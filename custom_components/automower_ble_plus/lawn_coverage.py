"""Read and update the allocation of departures to wired starting points."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from struct import error as StructError

from automower_ble.protocol import ResponseResult

from .features import (
    GET_STARTING_POINT_ENABLED,
    GET_STARTING_POINT_PROPORTION,
    SET_STARTING_POINT_ENABLED,
    SET_STARTING_POINT_PROPORTION,
    U8,
    Reading,
)
from .sites import async_active_installation_id
from .transport import AutomowerClient, CommandRejected, MowerConnectionError


@dataclass(frozen=True, slots=True)
class StartingPointAllocation:
    """Whether a starting point is enabled and how often the mower uses it."""

    enabled: bool
    proportion: int


type LawnCoverage = dict[int, StartingPointAllocation]


@dataclass(frozen=True, slots=True)
class LawnCoverageSnapshot:
    """The active installation and the allocations shown in its editor."""

    installation_id: int | None
    points: LawnCoverage


class LawnCoverageError(ValueError):
    """A save result with the live allocation when it can be verified."""

    def __init__(
        self, reason: str, observed: LawnCoverageSnapshot | None = None
    ) -> None:
        super().__init__(reason)
        self.reason = reason
        self.observed = observed


def active_proportion(points: LawnCoverage) -> int:
    """Return the share of departures assigned to active points."""
    return sum(point.proportion for point in points.values() if point.enabled)


async def async_read_lawn_coverage(
    client: AutomowerClient, indexes: Iterable[int], *, include_inactive: bool = True
) -> LawnCoverage:
    """Read each available point using the same settings as the native controls."""
    result = {}
    for index in indexes:
        enabled = Reading(GET_STARTING_POINT_ENABLED, U8, U8.pack(index))
        try:
            active = enabled.decode(
                await client.command(enabled.command, enabled.arguments)
            )
        except CommandRejected as err:
            if err.unsupported or err.result == ResponseResult.OUT_OF_RANGE:
                continue
            raise
        if active not in (0, 1):
            raise ValueError("The mower returned an invalid starting point status")
        proportion = 0
        if active or include_inactive:
            share = Reading(GET_STARTING_POINT_PROPORTION, U8, enabled.arguments)
            proportion = share.decode(
                await client.command(share.command, share.arguments)
            )
            if proportion > 100:
                raise ValueError(
                    "The mower returned an invalid starting point percentage"
                )
        result[index] = StartingPointAllocation(bool(active), proportion)
    return result


async def async_read_lawn_coverage_snapshot(
    client: AutomowerClient, indexes: tuple[int, ...]
) -> LawnCoverageSnapshot:
    """Capture points with the installation they belong to."""
    installation = await async_active_installation_id(client)
    points = await async_read_lawn_coverage(client, indexes)
    if installation != await async_active_installation_id(client):
        raise LawnCoverageError("lawn_coverage_changed")
    return LawnCoverageSnapshot(installation, points)


async def _async_apply_changes(
    client: AutomowerClient,
    installation: int | None,
    confirmed: LawnCoverage,
    requested: LawnCoverage,
) -> None:
    """Apply changes in an order that frees shares before allocating them."""
    disable = [
        (index, "enabled", False)
        for index in confirmed
        if confirmed[index].enabled and not requested[index].enabled
    ]
    proportions = [
        (index, "proportion", requested[index].proportion)
        for index in sorted(
            confirmed, key=lambda i: requested[i].proportion - confirmed[i].proportion
        )
        if requested[index].proportion != confirmed[index].proportion
    ]
    enable = [
        (index, "enabled", True)
        for index in confirmed
        if requested[index].enabled and not confirmed[index].enabled
    ]
    for index, field, value in (*disable, *proportions, *enable):
        if (
            installation is not None
            and await async_active_installation_id(client) != installation
        ):
            raise ValueError("The active installation changed during the update")
        if field == "enabled":
            read, write = GET_STARTING_POINT_ENABLED, SET_STARTING_POINT_ENABLED
        else:
            read, write = GET_STARTING_POINT_PROPORTION, SET_STARTING_POINT_PROPORTION
        args = U8.pack(index)
        reading = Reading(read, U8, args)
        if reading.decode(await client.command(read, args)) != getattr(
            confirmed[index], field
        ):
            raise ValueError("The starting point changed during the update")
        await client.command(write, args + U8.pack(value))
        if reading.decode(await client.command(read, args)) != value:
            raise ValueError("The mower did not confirm the starting point setting")
        confirmed[index] = replace(confirmed[index], **{field: value})


async def async_replace_lawn_coverage(
    client: AutomowerClient,
    indexes: tuple[int, ...],
    original: LawnCoverageSnapshot,
    requested: LawnCoverage,
) -> LawnCoverageSnapshot:
    """Check the edited snapshot, verify the save, and recover known partial writes."""
    if requested.keys() != original.points.keys() or any(
        not 0 <= point.proportion <= 100 for point in requested.values()
    ):
        raise ValueError("Choose percentages from 0 to 100 for the points shown")
    if active_proportion(requested) > 100:
        raise LawnCoverageError("lawn_coverage_total")
    before = await async_read_lawn_coverage_snapshot(client, indexes)
    if before != original:
        raise LawnCoverageError("lawn_coverage_changed", before)
    current = dict(before.points)
    try:
        await _async_apply_changes(client, before.installation_id, current, requested)
        verified = await async_read_lawn_coverage_snapshot(client, indexes)
        if verified == LawnCoverageSnapshot(before.installation_id, requested):
            return verified
    except (CommandRejected, MowerConnectionError, ValueError, StructError) as err:
        if not client.is_connected():
            raise LawnCoverageError("lawn_coverage_unconfirmed") from err
        try:
            observed = await async_read_lawn_coverage_snapshot(client, indexes)
            if (
                observed == LawnCoverageSnapshot(before.installation_id, current)
                and active_proportion(original.points) <= 100
            ):
                await _async_apply_changes(
                    client,
                    before.installation_id,
                    dict(observed.points),
                    original.points,
                )
                observed = await async_read_lawn_coverage_snapshot(client, indexes)
        except CommandRejected, MowerConnectionError, ValueError, StructError:
            observed = None
        reason = (
            "lawn_coverage_failed"
            if observed == original
            else "lawn_coverage_unconfirmed"
        )
        raise LawnCoverageError(reason, observed) from err
    raise LawnCoverageError("lawn_coverage_unconfirmed", verified)

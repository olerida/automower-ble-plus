"""Read and update the mower's wired starting points."""

from collections.abc import Iterable
from contextlib import suppress
from dataclasses import dataclass, replace
from struct import error as StructError

from automower_ble.protocol import ResponseResult

from .features import (
    GET_STARTING_POINT_ENABLED,
    GET_STARTING_POINT_PROPORTION,
    U8,
    Reading,
    Setting,
)
from .sites import async_active_installation_id
from .transport import AutomowerClient, CommandRejected, MowerConnectionError


@dataclass(frozen=True, slots=True)
class StartingPointAllocation:
    """The reported settings for one starting point."""

    enabled: bool
    proportion: int
    distance: int | None = None
    wire: int | None = None
    passage_cutting: bool | None = None


type LawnCoverage = dict[int, StartingPointAllocation]
type StartingPointSettings = dict[int, dict[str, Setting]]
OPTIONAL_FIELDS = ("wire", "distance", "passage_cutting")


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


async def _async_read_setting(client: AutomowerClient, setting: Setting) -> int:
    reading = setting.variants[0].read
    return reading.decode(await client.command(reading.command, reading.arguments))


async def _async_write_checked(
    client: AutomowerClient,
    installation: int | None,
    setting: Setting,
    expected: int,
    value: int,
) -> None:
    """Change a starting point setting after confirming its current value."""
    if (
        installation is not None
        and await async_active_installation_id(client) != installation
    ):
        raise ValueError("The active installation changed during the update")
    if await _async_read_setting(client, setting) != expected:
        raise ValueError("The starting point changed during the update")
    variant = setting.variants[0]
    await client.command(variant.write, setting.encode(variant, value))
    if await _async_read_setting(client, setting) != value:
        raise ValueError("The mower did not confirm the starting point setting")


async def async_change_starting_point_to_boundary(
    client: AutomowerClient, wire: Setting, passage: Setting, value: int
) -> int | None:
    """Disable passage mowing before changing an individual point to a boundary."""
    installation = await async_active_installation_id(client)
    old_wire = await _async_read_setting(client, wire)
    try:
        old_passage = await _async_read_setting(client, passage)
    except CommandRejected as err:
        if err.unsupported or err.result in (
            ResponseResult.OUT_OF_RANGE,
            ResponseResult.NOT_AVAILABLE,
        ):
            old_passage = None
        else:
            raise
    if old_passage == 1:
        await _async_write_checked(client, installation, passage, 1, 0)
    elif old_passage not in (None, 0):
        raise ValueError("The mower returned an invalid passage mowing status")
    try:
        await _async_write_checked(client, installation, wire, old_wire, value)
        if installation != await async_active_installation_id(client):
            raise ValueError("The active installation changed during the update")
    except CommandRejected, MowerConnectionError, ValueError, StructError:
        if (
            old_passage == 1
            and old_wire >= 2
            and old_wire in wire.option_values
            and client.is_connected()
        ):
            with suppress(
                CommandRejected, MowerConnectionError, ValueError, StructError
            ):
                if await _async_read_setting(client, wire) == old_wire:
                    await _async_write_checked(client, installation, passage, 0, 1)
        raise
    return None if old_passage is None else 0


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
    client: AutomowerClient, settings: StartingPointSettings
) -> LawnCoverageSnapshot:
    """Capture points with the installation they belong to."""
    installation = await async_active_installation_id(client)
    points = await async_read_lawn_coverage(client, settings)
    for index, point in points.items():
        extras = {}
        for field in OPTIONAL_FIELDS:
            if (setting := settings[index].get(field)) is None:
                continue
            if field == "passage_cutting" and "wire" not in extras:
                continue
            variant = setting.variants[0]
            try:
                value = await _async_read_setting(client, setting)
                setting.encode(variant, value)
            except CommandRejected as err:
                if err.unsupported or err.result in (
                    ResponseResult.OUT_OF_RANGE,
                    ResponseResult.NOT_AVAILABLE,
                ):
                    continue
                raise
            except ValueError:
                continue
            extras[field] = bool(value) if field == "passage_cutting" else value
        points[index] = replace(point, **extras)
    if installation != await async_active_installation_id(client):
        raise LawnCoverageError("lawn_coverage_changed")
    return LawnCoverageSnapshot(installation, points)


async def _async_apply_changes(
    client: AutomowerClient,
    settings: StartingPointSettings,
    installation: int | None,
    confirmed: LawnCoverage,
    requested: LawnCoverage,
) -> None:
    """Free shares first and change wires with passage mowing turned off."""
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
    disable_passages = [
        (index, "passage_cutting", False)
        for index in confirmed
        if confirmed[index].passage_cutting
        and requested[index].passage_cutting is False
    ]
    route = [
        (index, field, getattr(requested[index], field))
        for index in confirmed
        for field in ("wire", "distance")
        if getattr(requested[index], field) != getattr(confirmed[index], field)
    ]
    enable_passages = [
        (index, "passage_cutting", True)
        for index in confirmed
        if requested[index].passage_cutting
        and confirmed[index].passage_cutting is False
    ]
    enable = [
        (index, "enabled", True)
        for index in confirmed
        if requested[index].enabled and not confirmed[index].enabled
    ]
    for index, field, value in (
        *disable,
        *proportions,
        *disable_passages,
        *route,
        *enable_passages,
        *enable,
    ):
        await _async_write_checked(
            client,
            installation,
            settings[index][field],
            getattr(confirmed[index], field),
            value,
        )
        confirmed[index] = replace(confirmed[index], **{field: value})


async def async_replace_lawn_coverage(
    client: AutomowerClient,
    settings: StartingPointSettings,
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
    for index, point in requested.items():
        old = original.points[index]
        for field in OPTIONAL_FIELDS:
            value = getattr(point, field)
            if (value is None) != (getattr(old, field) is None):
                raise ValueError("Choose from the starting point settings shown")
            if value is not None:
                setting = settings[index][field]
                setting.encode(setting.variants[0], value)
        if (
            point.wire in (0, 1)
            and point.passage_cutting
            and (point.wire != old.wire or point.passage_cutting != old.passage_cutting)
        ):
            raise ValueError("Passage mowing requires a guide wire")
    before = await async_read_lawn_coverage_snapshot(client, settings)
    if before != original:
        raise LawnCoverageError("lawn_coverage_changed", before)
    current = dict(before.points)
    try:
        await _async_apply_changes(
            client, settings, before.installation_id, current, requested
        )
        verified = await async_read_lawn_coverage_snapshot(client, settings)
        if verified == LawnCoverageSnapshot(before.installation_id, requested):
            return verified
    except (CommandRejected, MowerConnectionError, ValueError, StructError) as err:
        if not client.is_connected():
            raise LawnCoverageError("lawn_coverage_unconfirmed") from err
        try:
            observed = await async_read_lawn_coverage_snapshot(client, settings)
            if (
                observed == LawnCoverageSnapshot(before.installation_id, current)
                and active_proportion(original.points) <= 100
            ):
                await _async_apply_changes(
                    client,
                    settings,
                    before.installation_id,
                    dict(observed.points),
                    original.points,
                )
                observed = await async_read_lawn_coverage_snapshot(client, settings)
        except CommandRejected, MowerConnectionError, ValueError, StructError:
            observed = None
        reason = (
            "lawn_coverage_failed"
            if observed == original
            else "lawn_coverage_unconfirmed"
        )
        raise LawnCoverageError(reason, observed) from err
    raise LawnCoverageError("lawn_coverage_unconfirmed", verified)

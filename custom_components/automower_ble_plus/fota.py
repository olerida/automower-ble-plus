"""Identify and manage vendor firmware already offered by the mower."""

from dataclasses import dataclass
from enum import IntEnum

from .features import GET_FIRMWARE, U8, U32, Reading
from .transport import AutomowerClient, CommandRejected, MowerConnectionError
from .wire import Command, Event

FIRMWARE_UPDATE_REQUIRED = "firmware_update_required"


class UpdatePhase(IntEnum):
    """Firmware update phases shared by the mower and charging station."""

    DISABLED = 0
    IDLE = 1
    DOWNLOADING = 2
    PAUSED = 3
    READY = 4
    INSTALLING = 5
    SCHEDULED = 6


class UpdateConnection(IntEnum):
    """Connectivity reported by the firmware update subsystem."""

    NOT_CONNECTED = 0
    CONNECTING = 1
    CONNECTED = 2


@dataclass(frozen=True, slots=True)
class FirmwareTarget:
    """HCP operations for one firmware recipient."""

    family: int
    state_operation: int
    version_operation: int
    check_operation: int
    install_operation: int
    installed: Command
    status_subscription: Command
    last_check_operation: int
    connection_operation: int
    progress_operation: int | None = None


FIRMWARE_TARGETS = {
    "mower_firmware_update": FirmwareTarget(
        5296, 6, 9, 8, 10, GET_FIRMWARE, Command(5296, 16), 12, 7, 36
    ),
    "station_firmware_update": FirmwareTarget(
        6244, 4, 7, 6, 8, Command(6552, 13), Command(6244, 14), 10, 5
    ),
}


def is_firmware_status_update(event: Event, target: FirmwareTarget) -> bool:
    """Recognize the status event with or without a transfer progress byte."""
    sizes = (69, 70) if target.progress_operation is not None else (69,)
    return (
        event.family == target.family
        and event.event_id == 0
        and len(event.payload) in sizes
        and event.payload[0] in UpdatePhase
    )


@dataclass(frozen=True, slots=True)
class FirmwareStatus:
    """The installed package and the update reported by the device."""

    phase: UpdatePhase
    installed: str
    offered: str | None
    progress: int | None
    last_check_seconds: int | None = None
    connection: UpdateConnection | None = None


async def _async_read_update_diagnostic(
    client: AutomowerClient, reading: Reading
) -> int | None:
    """Read an optional property independently of the update state."""
    try:
        return reading.decode(await client.command(reading.command))
    except CommandRejected, MowerConnectionError, ValueError:
        return None


async def async_read_firmware_status(
    client: AutomowerClient,
    target: FirmwareTarget,
    *,
    include_diagnostics: bool = False,
) -> FirmwareStatus | None:
    """Read the device's own update state and versions."""
    available = Reading(Command(target.family, 1), U8)
    if available.decode(await client.command(available.command)) != 1:
        return None
    phase_reader = Reading(Command(target.family, target.state_operation), U8)
    phase = UpdatePhase(phase_reader.decode(await client.command(phase_reader.command)))
    installed = (
        (await client.command(target.installed))
        .partition(b"\0")[0]
        .decode("ascii")
        .strip()
    )
    if not installed:
        return None

    offered = None
    if phase not in (UpdatePhase.DISABLED, UpdatePhase.IDLE):
        offered = (
            await client.command(Command(target.family, target.version_operation))
        ).partition(b"\0")[0].decode("ascii").strip() or None

    progress = None
    if phase == UpdatePhase.DOWNLOADING and target.progress_operation is not None:
        reader = Reading(Command(target.family, target.progress_operation), U8)
        try:
            reported = reader.decode(await client.command(reader.command))
        except CommandRejected as err:
            if not err.unsupported:
                raise
        else:
            if reported <= 100:
                progress = reported
    last_check = None
    connection = None
    if include_diagnostics:
        reported_check = await _async_read_update_diagnostic(
            client, Reading(Command(target.family, target.last_check_operation), U32)
        )
        if reported_check is not None and 0 < reported_check < 0xFFFFFFFF:
            last_check = reported_check
        reported_connection = await _async_read_update_diagnostic(
            client, Reading(Command(target.family, target.connection_operation), U8)
        )
        if reported_connection is not None and reported_connection in UpdateConnection:
            connection = UpdateConnection(reported_connection)
    return FirmwareStatus(phase, installed, offered, progress, last_check, connection)

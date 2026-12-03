"""Read and recenter the mower's GeoFence over BLE."""

from .features import POSITION, U8, U16, Reading
from .transport import AutomowerClient, CommandRejected
from .wire import Command, Event

GEOFENCE_AVAILABLE = Command(4734, 0)
GEOFENCE_CENTER_SETTABLE = Command(4734, 5)
GEOFENCE_EVENTS = Command(4734, 12)
GEOFENCE_STATUS = "geofence_status"
GEOFENCE_STATES = ("outside", "inside")
GEOFENCE_SETTING_KEYS = frozenset(
    {"geofence_enabled", "geofence_radius", "geofence_sensitivity"}
)
_ENABLED = Command(4734, 2)
_STATUS = Command(4734, 9)
_CENTER = Command(4734, 4)
_RECENTER = Command(4734, 6)


def is_geofence_update(event: Event) -> bool:
    """Recognize notifications that can affect the fence state or settings."""
    return event.family == GEOFENCE_EVENTS.family and (
        (event.event_id in (0, 3) and event.payload in (b"\x00", b"\x01"))
        or (event.event_id == 1 and len(event.payload) == POSITION.size)
        or (event.event_id == 2 and len(event.payload) == U16.size)
    )


async def async_read_geofence_status(client: AutomowerClient) -> int | None:
    """Read the status only while the mower confirms its GeoFence is enabled."""
    for command in (GEOFENCE_AVAILABLE, _ENABLED):
        if Reading(command, U8).decode(await client.command(command)) != 1:
            return None
    status = Reading(_STATUS, U8).decode(await client.command(_STATUS))
    return status if status < len(GEOFENCE_STATES) else None


async def async_get_geofence(client: AutomowerClient) -> dict:
    """Return the fence settings exposed by this mower."""
    try:
        available = U8.unpack(await client.command(GEOFENCE_AVAILABLE))[0] == 1
    except CommandRejected as err:
        if not err.unsupported:
            raise
        available = False
    data = {"available": available}
    if not available:
        return data
    for key, operation, codec in (
        ("enabled", _ENABLED, U8),
        ("center_settable", GEOFENCE_CENTER_SETTABLE, U8),
        ("radius_m", Command(4734, 10), U16),
        ("sensitivity", Command(4734, 7), U8),
        ("status", _STATUS, U8),
    ):
        try:
            value = codec.unpack(await client.command(operation))[0]
        except CommandRejected as err:
            if err.unsupported:
                continue
            raise
        data[key] = value == 1 if key in ("enabled", "center_settable") else value
    try:
        longitude, latitude = POSITION.unpack(await client.command(_CENTER))
    except CommandRejected as err:
        if not err.unsupported:
            raise
    else:
        data["center_raw"] = {"longitude": longitude, "latitude": latitude}
    return data


async def async_recenter_geofence(client: AutomowerClient, pin: bytes) -> None:
    """Recenter at the mower's position using its operator PIN."""
    available = U8.unpack(await client.command(GEOFENCE_AVAILABLE))[0]
    if (
        available != 1
        or U8.unpack(await client.command(GEOFENCE_CENTER_SETTABLE))[0] != 1
    ):
        raise ValueError(
            "The mower does not currently allow moving the GeoFence center"
        )
    await client.command(_RECENTER, pin)

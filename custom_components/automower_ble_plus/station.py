"""Discover charging stations, pair them, and read wire signals over BLE."""

from contextlib import suppress
from dataclasses import dataclass
from struct import Struct
from time import monotonic

from automower_ble.protocol import MowerActivity
from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant, callback

from .features import GET_ACTIVITY, U8, U32, Reading
from .transport import AutomowerClient, CommandRejected
from .wire import Command, Event

_INSTALLED_LOOPS = Command(4462, 29)
_LOOP_SIGNALS = Command(4462, 13)
_SIGNAL_QUALITY = Command(4462, 14)
_LOOPS = ("A", "F", "N", "G1", "G2", "G3")
_INSTALLED = Struct("<6B")
_SIGNALS = Struct("<6h")
_CHARGING_STATION = 4692
STATION_SETTINGS_SUBSCRIPTIONS = (
    Command(_CHARGING_STATION, 11),
    Command(_CHARGING_STATION, 0),
)
STATION_SETTING_KEYS = frozenset({"eco_mode", "mower_house"})
_IN_CHARGING_STATION = Command(_CHARGING_STATION, 27)
_PAIR_CHARGING_STATION = Command(_CHARGING_STATION, 2)
_PAIR_CHARGING_STATION_BY_SERIAL = Command(_CHARGING_STATION, 16)
_GET_CHARGING_STATION_SERIAL = Command(_CHARGING_STATION, 17)
_GET_CHARGING_STATION_CONNECTED = Command(_CHARGING_STATION, 18)
STATION_SERIAL = "charging_station_serial"
STATION_CONNECTED = "charging_station_connected"
STATION_LINK_READINGS = {
    STATION_CONNECTED: Reading(_GET_CHARGING_STATION_CONNECTED, U8),
    STATION_SERIAL: Reading(_GET_CHARGING_STATION_SERIAL, U32),
}
_PAIRING_CHANNEL = b"\x01"
_PAIRING_FAILED = 1
_PAIRING_SUCCESS = 2
_AUTOMOWER_UUID = "98bd0001-0b0e-421a-84e5-ddbf75dc6de4"
_HUSQVARNA_MANUFACTURER = 0x0426
_CHARGING_STATION_TYPE = b"\x0c"
_SCAN_SECONDS = 10
_MAX_ADVERTISEMENT_AGE = 15


def is_station_settings_update(event: Event) -> bool:
    """Recognize legacy and current settings notifications."""
    return (
        event.family == _CHARGING_STATION
        and (
            (event.event_id == 0 and len(event.payload) == 2)
            or (event.event_id == 3 and len(event.payload) in (1, 2))
        )
        and all(value in (0, 1) for value in event.payload)
    )


@dataclass(frozen=True, slots=True)
class StationSearchSnapshot:
    """The editable wired search settings for an identified installation."""

    installation_id: int | None
    values: dict[str, int]


class StationSearchError(ValueError):
    """A settings save outcome and the most recent verified snapshot."""

    def __init__(
        self, reason: str, observed: StationSearchSnapshot | None = None
    ) -> None:
        super().__init__(reason)
        self.reason = reason
        self.observed = observed


def charging_station_advertised_serial(
    service_info: bluetooth.BluetoothServiceInfoBleak,
) -> int | None:
    """Read the charging station's serial from a Husqvarna advertisement."""
    if _AUTOMOWER_UUID not in service_info.service_uuids:
        return None
    payload = service_info.manufacturer_data.get(_HUSQVARNA_MANUFACTURER, b"")
    fields = {}
    offset = 0
    while offset < len(payload):
        length = payload[offset]
        end = offset + length + 1
        if end > len(payload):
            return None
        if length:
            tag = payload[offset + 1]
            if tag in (4, 6):
                if tag in fields:
                    return None
                fields[tag] = payload[offset + 2 : end]
        offset = end
    serial = fields.get(4, b"")
    if fields.get(6) != _CHARGING_STATION_TYPE or len(serial) != U32.size:
        return None
    return U32.unpack(serial)[0] or None


async def async_scan_charging_stations(hass: HomeAssistant) -> tuple[int, ...]:
    """Collect nearby charging station serial numbers from Home Assistant Bluetooth."""
    stations = set()
    oldest = monotonic() - _MAX_ADVERTISEMENT_AGE

    @callback
    def _async_collect(service_info: bluetooth.BluetoothServiceInfoBleak) -> bool:
        if (
            service_info.time >= oldest
            and (serial := charging_station_advertised_serial(service_info)) is not None
        ):
            stations.add(serial)
        return False

    with suppress(TimeoutError):
        await bluetooth.async_process_advertisements(
            hass,
            _async_collect,
            {
                "service_uuid": _AUTOMOWER_UUID,
                "manufacturer_id": _HUSQVARNA_MANUFACTURER,
                "connectable": False,
            },
            bluetooth.BluetoothScanningMode.ACTIVE,
            _SCAN_SECONDS,
        )
    return tuple(sorted(stations))


async def async_get_loop_signals(
    client: AutomowerClient, sensor_positions: str
) -> dict:
    """Measure the installed loops at each supported sensor position."""
    if not sensor_positions:
        return {"available": False}
    try:
        flags = _INSTALLED.unpack(await client.command(_INSTALLED_LOOPS))
    except CommandRejected as err:
        if err.unsupported:
            return {"available": False}
        raise

    installed = [name for name, flag in zip(_LOOPS, flags, strict=True) if flag == 1]
    sensors = {}
    if installed:
        for index, position in enumerate(sensor_positions.split()):
            argument = U8.pack(index)
            try:
                signals = _SIGNALS.unpack(await client.command(_LOOP_SIGNALS, argument))
            except CommandRejected as err:
                if err.unsupported:
                    continue
                raise
            reading = {
                "signals": {
                    name: level
                    for name, level in zip(_LOOPS, signals, strict=True)
                    if name in installed
                }
            }
            try:
                quality = U8.unpack(await client.command(_SIGNAL_QUALITY, argument))[0]
            except CommandRejected as err:
                if not err.unsupported:
                    raise
            else:
                if quality <= 100:
                    reading["signal_quality"] = quality
            sensors[position] = reading
    return {"available": True, "installed_loops": installed, "sensors": sensors}


async def async_pair_charging_station(
    client: AutomowerClient, subscription: int, *, serial: int | None = None
) -> None:
    """Pair using the installed station or an explicit serial and verify the result."""
    operation = _PAIR_CHARGING_STATION
    payload = b""
    if serial is not None:
        if not 1 <= serial <= 0xFFFFFFFF:
            raise ValueError("Enter the charging station's serial number")
        operation = _PAIR_CHARGING_STATION_BY_SERIAL
        payload = U32.pack(serial)
    try:
        docked = U8.unpack(await client.command(_IN_CHARGING_STATION))[0] == 1
    except CommandRejected as err:
        if not err.unsupported or serial is not None:
            raise
        activity = U8.unpack(await client.command(GET_ACTIVITY))[0]
        docked = activity in (MowerActivity.PARKED, MowerActivity.CHARGING)
    if not docked:
        raise ValueError("Put the mower in its charging station before pairing")

    await client.command(Command(_CHARGING_STATION, subscription), _PAIRING_CHANNEL)
    outcome = await client.command_and_wait_for_event(
        operation, (_PAIRING_FAILED, _PAIRING_SUCCESS), payload, timeout=180
    )
    if outcome.event_id != _PAIRING_SUCCESS or outcome.payload:
        raise ValueError("The mower did not confirm successful station pairing")
    if (
        serial is not None
        and U32.unpack(await client.command(_GET_CHARGING_STATION_SERIAL))[0] != serial
    ):
        raise ValueError(
            "The mower did not confirm the selected station's serial number"
        )

"""Binary telemetry reported by the mower."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .appdrive import APPDRIVE_BINARY_KEYS
from .connect_module import CELLULAR_MODEM_ENABLED
from .coordinator import MowerEntry
from .entity import MowerValueEntity, async_add_detected
from .epos import EPOS_BINARY_KEYS
from .features import CONNECT_ENABLED_KEY, STARTUP_SEQUENCE_REQUIRED, THEFT_ALARM_STATES
from .fota import FIRMWARE_UPDATE_REQUIRED
from .station import STATION_CONNECTED
from .vision import VISION_STATUS_KEYS


async def async_setup_entry(
    hass: HomeAssistant, entry: MowerEntry, add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add charging and theft alarm telemetry when available."""
    async_add_detected(
        entry,
        add_entities,
        {"charging": None},
        lambda key, _: ChargingSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        {"in_charging_station": None},
        lambda key, _: InChargingStationSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        {"target_height_active": None},
        lambda key, _: TargetHeightSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        {"wifi_connected": None},
        lambda key, _: WifiConnectionSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        {STATION_CONNECTED: None},
        lambda key, _: ConnectivityStatusSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        {FIRMWARE_UPDATE_REQUIRED: None, STARTUP_SEQUENCE_REQUIRED: None},
        lambda key, _: MowerProblemSensor(entry.runtime_data, key),
    )
    if all(
        setting.key != CONNECT_ENABLED_KEY for setting in entry.runtime_data.settings
    ):
        async_add_detected(
            entry,
            add_entities,
            {CONNECT_ENABLED_KEY: None},
            lambda key, _: DiagnosticStatusSensor(entry.runtime_data, key),
        )
    async_add_detected(
        entry,
        add_entities,
        {
            "theft_motion_alarm": None,
            "theft_geofence_alarm": None,
            "theft_stop_alarm": None,
        },
        lambda key, _: TheftAlarmSensor(entry.runtime_data, key),
    )
    async_add_detected(
        entry,
        add_entities,
        dict.fromkeys(
            VISION_STATUS_KEYS
            | EPOS_BINARY_KEYS
            | APPDRIVE_BINARY_KEYS
            | {"is_daylight", "aim_enabled", CELLULAR_MODEM_ENABLED}
        ),
        lambda key, _: DiagnosticStatusSensor(entry.runtime_data, key),
    )


class ChargingSensor(MowerValueEntity, BinarySensorEntity):
    """Whether the mower reports it is charging."""

    _attr_device_class = BinarySensorDeviceClass.BATTERY_CHARGING
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        return None if self.value is None else bool(self.value)


class TheftAlarmSensor(MowerValueEntity, BinarySensorEntity):
    """Indicate an active alarm reported by the firmware."""

    _attr_device_class = BinarySensorDeviceClass.TAMPER
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        value = self.value
        return value == 2 if value in (0, 1, 2, 3, 4) else None

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        value = self.value
        if isinstance(value, int) and 0 <= value < len(THEFT_ALARM_STATES):
            return {"alarm_state": THEFT_ALARM_STATES[value]}
        return None


class InChargingStationSensor(MowerValueEntity, BinarySensorEntity):
    """Whether the mower is physically in its charging station."""

    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        value = self.value
        return value == 1 if value in (0, 1) else None


class DiagnosticStatusSensor(MowerValueEntity, BinarySensorEntity):
    """A status flag reported by supported hardware."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        value = self.value
        return value == 1 if value in (0, 1) else None


class MowerProblemSensor(DiagnosticStatusSensor):
    """Report an unresolved condition reported by the mower."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM


class ConnectivityStatusSensor(DiagnosticStatusSensor):
    """Report a connection made by the mower."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY


class WifiConnectionSensor(ConnectivityStatusSensor):
    """Report whether the mower is connected to its Wi-Fi network."""

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        name = self.coordinator.data.get("wifi_ssid")
        return {"ssid": name} if self.is_on and isinstance(name, str) else None


class TargetHeightSensor(DiagnosticStatusSensor):
    """Report whether automatic cutting-height reduction is in progress."""

    @property
    def extra_state_attributes(self) -> dict[str, int] | None:
        if not self.is_on:
            return None
        return {
            attribute: value
            for attribute, key in (
                ("mower_start_time_seconds", "target_height_start_seconds"),
                ("duration_seconds", "target_height_duration_seconds"),
            )
            if isinstance(value := self.coordinator.data.get(key), int)
        } or None

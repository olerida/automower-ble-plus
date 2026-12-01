"""Set up an Automower by discovery or Bluetooth address."""

import asyncio
import re
from dataclasses import replace
from pathlib import Path
from struct import error as StructError
from uuid import UUID

import probatio as vol
from automower_ble.models import MowerModels
from automower_ble.protocol import ResponseResult
from homeassistant.components import bluetooth
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_ADDRESS, CONF_PASSWORD, CONF_PIN
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import Required, section
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector
from homeassistant.helpers.translation import async_get_translations

from .const import CORE_DOMAIN, DOMAIN
from .exit_angles import ExitAnglesError, ExitAnglesSnapshot
from .faults import FAULT_STATES
from .features import GET_BATTERY, GET_MODEL, MODEL, U8
from .lawn_coverage import (
    LawnCoverageError,
    LawnCoverageSnapshot,
    active_proportion,
)
from .station import (
    StationSearchError,
    StationSearchSnapshot,
    async_scan_charging_stations,
    charging_station_advertised_serial,
)
from .transport import AutomowerClient, CommandRejected, MowerConnectionError
from .wifi import WifiNetwork, encode_wifi_password

_SECRET = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)
_MAC = re.compile(r"(?:[A-F0-9]{2}:){5}[A-F0-9]{2}")
_PIN = re.compile(r"[0-9]{4}")
_CHANGELOG_URL = "https://github.com/olerida/automower-ble-plus/blob/main/CHANGELOG.md"
_RELEASE_NOTES_PATH = Path(__file__).with_name("release_notes.md")
_MESSAGE_PAGE_SIZE = 10
_MOWER_OPERATION_TIMES = {
    "mow_for": ("180", "360", "720", "1440"),
    "park_for": ("30", "180", "1440"),
    "mow_secondary_area": ("30", "90", "until_battery_low"),
}


def _read_release_highlights() -> str:
    """Read the version and highlights packaged in the Marketplace ZIP."""
    try:
        notes = _RELEASE_NOTES_PATH.read_text(encoding="utf-8").strip()
    except OSError, UnicodeError:
        return ""
    return f"{notes}\n\n" if notes else ""


def normalize_address(value: str) -> str:
    """Normalize a MAC address or a Core Bluetooth identifier."""
    address = value.strip().upper().replace("-", ":")
    if _MAC.fullmatch(address):
        return address
    return str(UUID(value.strip())).upper()


def core_controls_address(hass: HomeAssistant, address: str) -> bool:
    """Detect an enabled core entry for the same mower."""
    return any(
        entry.disabled_by is None
        and str(entry.data.get(CONF_ADDRESS, "")).upper() == address
        for entry in hass.config_entries.async_entries(CORE_DOMAIN)
    )


class AutomowerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Validate the local BLE connection before creating an entry."""

    address: str

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Open maintenance for the configured mower."""
        return AutomowerMaintenanceFlow()

    async def async_step_bluetooth(
        self, discovery_info: bluetooth.BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Ask for credentials for a discovered mower."""
        if charging_station_advertised_serial(discovery_info) is not None:
            return self.async_abort(reason="charging_station_discovered")
        self.address = discovery_info.address.upper()
        await self.async_set_unique_id(self.address)
        self._abort_if_unique_id_configured()
        if core_controls_address(self.hass, self.address):
            return self.async_abort(reason="core_entry_enabled")
        self.context["title_placeholders"] = {
            "name": discovery_info.name or self.address
        }
        return await self.async_step_bluetooth_confirm()

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        """Set up a mower by its BLE address and operator PIN."""
        return await self._async_configure("user", user_input)

    async def async_step_bluetooth_confirm(self, user_input=None) -> ConfigFlowResult:
        """Confirm setup with the mower's operator PIN."""
        return await self._async_configure("bluetooth_confirm", user_input)

    async def async_step_reauth(self, entry_data) -> ConfigFlowResult:
        """Start reauthentication for a configured mower."""
        self.address = entry_data[CONF_ADDRESS]
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None) -> ConfigFlowResult:
        """Accept the mower's updated operator PIN."""
        return await self._async_configure("reauth_confirm", user_input)

    async def _async_configure(self, step: str, user_input) -> ConfigFlowResult:
        errors = {}
        fields = {vol.Optional(vol.Secret(CONF_PIN)): _SECRET}
        if step == "user":
            fields = {vol.Required(CONF_ADDRESS): str, **fields}
        if user_input is not None:
            try:
                if step == "user":
                    self.address = normalize_address(user_input[CONF_ADDRESS])
                    await self.async_set_unique_id(self.address)
                    self._abort_if_unique_id_configured()
            except ValueError:
                errors[CONF_ADDRESS] = "invalid_address"
            else:
                if core_controls_address(self.hass, self.address):
                    return self.async_abort(reason="core_entry_enabled")
                pin = user_input.get(CONF_PIN) or None
                if pin is not None and not _PIN.fullmatch(pin):
                    errors[CONF_PIN] = "invalid_pin"
                else:
                    error, model = await self._async_validate(pin)
                    if error is not None:
                        errors["base"] = error
                    elif step == "reauth_confirm":
                        return self.async_update_reload_and_abort(
                            self._get_reauth_entry(), data_updates={CONF_PIN: pin}
                        )
                    else:
                        return self.async_create_entry(
                            title=model or "Automower",
                            data={CONF_ADDRESS: self.address, CONF_PIN: pin},
                        )
        suggested = user_input and {CONF_ADDRESS: user_input.get(CONF_ADDRESS)}
        description = {"name": getattr(self, "address", "")}
        if step != "reauth_confirm":
            description["changelog_url"] = _CHANGELOG_URL
            description["release_highlights"] = await self.hass.async_add_executor_job(
                _read_release_highlights
            )
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), suggested
            ),
            errors=errors,
            description_placeholders=description,
        )

    async def _async_validate(self, pin: str | None) -> tuple[str | None, str | None]:
        device = bluetooth.async_ble_device_from_address(
            self.hass, self.address, connectable=True
        )
        if device is None:
            return "cannot_connect", None
        client = AutomowerClient(self.address, pin)
        try:
            result = await client.connect(device)
            if result in (ResponseResult.INVALID_PIN, ResponseResult.NOT_ALLOWED):
                return "invalid_auth", None
            if result != ResponseResult.OK:
                return "cannot_connect", None
            model_id = MODEL.unpack(await client.command(GET_MODEL))
            U8.unpack(await client.command(GET_BATTERY))
        except CommandRejected as err:
            if err.result in (ResponseResult.INVALID_PIN, ResponseResult.NOT_ALLOWED):
                return "invalid_auth", None
            return "cannot_connect", None
        except MowerConnectionError, StructError:
            return "cannot_connect", None
        finally:
            await client.disconnect()
        identity = MowerModels.get(model_id)
        return None, identity.model if identity else None


class AutomowerMaintenanceFlow(OptionsFlow):
    """Manage one configured mower's maintenance features."""

    def __init__(self) -> None:
        self._scan_task: asyncio.Task[tuple[WifiNetwork, ...]] | None = None
        self._network_task: asyncio.Task[None] | None = None
        self._selected_network: WifiNetwork | None = None
        self._saved_networks: tuple[str, ...] | None = None
        self._network_result = "wifi_joined"
        self._epos_origin_site: int | None = None
        self._epos_origin_task: asyncio.Task[bool] | None = None
        self._epos_origin_result = "epos_origin_set"
        self._epos_boundary_context: tuple[int, int | None] | None = None
        self._connect_pairing_task: asyncio.Task[str] | None = None
        self._station_pairing_task: asyncio.Task[None] | None = None
        self._station_scan_task: asyncio.Task[tuple[int, ...]] | None = None
        self._nearby_station_serials: tuple[int, ...] = ()
        self._lawn_coverage_snapshot: LawnCoverageSnapshot | None = None
        self._exit_angles_snapshot: ExitAnglesSnapshot | None = None
        self._station_search_snapshot: StationSearchSnapshot | None = None
        self._message_history_offset = 0
        self._message_history_revision: tuple[int, bytes] | None = None

    async def async_step_init(self, user_input=None) -> ConfigFlowResult:
        """Offer maintenance for the capabilities this mower reports."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        options = [
            step
            for step, supported in (
                ("mower_operation", coordinator.mower_operations),
                ("wifi", coordinator.can_configure_wifi),
                ("lawn_coverage", coordinator.can_edit_lawn_coverage),
                ("exit_angles", coordinator.can_edit_exit_angles),
                ("station_search", coordinator.can_edit_station_search),
                ("message_history", coordinator.can_read_message_history),
                ("station_pairing", coordinator.can_pair_station_by_serial),
                ("reset", coordinator.can_reset_user_settings),
                ("change_pin", coordinator.can_change_pin),
                (
                    "request_connect_pairing_code",
                    coordinator.can_request_connect_pairing_code,
                ),
                ("remove_connect_pairings", coordinator.can_remove_connect_pairings),
                ("regenerate_aim_map", coordinator.can_regenerate_aim_map),
                (
                    "setup_epos_origin",
                    coordinator.epos_origin_installation_id is not None,
                ),
                ("change_epos_boundary", coordinator.can_change_epos_boundary),
            )
            if supported
        ]
        if len(options) > 1:
            return self.async_show_menu(step_id="init", menu_options=options)
        step = options[0] if options else "reset"
        return await getattr(self, f"async_step_{step}")()

    async def async_step_mower_operation(self, user_input=None) -> ConfigFlowResult:
        """Request mowing, parking or resuming the schedule from Home Assistant."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        operations = coordinator.mower_operations
        if not operations:
            return self.async_abort(reason="mower_operation_unavailable")

        errors = {}
        if user_input is not None:
            operation = user_input["operation"]
            if operation not in operations:
                errors["base"] = "mower_operation_changed"
            elif operation == "mow_secondary_area" and not user_input.get(
                "mower_in_area"
            ):
                errors["mower_in_area"] = "mower_operation_place_secondary"
            else:
                duration = user_input.get(f"{operation}_duration")
                seconds = (
                    int(duration) * 60 if duration and duration.isdigit() else None
                )
                try:
                    await coordinator.async_mower_action(
                        operation, seconds, require_available=True
                    )
                except HomeAssistantError:
                    errors["base"] = "mower_operation_failed"
                else:
                    return self.async_abort(reason="mower_operation_requested")
        fields = {
            vol.Required("operation"): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(operations), translation_key="mower_operation"
                )
            )
        }
        for operation, times in _MOWER_OPERATION_TIMES.items():
            if operation in operations:
                fields[
                    Required(
                        f"{operation}_duration",
                        default=times[0],
                        visible={"field": "operation", "value": operation},
                    )
                ] = selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=list(times), translation_key="mower_operation_duration"
                    )
                )
        if "mow_secondary_area" in operations:
            fields[
                Required(
                    "mower_in_area",
                    default=False,
                    visible={"field": "operation", "value": "mow_secondary_area"},
                )
            ] = selector.BooleanSelector()
        next_start = (
            await coordinator.async_read_next_start()
            if "park_until_next_start" in operations
            else None
        )
        return self.async_show_form(
            step_id="mower_operation",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), user_input
            ),
            errors=errors,
            description_placeholders={
                "name": entry.title,
                "next_start": next_start.strftime("%Y-%m-%d %H:%M %Z")
                if next_start
                else "—",
            },
        )

    async def async_step_message_history(self, user_input=None) -> ConfigFlowResult:
        """Show the mower's stored messages without writing to the mower."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        if not coordinator.can_read_message_history:
            return self.async_abort(reason="message_history_unavailable")

        offset = self._message_history_offset
        match (user_input or {}).get("navigation"):
            case "previous":
                offset = max(0, offset - _MESSAGE_PAGE_SIZE)
            case "next":
                offset += _MESSAGE_PAGE_SIZE
            case "refresh":
                offset = 0
        self._message_history_offset = offset
        errors = {}
        try:
            page = await coordinator.async_read_history(
                offset, _MESSAGE_PAGE_SIZE, include_revision=True
            )
            if offset and page["revision"] != self._message_history_revision:
                offset = self._message_history_offset = 0
                page = await coordinator.async_read_history(
                    offset, _MESSAGE_PAGE_SIZE, include_revision=True
                )
                errors["base"] = "message_history_updated"
        except HomeAssistantError:
            return self.async_show_form(
                step_id="message_history_retry",
                data_schema=vol.Schema({}),
                last_step=False,
            )

        self._message_history_revision = page["revision"]
        total = page["total"]
        if not total:
            return self.async_abort(reason="message_history_empty")
        translations = await async_get_translations(
            self.hass, self.hass.config.language, "entity", {DOMAIN}
        )
        labels = f"component.{DOMAIN}.entity"
        records = []
        for message in page["messages"]:
            code = message["code"]
            if not code:
                continue
            severity = message.get("severity_name", "unknown")
            level = translations.get(
                f"{labels}.event.message_events.state_attributes.event_type.state.{severity}",
                severity.capitalize(),
            )
            state = FAULT_STATES.get(code)
            title = translations.get(
                f"{labels}.sensor.active_fault.state.{state}", message.get("message")
            )
            # The app displays the timestamp against the mower's wall clock.
            timestamp = (message.get("timestamp") or "")[:16].replace("T", " ") or "—"
            title_with_code = f"{title} (#{code})" if title else f"#{code}"
            records.append(f"- {timestamp} · {level} · {title_with_code}")

        last = offset + len(page["messages"])
        choices = ["refresh"]
        if offset:
            choices.append("previous")
        if last < total:
            choices.append("next")
        return self.async_show_form(
            step_id="message_history",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "navigation", default=choices[-1]
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=choices,
                            translation_key="message_history_navigation",
                        )
                    )
                }
            ),
            errors=errors,
            last_step=False,
            description_placeholders={
                "first": str(offset + 1),
                "last": str(last),
                "total": str(total),
                "messages": "\n".join(records) or "—",
            },
        )

    async def async_step_message_history_retry(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Retry the previous read after a Bluetooth connection failure."""
        return await self.async_step_message_history()

    async def async_step_station_search(self, user_input=None) -> ConfigFlowResult:
        """Configure how the mower searches for its charging station."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="station_search_unavailable")
        coordinator = entry.runtime_data
        snapshot = self._station_search_snapshot
        if snapshot is None:
            try:
                self._station_search_snapshot = (
                    snapshot
                ) = await coordinator.async_read_station_search()
            except StationSearchError as err:
                return self.async_abort(reason=err.reason)
        settings = coordinator.station_search_settings
        errors = {}
        if user_input is not None:
            values = dict(snapshot.values)
            for key, value in user_input.items():
                if key == "station_search_range":
                    values[key] = settings[key].options.index(value)
                elif key.endswith("_delay"):
                    if value != values[key] / 60:
                        if not float(value).is_integer():
                            errors["base"] = "station_search_invalid"
                            break
                        values[key] = int(value) * 60
                else:
                    values[key] = int(value)
            if not errors:
                try:
                    await coordinator.async_replace_station_search(snapshot, values)
                except StationSearchError as err:
                    if err.observed is None:
                        return self.async_abort(reason=err.reason)
                    self._station_search_snapshot = snapshot = err.observed
                    errors["base"] = err.reason
                else:
                    return self.async_abort(reason="station_search_saved")

        if not snapshot.values:
            return self.async_abort(reason="station_search_unavailable")
        fields = {}
        for key, value in snapshot.values.items():
            setting = settings[key]
            if setting.options:
                fields[vol.Required(key, default=setting.options[value])] = (
                    selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(setting.options),
                            translation_key="station_search_range",
                        )
                    )
                )
            elif key.endswith("_delay"):
                route = key.removesuffix("_delay")
                fields[
                    Required(
                        key,
                        default=value / 60,
                        visible={"field": route, "value": True}
                        if route in snapshot.values
                        else None,
                    )
                ] = selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=setting.minimum / 60,
                        max=setting.maximum / 60,
                        step=setting.step / 60,
                        mode=selector.NumberSelectorMode.BOX,
                        unit_of_measurement="min",
                    )
                )
            else:
                fields[vol.Required(key, default=bool(value))] = (
                    selector.BooleanSelector()
                )
        return self.async_show_form(
            step_id="station_search", data_schema=vol.Schema(fields), errors=errors
        )

    async def async_step_exit_angles(self, user_input=None) -> ConfigFlowResult:
        """Edit both departure sectors in the active boundary-wire installation."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="exit_angles_unavailable")
        coordinator = entry.runtime_data
        if self._exit_angles_snapshot is None:
            try:
                self._exit_angles_snapshot = await coordinator.async_read_exit_angles()
            except HomeAssistantError:
                return self.async_abort(reason="exit_angles_unavailable")
        snapshot = self._exit_angles_snapshot
        errors = {}
        if user_input is not None:
            values = {key: int(value) for key, value in user_input.items()}
            if values != user_input:
                errors["base"] = "exit_angles_invalid"
            else:
                try:
                    await coordinator.async_replace_exit_angles(snapshot, values)
                except ExitAnglesError as err:
                    if err.observed is None:
                        return self.async_abort(reason=err.reason)
                    self._exit_angles_snapshot = snapshot = err.observed
                    if err.reason == "exit_angles_changed":
                        user_input = None
                    errors["base"] = err.reason
                else:
                    return self.async_abort(reason="exit_angles_saved")

        fields = {}
        for key, setting in coordinator.exit_angle_settings.items():
            fields[vol.Required(key, default=(user_input or snapshot.values)[key])] = (
                selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=setting.minimum,
                        max=setting.maximum,
                        step=setting.step,
                        mode=selector.NumberSelectorMode.BOX,
                        unit_of_measurement=setting.unit,
                    )
                )
            )
        return self.async_show_form(
            step_id="exit_angles", data_schema=vol.Schema(fields), errors=errors
        )

    async def async_step_lawn_coverage(self, user_input=None) -> ConfigFlowResult:
        """Edit the active installation's settings for each starting point."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_edit_lawn_coverage
        ):
            return self.async_abort(reason="lawn_coverage_unavailable")
        coordinator = entry.runtime_data
        if self._lawn_coverage_snapshot is None:
            try:
                self._lawn_coverage_snapshot = (
                    await coordinator.async_read_lawn_coverage()
                )
            except HomeAssistantError:
                return self.async_abort(reason="lawn_coverage_unavailable")
        snapshot = self._lawn_coverage_snapshot
        if not snapshot.points:
            return self.async_abort(reason="lawn_coverage_unavailable")
        settings = coordinator.starting_point_settings
        errors = {}
        if user_input is not None:
            if any(
                not float(fields[field]).is_integer()
                for fields in user_input.values()
                for field in ("proportion", "distance")
                if field in fields
            ):
                errors["base"] = "lawn_coverage_whole_numbers"
            else:
                requested = {}
                for index, point in snapshot.points.items():
                    values = user_input[f"point_{index}"]
                    wire = point.wire
                    if "wire" in values:
                        wire_setting = settings[index]["wire"]
                        wire = wire_setting.option_values[
                            wire_setting.options.index(values["wire"])
                        ]
                    passage = values.get("passage_cutting", point.passage_cutting)
                    if wire in (0, 1) and wire != point.wire and passage is not None:
                        passage = False
                    requested[index] = replace(
                        point,
                        enabled=values["enabled"],
                        proportion=int(values["proportion"]),
                        wire=wire,
                        distance=int(values["distance"])
                        if "distance" in values
                        else point.distance,
                        passage_cutting=passage,
                    )
                try:
                    await coordinator.async_replace_lawn_coverage(snapshot, requested)
                except LawnCoverageError as err:
                    if err.reason == "lawn_coverage_unconfirmed":
                        return self.async_abort(reason=err.reason)
                    if err.reason == "lawn_coverage_changed":
                        if err.observed is None or not err.observed.points:
                            return self.async_abort(reason="lawn_coverage_unavailable")
                        self._lawn_coverage_snapshot = snapshot = err.observed
                        user_input = None
                    errors["base"] = err.reason
                except HomeAssistantError:
                    errors["base"] = "lawn_coverage_failed"
                else:
                    return self.async_abort(reason="lawn_coverage_saved")

        percentage = selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=0,
                max=100,
                step=1,
                mode=selector.NumberSelectorMode.BOX,
                unit_of_measurement="%",
            )
        )
        fields = {}
        for index, point in snapshot.points.items():
            name = f"point_{index}"
            suggested = (user_input or {}).get(name, {})
            point_fields = {
                vol.Required(
                    "enabled", default=suggested.get("enabled", point.enabled)
                ): selector.BooleanSelector(),
                vol.Required(
                    "proportion", default=suggested.get("proportion", point.proportion)
                ): percentage,
            }
            if point.wire is not None:
                wire_setting = settings[index]["wire"]
                options = wire_setting.options
                wire_index = wire_setting.option_values.index(point.wire)
                point_fields[
                    vol.Required(
                        "wire", default=suggested.get("wire", options[wire_index])
                    )
                ] = selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=list(options), translation_key="lawn_coverage_wire"
                    )
                )
            if point.distance is not None:
                distance = settings[index]["distance"]
                point_fields[
                    vol.Required(
                        "distance", default=suggested.get("distance", point.distance)
                    )
                ] = selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=distance.minimum,
                        max=distance.maximum,
                        step=distance.step,
                        mode=selector.NumberSelectorMode.BOX,
                        unit_of_measurement=distance.unit,
                    )
                )
            if point.passage_cutting is not None:
                point_fields[
                    Required(
                        "passage_cutting",
                        default=suggested.get("passage_cutting", point.passage_cutting),
                        visible={
                            "field": "wire",
                            "operator": "in",
                            "value": [
                                option
                                for value, option in zip(
                                    wire_setting.option_values, options, strict=True
                                )
                                if value >= 2
                            ],
                        },
                    )
                ] = selector.BooleanSelector()
            fields[vol.Required(name)] = section(vol.Schema(point_fields))
        return self.async_show_form(
            step_id="lawn_coverage",
            data_schema=vol.Schema(fields),
            errors=errors,
            description_placeholders={
                "name": entry.title,
                "active_percentage": str(active_proportion(snapshot.points)),
            },
        )

    async def async_step_change_epos_boundary(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Confirm the target perimeter and the reset it can trigger."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        if not coordinator.can_change_epos_boundary:
            return self.async_abort(reason="epos_boundary_unavailable")
        if self._epos_boundary_context is None:
            try:
                self._epos_boundary_context = (
                    await coordinator.async_epos_boundary_context()
                )
            except HomeAssistantError:
                return self.async_abort(reason="epos_boundary_unavailable")

        current = self._epos_boundary_context[0]
        errors = {}
        if user_input is not None:
            enabled = user_input["epos_boundary"] == "epos"
            if enabled == current:
                errors["epos_boundary"] = "epos_boundary_already_selected"
            elif not user_input["confirm_epos_boundary"]:
                errors["confirm_epos_boundary"] = "epos_boundary_confirmation_required"
            else:
                try:
                    confirmed = await coordinator.async_set_epos_boundary(
                        enabled, self._epos_boundary_context
                    )
                except HomeAssistantError:
                    return self.async_abort(reason="epos_boundary_failed")
                return self.async_abort(
                    reason="epos_boundary_changed"
                    if confirmed
                    else "epos_boundary_unconfirmed"
                )

        return self.async_show_form(
            step_id="change_epos_boundary",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "epos_boundary", default="boundary_wire" if current else "epos"
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=["boundary_wire", "epos"],
                            translation_key="epos_boundary_target",
                        )
                    ),
                    vol.Required(
                        "confirm_epos_boundary", default=False
                    ): selector.BooleanSelector(),
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_setup_epos_origin(self, user_input=None) -> ConfigFlowResult:
        """Ask to set up Husqvarna Cloud corrections for the selected empty profile."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        active = coordinator.epos_origin_installation_id
        if active is None or (
            self._epos_origin_site is not None and self._epos_origin_site != active
        ):
            return self.async_abort(reason="epos_origin_unavailable")
        self._epos_origin_site = active
        errors = {}
        if user_input is not None:
            if not user_input["confirm_epos_origin"]:
                errors["confirm_epos_origin"] = "epos_origin_confirmation_required"
            else:
                self._epos_origin_task = entry.async_create_background_task(
                    self.hass,
                    coordinator.async_setup_epos_origin(active),
                    "configure the Automower EPOS cloud origin",
                )
                return await self.async_step_epos_origin_progress()
        return self.async_show_form(
            step_id="setup_epos_origin",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "confirm_epos_origin", default=False
                    ): selector.BooleanSelector()
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_epos_origin_progress(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Show progress while the mower is determining a valid origin."""
        assert self._epos_origin_task is not None
        if not self._epos_origin_task.done():
            return self.async_show_progress(
                step_id="epos_origin_progress",
                progress_action="epos_origin_waiting",
                progress_task=self._epos_origin_task,
            )
        try:
            if not self._epos_origin_task.result():
                self._epos_origin_result = "epos_origin_unconfirmed"
        except TimeoutError:
            self._epos_origin_result = "epos_origin_timeout"
        except HomeAssistantError:
            self._epos_origin_result = "epos_origin_failed"
        return self.async_show_progress_done(next_step_id="epos_origin_result")

    async def async_step_epos_origin_result(self, user_input=None) -> ConfigFlowResult:
        """Report whether the mower established a valid origin."""
        return self.async_abort(reason=self._epos_origin_result)

    async def async_step_regenerate_aim_map(self, user_input=None) -> ConfigFlowResult:
        """Confirm replacement of the current AIM map."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_regenerate_aim_map
        ):
            return self.async_abort(reason="aim_map_unavailable")
        errors = {}
        if user_input is not None:
            if not user_input["confirm_aim_map"]:
                errors["confirm_aim_map"] = "aim_confirmation_required"
            else:
                try:
                    acknowledged = await entry.runtime_data.async_regenerate_aim_map()
                except HomeAssistantError:
                    if not entry.runtime_data.can_regenerate_aim_map:
                        return self.async_abort(reason="aim_map_unavailable")
                    errors["base"] = "aim_map_failed"
                else:
                    return self.async_abort(
                        reason="aim_map_requested"
                        if acknowledged
                        else "aim_map_unconfirmed"
                    )
        return self.async_show_form(
            step_id="regenerate_aim_map",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "confirm_aim_map", default=False
                    ): selector.BooleanSelector()
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_change_pin(self, user_input=None) -> ConfigFlowResult:
        """Use masked inputs for an operator-authorized PIN change."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_change_pin
        ):
            return self.async_abort(reason="pin_change_unavailable")

        errors = {}
        if user_input is not None:
            current_pin = user_input["current_pin"]
            new_pin = user_input["new_pin"]
            confirmation = user_input["confirm_pin"]
            if not _PIN.fullmatch(current_pin):
                errors["current_pin"] = "invalid_pin"
            elif current_pin != entry.data.get(CONF_PIN):
                errors["current_pin"] = "pin_current_mismatch"
            if not _PIN.fullmatch(new_pin):
                errors["new_pin"] = "invalid_pin"
            elif new_pin == current_pin:
                errors["new_pin"] = "pin_unchanged"
            if new_pin != confirmation:
                errors["confirm_pin"] = "pin_confirmation_mismatch"
            if not errors:
                try:
                    acknowledged = await entry.runtime_data.async_change_pin(
                        current_pin, new_pin
                    )
                except HomeAssistantError:
                    if not entry.runtime_data.can_change_pin:
                        return self.async_abort(reason="pin_change_unavailable")
                    errors["base"] = "pin_change_failed"
                else:
                    return self.async_abort(
                        reason="pin_changed"
                        if acknowledged
                        else "pin_change_unconfirmed"
                    )

        return self.async_show_form(
            step_id="change_pin",
            data_schema=vol.Schema(
                {
                    vol.Required(vol.Secret(field)): _SECRET
                    for field in ("current_pin", "new_pin", "confirm_pin")
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_reset(self, user_input=None) -> ConfigFlowResult:
        """Show the effect of a reset before sending the BLE command."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="mower_unavailable")
        coordinator = entry.runtime_data
        if not coordinator.can_reset_user_settings:
            return self.async_abort(reason="reset_unavailable")

        errors = {}
        if user_input is not None:
            if not user_input["confirm_reset"]:
                errors["confirm_reset"] = "confirmation_required"
            else:
                try:
                    acknowledged = await coordinator.async_reset_user_settings()
                except HomeAssistantError:
                    errors["base"] = "reset_failed"
                else:
                    return self.async_abort(
                        reason="reset_requested"
                        if acknowledged
                        else "reset_unconfirmed"
                    )

        return self.async_show_form(
            step_id="reset",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "confirm_reset", default=False
                    ): selector.BooleanSelector(),
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    @property
    def _station_pairing_available(self) -> bool:
        entry = self.config_entry
        return (
            entry.state is ConfigEntryState.LOADED
            and entry.runtime_data.can_pair_station_by_serial
        )

    async def async_step_station_pairing(self, user_input=None) -> ConfigFlowResult:
        """Offer Bluetooth discovery and manual entry for station pairing."""
        if not self._station_pairing_available:
            return self.async_abort(reason="station_serial_pairing_unavailable")
        return self.async_show_menu(
            step_id="station_pairing",
            menu_options=["find_charging_station", "pair_station_by_serial"],
        )

    async def async_step_find_charging_station(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Listen for stations through Home Assistant's Bluetooth integration."""
        if not self._station_pairing_available:
            return self.async_abort(reason="station_serial_pairing_unavailable")
        if self._station_scan_task is None:
            self._station_scan_task = self.config_entry.async_create_background_task(
                self.hass,
                async_scan_charging_stations(self.hass),
                "discover Automower charging stations",
            )
        if not self._station_scan_task.done():
            return self.async_show_progress(
                step_id="find_charging_station",
                progress_action="station_scan_waiting",
                progress_task=self._station_scan_task,
            )
        return self.async_show_progress_done(next_step_id="choose_charging_station")

    async def async_step_choose_charging_station(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Pair with the chosen station after the user reviews its serial number."""
        if not self._station_pairing_available:
            return self.async_abort(reason="station_serial_pairing_unavailable")
        if self._station_scan_task is not None:
            task, self._station_scan_task = self._station_scan_task, None
            try:
                self._nearby_station_serials = task.result()
            except HomeAssistantError, asyncio.CancelledError:
                return self.async_abort(reason="station_scan_failed")
        if not self._nearby_station_serials:
            return await self.async_step_station_scan_empty()
        if user_input is not None:
            return await self._async_request_station_pairing(
                int(user_input["station_serial"])
            )
        return self.async_show_form(
            step_id="choose_charging_station",
            data_schema=vol.Schema(
                {
                    vol.Required("station_serial"): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                str(serial) for serial in self._nearby_station_serials
                            ],
                        )
                    )
                }
            ),
            description_placeholders={"name": self.config_entry.title},
        )

    async def async_step_station_scan_empty(self, user_input=None) -> ConfigFlowResult:
        """Offer a rescan or manual entry when no station was received."""
        return self.async_show_menu(
            step_id="station_scan_empty",
            menu_options=["find_charging_station", "pair_station_by_serial"],
        )

    async def async_step_pair_station_by_serial(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Pair a docked mower with the charging station named on its label."""
        entry = self.config_entry
        if not self._station_pairing_available:
            return self.async_abort(reason="station_serial_pairing_unavailable")
        errors = {}
        if user_input is not None:
            serial = user_input["station_serial"].strip()
            if (
                not re.fullmatch(r"[0-9]{1,10}", serial)
                or not 1 <= int(serial) <= 0xFFFFFFFF
            ):
                errors["station_serial"] = "invalid_station_serial"
            else:
                return await self._async_request_station_pairing(int(serial))
        return self.async_show_form(
            step_id="pair_station_by_serial",
            data_schema=vol.Schema(
                {vol.Required("station_serial"): selector.TextSelector()}
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def _async_request_station_pairing(self, serial: int) -> ConfigFlowResult:
        entry = self.config_entry
        self._station_pairing_task = entry.async_create_background_task(
            self.hass,
            entry.runtime_data.async_pair_station(serial),
            "pair the Automower charging station by serial",
        )
        return await self.async_step_station_pairing_progress()

    async def async_step_station_pairing_progress(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Wait for the Bluetooth response and the serial number readback."""
        task = self._station_pairing_task
        assert task is not None
        if not task.done():
            return self.async_show_progress(
                step_id="station_pairing_progress",
                progress_action="station_pairing_waiting",
                progress_task=task,
            )
        return self.async_show_progress_done(next_step_id="station_pairing_result")

    async def async_step_station_pairing_result(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Tell the user whether the mower confirmed the requested station."""
        task, self._station_pairing_task = self._station_pairing_task, None
        assert task is not None
        try:
            task.result()
        except HomeAssistantError, asyncio.CancelledError:
            return self.async_abort(reason="station_serial_pairing_unconfirmed")
        return self.async_abort(reason="station_serial_paired")

    async def async_step_request_connect_pairing_code(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Ask for the current operator PIN before initiating a new pairing."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_request_connect_pairing_code
        ):
            return self.async_abort(reason="connect_pairing_code_unavailable")
        errors = {}
        if user_input is not None:
            current_pin = user_input["current_pin"]
            if not _PIN.fullmatch(current_pin):
                errors["current_pin"] = "invalid_pin"
            elif current_pin != entry.data.get(CONF_PIN):
                errors["current_pin"] = "pin_current_mismatch"
            else:
                self._connect_pairing_task = entry.async_create_background_task(
                    self.hass,
                    entry.runtime_data.async_request_connect_pairing_code(current_pin),
                    "request an Automower Connect pairing code",
                )
                return await self.async_step_connect_pairing_progress()
        return self.async_show_form(
            step_id="request_connect_pairing_code",
            data_schema=vol.Schema({vol.Required(vol.Secret("current_pin")): _SECRET}),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_connect_pairing_progress(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Wait for the result without blocking Home Assistant's options flow."""
        task = self._connect_pairing_task
        assert task is not None
        if not task.done():
            return self.async_show_progress(
                step_id="connect_pairing_progress",
                progress_action="connect_pairing_waiting",
                progress_task=task,
            )
        return self.async_show_progress_done(next_step_id="connect_pairing_result")

    async def async_step_connect_pairing_result(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Display the short-lived code in this operator's dialog."""
        task, self._connect_pairing_task = self._connect_pairing_task, None
        assert task is not None
        try:
            code = task.result()
        except HomeAssistantError, asyncio.CancelledError:
            return self.async_abort(reason="connect_pairing_code_failed")
        return self.async_abort(
            reason="connect_pairing_code_ready", description_placeholders={"code": code}
        )

    async def async_step_remove_connect_pairings(
        self, user_input=None
    ) -> ConfigFlowResult:
        """Confirm account unlinking and ask for the mower's current PIN."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_remove_connect_pairings
        ):
            return self.async_abort(reason="connect_pairings_unavailable")

        errors = {}
        if user_input is not None:
            current_pin = user_input["current_pin"]
            if not _PIN.fullmatch(current_pin):
                errors["current_pin"] = "invalid_pin"
            elif current_pin != entry.data.get(CONF_PIN):
                errors["current_pin"] = "pin_current_mismatch"
            if not user_input["confirm_remove_connect_pairings"]:
                errors["confirm_remove_connect_pairings"] = (
                    "connect_pairings_confirmation_required"
                )
            if not errors:
                try:
                    acknowledged = (
                        await entry.runtime_data.async_remove_connect_pairings(
                            current_pin
                        )
                    )
                except HomeAssistantError:
                    errors["base"] = "connect_pairings_failed"
                else:
                    return self.async_abort(
                        reason="connect_pairings_requested"
                        if acknowledged
                        else "connect_pairings_unconfirmed"
                    )

        return self.async_show_form(
            step_id="remove_connect_pairings",
            data_schema=vol.Schema(
                {
                    vol.Required(vol.Secret("current_pin")): _SECRET,
                    vol.Required(
                        "confirm_remove_connect_pairings", default=False
                    ): selector.BooleanSelector(),
                }
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_wifi(self, user_input=None) -> ConfigFlowResult:
        """Offer scanning and management of saved networks."""
        entry = self.config_entry
        if (
            entry.state is not ConfigEntryState.LOADED
            or not entry.runtime_data.can_configure_wifi
        ):
            return self.async_abort(reason="wifi_unavailable")
        return self.async_show_menu(
            step_id="wifi", menu_options=["wifi_scan", "wifi_saved"]
        )

    async def async_step_wifi_scan(self, user_input=None) -> ConfigFlowResult:
        """Scan at the mower while Home Assistant shows progress."""
        if self._scan_task is None:
            entry = self.config_entry
            self._scan_task = entry.async_create_background_task(
                self.hass,
                entry.runtime_data.async_scan_wifi(),
                "scan Wi-Fi networks from the Automower",
            )
        if not self._scan_task.done():
            return self.async_show_progress(
                step_id="wifi_scan",
                progress_action="wifi_scanning",
                progress_task=self._scan_task,
            )
        return self.async_show_progress_done(next_step_id="wifi_choose")

    async def async_step_wifi_choose(self, user_input=None) -> ConfigFlowResult:
        """Choose a network the mower found."""
        assert self._scan_task is not None
        try:
            networks = self._scan_task.result()
        except HomeAssistantError:
            return self.async_abort(reason="wifi_scan_failed")
        if not networks:
            return self.async_abort(reason="wifi_no_networks")
        if user_input is not None:
            self._selected_network = networks[int(user_input["network"])]
            if self._selected_network.auth:
                return await self.async_step_wifi_password()
            return await self._async_request_wifi_join(self._selected_network.name, "")
        return self.async_show_form(
            step_id="wifi_choose",
            data_schema=vol.Schema(
                {
                    vol.Required("network"): self._network_selector(
                        [network.label for network in networks]
                    )
                }
            ),
        )

    async def async_step_wifi_password(self, user_input=None) -> ConfigFlowResult:
        """Read a password for the current BLE request only."""
        assert self._selected_network is not None
        errors = {}
        if user_input is not None:
            password = user_input[CONF_PASSWORD]
            try:
                if not password:
                    raise ValueError
                encode_wifi_password(password)
            except ValueError:
                errors[CONF_PASSWORD] = "wifi_invalid_password"
            else:
                return await self._async_request_wifi_join(
                    self._selected_network.name, password
                )
        return self.async_show_form(
            step_id="wifi_password",
            data_schema=vol.Schema({vol.Required(vol.Secret(CONF_PASSWORD)): _SECRET}),
            errors=errors,
        )

    async def async_step_wifi_saved(self, user_input=None) -> ConfigFlowResult:
        """Choose whether to connect to or remove a saved network."""
        coordinator = self.config_entry.runtime_data
        if self._saved_networks is None:
            try:
                self._saved_networks = await coordinator.async_list_saved_wifi()
            except HomeAssistantError:
                return self.async_abort(reason="wifi_saved_failed")
        if not self._saved_networks:
            return self.async_abort(reason="wifi_no_saved")
        if user_input is not None:
            name = self._saved_networks[int(user_input["network"])]
            if user_input["operation"] == "connect":
                return await self._async_request_wifi_join(name, None)
            try:
                await coordinator.async_forget_wifi(name)
            except HomeAssistantError:
                return self.async_abort(reason="wifi_forget_failed")
            return self.async_abort(reason="wifi_forgotten")
        return self.async_show_form(
            step_id="wifi_saved",
            data_schema=vol.Schema(
                {
                    vol.Required("network"): self._network_selector(
                        list(self._saved_networks)
                    ),
                    vol.Required(
                        "operation", default="connect"
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=["connect", "forget"],
                            translation_key="wifi_operation",
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
        )

    async def _async_request_wifi_join(
        self, name: str, password: str | None
    ) -> ConfigFlowResult:
        entry = self.config_entry
        self._network_task = entry.async_create_background_task(
            self.hass,
            entry.runtime_data.async_join_wifi(name, password),
            "connect the Automower to Wi-Fi",
        )
        return await self.async_step_wifi_join()

    async def async_step_wifi_join(self, user_input=None) -> ConfigFlowResult:
        """Show progress while the mower attempts to join the network."""
        assert self._network_task is not None
        if not self._network_task.done():
            return self.async_show_progress(
                step_id="wifi_join",
                progress_action="wifi_joining",
                progress_task=self._network_task,
            )
        try:
            self._network_task.result()
        except HomeAssistantError:
            self._network_result = "wifi_join_failed"
        return self.async_show_progress_done(next_step_id="wifi_join_result")

    async def async_step_wifi_join_result(self, user_input=None) -> ConfigFlowResult:
        """Report the firmware's connection outcome."""
        return self.async_abort(reason=self._network_result)

    @staticmethod
    def _network_selector(labels: list[str]) -> selector.SelectSelector:
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectOptionDict(value=str(index), label=label)
                    for index, label in enumerate(labels)
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )

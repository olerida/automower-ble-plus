"""The main Home Assistant lawn mower entity."""

from automower_ble.protocol import MowerActivity, MowerState
from homeassistant.components.lawn_mower import (
    LawnMowerActivity,
    LawnMowerEntity,
    LawnMowerEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import MowerEntry
from .entity import MowerEntity
from .mapfiles import MapKind
from .schedule import ScheduleTask


async def async_setup_entry(
    hass: HomeAssistant, entry: MowerEntry, add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the mower entity for this entry."""
    add_entities([AutomowerEntity(entry.runtime_data, "mower")])


class AutomowerEntity(MowerEntity, LawnMowerEntity):
    """Expose standard mower controls and timed actions."""

    _attr_name = None
    _attr_supported_features = (
        LawnMowerEntityFeature.START_MOWING
        | LawnMowerEntityFeature.DOCK
        | LawnMowerEntityFeature.PAUSE
    )

    @property
    def activity(self) -> LawnMowerActivity | None:
        """Translate the mower state machine into Home Assistant activities."""
        state, activity = (
            self.coordinator.data["state"],
            self.coordinator.data["activity"],
        )
        if state == MowerState.PAUSED:
            return LawnMowerActivity.PAUSED
        if state in (
            MowerState.ERROR,
            MowerState.FATAL_ERROR,
            MowerState.WAIT_FOR_SAFETYPIN,
        ):
            return LawnMowerActivity.ERROR
        if state in (MowerState.OFF, MowerState.STOPPED):
            return LawnMowerActivity.IDLE
        if activity in (MowerActivity.CHARGING, MowerActivity.PARKED):
            return LawnMowerActivity.DOCKED
        if activity in (MowerActivity.GOING_OUT, MowerActivity.MOWING):
            return LawnMowerActivity.MOWING
        if activity == MowerActivity.GOING_HOME:
            return LawnMowerActivity.RETURNING
        if activity == MowerActivity.STOPPED_IN_GARDEN:
            return LawnMowerActivity.IDLE
        if activity == MowerActivity.NONE and state == MowerState.RESTRICTED:
            return LawnMowerActivity.DOCKED
        return None

    async def async_start_mowing(self) -> None:
        await self.coordinator.async_mower_action("start")

    async def async_dock(self) -> None:
        await self.coordinator.async_mower_action("park")

    async def async_pause(self) -> None:
        await self.coordinator.async_mower_action("pause")

    async def async_mow_for(
        self,
        minutes: int,
        mission_id: int | None = None,
        map_context: dict | None = None,
    ) -> None:
        """Mow outside the normal schedule for the requested duration."""
        if map_context is not None:
            if not mission_id:
                raise HomeAssistantError(
                    "A timed start from the map requires a linked work area ID"
                )
            await self.coordinator.async_start_work_area(
                mission_id, map_context, duration=minutes * 60
            )
            return
        await self.coordinator.async_mower_action(
            "mow_for", minutes * 60, mission_id=mission_id
        )

    async def async_park_for(self, minutes: int) -> None:
        """Park outside the normal schedule for the requested duration."""
        await self.coordinator.async_mower_action("park_for", minutes * 60)

    async def async_park_until_next_start(self) -> None:
        """Park until the next start in the mower's schedule."""
        await self.coordinator.async_mower_action(
            "park_until_next_start", require_available=True
        )

    async def async_park_indefinitely(self) -> None:
        """Park the mower until it receives another instruction."""
        await self.coordinator.async_mower_action(
            "park_indefinitely", require_available=True
        )

    async def async_resume_schedule(self) -> None:
        """Clear the temporary override and follow the mower's schedule."""
        await self.coordinator.async_mower_action(
            "resume_schedule", require_available=True
        )

    async def async_mow_work_area_until_complete(
        self, mission_id: int, map_context: dict | None = None
    ) -> None:
        """Start the selected systematic area without a timed override."""
        await self.coordinator.async_start_work_area(mission_id, map_context)

    async def async_mow_secondary_area(
        self,
        minutes: int | None = None,
        mission_id: int | None = None,
        map_context: dict | None = None,
        expected_pattern: str | None = None,
    ) -> None:
        """Start the mower in the secondary area for a duration or until the battery runs low."""
        if map_context is not None:
            if not mission_id or minutes is not None:
                raise HomeAssistantError(
                    "Starting a mapped secondary area requires the work area ID and no duration"
                )
            await self.coordinator.async_start_work_area(
                mission_id,
                map_context,
                secondary=True,
                expected_pattern=expected_pattern,
            )
            return
        if expected_pattern is not None:
            raise HomeAssistantError(
                "Provide the installation map context to check the mowing pattern"
            )
        await self.coordinator.async_mower_action(
            "mow_secondary_area",
            minutes * 60 if minutes is not None else None,
            mission_id=mission_id,
        )

    async def async_get_schedule(self) -> dict:
        """Return the mower's locally stored weekly schedule."""
        return await self.coordinator.async_read_schedule()

    async def async_replace_schedule(self, intervals: list[dict]) -> None:
        """Replace and verify the weekly schedule."""
        await self.coordinator.async_write_schedule(
            [ScheduleTask.from_action(**interval) for interval in intervals]
        )

    async def async_get_work_area_schedule(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Read the weekly schedule of the mission linked to a map area."""
        return await self.coordinator.async_work_area_schedule(
            feature_id,
            expected_checksum,
            expected_installation_id,
            kind=MapKind(map_type),
        )

    async def async_replace_work_area_schedule(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_schedule_revision: str,
        intervals: list[dict],
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Update one area's intervals while preserving the rest of the schedule."""
        return await self.coordinator.async_work_area_schedule(
            feature_id,
            expected_checksum,
            expected_installation_id,
            kind=MapKind(map_type),
            intervals=[
                ScheduleTask.from_wall_time(**interval) for interval in intervals
            ],
            expected_schedule_revision=expected_schedule_revision,
        )

    async def async_get_message_history(self, offset: int, limit: int) -> dict:
        """Return messages from the mower's local history."""
        return await self.coordinator.async_read_history(offset, limit)

    async def async_get_work_areas(self, offset: int, limit: int) -> dict:
        """Return available work areas and their device-assigned IDs."""
        return await self.coordinator.async_read_work_areas(offset, limit)

    async def async_create_work_area(
        self, name: str, area_id: str, expected_checksum: str
    ) -> dict:
        """Link a new mowing task to a polygon on the active map."""
        return await self.coordinator.async_create_work_area(
            name, area_id, expected_checksum
        )

    async def async_delete_work_area(self, mission_id: int, expected_name: str) -> None:
        """Remove a confirmed work area without pending scheduled intervals."""
        await self.coordinator.async_delete_work_area(mission_id, expected_name)

    async def async_get_work_area_status(self, mission_id: int | None = None) -> dict:
        """Read the area's saved progress and recent mowing timestamps."""
        return await self.coordinator.async_work_area_status(mission_id)

    async def async_reset_work_area_progress(
        self,
        mission_id: int,
        map_context: dict | None = None,
        expected_progress: int | None = None,
    ) -> None:
        """Reset the saved progress for this area."""
        await self.coordinator.async_clear_work_area_progress(
            mission_id, map_context, expected_progress
        )

    async def async_get_work_area_mowing(self, mission_id: int) -> dict:
        """Return the supported settings for one mowing area."""
        return await self.coordinator.async_read_work_area_mowing(mission_id)

    async def async_set_work_area_mowing(self, mission_id: int, **changes) -> None:
        """Change one supported setting for a mowing area."""
        await self.coordinator.async_write_work_area_mowing(mission_id, changes)

    async def async_get_map_work_area_progress(
        self,
        mission_id: int,
        feature_id: str,
        expected_installation_id: int | None = None,
    ) -> dict:
        """Read progress for a work area previously selected on the map."""
        return await self.coordinator.async_map_work_area_progress(
            mission_id, feature_id, expected_installation_id
        )

    async def async_get_map_work_area_mowing(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Read mowing settings for a work area in a selected map."""
        return await self.coordinator.async_map_work_area_mowing(
            feature_id,
            expected_checksum,
            expected_installation_id,
            kind=MapKind(map_type),
        )

    async def async_set_map_work_area_mowing(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_mission_id: int,
        expected_value: str | bool | float | dict[str, int],
        change: dict,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Change a verified map work area's mowing setting."""
        return await self.coordinator.async_map_work_area_mowing(
            feature_id,
            expected_checksum,
            expected_installation_id,
            kind=MapKind(map_type),
            expected_mission_id=expected_mission_id,
            expected_value=expected_value,
            change=change,
        )

    async def async_update_work_area(
        self, mission_id: int, name: str | None = None, enabled: bool | None = None
    ) -> None:
        """Rename or enable/disable an area when supported by the mower."""
        await self.coordinator.async_change_work_area(
            mission_id, name=name, enabled=enabled
        )

    async def async_get_installations(self, offset: int, limit: int) -> dict:
        """List the available installation profiles on the mower."""
        return await self.coordinator.async_read_installations(offset, limit)

    async def async_activate_installation(
        self, site_id: int, expected_active_id: int | None = None
    ) -> None:
        """Switch to a saved installation."""
        await self.coordinator.async_set_installation(site_id, expected_active_id)

    async def async_rename_installation(self, site_id: int, name: str) -> None:
        """Rename the active installation after verifying the site ID."""
        await self.coordinator.async_change_installation_name(site_id, name)

    async def async_create_installation(self, copy_current: bool) -> dict:
        """Create an installation and return the assigned identifier."""
        return await self.coordinator.async_create_installation(copy_current)

    async def async_delete_installation(self, site_id: int, expected_name: str) -> None:
        """Delete a confirmed inactive installation."""
        await self.coordinator.async_delete_installation(site_id, expected_name)

    async def async_get_map(self, generated: bool = False) -> dict:
        """Read the site or generated map as Automower SVG, when available."""
        return await self.coordinator.async_read_map(generated)

    async def async_get_zone_map(self) -> dict:
        """Read the separate zone map directly from the mower."""
        return await self.coordinator.async_read_zone_map()

    async def async_get_map_features(self, map_type: str) -> dict:
        """Return the named areas and paths reported in the selected map."""
        return await self.coordinator.async_read_map_features(MapKind(map_type))

    async def async_get_docking_reconnection(
        self,
        expected_checksum: str,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Preview how the new docking point changes the installation map."""
        return await self.coordinator.async_docking_reconnection(
            expected_checksum, expected_installation_id, MapKind(map_type)
        )

    async def async_apply_docking_reconnection(
        self,
        expected_checksum: str,
        expected_docking_revision: str,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Save the reviewed charging station and its connected paths."""
        return await self.coordinator.async_docking_reconnection(
            expected_checksum,
            expected_installation_id,
            MapKind(map_type),
            expected_docking_revision=expected_docking_revision,
        )

    async def async_edit_map_geometry(
        self,
        feature_id: str,
        expected_checksum: str,
        points: list[dict[str, int]],
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Update the vertices of a selected feature in the active map."""
        return await self.coordinator.async_edit_map_geometry(
            feature_id,
            expected_checksum,
            points,
            expected_installation_id,
            kind=MapKind(map_type),
        )

    async def async_set_map_feature_settings(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_installation_id: int | None = None,
        name: str | None = None,
        enabled: bool | None = None,
        width_mm: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Save name, activation or width for a compatible map feature."""
        return await self.coordinator.async_edit_map_feature_settings(
            feature_id,
            expected_checksum,
            expected_installation_id,
            name,
            enabled,
            width_mm,
            kind=MapKind(map_type),
        )

    async def async_create_map_feature(
        self,
        feature_type: str,
        name: str,
        points: list[dict[str, int]],
        expected_checksum: str,
        expected_installation_id: int | None = None,
        width_mm: int | None = None,
        map_type: str = MapKind.SITE.value,
        schedule_full_day: bool = False,
    ) -> dict:
        """Add a polygon or route to the active map."""
        return await self.coordinator.async_create_map_feature(
            feature_type,
            name,
            points,
            expected_checksum,
            expected_installation_id,
            width_mm,
            kind=MapKind(map_type),
            schedule_full_day=schedule_full_day,
        )

    async def async_delete_map_feature(
        self,
        feature_id: str,
        expected_checksum: str,
        expected_installation_id: int | None = None,
        map_type: str = MapKind.SITE.value,
    ) -> dict:
        """Remove a feature from the selected map revision."""
        return await self.coordinator.async_delete_map_feature(
            feature_id,
            expected_checksum,
            expected_installation_id,
            kind=MapKind(map_type),
        )

    async def async_get_position(self) -> dict:
        """Read the mower's geographic and local positions over BLE."""
        return await self.coordinator.async_read_position()

    async def async_capture_map_point(
        self, expected_installation_id: int | None = None
    ) -> dict:
        """Read a waypoint from the currently selected installation."""
        return await self.coordinator.async_capture_map_point(expected_installation_id)

    async def async_get_geofence(self) -> dict:
        """Read the GeoFence settings that this mower exposes over BLE."""
        return await self.coordinator.async_read_geofence()

    async def async_get_loop_signals(self) -> dict:
        """Read signal strength where the mower is currently standing."""
        return await self.coordinator.async_read_loop_signals()

    async def async_replace_map(self, svg: str, expected_checksum: str) -> dict:
        """Upload a matching revision of the active installation map."""
        return await self.coordinator.async_write_map(svg, expected_checksum)

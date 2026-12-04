"""Read model-supported mowing areas from the Missions BLE family."""

from collections.abc import Awaitable, Callable
from contextlib import suppress
from math import isclose
from struct import Struct
from struct import error as StructError

from automower_ble.protocol import ResponseResult

from .features import (
    BOUNDARY_EDGE_DETECTION_AVAILABLE,
    I16,
    IS_DAYLIGHT,
    U8,
    U16,
    U32,
    VISION_OBSTACLE_AVOIDANCE_AVAILABLE,
    VISION_POSITIONING_AVAILABLE,
    Reading,
)
from .indexed import async_indexed_page, decode_name, encode_name
from .mapfiles import MapKind, async_verify_mowing_area
from .schedule import async_get_schedule
from .transport import AutomowerClient, CommandRejected, MowerConnectionError
from .wire import Command, Event

_AVAILABLE = Command(5604, 20)
_COUNT = Command(5604, 2)
_MAX_COUNT = Command(5604, 38)
_ENTRY = Command(5604, 3)
_CREATE = Command(5604, 1)
_DELETE = Command(5604, 5)
_TYPE = Command(5604, 13)
_ENABLED = Command(5604, 31)
_SCHEDULABLE = Command(5604, 18)
_SET_SCHEDULABLE = Command(5604, 19)
_GET_NAME = Command(5604, 7)
_SET_NAME = Command(5604, 8)
_SET_ENABLED = Command(5604, 32)
_GET_MOWING_AREA = Command(5604, 11)
_SET_MOWING_AREA = Command(5604, 12)
CURRENT_MISSION = Command(5604, 16)
WORK_AREA_EVENTS = Command(5604, 0)
ACTIVE_WORK_AREA_PROGRESS = "active_work_area_progress"
ACTIVE_WORK_AREA_ID = "active_work_area_id"
ACTIVE_WORK_AREA_NAME = "active_work_area_name"
_PROGRESS = Command(5604, 15)
_CLEAR_PROGRESS = Command(5604, 28)
_WORK_AREA_STATUS = {
    "last_completed_epoch_seconds": Reading(Command(5604, 14), U32),
    "last_abandoned_epoch_seconds": Reading(Command(5604, 36), U32),
    "last_scheduled_start_epoch_seconds": Reading(Command(5604, 44), U32),
}
_PRIORITY_KEY = "priority"
_PRIORITY = (Reading(Command(5604, 71), U8), Command(5604, 72))
AREA_PRIORITIES = {0: "lowest", 1: "low", 2: "medium", 3: "high", 4: "highest"}
AREA_STAY_OUT_PRIORITIES = {0: "with_outer_boundary", 1: "on_arrival", 2: "disabled"}
MAX_MOWING_OVERLAP = 100
STRIPE_WIDTH_MIN = 100
STRIPE_WIDTH_MAX = 8000
_SYSTEMATIC_AVAILABLE = Reading(Command(5582, 0), U8)
_STRIPING_AVAILABLE = Reading(Command(7462, 0), U8)
_STRIPING_MISSION = 4
STRIPE_REFERENCE_POINT = "stripe_reference_point"
_STRIPE_POINT = Struct("<ii")
_GET_STRIPE_POINT = Command(7462, 22)
_SET_STRIPE_POINT = Command(7462, 21)
_RESET_STRIPE_POINT = Command(7462, 23)
_MOWING_PATTERNS = {1: "random", 2: "systematic"}
_PATTERN_TYPES = {**_MOWING_PATTERNS, _STRIPING_MISSION: "striping"}
AREA_PATTERN_TYPES = tuple(_PATTERN_TYPES.values())
_PATTERN_TYPE_SET = Command(5604, 17)
_PRESET_SHIFTS = {"parallel": 0, "checkerboard": 900, "triangle": 600}
_PRESET_NAMES = {shift: name for name, shift in _PRESET_SHIFTS.items()}
AREA_PATTERN_PRESETS = ("random", *_PRESET_SHIFTS)
_AREA_PATTERN_PRESET_KEY = "mowing_pattern_preset"
_SYSTEMATIC_SETTINGS = {
    "orientation": (Reading(Command(5582, 3), I16), Command(5582, 4)),
    "orientation_shift": (Reading(Command(5582, 5), I16), Command(5582, 6)),
    "boundary_mowing": (Reading(Command(5582, 10), U8), Command(5582, 9)),
    "fixed_boundary": (Reading(Command(5582, 13), U8), Command(5582, 12)),
    "mowing_overlap": (Reading(Command(5582, 15), U8), Command(5582, 14)),
    "raise_height_on_turn": (Reading(Command(5582, 17), U8), Command(5582, 16)),
    "stay_out_mowing_priority": (
        Reading(Command(5582, 25), Struct("<b")),
        Command(5582, 24),
    ),
}
AREA_STRIPING_BOOLEAN_SETTINGS = (
    "stripe_track_shift",
    "flip_stripe_direction",
    "mirror_stripe_direction",
)
_STRIPING_SETTINGS = {
    "orientation": (Reading(Command(7462, 6), I16), Command(7462, 5)),
    "orientation_shift": (Reading(Command(7462, 8), I16), Command(7462, 7)),
    "current_orientation": (Reading(Command(7462, 9), I16), None),
    "fixed_boundary": (Reading(Command(7462, 11), U8), Command(7462, 10)),
    "raise_height_on_turn": (Reading(Command(7462, 13), U8), Command(7462, 12)),
    "stay_out_mowing_priority": (
        Reading(Command(7462, 15), Struct("<b")),
        Command(7462, 14),
    ),
    "stripe_track_shift": (Reading(Command(7462, 17), U8), Command(7462, 16)),
    "lines_per_stripe": (Reading(Command(7462, 18), U8), None),
    "stripe_width": (Reading(Command(7462, 20), U16), Command(7462, 19)),
    "flip_stripe_direction": (Reading(Command(7462, 25), U8), Command(7462, 24)),
    "mirror_stripe_direction": (Reading(Command(7462, 27), U8), Command(7462, 26)),
}
_DISTANCE_RANGES = {
    "mowing_overlap": (0, MAX_MOWING_OVERLAP),
    "stripe_width": (STRIPE_WIDTH_MIN, STRIPE_WIDTH_MAX),
}
_HEIGHT_SETTINGS = {
    "cutting_height": (Reading(Command(5604, 9), U8), Command(5604, 10)),
    "use_global_cutting_height": (Reading(Command(5604, 23), U8), Command(5604, 24)),
}
_AREA_ASSISTANCE_FLAGS = {
    VISION_POSITIONING_AVAILABLE: {
        "vision_positioning": (48, 47),
        "use_global_vision_positioning": (60, 59),
    },
    IS_DAYLIGHT: {
        "daylight_only": (50, 49),
        "use_global_daylight_only": (62, 61),
    },
    BOUNDARY_EDGE_DETECTION_AVAILABLE: {
        "boundary_edge_detection": (52, 51),
        "use_global_boundary_edge_detection": (64, 63),
    },
    Command(5356, 2): {
        "obstacle_avoidance": (54, 53),
        "use_global_obstacle_avoidance": (66, 65),
        "obstacle_avoidance_at_boundary": (56, 55),
        "use_global_obstacle_avoidance_at_boundary": (68, 67),
    },
    VISION_OBSTACLE_AVOIDANCE_AVAILABLE: {
        "use_global_vision_obstacle_profile": (70, 69),
    },
}
AREA_ASSISTANCE_BOOLEAN_SETTINGS = frozenset(
    key for group in _AREA_ASSISTANCE_FLAGS.values() for key in group
)
AREA_ENABLED = "area_enabled"
AREA_NAME = "area_name"
AREA_VISION_PROFILES = {
    0: "default_pro",
    1: "risk_objects_only",
    2: "residential_garden",
}
_VISION_PROFILE_KEY = "vision_obstacle_profile"
_OPTIONS = {
    "mowing_pattern": _PATTERN_TYPES,
    _VISION_PROFILE_KEY: AREA_VISION_PROFILES,
    _PRIORITY_KEY: AREA_PRIORITIES,
    "stay_out_mowing_priority": AREA_STAY_OUT_PRIORITIES,
}
_ASSISTANCE_KEYS = {*AREA_ASSISTANCE_BOOLEAN_SETTINGS, _VISION_PROFILE_KEY}
_BOOLEAN_SETTINGS = {
    AREA_ENABLED,
    "boundary_mowing",
    "fixed_boundary",
    "raise_height_on_turn",
    "use_global_cutting_height",
    *AREA_ASSISTANCE_BOOLEAN_SETTINGS,
    *AREA_STRIPING_BOOLEAN_SETTINGS,
}
_ANGLE_SETTINGS = {"orientation", "orientation_shift", "current_orientation"}


async def async_work_areas_available(
    client: AutomowerClient, *, allow_legacy: bool = True
) -> bool:
    """Check work area support, including older firmware with a readable list."""
    try:
        return U8.unpack(await client.command(_AVAILABLE))[0] == 1
    except CommandRejected as err:
        if not err.unsupported:
            raise
        return allow_legacy


async def async_mission_ids(client: AutomowerClient) -> set[int]:
    """Read the IDs of the missions in the active installation."""
    count = U32.unpack(await client.command(_COUNT))[0]
    return {
        U32.unpack_from(raw)[0]
        async for _, raw in async_indexed_page(client, _ENTRY, count, 0, count)
    }


async def async_require_work_area_capacity(
    client: AutomowerClient, name: str
) -> set[int]:
    """Check that a mapped work area can have a mission before uploading its polygon."""
    encode_name(name)
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    mission_ids = await async_mission_ids(client)
    try:
        maximum = U32.unpack(await client.command(_MAX_COUNT))[0]
    except CommandRejected as err:
        if not err.unsupported:
            raise
    else:
        if len(mission_ids) >= maximum:
            raise ValueError("The mower reports that its work area list is full")
    return mission_ids


async def async_get_linked_work_areas(
    client: AutomowerClient, area_id: str, *, require_available: bool = False
) -> list[tuple[int, str]]:
    """Find every mission that references the selected polygon."""
    if not await async_work_areas_available(client):
        if require_available:
            raise ValueError("The mower does not report the work area list")
        return []
    try:
        mission_ids = await async_mission_ids(client)
    except CommandRejected as err:
        if not require_available and err.command == _COUNT and err.unsupported:
            return []
        raise
    linked = []
    for mission_id in sorted(mission_ids):
        identity = U32.pack(mission_id)
        raw = await client.command(_GET_MOWING_AREA, identity)
        if raw.partition(b"\0")[0].decode("ascii") == area_id:
            linked.append(
                (mission_id, decode_name(await client.command(_GET_NAME, identity)))
            )
    return linked


async def async_get_work_areas(
    client: AutomowerClient, offset: int, limit: int
) -> dict:
    """Return the names and identifiers needed for area-specific schedules."""
    entries: list[dict] = []
    result = {"total": 0, "offset": offset, "work_areas": entries}
    if not await async_work_areas_available(client):
        return result
    try:
        count = U32.unpack(await client.command(_COUNT))[0]
    except CommandRejected as err:
        if err.unsupported:
            return result
        raise
    result["total"] = count
    async for _, raw in async_indexed_page(client, _ENTRY, count, offset, limit):
        mission_id = U32.unpack_from(raw)[0]
        name = decode_name(raw[U32.size :])
        area = {"id": mission_id, "name": name}
        for key, command in (
            ("type", _TYPE),
            ("enabled", _ENABLED),
            ("schedulable", _SCHEDULABLE),
        ):
            try:
                value = U8.unpack(await client.command(command, U32.pack(mission_id)))[
                    0
                ]
            except CommandRejected as err:
                if err.unsupported:
                    continue
                raise
            area[key] = value if key == "type" else value == 1
        try:
            raw_id = await client.command(_GET_MOWING_AREA, U32.pack(mission_id))
            polygon_id = raw_id.partition(b"\0")[0].decode("ascii")
        except CommandRejected as err:
            if not err.unsupported and err.result != ResponseResult.NOT_AVAILABLE:
                raise
        except UnicodeDecodeError:
            pass
        else:
            if polygon_id.isprintable():
                area["mowing_area_id"] = polygon_id
        entries.append(area)
    return result


async def async_get_map_work_area_names(
    client: AutomowerClient, area_ids: set[str]
) -> dict[str, str]:
    """Return names of uniquely linked work areas in one mission catalogue read."""
    count = U32.unpack(await client.command(_COUNT))[0]
    names: dict[str, str] = {}
    ambiguous: set[str] = set()
    async for _, raw in async_indexed_page(client, _ENTRY, count, 0, count):
        identity = U32.pack(U32.unpack_from(raw)[0])
        try:
            area = await client.command(_GET_MOWING_AREA, identity)
            area_id = area.partition(b"\0")[0].decode("ascii")
        except CommandRejected as err:
            if not err.unsupported and err.result != ResponseResult.NOT_AVAILABLE:
                raise
            continue
        except UnicodeDecodeError:
            continue
        if area_id in area_ids:
            if area_id in names:
                ambiguous.add(area_id)
            names[area_id] = decode_name(raw[U32.size :])
    return {
        area_id: name
        for area_id, name in names.items()
        if name.strip() and area_id not in ambiguous
    }


async def async_confirm_linked_area(
    client: AutomowerClient, mission_id: int, area_id: str
) -> None:
    """Verify a mission still refers to the selected polygon."""
    if mission_id == 0:
        raise ValueError("The selected work area has no dedicated mowing mission")
    identity = U32.pack(mission_id)
    raw_id = await client.command(_GET_MOWING_AREA, identity)
    if raw_id.partition(b"\0")[0].decode("ascii") != area_id:
        raise ValueError("The mowing mission no longer matches this area")


async def async_work_area_start_pattern(
    client: AutomowerClient, mission_id: int
) -> str | None:
    """Return the pattern when a linked mission is enabled for mowing."""
    if not mission_id:
        return None
    identity = U32.pack(mission_id)
    try:
        mission_type = U8.unpack(await client.command(_TYPE, identity))[0]
        if mission_type == 2:
            if (
                _SYSTEMATIC_AVAILABLE.decode(
                    await client.command(_SYSTEMATIC_AVAILABLE.command)
                )
                != 1
            ):
                return None
        elif mission_type not in (0, 1):
            return None
    except CommandRejected as err:
        if err.unsupported or err.result == ResponseResult.NOT_AVAILABLE:
            return None
        raise
    try:
        if U8.unpack(await client.command(_ENABLED, identity))[0] != 1:
            return None
    except CommandRejected as err:
        if err.result == ResponseResult.NOT_AVAILABLE:
            return None
        if not err.unsupported:
            raise
        # Earlier firmware has no disabled mission state.
    # Older mapped areas use the default mission type for irregular mowing.
    return "systematic" if mission_type == 2 else "random"


async def async_confirm_schedulable_area(
    client: AutomowerClient, mission_id: int, area_id: str
) -> None:
    """Verify a mission still refers to the area and accepts schedule intervals."""
    await async_confirm_linked_area(client, mission_id, area_id)
    identity = U32.pack(mission_id)
    if U8.unpack(await client.command(_SCHEDULABLE, identity))[0] != 1:
        raise ValueError("The mower reports that this area does not support scheduling")


async def async_update_work_area(
    client: AutomowerClient,
    mission_id: int,
    *,
    name: str | None,
    enabled: bool | None,
    expected_name: str | None = None,
    confirm_context: Callable[[], Awaitable[None]] | None = None,
) -> None:
    """Update one setting for a stored area, then read the value back."""
    if (name is None) == (enabled is None):
        raise ValueError("Provide either a name or an enabled state")
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    identity = U32.pack(mission_id)
    if name is not None:
        getter, setter = _GET_NAME, _SET_NAME
        payload = encode_name(name)
        expected = name
        decode = decode_name
    else:
        getter, setter = _ENABLED, _SET_ENABLED
        payload = U8.pack(enabled)
        expected = U8.unpack(payload)
        decode = U8.unpack
    current = decode(await client.command(getter, identity))
    if expected_name is not None and current != expected_name:
        raise ValueError("The work area name changed. Read it again before saving")
    if current == expected:
        return
    if confirm_context is not None:
        await confirm_context()
    await client.command(setter, identity + payload)
    if decode(await client.command(getter, identity)) != expected:
        raise ValueError("The mower returned a different work area value after writing")


async def async_create_work_area(
    client: AutomowerClient,
    name: str,
    area_id: str,
    expected_checksum: str,
    *,
    kind: MapKind = MapKind.SITE,
    confirm_context: Callable[[], Awaitable[None]] | None = None,
) -> dict:
    """Create a named work area linked to an existing mowing polygon."""
    encoded_name = encode_name(name)
    if (
        not area_id
        or not area_id.isascii()
        or not area_id.isprintable()
        or len(area_id) > 65514
    ):
        raise ValueError("Enter a valid mowing polygon ID")
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    existing = await async_mission_ids(client)
    await async_verify_mowing_area(client, area_id, expected_checksum, kind=kind)
    if confirm_context is not None:
        await confirm_context()
    mission_id = U32.unpack(await client.command(_CREATE, encoded_name))[0]
    if mission_id in existing:
        raise ValueError("The mower returned an existing work area ID")
    identity = U32.pack(mission_id)
    try:
        if confirm_context is not None:
            await confirm_context()
        await client.command(
            _SET_MOWING_AREA, identity + area_id.encode("ascii") + b"\0"
        )
        await client.command(_SET_SCHEDULABLE, identity + b"\x01")
        actual_name = decode_name(await client.command(_GET_NAME, identity))
        actual_area = (
            (await client.command(_GET_MOWING_AREA, identity))
            .partition(b"\0")[0]
            .decode("ascii")
        )
        schedulable = U8.unpack(await client.command(_SCHEDULABLE, identity))[0]
        if (actual_name, actual_area, schedulable) != (name, area_id, 1):
            raise ValueError("The mower did not confirm the new work area")
        if confirm_context is not None:
            await confirm_context()
    except (CommandRejected, MowerConnectionError, ValueError, StructError) as err:
        if client.is_connected():
            try:
                if confirm_context is not None:
                    await confirm_context()
                await client.command(_DELETE, identity)
                reverted = mission_id not in await async_mission_ids(client)
            except CommandRejected, MowerConnectionError, StructError, ValueError:
                reverted = False
            if reverted:
                raise ValueError(f"Work area creation was reverted: {err}") from err
        raise ValueError(
            f"Check work area {mission_id} after the interrupted creation: {err}"
        ) from err
    return {
        "mission_id": mission_id,
        "name": actual_name,
        "mowing_area_id": actual_area,
    }


async def async_delete_work_area(
    client: AutomowerClient,
    mission_id: int,
    expected_name: str,
    *,
    confirm_context: Callable[[], Awaitable[None]] | None = None,
) -> None:
    """Delete the named mission and check that the mower removed its ID."""
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    identity = U32.pack(mission_id)
    if decode_name(await client.command(_GET_NAME, identity)) != expected_name:
        raise ValueError("The work area name has changed")
    if any(task.mission_id == mission_id for task in await async_get_schedule(client)):
        raise ValueError(
            "Remove the schedule intervals assigned to this work area before deleting it"
        )
    if confirm_context is not None:
        await confirm_context()
    await client.command(_DELETE, identity)
    if confirm_context is not None:
        await confirm_context()
    if mission_id in await async_mission_ids(client):
        raise ValueError("The mower still reports this work area after deletion")


async def async_get_work_area_status(
    client: AutomowerClient, mission_id: int | None
) -> dict:
    """Return the active area and the status of the selected mowing task."""
    if not await async_work_areas_available(client):
        return {"available": False}
    result: dict = {"available": True}
    try:
        current = U32.unpack(await client.command(CURRENT_MISSION))[0]
    except CommandRejected as err:
        if not err.unsupported:
            raise
        current = None
    if current is not None:
        result["current_id"] = current
    area = current if mission_id is None else mission_id
    if area is None:
        return result
    identity = U32.pack(area)
    try:
        name = decode_name(await client.command(_GET_NAME, identity))
    except CommandRejected as err:
        if mission_id is None and err.unsupported:
            return result
        raise
    result.update(mission_id=area, name=name)
    if (progress := await async_read_work_area_progress(client, area)) is not None:
        result["progress_percent"] = progress
    result.update(await async_read_work_area_history(client, area))
    return result


async def async_read_work_area_history(
    client: AutomowerClient, mission_id: int
) -> dict[str, int]:
    """Read the recorded times reported for a single work area."""
    identity = U32.pack(mission_id)
    history = {}
    for key, reading in _WORK_AREA_STATUS.items():
        try:
            value = reading.decode(await client.command(reading.command, identity))
        except CommandRejected as err:
            if err.unsupported or err.result == ResponseResult.NOT_AVAILABLE:
                continue
            raise
        except ValueError:
            continue
        if value not in (0, 0xFFFFFFFF):
            history[key] = value
    return history


async def async_read_work_area_progress(
    client: AutomowerClient, mission_id: int
) -> int | None:
    """Read a percentage when the mower reports progress for this mission."""
    try:
        progress = Reading(_PROGRESS, U8).decode(
            await client.command(_PROGRESS, U32.pack(mission_id))
        )
    except CommandRejected as err:
        if not err.unsupported and err.result != ResponseResult.NOT_AVAILABLE:
            raise
        return None
    return progress if progress <= 100 else None


def is_active_work_area_update(event: Event) -> bool:
    """Recognize events that may change the current work area or its progress."""
    return event.family == WORK_AREA_EVENTS.family and (
        (event.event_id == 5 and len(event.payload) == U32.size)
        or (
            event.event_id == 6
            and len(event.payload) == U32.size + U8.size
            and event.payload[-1] <= 100
        )
    )


async def async_read_active_work_area(
    client: AutomowerClient,
) -> tuple[int, str | None, int | None] | None:
    """Read the current area's name and any systematic progress in one snapshot."""
    mission = await client.command(CURRENT_MISSION)
    mission_id = U32.unpack(mission)[0]
    if mission_id == 0xFFFFFFFF:
        return None
    name = None
    with suppress(CommandRejected, ValueError):
        decoded = decode_name(await client.command(_GET_NAME, mission))
        if decoded.strip():
            name = decoded
    progress = None
    with suppress(CommandRejected, ValueError, StructError):
        if U8.unpack(await client.command(_TYPE, mission))[0] == 2:
            progress = await async_read_work_area_progress(client, mission_id)
    if (name is None and progress is None) or (
        await client.command(CURRENT_MISSION) != mission
    ):
        return None
    return mission_id, name, progress


async def async_reset_work_area_progress(
    client: AutomowerClient,
    mission_id: int,
    *,
    expected_progress: int | None = None,
    confirm_context: Callable[[], Awaitable[None]] | None = None,
) -> None:
    """Clear one work area's saved progress and read its counter back."""
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    identity = U32.pack(mission_id)
    progress = U8.unpack(await client.command(_PROGRESS, identity))[0]
    if progress > 100:
        raise ValueError("The mower did not report a valid work area progress")
    if expected_progress is not None and progress != expected_progress:
        raise ValueError(
            "The work area progress changed. Read it again before resetting"
        )
    if progress:
        if confirm_context is not None:
            await confirm_context()
        await client.command(_CLEAR_PROGRESS, identity)
        if U8.unpack(await client.command(_PROGRESS, identity))[0] != 0:
            raise ValueError(
                "The mower did not confirm clearing the work area progress"
            )


async def _async_area_mowing_fields(
    client: AutomowerClient,
    identity: bytes,
    height_max: int,
    requested: str | None = None,
) -> tuple[dict[str, tuple[Reading, Command | None]], list[str]]:
    if not await async_work_areas_available(client):
        raise ValueError("This mower reports that work areas are unavailable")
    mission_type = Reading(_TYPE, U8).decode(await client.command(_TYPE, identity))
    fields: dict[str, tuple[Reading, Command | None]] = {}
    if requested is None or requested == AREA_ENABLED:
        fields[AREA_ENABLED] = (Reading(_ENABLED, U8), _SET_ENABLED)
        if requested is not None:
            return fields, []
    if requested is None or requested == _PRIORITY_KEY:
        fields[_PRIORITY_KEY] = _PRIORITY
        if requested is not None:
            return fields, []
    if requested is None or requested in _ASSISTANCE_KEYS:
        fields.update(await _async_area_assistance_fields(client, requested))
        if requested is not None:
            return fields, []
    if height_max:
        fields.update(_HEIGHT_SETTINGS)
    if mission_type not in _PATTERN_TYPES:
        return fields, []
    read_patterns = requested is None or requested == "mowing_pattern"
    striping = (
        read_patterns or mission_type == _STRIPING_MISSION
    ) and await _async_mission_pattern_available(client, _STRIPING_AVAILABLE)
    if mission_type == _STRIPING_MISSION and striping:
        fields.update(_STRIPING_SETTINGS)
    systematic = (
        mission_type != _STRIPING_MISSION or (read_patterns and striping)
    ) and await _async_mission_pattern_available(client, _SYSTEMATIC_AVAILABLE)
    choices = []
    if read_patterns and (systematic or striping):
        fields["mowing_pattern"] = (Reading(_TYPE, U8), _PATTERN_TYPE_SET)
        choices.append("random")
        if systematic or mission_type == 2:
            choices.append("systematic")
        if striping:
            choices.append("striping")
    if systematic and mission_type == 2:
        fields.update(_SYSTEMATIC_SETTINGS)
        fields["current_orientation"] = (Reading(Command(5582, 7), I16), None)
    return fields, choices


async def _async_mission_pattern_available(
    client: AutomowerClient, reading: Reading
) -> bool:
    try:
        return reading.decode(await client.command(reading.command)) == 1
    except CommandRejected as err:
        if err.unsupported or err.result == ResponseResult.NOT_AVAILABLE:
            return False
        raise


async def _async_area_assistance_fields(
    client: AutomowerClient, requested: str | None
) -> dict[str, tuple[Reading, Command]]:
    """Probe the hardware behind per-area assistance settings."""
    fields = {}
    for availability, setting_ids in _AREA_ASSISTANCE_FLAGS.items():
        vision_profile = availability == VISION_OBSTACLE_AVOIDANCE_AVAILABLE
        if (
            requested is not None
            and requested not in setting_ids
            and not (vision_profile and requested == _VISION_PROFILE_KEY)
        ):
            continue
        try:
            supported = Reading(availability, U8).decode(
                await client.command(availability)
            )
        except CommandRejected as err:
            if err.unsupported:
                continue
            raise
        if supported != 1 and not (availability == IS_DAYLIGHT and supported == 0):
            continue
        fields.update(
            {
                key: (Reading(Command(5604, read), U8), Command(5604, write))
                for key, (read, write) in setting_ids.items()
            }
        )
        if vision_profile:
            fields[_VISION_PROFILE_KEY] = (
                Reading(Command(5604, 58), U32),
                Command(5604, 57),
            )
    return fields


async def async_get_area_mowing_settings(
    client: AutomowerClient,
    mission_id: int,
    height_max: int,
    *,
    pattern_presets: bool = False,
) -> dict:
    """Read the mowing settings supported in a single work area."""
    identity = U32.pack(mission_id)
    fields, patterns = await _async_area_mowing_fields(client, identity, height_max)
    settings = {}
    editable = []
    for key, (reader, setter) in fields.items():
        try:
            value = reader.decode(await client.command(reader.command, identity))
        except CommandRejected as err:
            if err.unsupported or (
                (
                    key == AREA_ENABLED
                    or key in _SYSTEMATIC_SETTINGS
                    or key in _STRIPING_SETTINGS
                )
                and err.result == ResponseResult.NOT_AVAILABLE
            ):
                continue
            raise
        if key in _ANGLE_SETTINGS:
            settings[key] = value / 10
        elif key in _BOOLEAN_SETTINGS:
            if value not in (0, 1):
                continue
            settings[key] = value == 1
        elif key in _OPTIONS:
            options = _OPTIONS[key]
            if value not in options:
                continue
            settings[key] = options[value]
        else:
            if (limits := _DISTANCE_RANGES.get(key)) and not limits[
                0
            ] <= value <= limits[1]:
                continue
            if key == "lines_per_stripe" and not 1 <= value <= 40:
                continue
            settings[key] = value
        if setter is not None:
            editable.append(key)
    if "cutting_height" in settings:
        settings["cutting_height_unit"] = "%" if height_max == 100 else "level"
    if pattern_presets and "systematic" in patterns and "mowing_pattern" in editable:
        if settings["mowing_pattern"] == "random":
            settings[_AREA_PATTERN_PRESET_KEY] = "random"
        elif "orientation_shift" in editable:
            settings[_AREA_PATTERN_PRESET_KEY] = _PRESET_NAMES.get(
                round(settings["orientation_shift"] * 10), "custom"
            )
        if _AREA_PATTERN_PRESET_KEY in settings:
            editable.append(_AREA_PATTERN_PRESET_KEY)
    if (
        "stripe_width" in fields
        and (point := await _async_read_stripe_point(client, identity)) is not None
    ):
        settings[STRIPE_REFERENCE_POINT] = point
        editable.append(STRIPE_REFERENCE_POINT)
    return {
        "mission_id": mission_id,
        "settings": settings,
        "editable": editable,
        "options": area_mowing_options(editable, patterns),
    }


async def _async_read_stripe_point(
    client: AutomowerClient, identity: bytes
) -> dict[str, int] | None:
    try:
        payload = await client.command(_GET_STRIPE_POINT, identity)
    except CommandRejected as err:
        if err.unsupported or err.result == ResponseResult.NOT_AVAILABLE:
            return None
        raise
    if len(payload) != _STRIPE_POINT.size:
        return None
    x_mm, y_mm = _STRIPE_POINT.unpack(payload)
    return {"x_mm": x_mm, "y_mm": y_mm}


async def _async_set_stripe_point(
    client: AutomowerClient,
    identity: bytes,
    value: dict[str, int] | None,
    expected: str | bool | float | dict[str, int] | None,
    confirm_context: Callable[[], Awaitable[None]] | None,
) -> None:
    current = await _async_read_stripe_point(client, identity)
    if current is None:
        raise ValueError("This work area did not report a stripe reference point")
    if expected is not None and current != expected:
        raise ValueError(
            "The stripe reference point changed. Read it again before saving"
        )
    if value == current:
        return
    payload = identity
    command = _RESET_STRIPE_POINT
    if value is not None:
        if (
            not isinstance(value, dict)
            or value.keys() != current.keys()
            or any(type(coordinate) is not int for coordinate in value.values())
        ):
            raise ValueError("Enter signed X and Y coordinates in millimetres")
        payload += _STRIPE_POINT.pack(value["x_mm"], value["y_mm"])
        command = _SET_STRIPE_POINT
    if confirm_context is not None:
        await confirm_context()
    await client.command(command, payload)
    if value is not None and await _async_read_stripe_point(client, identity) != value:
        raise ValueError(
            "The mower returned a different stripe reference point after writing"
        )


def area_mowing_options(
    editable: list[str], patterns: list[str]
) -> dict[str, list[str]]:
    """Return the available choices for editable enumerated settings."""
    options = {key: list(_OPTIONS[key].values()) for key in editable if key in _OPTIONS}
    if "mowing_pattern" in options:
        options["mowing_pattern"] = patterns
    if _AREA_PATTERN_PRESET_KEY in editable:
        options[_AREA_PATTERN_PRESET_KEY] = list(AREA_PATTERN_PRESETS)
    return options


async def async_set_area_mowing_setting(
    client: AutomowerClient,
    mission_id: int,
    height_max: int,
    changes: dict,
    *,
    expected_value: str | bool | float | dict[str, int] | None = None,
    confirm_context: Callable[[], Awaitable[None]] | None = None,
    pattern_presets: bool = False,
) -> None:
    """Write one supported setting and verify the value stored by the mower."""
    if len(changes) != 1:
        raise ValueError("Provide exactly one work area setting")
    key, value = next(iter(changes.items()))
    identity = U32.pack(mission_id)
    if key == _AREA_PATTERN_PRESET_KEY:
        if not pattern_presets:
            raise ValueError(
                "This mower firmware does not support mowing pattern presets"
            )
        await _async_set_pattern_preset(
            client, identity, value, expected_value, confirm_context
        )
        return
    fields, patterns = await _async_area_mowing_fields(
        client, identity, height_max, key
    )
    if key == STRIPE_REFERENCE_POINT and "stripe_width" in fields:
        await _async_set_stripe_point(
            client, identity, value, expected_value, confirm_context
        )
        return
    if key not in fields or (setter := fields[key][1]) is None:
        raise ValueError(f"This work area does not support changing {key}")
    reader, _ = fields[key]
    if key in _ANGLE_SETTINGS:
        encoded = round(value * 10)
        if not -3600 <= encoded <= 3600 or not isclose(encoded, value * 10):
            raise ValueError(
                "Provide an angle between −360 and 360 in tenths of a degree"
            )
    elif key in _OPTIONS:
        encoded = next(
            (number for number, label in _OPTIONS[key].items() if label == value),
            None,
        )
        if encoded is None or (key == "mowing_pattern" and value not in patterns):
            raise ValueError(f"Select a supported option for {key}")
    else:
        encoded = value
        if key == "cutting_height":
            minimum = 0 if height_max == 100 else 1
            if not minimum <= value <= height_max:
                raise ValueError("The cutting height is outside the firmware range")
        elif (limits := _DISTANCE_RANGES.get(key)) and (
            type(value) is not int or not limits[0] <= value <= limits[1]
        ):
            raise ValueError(
                f"{key} must be a whole number between {limits[0]} and {limits[1]} mm"
            )
    current = reader.decode(await client.command(reader.command, identity))
    limits = _DISTANCE_RANGES.get(key)
    if (
        (key in _BOOLEAN_SETTINGS and current not in (0, 1))
        or (key in _OPTIONS and current not in _OPTIONS[key])
        or (limits is not None and not limits[0] <= current <= limits[1])
    ):
        raise ValueError(f"The mower did not report a supported value for {key}")
    if expected_value is not None:
        decoded = current
        if key in _ANGLE_SETTINGS:
            decoded = current / 10
        elif key in _OPTIONS:
            decoded = _OPTIONS[key][current]
        elif key in _BOOLEAN_SETTINGS:
            decoded = bool(current)
        if decoded != expected_value:
            raise ValueError(
                "The work area setting changed. Read it again before saving"
            )
    if current != encoded:
        if confirm_context is not None:
            await confirm_context()
        await client.command(setter, identity + reader.codec.pack(encoded))
        if reader.decode(await client.command(reader.command, identity)) != encoded:
            raise ValueError(
                "The mower returned a different work area value after writing"
            )


async def _async_set_pattern_preset(
    client: AutomowerClient,
    identity: bytes,
    preset: str,
    expected: str | bool | float | None,
    confirm_context: Callable[[], Awaitable[None]] | None,
) -> None:
    if preset not in AREA_PATTERN_PRESETS:
        raise ValueError("Select a supported mowing pattern preset")
    _, patterns = await _async_area_mowing_fields(client, identity, 0, "mowing_pattern")
    if "systematic" not in patterns:
        raise ValueError("This work area does not support systematic mowing")
    reader, setter = _SYSTEMATIC_SETTINGS["orientation_shift"]
    previous_type = U8.unpack(await client.command(_TYPE, identity))[0]
    if previous_type not in _MOWING_PATTERNS:
        raise ValueError("The mower returned an unsupported mowing pattern")
    previous_shift = (
        reader.decode(await client.command(reader.command, identity))
        if previous_type == 2
        else None
    )
    previous_preset = (
        "random" if previous_type == 1 else _PRESET_NAMES.get(previous_shift, "custom")
    )
    if expected is not None and expected != previous_preset:
        raise ValueError("The work area setting changed. Read it again before saving")
    if preset == previous_preset:
        return

    async def set_type(value: int) -> None:
        await client.command(_PATTERN_TYPE_SET, identity + U8.pack(value))
        if U8.unpack(await client.command(_TYPE, identity))[0] != value:
            raise ValueError("The mower did not confirm the new mowing type")

    if confirm_context is not None:
        await confirm_context()
    if preset == "random":
        await set_type(1)
        return
    shift = _PRESET_SHIFTS[preset]
    try:
        if previous_type == 1:
            await set_type(2)
            if confirm_context is not None:
                await confirm_context()
        await client.command(setter, identity + I16.pack(shift))
        if reader.decode(await client.command(reader.command, identity)) != shift:
            raise ValueError(
                "The mower did not confirm the pattern's orientation shift"
            )
    except (CommandRejected, MowerConnectionError, StructError, ValueError) as err:
        if previous_type != 1:
            raise
        if client.is_connected():
            try:
                if confirm_context is not None:
                    await confirm_context()
                active_type = U8.unpack(await client.command(_TYPE, identity))[0]
                if active_type == 2:
                    await set_type(1)
                elif active_type != 1:
                    raise ValueError(
                        "The mower did not report the previous mowing type"
                    )
            except CommandRejected, MowerConnectionError, StructError, ValueError:
                pass
            else:
                raise ValueError(
                    f"The mower kept the previous mowing type: {err}"
                ) from err
        raise ValueError(
            f"Check the area's mowing pattern before retrying: {err}"
        ) from err

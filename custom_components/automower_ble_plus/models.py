"""Model-specific bounds observed in the Automower Connect app."""

# Husqvarna lists these models for Rewilding Mode on wired AIM installations.
AIM_REWILDING_MODELS = frozenset({(28, 1), (28, 2), (20, 0), (31, 2), (31, 3)})

# System.GetModel identifies the device by (type, variant). Bounds are HCP mm.
_BOUNDARY_MODELS = {
    (200, 350): ((32, 1),),
    (250, 400): (
        (12, 0),
        (12, 1),
        (12, 23),
        (19, 1),
        (23, 1),
        (23, 2),
        (23, 3),
        (28, 1),
        (28, 2),
        (39, 1),
        (39, 2),
        (39, 4),
        (39, 5),
        (39, 7),
        (39, 8),
    ),
    (250, 500): (
        (11, 0),
        (31, 1),
        (31, 2),
        (31, 3),
        (31, 4),
        (31, 5),
        (41, 1),
        (41, 2),
        (41, 3),
        (41, 4),
        (42, 1),
        (42, 2),
        (42, 3),
    ),
    (200, 500): (
        (5, 0),
        (7, 0),
        (7, 1),
        (8, 0),
        (8, 1),
        (15, 0),
        (16, 0),
        (16, 1),
        (17, 0),
        (17, 1),
        (20, 0),
        (20, 1),
        (20, 2),
        (21, 0),
        (21, 1),
        (24, 1),
        (24, 2),
        (26, 1),
        (26, 2),
        (26, 3),
        (26, 4),
        (27, 1),
        (27, 2),
        (27, 3),
        (33, 1),
        (40, 1),
        (40, 2),
        (48, 1),
        (48, 2),
        (48, 3),
        (48, 4),
        (48, 5),
        (48, 6),
    ),
}

BOUNDARY_RANGES = {
    model: bounds for bounds, models in _BOUNDARY_MODELS.items() for model in models
}

# Speeds in centimetres per second used by the app's estimated distance display.
DEFAULT_TRAVEL_SPEED_CM_PER_SECOND = 32
_TRAVEL_SPEED_GROUPS = {
    28: ((28, 1),),
    29: ((32, 1),),
    31: ((28, 2),),
    35: ((11, 0), (23, 3)),
    36: ((26, 3), (26, 4), (17, 0), (17, 1), (5, 0)),
    38: (
        (31, 1),
        (39, 1),
        (39, 2),
        (48, 1),
        (48, 2),
        (48, 3),
        (48, 4),
        (48, 5),
        (48, 6),
    ),
    39: ((15, 0), (7, 0), (7, 1), (12, 0), (12, 1), (19, 1), (12, 23)),
    41: ((31, 2), (31, 4)),
    42: ((42, 1), (39, 4), (39, 7), (39, 5), (39, 8)),
    46: ((42, 2), (33, 1), (41, 1)),
    53: ((31, 3), (31, 5)),
    54: ((16, 0), (16, 1), (8, 0), (8, 1)),
    57: (
        (26, 1),
        (26, 2),
        (21, 0),
        (21, 1),
        (20, 0),
        (20, 1),
        (20, 2),
        (40, 1),
        (40, 2),
    ),
    64: ((24, 2),),
    65: ((42, 3), (41, 2)),
    80: ((41, 3), (41, 4)),
    85: ((24, 1),),
}
TRAVEL_SPEED_CM_PER_SECOND = {
    model: speed for speed, models in _TRAVEL_SPEED_GROUPS.items() for model in models
}

LIFT_TILT_ALARM_MODELS = frozenset(
    {(16, 0), (16, 1), (17, 0), (17, 1), (27, 1), (27, 3)}
)
MOTION_ALARM_MODELS = frozenset(
    {
        (20, 0),
        (20, 1),
        (20, 2),
        (21, 0),
        (21, 1),
        (24, 1),
        (26, 1),
        (26, 2),
        (26, 3),
        (26, 4),
        (28, 1),
        (28, 2),
        (31, 4),
        (39, 1),
        (39, 2),
        (39, 7),
        (39, 8),
        (40, 1),
        (41, 1),
        (41, 2),
        (41, 3),
        (41, 4),
        (42, 1),
        (42, 2),
        (42, 3),
        (48, 1),
        (48, 2),
        (48, 3),
        (48, 4),
        (48, 5),
        (48, 6),
    }
)

_STARTING_POINT_MODELS = {
    3: (
        (11, 0),
        (12, 0),
        (12, 1),
        (12, 23),
        (19, 1),
        (23, 1),
        (23, 2),
        (23, 3),
        (28, 1),
        (28, 2),
        (32, 1),
    ),
    5: (
        (5, 0),
        (7, 0),
        (7, 1),
        (8, 0),
        (8, 1),
        (15, 0),
        (16, 0),
        (16, 1),
        (17, 0),
        (17, 1),
        (20, 0),
        (20, 1),
        (20, 2),
        (21, 0),
        (21, 1),
        (27, 1),
        (27, 2),
        (27, 3),
        (31, 1),
        (31, 2),
        (31, 3),
        (39, 1),
        (39, 2),
        (39, 4),
        (39, 5),
        (42, 1),
        (42, 2),
        (42, 3),
    ),
}

STARTING_POINT_COUNTS = {
    model: count for count, models in _STARTING_POINT_MODELS.items() for model in models
}

# The app's minimum transport path width for each model that it classifies.
# Other models use the EPOS editor's 3000 mm fallback if they expose a path.
MAP_PATH_WIDTH_MINIMUMS = {
    **dict.fromkeys(((31, i) for i in range(1, 6)), 1200),
    **dict.fromkeys(((39, i) for i in (1, 2, 4, 5, 7, 8)), 1200),
    **dict.fromkeys(((42, i) for i in range(1, 4)), 1200),
    **dict.fromkeys(((48, i) for i in range(1, 7)), 1200),
    **dict.fromkeys(
        (
            (20, 1),
            (20, 2),
            (21, 1),
            (26, 1),
            (26, 2),
            (26, 3),
            (26, 4),
            (33, 1),
            (40, 1),
            (40, 2),
            (41, 1),
            (41, 2),
            (41, 3),
            (41, 4),
        ),
        2000,
    ),
}
DEFAULT_MAP_PATH_WIDTH_MINIMUM = 3000

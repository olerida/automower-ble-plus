"""Describe the mower's two wired departure sectors."""

from dataclasses import dataclass
from struct import Struct

from .features import EXIT_ANGLE_KEYS, EXIT_ANGLE_PAIRS
from .wire import Command

GET_EXIT_ANGLES = Command(4716, 12)
EXIT_ANGLE_LAYOUT = Struct("<5HB")


@dataclass(frozen=True, slots=True)
class ExitAnglesSnapshot:
    """Departure sectors reported by one active installation."""

    installation_id: int | None
    values: dict[str, int]


class ExitAnglesError(ValueError):
    """A save result that can include the mower's latest values."""

    def __init__(self, reason: str, observed: ExitAnglesSnapshot | None = None) -> None:
        super().__init__(reason)
        self.reason = reason
        self.observed = observed


def exit_angle_changes(before: dict[str, int], after: dict[str, int]) -> list[str]:
    """Order the changes so each departure sector stays valid while writing."""
    order = []
    for start, end in EXIT_ANGLE_PAIRS:
        order.extend((end, start) if after[start] > before[end] else (start, end))
    order.append(EXIT_ANGLE_KEYS[-1])
    return [key for key in order if before[key] != after[key]]

from dataclasses import dataclass
from enum import Enum


class TheatreStatus(Enum):
    NOT_RELEASED = "NOT_RELEASED"
    AVAILABLE = "AVAILABLE"
    NO_SHOWS = "NO_SHOWS"
    BLOCKED = "BLOCKED"
    ERROR = "ERROR"


@dataclass
class Show:
    time: str
    label: str


@dataclass
class TheatreResult:
    theatre: str
    status: TheatreStatus
    shows: list[Show]
    error: str | None = None
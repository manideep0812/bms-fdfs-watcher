from dataclasses import dataclass
from enum import Enum


class EventType(Enum):
    THEATRE_RELEASED = "THEATRE_RELEASED"
    NEW_SHOW = "NEW_SHOW"
    SHOW_BECAME_AVAILABLE = "SHOW_BECAME_AVAILABLE"


@dataclass
class DetectionEvent:
    event_type: EventType
    theatre_name: str
    showtime: object = None


@dataclass
class DetectionResult:
    theatre_found: bool
    events: list


def detect(
    current_theatre,
    previous_state=None,
):
    """
    Compare current BMS theatre state against
    the state saved from the previous check.
    """

    if previous_state is None:
        previous_state = {}

    events = []

    # --------------------------------------------------
    # Theatre is not currently released
    # --------------------------------------------------

    if current_theatre is None:

        return DetectionResult(
            theatre_found=False,
            events=[],
        )

    # --------------------------------------------------
    # Was theatre present previously?
    # --------------------------------------------------

    previous_theatre_found = previous_state.get(
        "theatre_found",
        False,
    )

    previous_shows = previous_state.get(
        "showtimes",
        {},
    )

    # --------------------------------------------------
    # THEATRE_RELEASED
    # --------------------------------------------------

    if not previous_theatre_found:

        events.append(
            DetectionEvent(
                event_type=EventType.THEATRE_RELEASED,
                theatre_name=current_theatre.name,
            )
        )

    # --------------------------------------------------
    # Current shows indexed by time
    # --------------------------------------------------

    current_shows = {
        show.time: show
        for show in current_theatre.showtimes
    }

    # --------------------------------------------------
    # Detect new showtimes
    # --------------------------------------------------

    for time, show in current_shows.items():

        if time not in previous_shows:

            events.append(
                DetectionEvent(
                    event_type=EventType.NEW_SHOW,
                    theatre_name=current_theatre.name,
                    showtime=show,
                )
            )

    # --------------------------------------------------
    # Detect availability improvement
    # --------------------------------------------------

    for time, show in current_shows.items():

        if time not in previous_shows:
            continue

        previous_status = previous_shows[
            time
        ].get(
            "availability_status"
        )

        current_status = (
            show.availability_status
        )

        # BMS status 3 = AVAILABLE
        #
        # We only notify when a previously
        # non-available show becomes available.

        if (
            current_status == 3
            and previous_status != 3
        ):

            events.append(
                DetectionEvent(
                    event_type=(
                        EventType
                        .SHOW_BECAME_AVAILABLE
                    ),
                    theatre_name=current_theatre.name,
                    showtime=show,
                )
            )

    return DetectionResult(
        theatre_found=True,
        events=events,
    )
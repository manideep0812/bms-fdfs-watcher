from dataclasses import dataclass, asdict


@dataclass
class Showtime:
    time: str
    session_id: str
    availability_status: int | None
    availability: str
    screen: str


@dataclass
class Theatre:
    name: str
    venue_code: str
    showtimes: list[Showtime]


def availability_label(status):
    """
    BookMyShow availability status mapping
    observed in the API response.
    """

    mapping = {
        0: "SOLD OUT",
        1: "ALMOST FULL",
        2: "FILLING FAST",
        3: "AVAILABLE",
    }

    if status is None:
        return "UNKNOWN"

    return mapping.get(
        int(status),
        f"UNKNOWN ({status})"
    )


def get_theatre_name(venue):
    """
    Extract theatre name from the current
    BookMyShow venue-card structure.
    """

    try:

        components = (
            venue["header"]
            ["data"]
            ["components"]
        )

        for component in components:

            if component.get("type") != "text":
                continue

            component_data = component.get(
                "data",
                {}
            )

            for item in component_data.get(
                "data",
                []
            ):

                for child in item.get(
                    "components",
                    []
                ):

                    if child.get("type") == "text":

                        text = child.get("text")

                        if text:
                            return text.strip()

    except (KeyError, TypeError):

        pass

    return None


def parse_showtime(show):
    """
    Convert one BMS showtime object into
    our own Showtime object.
    """

    additional = show.get(
        "additionalData",
        {}
    )

    status = additional.get(
        "availStatus"
    )

    return Showtime(
        time=additional.get(
            "showTime",
            ""
        ),
        session_id=str(
            additional.get(
                "sessionId",
                ""
            )
        ),
        availability_status=(
            int(status)
            if status is not None
            else None
        ),
        availability=availability_label(
            status
        ),
        screen=show.get(
            "screenAttr",
            ""
        ),
    )


def parse_theatres(data):
    """
    Parse all theatres from the BMS response.
    """

    theatres = []

    widgets = (
        data
        .get("data", {})
        .get("showtimeWidgets", [])
    )

    group_widget = next(
        (
            widget
            for widget in widgets
            if widget.get("type") == "groupList"
        ),
        None,
    )

    if group_widget is None:
        return theatres

    for group in group_widget.get(
        "data",
        []
    ):

        if group.get("type") != "venueGroup":
            continue

        for venue in group.get(
            "data",
            []
        ):

            name = get_theatre_name(
                venue
            )

            if not name:
                continue

            showtimes = [
                parse_showtime(show)
                for show in venue.get(
                    "showtimes",
                    []
                )
            ]

            theatres.append(
                Theatre(
                    name=name,
                    venue_code=venue.get(
                        "id",
                        ""
                    ),
                    showtimes=showtimes,
                )
            )

    return theatres


def find_theatre(
    theatres,
    target_name
):
    """
    Find a theatre by exact,
    case-insensitive name.
    """

    target = target_name.casefold()

    for theatre in theatres:

        if theatre.name.casefold() == target:
            return theatre

    return None
from bms_detector import EventType


def format_theatre_release(theatre, events):
    lines = [
        "🎬 TICKETS RELEASED",
        "",
        "Vishwanath and Sons",
        "",
        f"📍 {theatre.name}",
        "",
        "Shows:",
    ]

    for show in theatre.showtimes:
        lines.append(
            f"{availability_emoji(show.availability)} "
            f"{show.time} — {show.availability}"
        )

    return "\n".join(lines)


def format_available(event):
    show = event.showtime

    return (
        "🚨 TICKETS AVAILABLE\n\n"
        "Vishwanath and Sons\n\n"
        f"📍 {event.theatre_name}\n\n"
        f"🎟 {show.time} — AVAILABLE"
    )


def format_new_show(event):
    show = event.showtime

    return (
        "🎬 NEW SHOW RELEASED\n\n"
        "Vishwanath and Sons\n\n"
        f"📍 {event.theatre_name}\n\n"
        f"🎟 {show.time} — {show.availability}"
    )


def availability_emoji(status):

    mapping = {
        "AVAILABLE": "🟢",
        "FILLING FAST": "🟠",
        "ALMOST FULL": "🔴",
        "SOLD OUT": "⚫",
    }

    return mapping.get(status, "⚪")
import json
import os


STATE_FILE = "state.json"


def load_state():

    if not os.path.exists(STATE_FILE):
        return {}

    with open(
        STATE_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def save_state(theatre, config):

    state = {
        "config": {
            "event_code": config["movie"]["event_code"],
            "date_code": config["movie"]["date_code"],
            "language": config["movie"].get(
                "language",
                ""
            ),
            "theatre": config["theatre"]["name"],
        },

        "theatre_found": True,

        "theatre_name": theatre.name,

        "venue_code": theatre.venue_code,

        "showtimes": {},
    }

    for show in theatre.showtimes:

        state["showtimes"][show.time] = {
            "session_id": show.session_id,

            "availability_status": (
                show.availability_status
            ),

            "availability": show.availability,
        }

    with open(
        STATE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            state,
            f,
            indent=2,
            ensure_ascii=False
        )


def save_not_released(config):

    state = {
        "config": {
            "event_code": config["movie"]["event_code"],
            "date_code": config["movie"]["date_code"],
            "language": config["movie"].get(
                "language",
                ""
            ),
            "theatre": config["theatre"]["name"],
        },

        "theatre_found": False,

        "showtimes": {},
    }

    with open(
        STATE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            state,
            f,
            indent=2,
            ensure_ascii=False
        )
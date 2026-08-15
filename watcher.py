import json
import os
import time
from datetime import datetime

from bms_client import BookMyShowClient
from bms_parser import parse_theatres, find_theatre
from bms_detector import detect, EventType
from telegram_notifier import TelegramNotifier
from notification_formatter import (
    format_theatre_release,
    format_available,
    format_new_show,
)
from state_manager import (
    load_state,
    save_state,
    save_not_released,
)


CONFIG_FILE = "config.json"


def load_config():

    with open(
        CONFIG_FILE,
        "r",
        encoding="utf-8",
    ) as f:

        return json.load(f)


def send_events(notifier, theatre, events):

    # ==================================================
    # THEATRE RELEASE
    # ==================================================

    release_event = any(
        event.event_type
        == EventType.THEATRE_RELEASED
        for event in events
    )

    if release_event:

        message = format_theatre_release(
            theatre,
            events,
        )

        notifier.send(message)

        print(
            "Telegram: THEATRE RELEASED"
        )

        return

    # ==================================================
    # OTHER EVENTS
    # ==================================================

    for event in events:

        if (
            event.event_type
            == EventType.SHOW_BECAME_AVAILABLE
        ):

            message = format_available(
                event
            )

            notifier.send(message)

            print(
                "Telegram: SHOW AVAILABLE - "
                f"{event.showtime.time}"
            )

        elif (
            event.event_type
            == EventType.NEW_SHOW
        ):

            message = format_new_show(
                event
            )

            notifier.send(message)

            print(
                "Telegram: NEW SHOW - "
                f"{event.showtime.time}"
            )


def main():

    # ==================================================
    # LOAD CONFIGURATION
    # ==================================================

    config = load_config()

    movie = config["movie"]

    theatre_config = config["theatre"]

    polling = config["polling"]

    movie_name = movie["name"]

    event_code = movie["event_code"]

    date_code = movie["date_code"]

    language = movie.get(
        "language",
        "",
    )

    target_theatre = theatre_config["name"]

    poll_interval = polling[
        "interval_seconds"
    ]

    # ==================================================
    # GITHUB ACTIONS / BOUNDED RUN CONFIGURATION
    #
    # MAX_CHECKS = 0  -> unlimited
    # MAX_CHECKS = 2  -> run exactly 2 checks
    # ==================================================

    max_checks = int(
        os.getenv(
            "MAX_CHECKS",
            "0",
        )
    )

    # ==================================================
    # CURRENT CONFIGURATION IDENTITY
    # ==================================================

    current_config = {
        "event_code": event_code,
        "date_code": date_code,
        "language": language,
        "theatre": target_theatre,
    }

    # ==================================================
    # DISPLAY CONFIGURATION
    # ==================================================

    print("=" * 70)
    print("BOOKMYSHOW LIVE WATCHER")
    print("=" * 70)

    print()
    print("CONFIGURATION")

    print(
        f"Movie:       {movie_name}"
    )

    print(
        f"Event code:  {event_code}"
    )

    print(
        f"Date:        {date_code}"
    )

    print(
        f"Language:    {language}"
    )

    print(
        f"Theatre:     {target_theatre}"
    )

    print(
        f"Interval:    {poll_interval}s"
    )

    if max_checks > 0:

        print(
            f"Max checks:  {max_checks}"
        )

    else:

        print(
            "Max checks:  unlimited"
        )

    # ==================================================
    # CREATE BOOKMYSHOW CLIENT
    # ==================================================

    client = BookMyShowClient(
        event_code=event_code,
        date_code=date_code,
    )

    # ==================================================
    # CREATE TELEGRAM NOTIFIER
    # ==================================================

    notifier = TelegramNotifier()

    # ==================================================
    # LOAD PERSISTENT STATE
    # ==================================================

    previous_state = load_state()

    if previous_state:

        previous_config = previous_state.get(
            "config"
        )

        # --------------------------------------------------
        # CHECK WHETHER STATE BELONGS TO CURRENT CONFIG
        # --------------------------------------------------

        if previous_config != current_config:

            print()
            print(
                "Configuration changed."
            )

            print(
                "Previous state belongs to "
                "another movie/date/theatre."
            )

            print(
                "Starting with a clean state."
            )

            previous_state = {
                "theatre_found": False,
                "showtimes": {},
            }

        else:

            print()
            print(
                "Previous state loaded."
            )

            print(
                "Theatre found:",
                previous_state.get(
                    "theatre_found",
                    False,
                ),
            )

    else:

        print()
        print(
            "No previous state found."
        )

        previous_state = {
            "theatre_found": False,
            "showtimes": {},
        }

    # ==================================================
    # CHECK COUNTER
    # ==================================================

    check_count = 0

    # ==================================================
    # POLLING LOOP
    # ==================================================

    while True:

        check_count += 1

        now = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        print()
        print("=" * 70)
        print(
            f"CHECK: {now}"
        )
        print("=" * 70)

        try:

            # ==================================================
            # 1. FETCH BOOKMYSHOW API
            # ==================================================

            print(
                "Fetching BookMyShow..."
            )

            data = client.fetch()

            print(
                "API request successful."
            )

            # ==================================================
            # 2. PARSE THEATRES
            # ==================================================

            theatres = parse_theatres(
                data
            )

            print(
                f"Theatres received: "
                f"{len(theatres)}"
            )

            # ==================================================
            # 3. FIND TARGET THEATRE
            # ==================================================

            theatre = find_theatre(
                theatres,
                target_theatre,
            )

            # ==================================================
            # 4. DETECT EVENTS
            # ==================================================

            result = detect(
                current_theatre=theatre,
                previous_state=previous_state,
            )

            # ==================================================
            # 5. THEATRE NOT RELEASED
            # ==================================================

            if not result.theatre_found:

                print(
                    "STATUS: NOT_RELEASED"
                )

                # API succeeded, but the target theatre
                # is genuinely absent.

                save_not_released(
                    config
                )

                previous_state = {
                    "config": current_config,
                    "theatre_found": False,
                    "showtimes": {},
                }

                print(
                    "State updated: "
                    "NOT_RELEASED"
                )

            # ==================================================
            # 6. THEATRE RELEASED
            # ==================================================

            else:

                print(
                    "STATUS: RELEASED"
                )

                print(
                    f"Theatre: "
                    f"{theatre.name}"
                )

                print(
                    f"Shows: "
                    f"{len(theatre.showtimes)}"
                )

                # --------------------------------------------------
                # DISPLAY SHOWTIMES
                # --------------------------------------------------

                for show in theatre.showtimes:

                    print(
                        f"  {show.time:<10} | "
                        f"{show.availability}"
                    )

                # ==================================================
                # 7. PROCESS EVENTS
                # ==================================================

                if result.events:

                    print()
                    print(
                        "EVENTS DETECTED:"
                    )

                    for event in result.events:

                        print(
                            f"  "
                            f"{event.event_type.value}"
                            + (
                                f" | "
                                f"{event.showtime.time}"
                                if event.showtime
                                else ""
                            )
                        )

                    send_events(
                        notifier,
                        theatre,
                        result.events,
                    )

                else:

                    print()
                    print(
                        "EVENTS: None"
                    )

                # ==================================================
                # 8. SAVE CURRENT STATE
                # ==================================================

                save_state(
                    theatre,
                    config,
                )

                previous_state = load_state()

                print()
                print(
                    "State saved."
                )

            # ==================================================
            # 9. CHECK WHETHER THIS WAS THE LAST CHECK
            # ==================================================

            if (
                max_checks > 0
                and check_count >= max_checks
            ):

                print()
                print(
                    f"Completed "
                    f"{check_count} checks."
                )

                print(
                    "Maximum checks reached."
                )

                print(
                    "Watcher exiting cleanly."
                )

                break

            # ==================================================
            # 10. WAIT FOR NEXT CHECK
            # ==================================================

            print()

            if max_checks > 0:

                print(
                    f"Check "
                    f"{check_count}/"
                    f"{max_checks}"
                )

            else:

                print(
                    f"Check "
                    f"{check_count}"
                )

            print(
                f"Next check in "
                f"{poll_interval} seconds..."
            )

            time.sleep(
                poll_interval
            )

        # ==================================================
        # USER INTERRUPT
        # ==================================================

        except KeyboardInterrupt:

            print()
            print(
                "Watcher stopped."
            )

            break

        # ==================================================
        # API / PARSER / OTHER ERROR
        # ==================================================

        except Exception as exc:

            print()
            print(
                "⚠️ CHECK FAILED"
            )

            print(
                "Error type:",
                type(exc).__name__,
            )

            print(
                "Error:",
                str(exc),
            )

            print()
            print(
                "Previous state was NOT modified."
            )

            print(
                f"Retrying in "
                f"{poll_interval} seconds..."
            )

            time.sleep(
                poll_interval
            )


if __name__ == "__main__":
    main()
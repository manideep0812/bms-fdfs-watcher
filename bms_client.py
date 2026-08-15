import requests


API_URL = (
    "https://in.bookmyshow.com/api/movies-data/v4/"
    "showtimes-by-event/primary-dynamic"
)


class BookMyShowClient:

    def __init__(
        self,
        event_code,
        date_code,
    ):

        self.event_code = event_code
        self.date_code = date_code

    def fetch(self):

        params = {
            "eventCode": self.event_code,
            "dateCode": self.date_code,
            "isDesktop": "true",
            "regionCode": "HYD",
            "xLocationShared": "false",
            "memberId": "",
            "lsId": "",
            "subCode": "",
            "lat": "17.385",
            "lon": "78.487",
        }

        headers = {
            "User-Agent": (
                "Mozilla/5.0 "
                "(Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/145.0.0.0 "
                "Safari/537.36"
            ),

            "Accept": (
                "application/json, text/plain, */*"
            ),

            "Accept-Language":
                "en-US,en;q=0.9",

            "Referer": (
                "https://in.bookmyshow.com/"
            ),

            "x-app-code": "WEB",
            "x-region-code": "HYD",
            "x-region-slug": "hyderabad",
            "x-geohash": "tep",

            "x-latitude": "17.385",
            "x-longitude": "78.487",

            "x-location-selection":
                "manual",

            "x-lsid": "",
        }

        response = requests.get(
            API_URL,
            params=params,
            headers=headers,
            timeout=20,
        )

        response.raise_for_status()

        return response.json()
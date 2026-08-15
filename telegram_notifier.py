import os
import requests


class TelegramNotifier:

    def __init__(self):

        self.bot_token = os.environ[
            "TELEGRAM_BOT_TOKEN"
        ]

        self.chat_id = os.environ[
            "TELEGRAM_CHAT_ID"
        ]

        self.url = (
            f"https://api.telegram.org/"
            f"bot{self.bot_token}/sendMessage"
        )

    def send(self, message):

        response = requests.post(
            self.url,
            json={
                "chat_id": self.chat_id,
                "text": message,
            },
            timeout=20,
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            raise RuntimeError(
                f"Telegram API error: {result}"
            )

        return result
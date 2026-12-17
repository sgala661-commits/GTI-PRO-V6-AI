
import logging
import os
import requests

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

log = logging.getLogger("GTI_PRO_V6")


def send_telegram_chart(image_path, caption="GTI PRO V6 AI Chart"):

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log.warning("Telegram credentials are not configured.")
        return False

    if not image_path or not os.path.isfile(image_path):
        log.warning("Chart image does not exist: %s", image_path)
        return False

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    )

    try:
        with open(image_path, "rb") as image_file:

            response = requests.post(
                url,
                data={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "caption": caption[:1024]
                },
                files={
                    "photo": image_file
                },
                timeout=45
            )

        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            log.error("Telegram rejected chart: %s", result)
            return False

        log.info("Telegram chart sent successfully.")
        return True

    except (OSError, requests.RequestException):
        log.exception("Unable to send Telegram chart.")
        return False

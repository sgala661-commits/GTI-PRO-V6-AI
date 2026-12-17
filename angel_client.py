
import pyotp
import logging
from SmartApi import SmartConnect

from config import (
    ANGEL_API_KEY,
    ANGEL_CLIENT_ID,
    ANGEL_PASSWORD,
    ANGEL_TOTP_SECRET
)

log = logging.getLogger("GTI_PRO_V6")


class AngelClient:

    def __init__(self):
        self.smart_api = None
        self.auth_token = None
        self.refresh_token = None
        self.feed_token = None

    def connect(self):

        if not all([
            ANGEL_API_KEY,
            ANGEL_CLIENT_ID,
            ANGEL_PASSWORD,
            ANGEL_TOTP_SECRET
        ]):
            raise ValueError(
                "Angel One credentials missing. "
                "Please configure GitHub Secrets."
            )

        self.smart_api = SmartConnect(
            api_key=ANGEL_API_KEY
        )

        totp = pyotp.TOTP(
            ANGEL_TOTP_SECRET
        ).now()

        response = self.smart_api.generateSession(
            ANGEL_CLIENT_ID,
            ANGEL_PASSWORD,
            totp
        )

        if not response or not response.get("status"):
            raise ConnectionError(
                f"Angel One login failed: {response}"
            )

        data = response.get("data", {})

        self.auth_token = data.get("jwtToken")
        self.refresh_token = data.get("refreshToken")
        self.feed_token = self.smart_api.getfeedToken()

        if not self.auth_token:
            raise ConnectionError(
                "Angel One authentication token missing."
            )

        log.info("Angel One connection successful.")

        return True

    def get_candles(
        self,
        exchange,
        symbol_token,
        interval,
        from_date,
        to_date
    ):

        if not self.smart_api:
            raise ConnectionError(
                "Please connect to Angel One first."
            )

        params = {
            "exchange": exchange,
            "symboltoken": str(symbol_token),
            "interval": interval,
            "fromdate": from_date,
            "todate": to_date
        }

        response = self.smart_api.getCandleData(params)

        if not response or not response.get("status"):
            log.warning(
                "Candle request failed: %s", response
            )
            return []

        return response.get("data", [])

    def disconnect(self):

        if self.smart_api and self.auth_token:
            try:
                self.smart_api.terminateSession(
                    ANGEL_CLIENT_ID
                )
                log.info("Angel One session terminated.")
            except Exception as error:
                log.warning(
                    "Session termination error: %s", error
                )

        self.smart_api = None
        self.auth_token = None
        self.refresh_token = None
        self.feed_token = None

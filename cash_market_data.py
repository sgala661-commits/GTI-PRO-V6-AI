
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from market_data import get_market_data

log = logging.getLogger("GTI_PRO_V6")

IST = ZoneInfo("Asia/Kolkata")

# Historical data period for each timeframe
TIMEFRAME_DAYS = {
    "FIVE_MINUTE": 5,
    "FIFTEEN_MINUTE": 15,
    "ONE_HOUR": 60,
    "ONE_DAY": 250
}


def get_cash_market_data(
    angel_client,
    symbol_token,
    interval="FIVE_MINUTE"
):

    try:

        if interval not in TIMEFRAME_DAYS:
            raise ValueError(
                f"Unsupported timeframe: {interval}"
            )

        now = datetime.now(IST)

        days = TIMEFRAME_DAYS[interval]

        from_date = (
            now - timedelta(days=days)
        ).strftime("%Y-%m-%d %H:%M")

        to_date = now.strftime(
            "%Y-%m-%d %H:%M"
        )

        log.info(
            "Fetching NSE Cash data | Token: %s | Timeframe: %s",
            symbol_token,
            interval
        )

        df = get_market_data(
            angel_client=angel_client,
            exchange="NSE",
            symbol_token=str(symbol_token),
            interval=interval,
            from_date=from_date,
            to_date=to_date
        )

        if df is None or df.empty:
            log.warning(
                "No cash candles received for token %s",
                symbol_token
            )
            return pd.DataFrame()

        required = [
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        if not all(
            column in df.columns
            for column in required
        ):
            log.error(
                "Invalid candle data for token %s",
                symbol_token
            )
            return pd.DataFrame()

        df = df.copy()

        for column in [
            "open", "high", "low",
            "close", "volume"
        ]:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        df = df.dropna(
            subset=[
                "open", "high", "low",
                "close", "volume"
            ]
        )

        df = df.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        log.info(
            "Received %d candles | Token: %s | %s",
            len(df),
            symbol_token,
            interval
        )

        return df

    except Exception:

        log.exception(
            "Cash market data error for token %s",
            symbol_token
        )

        return pd.DataFrame()


import logging
import pandas as pd

log = logging.getLogger("GTI_PRO_V6")


CANDLE_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume"
]


def get_market_data(
    angel_client,
    exchange,
    symbol_token,
    interval,
    from_date,
    to_date
):
    """
    Fetch historical candle data from Angel One
    and return it as a Pandas DataFrame.
    """

    try:
        candles = angel_client.get_candles(
            exchange=exchange,
            symbol_token=symbol_token,
            interval=interval,
            from_date=from_date,
            to_date=to_date
        )

        if not candles:
            log.warning(
                "No candle data received for token %s",
                symbol_token
            )
            return pd.DataFrame(columns=CANDLE_COLUMNS)

        df = pd.DataFrame(
            candles,
            columns=CANDLE_COLUMNS
        )

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        numeric_columns = [
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        for column in numeric_columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        df = df.dropna(
            subset=[
                "timestamp",
                "open",
                "high",
                "low",
                "close"
            ]
        )

        df = df.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        if df.empty:
            log.warning(
                "Candle data is empty after cleaning."
            )

        return df

    except Exception:
        log.exception(
            "Market data fetch failed for token %s",
            symbol_token
        )
        return pd.DataFrame(columns=CANDLE_COLUMNS)

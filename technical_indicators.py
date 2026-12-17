
import pandas as pd
import numpy as np


def calculate_indicators(df):

    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy()

    required = [
        "open", "high", "low", "close", "volume"
    ]

    if not all(col in data.columns for col in required):
        raise ValueError("Required candle columns are missing.")

    for col in required:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data = data.dropna(
        subset=["high", "low", "close", "volume"]
    ).copy()

    if data.empty:
        return data

    # EMA
    data["EMA_9"] = data["close"].ewm(
        span=9, adjust=False
    ).mean()

    data["EMA_21"] = data["close"].ewm(
        span=21, adjust=False
    ).mean()

    data["EMA_50"] = data["close"].ewm(
        span=50, adjust=False
    ).mean()

    # RSI
    change = data["close"].diff()

    gain = change.clip(lower=0)
    loss = -change.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    data["RSI_14"] = 100 - (100 / (1 + rs))

    data.loc[
        (avg_loss == 0) & (avg_gain > 0), "RSI_14"
    ] = 100

    data.loc[
        (avg_loss == 0) & (avg_gain == 0), "RSI_14"
    ] = 50

    # MACD
    ema_12 = data["close"].ewm(
        span=12, adjust=False
    ).mean()

    ema_26 = data["close"].ewm(
        span=26, adjust=False
    ).mean()

    data["MACD"] = ema_12 - ema_26

    data["MACD_SIGNAL"] = data["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    data["MACD_HIST"] = (
        data["MACD"] - data["MACD_SIGNAL"]
    )

    # ATR
    previous_close = data["close"].shift(1)

    true_range = pd.concat(
        [
            data["high"] - data["low"],
            (data["high"] - previous_close).abs(),
            (data["low"] - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    data["ATR_14"] = true_range.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    # VWAP
    typical_price = (
        data["high"] + data["low"] + data["close"]
    ) / 3

    volume = data["volume"].clip(lower=0)

    cumulative_volume = volume.cumsum()

    cumulative_value = (
        typical_price * volume
    ).cumsum()

    data["VWAP"] = (
        cumulative_value /
        cumulative_volume.replace(0, np.nan)
    )

    # Volume Ratio
    average_volume = data["volume"].rolling(
        window=20, min_periods=1
    ).mean()

    data["VOLUME_RATIO"] = (
        data["volume"] /
        average_volume.replace(0, np.nan)
    )

    # Trend direction
    data["EMA_TREND"] = np.where(
        (data["EMA_9"] > data["EMA_21"]) &
        (data["EMA_21"] > data["EMA_50"]),
        "BULLISH",
        np.where(
            (data["EMA_9"] < data["EMA_21"]) &
            (data["EMA_21"] < data["EMA_50"]),
            "BEARISH",
            "NEUTRAL"
        )
    )

    return data.reset_index(drop=True)

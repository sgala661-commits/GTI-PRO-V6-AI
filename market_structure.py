
import pandas as pd


def detect_market_structure(df, lookback=5):

    if df is None or len(df) < lookback * 2 + 2:
        return {
            "trend": "UNKNOWN",
            "bos": "NONE",
            "choch": "NONE",
            "swing_high": None,
            "swing_low": None,
            "demand_zone": None,
            "supply_zone": None,
            "liquidity_sweep": "NONE"
        }

    data = df.copy().reset_index(drop=True)

    for col in ["open", "high", "low", "close"]:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data = data.dropna(
        subset=["open", "high", "low", "close"]
    ).reset_index(drop=True)

    if len(data) < lookback * 2 + 2:
        return {
            "trend": "UNKNOWN",
            "bos": "NONE",
            "choch": "NONE",
            "swing_high": None,
            "swing_low": None,
            "demand_zone": None,
            "supply_zone": None,
            "liquidity_sweep": "NONE"
        }

    recent = data.iloc[:-1].copy()
    last = data.iloc[-1]

    window = lookback * 2 + 1

    recent["is_swing_high"] = (
        recent["high"] ==
        recent["high"].rolling(
            window, center=True
        ).max()
    )

    recent["is_swing_low"] = (
        recent["low"] ==
        recent["low"].rolling(
            window, center=True
        ).min()
    )

    highs = recent.loc[
        recent["is_swing_high"], "high"
    ]

    lows = recent.loc[
        recent["is_swing_low"], "low"
    ]

    swing_high = (
        float(highs.iloc[-1])
        if not highs.empty else None
    )

    swing_low = (
        float(lows.iloc[-1])
        if not lows.empty else None
    )

    previous_trend = "NEUTRAL"

    if len(highs) >= 2 and len(lows) >= 2:
        if (
            highs.iloc[-1] > highs.iloc[-2]
            and lows.iloc[-1] > lows.iloc[-2]
        ):
            previous_trend = "BULLISH"

        elif (
            highs.iloc[-1] < highs.iloc[-2]
            and lows.iloc[-1] < lows.iloc[-2]
        ):
            previous_trend = "BEARISH"

    close = float(last["close"])
    high = float(last["high"])
    low = float(last["low"])

    bos = "NONE"
    choch = "NONE"
    trend = previous_trend

    if swing_high is not None and close > swing_high:
        bos = "BULLISH"

        if previous_trend == "BEARISH":
            choch = "BULLISH"

        trend = "BULLISH"

    elif swing_low is not None and close < swing_low:
        bos = "BEARISH"

        if previous_trend == "BULLISH":
            choch = "BEARISH"

        trend = "BEARISH"

    liquidity_sweep = "NONE"

    if swing_high is not None:
        if high > swing_high and close < swing_high:
            liquidity_sweep = "BUY_SIDE_SWEEP"

    if swing_low is not None:
        if low < swing_low and close > swing_low:
            liquidity_sweep = "SELL_SIDE_SWEEP"

    demand_zone = None
    supply_zone = None

    if swing_low is not None:
        demand_zone = {
            "low": swing_low,
            "high": float(
                recent.loc[
                    recent["low"] == swing_low, "open"
                ].iloc[-1]
            )
        }

    if swing_high is not None:
        supply_zone = {
            "low": float(
                recent.loc[
                    recent["high"] == swing_high, "open"
                ].iloc[-1]
            ),
            "high": swing_high
        }

    return {
        "trend": trend,
        "bos": bos,
        "choch": choch,
        "swing_high": swing_high,
        "swing_low": swing_low,
        "demand_zone": demand_zone,
        "supply_zone": supply_zone,
        "liquidity_sweep": liquidity_sweep
    }

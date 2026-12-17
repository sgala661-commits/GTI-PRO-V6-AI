
import logging

log = logging.getLogger("GTI_PRO_V6")


def validate_market_data(df):

    if df is None or df.empty:
        return False, "Market data is empty"

    if len(df) < 60:
        return False, "Insufficient candle history"

    required = [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    if not all(col in df.columns for col in required):
        return False, "Required market columns missing"

    last = df.iloc[-1]

    for column in required:

        value = last[column]

        if value is None:
            return False, f"Missing value: {column}"

        try:
            value = float(value)
        except (TypeError, ValueError):
            return False, f"Invalid value: {column}"

        if value != value:
            return False, f"NaN value: {column}"

    if float(last["close"]) <= 0:
        return False, "Invalid closing price"

    if float(last["high"]) < float(last["low"]):
        return False, "Invalid candle high/low"

    if float(last["volume"]) < 0:
        return False, "Invalid volume"

    return True, "Market data valid"


def apply_market_filters(indicators):

    if indicators is None or indicators.empty:
        return {
            "valid": False,
            "reasons": ["No indicator data"]
        }

    last = indicators.iloc[-1]

    reasons = []

    try:
        close = float(last["close"])
        rsi = float(last["RSI_14"])
        atr = float(last["ATR_14"])
        volume_ratio = float(last["VOLUME_RATIO"])

        if close <= 0:
            reasons.append("Invalid closing price")

        if not 0 <= rsi <= 100:
            reasons.append("Invalid RSI")

        if atr <= 0:
            reasons.append("ATR is zero or invalid")

        if volume_ratio < 0.5:
            reasons.append("Very low volume")

        if rsi >= 80:
            reasons.append("Extremely overbought")

        if rsi <= 20:
            reasons.append("Extremely oversold")

        if not reasons:
            return {
                "valid": True,
                "reasons": ["Market filters passed"]
            }

        return {
            "valid": False,
            "reasons": reasons
        }

    except (KeyError, TypeError, ValueError):
        log.exception("Market filter calculation failed")

        return {
            "valid": False,
            "reasons": ["Indicator data validation failed"]
        }

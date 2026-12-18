
import logging
import numpy as np
import pandas as pd

log = logging.getLogger("GTI_PRO_V6")


def calculate_cash_indicators(df):

    data = df.copy()

    required = ["open", "high", "low", "close", "volume"]

    if not all(col in data.columns for col in required):
        raise ValueError("Missing OHLCV columns")

    for col in required:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(subset=required).copy()

    if "timestamp" in data.columns:
        data = data.sort_values("timestamp").reset_index(drop=True)
    else:
        data = data.reset_index(drop=True)

    if len(data) < 60:
        raise ValueError("At least 60 candles required")

    # OHLC data integrity
    valid_ohlc = (
        (data["open"] > 0) &
        (data["high"] > 0) &
        (data["low"] > 0) &
        (data["close"] > 0) &
        (data["volume"] >= 0) &
        (data["high"] >= data["low"]) &
        (data["high"] >= data["open"]) &
        (data["high"] >= data["close"]) &
        (data["low"] <= data["open"]) &
        (data["low"] <= data["close"])
    )

    data = data.loc[valid_ohlc].copy()
    data = data.reset_index(drop=True)

    if len(data) < 60:
        raise ValueError("Insufficient valid OHLC candles")

    close = data["close"]
    high = data["high"]
    low = data["low"]
    volume = data["volume"]

    data["ema20"] = close.ewm(span=20, adjust=False).mean()
    data["ema50"] = close.ewm(span=50, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / 14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    data["rsi"] = 100 - (100 / (1 + rs))

    previous_close = close.shift(1)

    true_range = pd.concat([
        high - low,
        (high - previous_close).abs(),
        (low - previous_close).abs()
    ], axis=1).max(axis=1)

    data["atr"] = true_range.ewm(
        alpha=1 / 14, adjust=False
    ).mean()

    data["avg_volume"] = volume.shift(1).rolling(20).mean()

    data["resistance"] = high.shift(1).rolling(20).max()
    data["support"] = low.shift(1).rolling(20).min()

    data["previous_resistance"] = data["resistance"].shift(1)
    data["previous_support"] = data["support"].shift(1)

    data["volume_ratio"] = (
        volume / data["avg_volume"].replace(0, np.nan)
    )

    return data


def analyze_cash_stock(df, symbol, timeframe="FIVE_MINUTE"):

    try:
        data = calculate_cash_indicators(df)

        current = data.iloc[-1]
        previous = data.iloc[-2]

        price = float(current["close"])
        previous_close = float(previous["close"])

        resistance = float(current["resistance"])
        support = float(current["support"])

        ema20 = float(current["ema20"])
        ema50 = float(current["ema50"])

        rsi = float(current["rsi"])
        volume_ratio = float(current["volume_ratio"])
        atr = float(current["atr"])

        previous_resistance = float(current["previous_resistance"])
        previous_support = float(current["previous_support"])

        values = [
            price, previous_close, resistance, support,
            ema20, ema50, rsi, volume_ratio, atr,
            previous_resistance, previous_support
        ]

        if not all(np.isfinite(x) for x in values):
            return None

        if min(price, resistance, support, atr) <= 0:
            return None

        # FILTER 1: DATA ANOMALY
        price_jump = abs(
            (price - previous_close) / previous_close
        ) * 100

        ema_gap = abs(
            (price - ema50) / ema50
        ) * 100

        atr_percent = (atr / price) * 100

        if price_jump > 15:
            log.warning("%s rejected: abnormal price jump", symbol)
            return None

        if ema_gap > 20:
            log.warning("%s rejected: abnormal EMA gap", symbol)
            return None

        if atr_percent > 20:
            log.warning("%s rejected: abnormal ATR", symbol)
            return None

        # FILTER 2: FALSE BREAKOUT / BREAKDOWN
        breakout = (
            price > resistance and
            previous_close <= previous_resistance
        )

        breakdown = (
            price < support and
            previous_close >= previous_support
        )

        bullish_trend = price > ema20 and ema20 > ema50
        bearish_trend = price < ema20 and ema20 < ema50

        strong_volume = volume_ratio >= 1.5
        valid_volume = volume_ratio >= 1.2

        score = 0
        signal = "NO TRADE"
        setup = "NONE"
        direction = None

        # FILTER 3: VOLUME CONFIRMATION
        if breakout:

            if not valid_volume:
                log.info("%s breakout rejected: weak volume", symbol)
                return None

            setup = "BREAKOUT"
            direction = "BUY"

            if bullish_trend:
                score += 25

            if strong_volume:
                score += 30

            if 55 <= rsi <= 80:
                score += 20

            score += 25

            if score >= 80 and strong_volume and bullish_trend:
                signal = "STRONG BUY"

            elif score >= 65 and valid_volume:
                signal = "MODERATE BUY"

        elif breakdown:

            if not valid_volume:
                log.info("%s breakdown rejected: weak volume", symbol)
                return None

            setup = "BREAKDOWN"
            direction = "SELL"

            if bearish_trend:
                score += 25

            if strong_volume:
                score += 30

            if 20 <= rsi <= 45:
                score += 20

            score += 25

            if score >= 80 and strong_volume and bearish_trend:
                signal = "STRONG SELL"

            elif score >= 65 and valid_volume:
                signal = "MODERATE SELL"

        else:

            distance = ((resistance - price) / price) * 100
            downside_distance = ((price - support) / price) * 100

            if (
                0 <= distance <= 1.5
                and bullish_trend
                and valid_volume
                and 50 <= rsi <= 70
            ):
                setup = "EARLY BREAKOUT"
                signal = "WATCHLIST"
                direction = "BUY"
                score = 60

            elif (
                0 <= downside_distance <= 1.5
                and bearish_trend
                and valid_volume
                and 30 <= rsi <= 50
            ):
                setup = "EARLY BREAKDOWN"
                signal = "WATCHLIST"
                direction = "SELL"
                score = 60

        if signal == "NO TRADE":
            return None

        entry = price
        risk_distance = atr * 1.5

        if direction == "BUY":
            stop_loss = entry - risk_distance
            target_1 = entry + risk_distance
            target_2 = entry + (risk_distance * 2)

        else:
            stop_loss = entry + risk_distance
            target_1 = entry - risk_distance
            target_2 = entry - (risk_distance * 2)

        if min(stop_loss, target_1, target_2) <= 0:
            return None

        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "market": "NSE CASH",
            "setup": setup,
            "signal": signal,
            "direction": direction,
            "score": int(score),
            "entry": round(entry, 2),
            "stop_loss": round(stop_loss, 2),
            "target_1": round(target_1, 2),
            "target_2": round(target_2, 2),
            "atr": round(atr, 2),
            "resistance": round(resistance, 2),
            "support": round(support, 2),
            "ema20": round(ema20, 2),
            "ema50": round(ema50, 2),
            "rsi": round(rsi, 2),
            "volume_ratio": round(volume_ratio, 2),
            "trend": (
                "BULLISH" if bullish_trend
                else "BEARISH" if bearish_trend
                else "SIDEWAYS"
            ),
            "filters": {
                "data_anomaly": "PASSED",
                "false_breakout": "PASSED",
                "volume_confirmation": "PASSED"
            },
            "paper_trading": True
        }

    except Exception:
        log.exception("Cash analysis failed for %s", symbol)
        return None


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
    data = data.sort_values("timestamp").reset_index(drop=True) if "timestamp" in data.columns else data.reset_index(drop=True)

    if len(data) < 60:
        raise ValueError("At least 60 candles required")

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

    data["volume_ratio"] = (
        volume / data["avg_volume"].replace(0, np.nan)
    )

    return data


def analyze_cash_stock(df, symbol, timeframe="FIVE_MINUTE"):

    try:
        data = calculate_cash_indicators(df)

        # Use only completed candles.
        # Caller must provide completed candles in df.
        current = data.iloc[-1]

        price = float(current["close"])
        resistance = float(current["resistance"])
        support = float(current["support"])
        ema20 = float(current["ema20"])
        ema50 = float(current["ema50"])
        rsi = float(current["rsi"])
        volume_ratio = float(current["volume_ratio"])
        atr = float(current["atr"])

        values = [
            price, resistance, support, ema20,
            ema50, rsi, volume_ratio, atr
        ]

        if not all(np.isfinite(x) for x in values):
            return None

        if min(price, resistance, support, atr) <= 0:
            return None

        breakout = price > resistance
        breakdown = price < support

        bullish_trend = price > ema20 and ema20 > ema50
        bearish_trend = price < ema20 and ema20 < ema50

        strong_volume = volume_ratio >= 1.5

        score = 0
        signal = "NO TRADE"
        setup = "NONE"
        direction = None

        if breakout:
            setup = "BREAKOUT"
            direction = "BUY"

            if bullish_trend:
                score += 25
            if strong_volume:
                score += 30
            if 55 <= rsi <= 80:
                score += 20
            score += 25

            if score >= 80:
                signal = "STRONG BUY"
            elif score >= 65:
                signal = "MODERATE BUY"

        elif breakdown:
            setup = "BREAKDOWN"
            direction = "SELL"

            if bearish_trend:
                score += 25
            if strong_volume:
                score += 30
            if 20 <= rsi <= 45:
                score += 20
            score += 25

            if score >= 80:
                signal = "STRONG SELL"
            elif score >= 65:
                signal = "MODERATE SELL"

        else:
            distance = ((resistance - price) / price) * 100
            downside_distance = ((price - support) / price) * 100

            if (
                0 <= distance <= 1.5
                and bullish_trend
                and volume_ratio >= 1.2
                and 50 <= rsi <= 70
            ):
                setup = "EARLY BREAKOUT"
                signal = "WATCHLIST"
                direction = "BUY"
                score = 60

            elif (
                0 <= downside_distance <= 1.5
                and bearish_trend
                and volume_ratio >= 1.2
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

        if stop_loss <= 0 or target_1 <= 0 or target_2 <= 0:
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
            "paper_trading": True
        }

    except Exception:
        log.exception("Cash analysis failed for %s", symbol)
        return None



def calculate_confluence(indicators, structure):

    if indicators is None or len(indicators) < 2:
        return {
            "score": 0,
            "signal": "NO TRADE",
            "direction": "NEUTRAL",
            "reasons": ["Insufficient market data"]
        }

    last = indicators.iloc[-1]
    previous = indicators.iloc[-2]

    score = 0
    reasons = []
    bullish_categories = 0
    bearish_categories = 0

    def add_points(direction, points, reason):
        nonlocal score
        nonlocal bullish_categories
        nonlocal bearish_categories

        score += points if direction == "BUY" else -points

        if direction == "BUY":
            bullish_categories += 1
        else:
            bearish_categories += 1

        reasons.append(reason)

    # 1. EMA Trend
    if last["EMA_9"] > last["EMA_21"] > last["EMA_50"]:
        add_points("BUY", 25, "Bullish EMA alignment")

    elif last["EMA_9"] < last["EMA_21"] < last["EMA_50"]:
        add_points("SELL", 25, "Bearish EMA alignment")

    # 2. Market Structure
    if structure.get("bos") == "BULLISH":
        add_points("BUY", 20, "Bullish Break of Structure")

    elif structure.get("bos") == "BEARISH":
        add_points("SELL", 20, "Bearish Break of Structure")

    # 3. Liquidity
    if structure.get("liquidity_sweep") == "SELL_SIDE_SWEEP":
        add_points("BUY", 20, "Sell-side liquidity sweep")

    elif structure.get("liquidity_sweep") == "BUY_SIDE_SWEEP":
        add_points("SELL", 20, "Buy-side liquidity sweep")

    # 4. RSI
    if 50 < last["RSI_14"] < 70:
        add_points("BUY", 10, "Positive RSI momentum")

    elif 30 < last["RSI_14"] < 50:
        add_points("SELL", 10, "Negative RSI momentum")

    # 5. MACD
    if (
        last["MACD"] > last["MACD_SIGNAL"]
        and previous["MACD"] <= previous["MACD_SIGNAL"]
    ):
        add_points("BUY", 10, "Bullish MACD crossover")

    elif (
        last["MACD"] < last["MACD_SIGNAL"]
        and previous["MACD"] >= previous["MACD_SIGNAL"]
    ):
        add_points("SELL", 10, "Bearish MACD crossover")

    # 6. VWAP
    if last["close"] > last["VWAP"]:
        add_points("BUY", 10, "Price above VWAP")

    elif last["close"] < last["VWAP"]:
        add_points("SELL", 10, "Price below VWAP")

    # 7. Volume confirmation
    if last["VOLUME_RATIO"] >= 1.5:
        if score > 0:
            add_points("BUY", 5, "High volume confirmation")
        elif score < 0:
            add_points("SELL", 5, "High volume confirmation")

    # Determine direction
    if score > 0:
        direction = "BUY"
    elif score < 0:
        direction = "SELL"
    else:
        direction = "NEUTRAL"

    final_score = min(abs(score), 100)

    # Require independent confirmation
    categories = (
        bullish_categories
        if direction == "BUY"
        else bearish_categories
    )

    if categories < 3:
        signal = "NO TRADE"
        reasons.append("Fewer than 3 independent confirmations")

    elif final_score >= 80:
        signal = "STRONG " + direction

    elif final_score >= 65:
        signal = "MODERATE " + direction

    else:
        signal = "NO TRADE"

    return {
        "score": final_score,
        "signal": signal,
        "direction": direction,
        "reasons": reasons,
        "confirmation_categories": categories
    }

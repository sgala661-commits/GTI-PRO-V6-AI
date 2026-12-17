
import logging

from technical_indicators import calculate_indicators
from market_structure import detect_market_structure
from confluence_engine import calculate_confluence
from risk_manager import calculate_trade_levels

log = logging.getLogger("GTI_PRO_V6")


def generate_signal(
    df,
    symbol,
    timeframe,
    capital=100000
):

    if df is None or len(df) < 60:
        return None

    try:
        # 1. Calculate indicators
        indicators = calculate_indicators(df)

        if indicators.empty or len(indicators) < 2:
            return None

        # 2. Detect market structure
        structure = detect_market_structure(
            indicators
        )

        # 3. Calculate confluence
        confluence = calculate_confluence(
            indicators,
            structure
        )

        direction = confluence["direction"]

        if confluence["signal"] == "NO TRADE":
            return {
                "symbol": symbol,
                "timeframe": timeframe,
                "signal": "NO TRADE",
                "score": confluence["score"],
                "reasons": confluence["reasons"]
            }

        # 4. Calculate entry and risk levels
        last = indicators.iloc[-1]

        entry = float(last["close"])
        atr = float(last["ATR_14"])

        levels = calculate_trade_levels(
            entry=entry,
            direction=direction,
            atr=atr,
            capital=capital
        )

        if not levels.get("valid"):
            return {
                "symbol": symbol,
                "timeframe": timeframe,
                "signal": "NO TRADE",
                "score": confluence["score"],
                "reasons": [
                    "Risk validation failed",
                    levels.get("reason", "")
                ]
            }

        # 5. Final signal
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "signal": confluence["signal"],
            "direction": direction,
            "score": confluence["score"],
            "entry": levels["entry"],
            "stop_loss": levels["stop_loss"],
            "target_1": levels["target_1"],
            "target_2": levels["target_2"],
            "target_3": levels["target_3"],
            "quantity": levels["quantity"],
            "risk_amount": levels["risk_amount"],
            "reward_risk": levels["reward_risk"],
            "trend": structure["trend"],
            "bos": structure["bos"],
            "choch": structure["choch"],
            "liquidity_sweep": structure["liquidity_sweep"],
            "reasons": confluence["reasons"]
        }

    except Exception as error:
        log.exception(
            "Signal generation failed for %s",
            symbol
        )
        return None

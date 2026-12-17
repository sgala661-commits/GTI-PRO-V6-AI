
from config import MAX_RISK_PERCENT


def calculate_trade_levels(
    entry,
    direction,
    atr,
    capital=100000,
    risk_percent=MAX_RISK_PERCENT
):

    if entry is None or atr is None:
        return {
            "valid": False,
            "reason": "Entry or ATR missing"
        }

    entry = float(entry)
    atr = float(atr)
    capital = float(capital)
    risk_percent = float(risk_percent)

    if (
        entry <= 0
        or atr <= 0
        or capital <= 0
        or risk_percent <= 0
        or risk_percent > 1
    ):
        return {
            "valid": False,
            "reason": "Invalid risk parameters"
        }

    if direction not in ["BUY", "SELL"]:
        return {
            "valid": False,
            "reason": "Invalid trade direction"
        }

    # Initial stop loss distance
    sl_distance = atr * 1.5

    if direction == "BUY":
        stop_loss = entry - sl_distance

        target_1 = entry + sl_distance
        target_2 = entry + (sl_distance * 2)
        target_3 = entry + (sl_distance * 3)

    else:
        stop_loss = entry + sl_distance

        target_1 = entry - sl_distance
        target_2 = entry - (sl_distance * 2)
        target_3 = entry - (sl_distance * 3)

    risk_amount = capital * (risk_percent / 100)

    risk_per_unit = abs(entry - stop_loss)

    quantity = int(risk_amount / risk_per_unit)

    if quantity < 1:
        return {
            "valid": False,
            "reason": "Capital too small for calculated risk"
        }

    reward_risk = abs(target_2 - entry) / risk_per_unit

    if reward_risk < 1.5:
        return {
            "valid": False,
            "reason": "Risk reward below minimum"
        }

    return {
        "valid": True,
        "direction": direction,
        "entry": round(entry, 2),
        "stop_loss": round(stop_loss, 2),
        "target_1": round(target_1, 2),
        "target_2": round(target_2, 2),
        "target_3": round(target_3, 2),
        "quantity": quantity,
        "risk_amount": round(risk_amount, 2),
        "reward_risk": round(reward_risk, 2)
    }

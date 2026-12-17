
import logging

log = logging.getLogger("GTI_PRO_V6")


def generate_options_signal(
    underlying_price,
    direction,
    confluence_score,
    atr,
    option_chain=None,
    capital=100000
):

    try:
        price = float(underlying_price)
        atr = float(atr)
        score = int(confluence_score)
        capital = float(capital)

        if (
            price <= 0
            or atr <= 0
            or capital <= 0
        ):
            raise ValueError("Invalid market or capital values")

        if direction not in ["BUY", "SELL"]:
            return {
                "signal": "NO TRADE",
                "reason": "Direction is neutral or invalid"
            }

        if score < 65:
            return {
                "signal": "NO TRADE",
                "reason": "Confluence score below 65"
            }

        # Nearest 50-point ATM reference
        atm_strike = round(price / 50) * 50

        if direction == "BUY":
            option_type = "CE"
            option_action = "BUY CALL"
        else:
            option_type = "PE"
            option_action = "BUY PUT"

        result = {
            "underlying_price": round(price, 2),
            "direction": direction,
            "option_action": option_action,
            "option_type": option_type,
            "atm_strike_reference": atm_strike,
            "confluence_score": score,
            "atr": round(atr, 2),
            "capital": round(capital, 2),
            "selling_signals": [],
            "risk_warning": (
                "Option buying can lose the entire premium. "
                "Verify expiry, liquidity, spread and live option data."
            ),
            "status": "RESEARCH SIGNAL ONLY"
        }

        # Selling is only a strategy template.
        # Actual option-chain premiums and Greeks are required.
        if score >= 80:

            result["selling_signals"] = [
                {
                    "strategy": "HEDGED",
                    "description": (
                        "Evaluate a defined-risk credit spread "
                        "using live option-chain data."
                    ),
                    "status": "NOT CONFIRMED"
                },
                {
                    "strategy": "NAKED",
                    "description": (
                        "Unhedged selling has potentially very "
                        "large losses and requires separate risk approval."
                    ),
                    "status": "HIGH RISK - NOT RECOMMENDED"
                }
            ]

        return result

    except (TypeError, ValueError) as error:

        log.warning(
            "Options signal calculation failed: %s",
            error
        )

        return {
            "signal": "NO TRADE",
            "reason": str(error)
        }

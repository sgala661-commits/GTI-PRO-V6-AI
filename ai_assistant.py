
import logging

log = logging.getLogger("GTI_PRO_V6")


def answer_scanner_question(question, report):

    if not question or not question.strip():
        return "Please enter a question."

    signals = report.get("signals", [])

    if not signals:
        return (
            "Abhi scanner mein koi signal available nahi hai. "
            "Pehle market scan run karein."
        )

    question = question.lower().strip()

    strong = [
        s for s in signals
        if str(s.get("signal", "")).startswith("STRONG")
    ]

    moderate = [
        s for s in signals
        if str(s.get("signal", "")).startswith("MODERATE")
    ]

    if any(word in question for word in [
        "strong", "best", "sabse achha", "सबसे अच्छा"
    ]):

        candidates = strong or moderate

        if not candidates:
            return "Abhi koi strong ya moderate signal nahi hai."

        best = max(
            candidates,
            key=lambda x: x.get("score", 0)
        )

        return (
            f"Top signal: {best.get('symbol')}\n"
            f"Signal: {best.get('signal')}\n"
            f"Score: {best.get('score')}/100\n"
            f"Entry: {best.get('entry', 'N/A')}\n"
            f"Stop Loss: {best.get('stop_loss', 'N/A')}\n"
            f"Target 1: {best.get('target_1', 'N/A')}\n"
            f"Target 2: {best.get('target_2', 'N/A')}"
        )

    if any(word in question for word in [
        "buy", "खरीद", "long"
    ]):

        buys = [
            s for s in signals
            if s.get("direction") == "BUY"
            and s.get("signal") != "NO TRADE"
        ]

        if not buys:
            return "Abhi koi confirmed BUY candidate nahi hai."

        return "\n".join(
            f"{s.get('symbol')}: {s.get('signal')} "
            f"(Score {s.get('score')}/100)"
            for s in buys[:10]
        )

    if any(word in question for word in [
        "sell", "बेच", "short"
    ]):

        sells = [
            s for s in signals
            if s.get("direction") == "SELL"
            and s.get("signal") != "NO TRADE"
        ]

        if not sells:
            return "Abhi koi confirmed SELL candidate nahi hai."

        return "\n".join(
            f"{s.get('symbol')}: {s.get('signal')} "
            f"(Score {s.get('score')}/100)"
            for s in sells[:10]
        )

    if any(word in question for word in [
        "risk", "stop loss", "sl"
    ]):

        if not signals:
            return "Risk data available nahi hai."

        return "\n".join(
            f"{s.get('symbol')}: SL {s.get('stop_loss', 'N/A')}, "
            f"Risk ₹{s.get('risk_amount', 'N/A')}, "
            f"R:R {s.get('reward_risk', 'N/A')}"
            for s in signals[:10]
        )

    if any(word in question for word in [
        "liquidity", "sweep", "liquidity sweep"
    ]):

        results = [
            s for s in signals
            if s.get("liquidity_sweep") != "NONE"
        ]

        if not results:
            return "Koi liquidity sweep signal detect nahi hua."

        return "\n".join(
            f"{s.get('symbol')}: {s.get('liquidity_sweep')}"
            for s in results[:10]
        )

    return (
        "Main abhi scanner ke available data par basic "
        "questions answer kar sakta hoon.\n\n"
        "Try: Best signal, BUY signals, SELL signals, "
        "Risk details ya Liquidity sweep."
    )

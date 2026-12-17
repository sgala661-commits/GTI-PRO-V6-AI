
import logging
import requests

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

log = logging.getLogger("GTI_PRO_V6")


def send_telegram_message(message):

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log.warning("Telegram credentials are not configured.")
        return False

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=20
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            log.error("Telegram API rejected message: %s", result)
            return False

        return True

    except requests.RequestException:
        log.exception("Telegram message delivery failed.")
        return False


def send_signal_alert(signal):

    if not signal:
        return False

    if signal.get("signal") == "NO TRADE":
        return False

    message = (
        "🚀 GTI PRO V6 AI SIGNAL\n\n"
        f"Symbol: {signal.get('symbol', 'N/A')}\n"
        f"Timeframe: {signal.get('timeframe', 'N/A')}\n"
        f"Signal: {signal.get('signal', 'N/A')}\n"
        f"AI Score: {signal.get('score', 0)}/100\n\n"
        f"Entry: {signal.get('entry', 'N/A')}\n"
        f"Stop Loss: {signal.get('stop_loss', 'N/A')}\n"
        f"Target 1: {signal.get('target_1', 'N/A')}\n"
        f"Target 2: {signal.get('target_2', 'N/A')}\n"
        f"Target 3: {signal.get('target_3', 'N/A')}\n\n"
        f"Risk Amount: ₹{signal.get('risk_amount', 'N/A')}\n"
        f"Risk/Reward: {signal.get('reward_risk', 'N/A')}\n\n"
        f"Market Structure: {signal.get('trend', 'N/A')}\n"
        f"BOS: {signal.get('bos', 'N/A')}\n"
        f"CHoCH: {signal.get('choch', 'N/A')}\n"
        f"Liquidity: {signal.get('liquidity_sweep', 'N/A')}\n\n"
        "⚠️ Paper-trading signal only. Verify before any trade."
    )

    return send_telegram_message(message)


def send_scan_summary(report):

    signals = report.get("signals", [])

    strong = [
        item for item in signals
        if str(item.get("signal", "")).startswith("STRONG")
    ]

    moderate = [
        item for item in signals
        if str(item.get("signal", "")).startswith("MODERATE")
    ]

    message = (
        "📊 GTI PRO V6 AI SCAN SUMMARY\n\n"
        f"Stocks scanned: {report.get('stocks_scanned', 0)}\n"
        f"Total signals: {len(signals)}\n"
        f"Strong signals: {len(strong)}\n"
        f"Moderate signals: {len(moderate)}\n"
        f"Errors: {len(report.get('errors', []))}\n\n"
        "⚠️ Scanner output is not a guaranteed trade recommendation."
    )

    return send_telegram_message(message)

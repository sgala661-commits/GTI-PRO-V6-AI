
import os

# ==================================
# GTI PRO V6 AI - MAIN CONFIGURATION
# ==================================

APP_NAME = "GTI PRO V6 AI"
APP_VERSION = "6.0.0"

# Market Settings
TIMEFRAMES = ["FIVE_MINUTE", "FIFTEEN_MINUTE"]
SWING_TIMEFRAMES = ["ONE_HOUR", "ONE_DAY"]

MARKET_START = "09:15"
MARKET_END = "15:30"

# Scanner Settings
MAX_STOCKS = 5
SCAN_INTERVAL = 300

# Signal Settings
STRONG_SCORE = 80
MODERATE_SCORE = 65

# Angel One API Credentials
ANGEL_API_KEY = os.getenv("ANGEL_API_KEY", "")
ANGEL_CLIENT_ID = os.getenv("ANGEL_CLIENT_ID", "")
ANGEL_PASSWORD = os.getenv("ANGEL_PASSWORD", "")
ANGEL_TOTP_SECRET = os.getenv("ANGEL_TOTP_SECRET", "")

# Telegram Settings
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Trading Settings
ENABLE_CASH = True
ENABLE_FUTURES = True
ENABLE_OPTIONS = True

ENABLE_CALL_SIGNALS = True
ENABLE_PUT_SIGNALS = True

ENABLE_HEDGED_SELLING = True
ENABLE_NAKED_SELLING = True

# Safety Settings
PAPER_TRADING = True
AUTO_ORDER_EXECUTION = False

MAX_RISK_PERCENT = 1.0

# Dashboard Settings
DASHBOARD_TITLE = "GTI PRO V6 AI Dashboard"


import logging
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from angel_client import AngelClient
from symbol_universe import load_fno_universe
from cash_universe import load_cash_universe

from market_data import get_market_data
from cash_market_data import get_cash_market_data
from cash_scanner import analyze_cash_stock

from technical_indicators import calculate_indicators
from market_filters import (
    validate_market_data,
    apply_market_filters
)

from signal_engine import generate_signal
from futures_engine import analyze_futures

from telegram_alerts import (
    send_signal_alert,
    send_scan_summary
)

from chart_generator import create_signal_chart
from telegram_charts import send_telegram_chart

from report_manager import save_scan_report

from config import (
    TIMEFRAMES,
    CASH_SCAN_ENABLED,
    CASH_SCAN_BATCH_SIZE,
    CASH_INTRADAY_TIMEFRAMES,
    CASH_SWING_TIMEFRAMES,
    CASH_ENABLE_INTRADAY,
    CASH_ENABLE_SWING
)

log = logging.getLogger("GTI_PRO_V6")
IST = ZoneInfo("Asia/Kolkata")



def get_closed_cash_candles(df, timeframe, now):
    """Remove candles that have not completed yet."""

    if df is None or df.empty:
        return pd.DataFrame()

    if "timestamp" not in df.columns:
        log.warning("Cash candle timestamp missing")
        return pd.DataFrame()

    data = df.copy()

    timestamps = pd.to_datetime(
        data["timestamp"],
        errors="coerce"
    )

    if timestamps.dt.tz is None:
        timestamps = timestamps.dt.tz_localize(IST)
    else:
        timestamps = timestamps.dt.tz_convert(IST)

    data["_candle_time"] = timestamps
    data = data.dropna(subset=["_candle_time"])

    if timeframe == "ONE_DAY":
        candle_end = (
            data["_candle_time"].dt.normalize()
            + pd.Timedelta(hours=15, minutes=30)
        )
    else:
        durations = {
            "FIVE_MINUTE": 5,
            "FIFTEEN_MINUTE": 15,
            "ONE_HOUR": 60
        }

        minutes = durations.get(timeframe)

        if minutes is None:
            return pd.DataFrame()

        candle_end = (
            data["_candle_time"]
            + pd.Timedelta(minutes=minutes)
        )

    data = data[candle_end <= now]

    data = data.drop(
        columns=["_candle_time"]
    ).reset_index(drop=True)

    return data



def select_cash_batch(universe, batch_size, now):
    """Rotate through the complete cash universe."""

    if not universe:
        return []

    batch_size = max(1, int(batch_size))

    total_batches = math.ceil(
        len(universe) / batch_size
    )

    current_slot = int(now.timestamp() // 300)

    batch_number = current_slot % total_batches

    start = batch_number * batch_size
    end = start + batch_size

    selected = universe[start:end]

    log.info(
        "Cash batch %d/%d | Stocks: %d",
        batch_number + 1,
        total_batches,
        len(selected)
    )

    return selected


def scan_fno(client, now, report):
    """Existing F&O scanner logic."""

    signals = []
    errors = []

    universe = load_fno_universe()

    if not universe:
        raise RuntimeError("F&O stock universe is empty")

    report["stocks_scanned"] = len(universe)

    to_date = now.strftime("%Y-%m-%d %H:%M")

    from_date = (
        now - timedelta(days=5)
    ).strftime("%Y-%m-%d %H:%M")

    for instrument in universe:

        symbol = instrument["symbol"]
        token = instrument["token"]
        exchange = instrument["exchange"]

        for timeframe in TIMEFRAMES:

            try:
                log.info(
                    "F&O scanning %s | %s",
                    symbol,
                    timeframe
                )

                df = get_market_data(
                    angel_client=client,
                    exchange=exchange,
                    symbol_token=token,
                    interval=timeframe,
                    from_date=from_date,
                    to_date=to_date
                )

                valid, message = validate_market_data(df)

                if not valid:
                    errors.append({
                        "market": "F&O",
                        "symbol": symbol,
                        "timeframe": timeframe,
                        "error": message
                    })
                    continue

                indicators = calculate_indicators(df)

                filter_result = apply_market_filters(
                    indicators
                )

                if not filter_result["valid"]:
                    continue

                result = generate_signal(
                    df=df,
                    symbol=symbol,
                    timeframe=timeframe,
                    capital=100000
                )

                if not result:
                    continue

                result["market"] = "F&O"
                result["filter_status"] = "PASSED"

                last_price = float(
                    df.iloc[-1]["close"]
                )

                result["futures_analysis"] = analyze_futures(
                    spot_price=last_price,
                    futures_price=last_price
                )

                signals.append(result)

                if result.get("signal") == "NO TRADE":
                    continue

                try:
                    send_signal_alert(result)
                except Exception:
                    log.exception(
                        "F&O Telegram alert failed: %s",
                        symbol
                    )

                try:
                    chart_path = create_signal_chart(
                        df=df,
                        signal=result
                    )

                    if chart_path:
                        caption = (
                            f"GTI PRO V6 AI | F&O | {symbol}\n"
                            f"{result.get('signal')}\n"
                            f"Score: {result.get('score')}/100"
                        )

                        send_telegram_chart(
                            chart_path,
                            caption
                        )

                except Exception:
                    log.exception(
                        "F&O chart failed: %s",
                        symbol
                    )

            except Exception as error:
                log.exception(
                    "F&O error scanning %s",
                    symbol
                )

                errors.append({
                    "market": "F&O",
                    "symbol": symbol,
                    "timeframe": timeframe,
                    "error": str(error)
                })

    return signals, errors


def scan_cash(client, now, report):
    """Scan a rotating batch of NSE cash stocks."""

    signals = []
    errors = []

    if not CASH_SCAN_ENABLED:
        log.info("Cash scanner disabled")
        return signals, errors

    universe = load_cash_universe()

    if not universe:
        log.warning("NSE cash universe is empty")
        errors.append({
            "market": "NSE CASH",
            "error": "Cash universe is empty"
        })
        return signals, errors

    report["cash_stocks_available"] = len(universe)

    selected = select_cash_batch(
        universe,
        CASH_SCAN_BATCH_SIZE,
        now
    )

    report["cash_stocks_scanned"] = len(selected)

    timeframes = []

    if CASH_ENABLE_INTRADAY:
        timeframes.extend(CASH_INTRADAY_TIMEFRAMES)

    if CASH_ENABLE_SWING:
        timeframes.extend(CASH_SWING_TIMEFRAMES)

    for instrument in selected:

        symbol = instrument["symbol"]
        token = instrument["token"]

        for timeframe in timeframes:

            try:
                log.info(
                    "Cash scanning %s | %s",
                    symbol,
                    timeframe
                )

                df = get_cash_market_data(
                    angel_client=client,
                    symbol_token=token,
                    interval=timeframe
                )

                df = get_closed_cash_candles(
                    df,
                    timeframe,
                    now
                )

                if df.empty or len(df) < 60:
                    log.warning(
                        "Insufficient closed candles: %s | %s",
                        symbol,
                        timeframe
                    )
                    continue

                result = analyze_cash_stock(
                    df=df,
                    symbol=symbol,
                    timeframe=timeframe
                )

                if not result:
                    continue

                result["market"] = "NSE CASH"
                signals.append(result)

                # Watchlist is informational, not a trade alert.
                if result.get("signal") == "WATCHLIST":
                    log.info(
                        "Cash watchlist: %s | %s",
                        symbol,
                        result.get("setup")
                    )
                    continue

                try:
                    send_signal_alert(result)
                except Exception:
                    log.exception(
                        "Cash Telegram alert failed: %s",
                        symbol
                    )

                try:
                    chart_path = create_signal_chart(
                        df=df,
                        signal=result
                    )

                    if chart_path:
                        caption = (
                            f"GTI PRO V6 AI | NSE CASH | {symbol}\n"
                            f"{result.get('signal')}\n"
                            f"Score: {result.get('score')}/100"
                        )

                        send_telegram_chart(
                            chart_path,
                            caption
                        )

                except Exception:
                    log.exception(
                        "Cash chart failed: %s",
                        symbol
                    )

            except Exception as error:
                log.exception(
                    "Cash error scanning %s",
                    symbol
                )

                errors.append({
                    "market": "NSE CASH",
                    "symbol": symbol,
                    "timeframe": timeframe,
                    "error": str(error)
                })

    return signals, errors


def run_scan():

    client = None
    signals = []
    errors = []

    now = datetime.now(IST)

    report = {
        "scan_time": now.isoformat(),
        "stocks_scanned": 0,
        "cash_stocks_available": 0,
        "cash_stocks_scanned": 0,
        "signals": [],
        "errors": []
    }

    try:
        log.info("GTI PRO V6 AI scanner starting")

        client = AngelClient()
        client.connect()

        # Existing F&O scanner
        fno_signals, fno_errors = scan_fno(
            client,
            now,
            report
        )

        signals.extend(fno_signals)
        errors.extend(fno_errors)

        # New NSE Cash scanner
        cash_signals, cash_errors = scan_cash(
            client,
            now,
            report
        )

        signals.extend(cash_signals)
        errors.extend(cash_errors)

        signals.sort(
            key=lambda item: item.get("score", 0),
            reverse=True
        )

        report["signals"] = signals
        report["errors"] = errors

        try:
            save_scan_report(report)
        except Exception:
            log.exception("Report saving failed")

        try:
            send_scan_summary(report)
        except Exception:
            log.exception("Telegram summary failed")

        log.info(
            "Scan completed | F&O stocks: %d | Cash stocks: %d | Signals: %d | Errors: %d",
            report["stocks_scanned"],
            report["cash_stocks_scanned"],
            len(signals),
            len(errors)
        )

        return report

    except Exception as error:

        log.exception("Scanner initialization failed")

        errors.append({
            "error": str(error)
        })

        report["errors"] = errors
        report["signals"] = signals

        try:
            save_scan_report(report)
        except Exception:
            log.exception(
                "Failure report could not be saved"
            )

        return report

    finally:
        if client is not None:
            try:
                client.disconnect()
            except Exception:
                log.exception(
                    "Angel One disconnect failed"
                )


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    result = run_scan()

    print("\n===== GTI PRO V6 AI REPORT =====")

    print(
        "F&O stocks scanned:",
        result["stocks_scanned"]
    )

    print(
        "Cash stocks available:",
        result["cash_stocks_available"]
    )

    print(
        "Cash stocks scanned:",
        result["cash_stocks_scanned"]
    )

    print(
        "Total signals:",
        len(result["signals"])
    )

    print(
        "Total errors:",
        len(result["errors"])
    )

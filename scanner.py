
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from angel_client import AngelClient
from symbol_universe import load_fno_universe
from market_data import get_market_data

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

from config import TIMEFRAMES

log = logging.getLogger("GTI_PRO_V6")
IST = ZoneInfo("Asia/Kolkata")


def run_scan():

    client = None

    signals = []
    errors = []

    now = datetime.now(IST)

    report = {
        "scan_time": now.isoformat(),
        "stocks_scanned": 0,
        "signals": [],
        "errors": []
    }

    try:

        log.info("GTI PRO V6 AI scanner starting")

        client = AngelClient()
        client.connect()

        universe = load_fno_universe()

        if not universe:
            raise RuntimeError("F&O stock universe is empty")

        report["stocks_scanned"] = len(universe)

        log.info(
            "Loaded %d stocks",
            len(universe)
        )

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
                        "Scanning %s | %s",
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

                        log.info(
                            "%s filtered: %s",
                            symbol,
                            filter_result["reasons"]
                        )

                        continue

                    result = generate_signal(
                        df=df,
                        symbol=symbol,
                        timeframe=timeframe,
                        capital=100000
                    )

                    if not result:
                        continue

                    result["filter_status"] = "PASSED"

                    # Futures premium reference.
                    # Actual live futures price and OI
                    # are not yet connected.
                    last_price = float(
                        df.iloc[-1]["close"]
                    )

                    result["futures_analysis"] = (
                        analyze_futures(
                            spot_price=last_price,
                            futures_price=last_price
                        )
                    )

                    signals.append(result)

                    if result.get("signal") == "NO TRADE":
                        continue

                    # Telegram text alert
                    try:
                        send_signal_alert(result)
                    except Exception:

                        log.exception(
                            "Telegram alert failed: %s",
                            symbol
                        )

                    # Generate and send chart
                    try:

                        chart_path = create_signal_chart(
                            df=df,
                            signal=result
                        )

                        if chart_path:

                            caption = (
                                f"GTI PRO V6 AI | {symbol}\n"
                                f"{result.get('signal')}\n"
                                f"Score: {result.get('score')}/100"
                            )

                            send_telegram_chart(
                                chart_path,
                                caption
                            )

                    except Exception:

                        log.exception(
                            "Chart processing failed: %s",
                            symbol
                        )

                except Exception as error:

                    log.exception(
                        "Error scanning %s",
                        symbol
                    )

                    errors.append({
                        "symbol": symbol,
                        "timeframe": timeframe,
                        "error": str(error)
                    })

        signals.sort(
            key=lambda item: item.get("score", 0),
            reverse=True
        )

        report["signals"] = signals
        report["errors"] = errors

        # Save complete scan report
        try:

            save_scan_report(report)

        except Exception:

            log.exception("Report saving failed")

        # Send final summary
        try:

            send_scan_summary(report)

        except Exception:

            log.exception("Telegram summary failed")

        log.info(
            "Scan completed. Signals: %d | Errors: %d",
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
            log.exception("Failure report could not be saved")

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
        "Stocks scanned:",
        result["stocks_scanned"]
    )

    print(
        "Total signals:",
        len(result["signals"])
    )

    print(
        "Total errors:",
        len(result["errors"])
    )


import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from angel_client import AngelClient
from symbol_universe import load_fno_universe
from market_data import get_market_data
from signal_engine import generate_signal

from config import TIMEFRAMES, SCAN_INTERVAL


log = logging.getLogger("GTI_PRO_V6")

IST = ZoneInfo("Asia/Kolkata")


def run_scan():

    client = AngelClient()
    signals = []
    errors = []

    try:
        log.info("GTI PRO V6 AI scanner starting")

        # 1. Connect to Angel One
        client.connect()

        # 2. Load F&O stock universe
        universe = load_fno_universe()

        if not universe:
            raise RuntimeError(
                "F&O stock universe is empty"
            )

        log.info(
            "Loaded %d stocks for scanning",
            len(universe)
        )

        # 3. Prepare candle date range
        now = datetime.now(IST)

        to_date = now.strftime(
            "%Y-%m-%d %H:%M"
        )

        from_date = (
            now - timedelta(days=5)
        ).strftime("%Y-%m-%d %H:%M")

        # 4. Scan each stock and timeframe
        for instrument in universe:

            symbol = instrument["symbol"]
            token = instrument["token"]
            exchange = instrument["exchange"]

            for timeframe in TIMEFRAMES:

                try:
                    log.info(
                        "Scanning %s on %s",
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

                    if df.empty or len(df) < 60:
                        log.warning(
                            "Insufficient candles for %s",
                            symbol
                        )
                        continue

                    result = generate_signal(
                        df=df,
                        symbol=symbol,
                        timeframe=timeframe,
                        capital=100000
                    )

                    if result:
                        signals.append(result)

                except Exception as error:
                    log.exception(
                        "Error scanning %s",
                        symbol
                    )

                    errors.append({
                        "symbol": symbol,
                        "error": str(error)
                    })

        # 5. Sort signals by score
        signals.sort(
            key=lambda item: item.get("score", 0),
            reverse=True
        )

        log.info(
            "Scan completed. Total results: %d",
            len(signals)
        )

        return {
            "scan_time": now.isoformat(),
            "stocks_scanned": len(universe),
            "signals": signals,
            "errors": errors
        }

    except Exception:
        log.exception("Scanner failed")

        return {
            "scan_time": datetime.now(IST).isoformat(),
            "stocks_scanned": 0,
            "signals": [],
            "errors": errors + [
                {"error": "Scanner initialization failed"}
            ]
        }

    finally:
        client.disconnect()


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    report = run_scan()

    print("\n========== GTI PRO V6 AI ==========")

    for signal in report["signals"]:
        print(signal)

    print("\n========== SCAN SUMMARY ==========")
    print("Stocks scanned:", report["stocks_scanned"])
    print("Signals generated:", len(report["signals"]))
    print("Errors:", len(report["errors"]))

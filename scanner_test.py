
import pandas as pd
import numpy as np

import scanner


class FakeAngelClient:

    def __init__(self):
        self.connected = False
        self.disconnected = False

    def connect(self):
        self.connected = True
        return True

    def disconnect(self):
        self.disconnected = True


def fake_universe():

    return [
        {
            "name": "TESTONE",
            "symbol": "TESTONE-EQ",
            "token": "1001",
            "exchange": "NSE"
        },
        {
            "name": "TESTTWO",
            "symbol": "TESTTWO-EQ",
            "token": "1002",
            "exchange": "NSE"
        }
    ]


def fake_market_data(
    angel_client,
    exchange,
    symbol_token,
    interval,
    from_date,
    to_date
):

    np.random.seed(int(symbol_token))

    count = 100
    close = 1000 + np.cumsum(
        np.random.normal(0.5, 2, count)
    )

    return pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01",
            periods=count,
            freq="5min"
        ),
        "open": close - 1,
        "high": close + 2,
        "low": close - 2,
        "close": close,
        "volume": np.random.randint(
            5000, 15000, count
        )
    })


def fake_signal(
    df,
    symbol,
    timeframe,
    capital=100000
):

    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "signal": "STRONG BUY",
        "direction": "BUY",
        "score": 85,
        "entry": float(df.iloc[-1]["close"]),
        "stop_loss": 990,
        "target_1": 1010,
        "target_2": 1020,
        "target_3": 1030
    }


def run_test():

    print("\n===== SCANNER TEST =====")

    fake_client = FakeAngelClient()

    # Replace live API dependencies
    scanner.AngelClient = lambda: fake_client
    scanner.load_fno_universe = fake_universe
    scanner.get_market_data = fake_market_data
    scanner.generate_signal = fake_signal

    # Run scanner with simulated data
    report = scanner.run_scan()

    # Validate connection
    assert fake_client.connected
    assert fake_client.disconnected

    print("PASS: Fake Angel One connection")

    # Validate stock universe
    assert report["stocks_scanned"] == 2

    print("PASS: Stock universe loading")

    # Validate timeframe scanning
    expected = 2 * len(scanner.TIMEFRAMES)

    assert len(report["signals"]) == expected

    print("PASS: Multi-timeframe scanning")

    # Validate signal collection
    assert all(
        signal["signal"] == "STRONG BUY"
        for signal in report["signals"]
    )

    print("PASS: Signal collection")

    # Validate sorting
    scores = [
        signal["score"]
        for signal in report["signals"]
    ]

    assert scores == sorted(scores, reverse=True)

    print("PASS: Signal sorting")

    # Validate errors
    assert isinstance(report["errors"], list)

    print("PASS: Error reporting")

    print("\nALL SCANNER TESTS PASSED")


if __name__ == "__main__":
    run_test()

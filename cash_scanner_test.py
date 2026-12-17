
import numpy as np
import pandas as pd

from cash_scanner import (
    calculate_cash_indicators,
    analyze_cash_stock
)


def create_test_data(direction="bullish", count=120):

    np.random.seed(42)

    close = []
    price = 100.0

    for i in range(count):

        if direction == "bullish":
            price += 0.15 + np.random.uniform(0, 0.25)

        elif direction == "bearish":
            price -= 0.15 + np.random.uniform(0, 0.25)

        else:
            price += np.random.uniform(-0.15, 0.15)

        close.append(price)

    df = pd.DataFrame({
        "open": close,
        "high": [x + 0.5 for x in close],
        "low": [x - 0.5 for x in close],
        "close": close,
        "volume": [100000] * count
    })

    # Add a high-volume breakout candle for bullish test
    if direction == "bullish":
        df.loc[count - 1, "close"] += 3
        df.loc[count - 1, "high"] += 3
        df.loc[count - 1, "volume"] = 300000

    return df


def test_indicators():

    df = create_test_data()

    result = calculate_cash_indicators(df)

    required = [
        "ema20", "ema50", "rsi",
        "atr", "resistance", "support",
        "volume_ratio"
    ]

    for column in required:
        assert column in result.columns, (
            f"Missing indicator: {column}"
        )

    assert len(result) == 120

    print("Indicator test: PASSED")


def test_signal_structure():

    df = create_test_data("bullish")

    result = analyze_cash_stock(
        df,
        "TEST-EQ",
        "FIVE_MINUTE"
    )

    if result is not None:

        required = [
            "symbol", "timeframe", "market",
            "signal", "direction", "score",
            "entry", "stop_loss",
            "target_1", "target_2",
            "atr", "paper_trading"
        ]

        for key in required:
            assert key in result, (
                f"Missing signal field: {key}"
            )

        assert result["stop_loss"] > 0
        assert result["target_1"] > 0
        assert result["target_2"] > 0

        if result["direction"] == "BUY":
            assert result["stop_loss"] < result["entry"]
            assert result["target_1"] > result["entry"]
            assert result["target_2"] > result["target_1"]

        elif result["direction"] == "SELL":
            assert result["stop_loss"] > result["entry"]
            assert result["target_1"] < result["entry"]
            assert result["target_2"] < result["target_1"]

        print("Signal structure test: PASSED")

    else:
        print("No signal generated in test data")


def test_bearish_analysis():

    df = create_test_data("bearish")

    result = analyze_cash_stock(
        df,
        "TEST-BEAR-EQ",
        "FIFTEEN_MINUTE"
    )

    print("Bearish analysis executed")


def test_sideways_analysis():

    df = create_test_data("sideways")

    result = analyze_cash_stock(
        df,
        "TEST-SIDE-EQ",
        "ONE_HOUR"
    )

    print("Sideways analysis executed")


if __name__ == "__main__":

    print("Starting Improved Cash Scanner Tests")

    test_indicators()
    test_signal_structure()
    test_bearish_analysis()
    test_sideways_analysis()

    print("ALL IMPROVED CASH SCANNER TESTS COMPLETED")

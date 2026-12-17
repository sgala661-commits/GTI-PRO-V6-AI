
import numpy as np
import pandas as pd

from cash_scanner import (
    calculate_cash_indicators,
    analyze_cash_stock
)


def create_test_data(direction="bullish"):

    np.random.seed(42)

    count = 100

    if direction == "bullish":
        prices = np.linspace(100, 125, count)

    elif direction == "bearish":
        prices = np.linspace(125, 100, count)

    else:
        prices = np.full(count, 110.0)

    df = pd.DataFrame({
        "open": prices - 0.2,
        "high": prices + 0.5,
        "low": prices - 0.5,
        "close": prices,
        "volume": np.full(count, 10000)
    })

    return df


def run_tests():

    print("Starting Cash Scanner Tests")

    bullish_df = create_test_data("bullish")

    result = calculate_cash_indicators(bullish_df)

    assert "ema20" in result.columns
    assert "ema50" in result.columns
    assert "rsi" in result.columns
    assert "resistance" in result.columns
    assert "support" in result.columns

    print("Indicator test: PASSED")

    bearish_df = create_test_data("bearish")

    bearish_result = analyze_cash_stock(
        bearish_df,
        "TEST-BEARISH",
        "FIVE_MINUTE"
    )

    print("Bearish analysis executed")

    sideways_df = create_test_data("sideways")

    sideways_result = analyze_cash_stock(
        sideways_df,
        "TEST-SIDEWAYS",
        "FIFTEEN_MINUTE"
    )

    print("Sideways analysis executed")

    assert isinstance(
        bearish_result, (dict, type(None))
    )

    assert isinstance(
        sideways_result, (dict, type(None))
    )

    print("Output structure test: PASSED")

    print("ALL CASH SCANNER TESTS COMPLETED")


if __name__ == "__main__":
    run_tests()

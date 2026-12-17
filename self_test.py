
import pandas as pd

from futures_engine import analyze_futures
from market_filters import (
    validate_market_data,
    apply_market_filters
)


def test_futures_engine():

    result = analyze_futures(
        spot_price=1000,
        futures_price=1005,
        current_oi=120000,
        previous_oi=100000,
        current_price=1010,
        previous_price=1000,
        current_volume=20000,
        average_volume=10000
    )

    assert result["interpretation"] == "LONG BUILDUP"
    assert result["volume_confirmation"] == "HIGH"

    print("PASS: Futures Engine")


def test_market_filters():

    data = pd.DataFrame({
        "open": [100] * 60,
        "high": [102] * 60,
        "low": [99] * 60,
        "close": [101] * 60,
        "volume": [10000] * 60,
        "RSI_14": [55] * 60,
        "ATR_14": [1.5] * 60,
        "VOLUME_RATIO": [1.2] * 60
    })

    valid, message = validate_market_data(data)

    assert valid, message

    result = apply_market_filters(data)

    assert result["valid"]

    print("PASS: Market Filters")


if __name__ == "__main__":

    test_futures_engine()
    test_market_filters()

    print("GTI PRO V6 AI BASIC TESTS PASSED")

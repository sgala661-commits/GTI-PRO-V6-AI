
import pandas as pd

import cash_market_data


def fake_market_data(
    angel_client,
    exchange,
    symbol_token,
    interval,
    from_date,
    to_date
):
    return pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-12-17 09:15",
            periods=60,
            freq="5min"
        ),
        "open": [100.0] * 60,
        "high": [102.0] * 60,
        "low": [99.0] * 60,
        "close": [101.0] * 60,
        "volume": [10000] * 60
    })


def run_tests():

    print("Starting Cash Market Data Tests")

    # Replace real API call with safe test data
    cash_market_data.get_market_data = fake_market_data

    timeframes = [
        "FIVE_MINUTE",
        "FIFTEEN_MINUTE",
        "ONE_HOUR",
        "ONE_DAY"
    ]

    for timeframe in timeframes:

        df = cash_market_data.get_cash_market_data(
            angel_client=None,
            symbol_token="12345",
            interval=timeframe
        )

        assert not df.empty
        assert len(df) == 60
        assert "close" in df.columns
        assert "volume" in df.columns

        print(timeframe, "PASSED")

    # Invalid timeframe should return empty DataFrame
    invalid = cash_market_data.get_cash_market_data(
        angel_client=None,
        symbol_token="12345",
        interval="INVALID"
    )

    assert invalid.empty

    print("Invalid timeframe test: PASSED")
    print("ALL CASH MARKET DATA TESTS COMPLETED")


if __name__ == "__main__":
    run_tests()

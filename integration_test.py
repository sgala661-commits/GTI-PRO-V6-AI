
import numpy as np
import pandas as pd

from technical_indicators import calculate_indicators
from market_structure import detect_market_structure
from confluence_engine import calculate_confluence
from risk_manager import calculate_trade_levels
from signal_engine import generate_signal


def create_test_data():

    np.random.seed(42)

    count = 100
    prices = []

    price = 1000

    for i in range(count):
        price += 0.8 + np.random.normal(0, 2)
        prices.append(price)

    close = np.array(prices)

    data = pd.DataFrame({
        "open": close - 0.5,
        "high": close + 2,
        "low": close - 2,
        "close": close,
        "volume": np.random.randint(5000, 15000, count)
    })

    return data


def run_tests():

    print("\n===== GTI PRO V6 AI INTEGRATION TEST =====")

    df = create_test_data()

    # 1. Technical Indicators
    indicators = calculate_indicators(df)

    assert len(indicators) == 100
    assert "EMA_9" in indicators.columns
    assert "RSI_14" in indicators.columns
    assert "ATR_14" in indicators.columns
    assert "VWAP" in indicators.columns

    print("PASS: Technical Indicators")

    # 2. Market Structure
    structure = detect_market_structure(indicators)

    assert "trend" in structure
    assert "bos" in structure
    assert "choch" in structure

    print("PASS: Market Structure")

    # 3. Confluence Engine
    confluence = calculate_confluence(
        indicators,
        structure
    )

    assert 0 <= confluence["score"] <= 100
    assert confluence["signal"] in [
        "NO TRADE",
        "STRONG BUY",
        "STRONG SELL",
        "MODERATE BUY",
        "MODERATE SELL"
    ]

    print("PASS: Confluence Engine")

    # 4. Risk Manager BUY
    buy_levels = calculate_trade_levels(
        entry=1000,
        direction="BUY",
        atr=10,
        capital=100000
    )

    assert buy_levels["valid"]
    assert buy_levels["stop_loss"] < 1000
    assert buy_levels["target_2"] > 1000

    print("PASS: BUY Risk Management")

    # 5. Risk Manager SELL
    sell_levels = calculate_trade_levels(
        entry=1000,
        direction="SELL",
        atr=10,
        capital=100000
    )

    assert sell_levels["valid"]
    assert sell_levels["stop_loss"] > 1000
    assert sell_levels["target_2"] < 1000

    print("PASS: SELL Risk Management")

    # 6. Complete Signal Engine
    signal = generate_signal(
        df=df,
        symbol="TEST",
        timeframe="FIVE_MINUTE",
        capital=100000
    )

    assert signal is not None
    assert signal["symbol"] == "TEST"
    assert signal["timeframe"] == "FIVE_MINUTE"
    assert "signal" in signal

    print("PASS: Signal Engine Integration")

    print("\nALL INTEGRATION TESTS PASSED")


if __name__ == "__main__":
    run_tests()

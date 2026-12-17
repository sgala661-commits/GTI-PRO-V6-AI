
import streamlit as st
import pandas as pd
import json
import os

from datetime import datetime

st.set_page_config(
    page_title="GTI PRO V6 AI",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 GTI PRO V6 AI")
st.caption("Institutional Trading Intelligence Dashboard")

st.sidebar.title("GTI PRO V6 AI")
page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Trading Signals",
        "Options Analysis",
        "Signal History",
        "AI Assistant"
    ]
)

REPORT_FILE = "latest_report.json"
HISTORY_FILE = "signal_history.json"


def load_json(path, default):
    if not os.path.exists(path):
        return default

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default


report = load_json(REPORT_FILE, {})
signals = report.get("signals", [])


if page == "Dashboard":

    st.subheader("Market Scanner Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Stocks Scanned",
        report.get("stocks_scanned", 0)
    )

    col2.metric(
        "Total Signals",
        len(signals)
    )

    strong_count = sum(
        1 for s in signals
        if str(s.get("signal", "")).startswith("STRONG")
    )

    col3.metric(
        "Strong Signals",
        strong_count
    )

    st.divider()

    st.subheader("Latest Trading Signals")

    if signals:
        st.dataframe(
            pd.DataFrame(signals),
            use_container_width=True
        )
    else:
        st.info(
            "No scan results available. Run the scanner first."
        )

    st.caption(
        "Last scan: " + str(report.get("scan_time", "Not available"))
    )


elif page == "Trading Signals":

    st.subheader("BUY / SELL Signal Board")

    if signals:

        filtered = [
            s for s in signals
            if s.get("signal") != "NO TRADE"
        ]

        if filtered:
            st.dataframe(
                pd.DataFrame(filtered),
                use_container_width=True
            )
        else:
            st.info("No active BUY or SELL signals.")

    else:
        st.info("No trading signals available.")


elif page == "Options Analysis":

    st.subheader("CALL / PUT Analysis")

    st.warning(
        "Options analysis is currently a research module. "
        "Live option-chain, Greeks, expiry and margin validation "
        "are not yet connected."
    )

    st.info(
        "CE Buy, PE Buy, hedged selling and naked selling "
        "will appear here after live options integration."
    )


elif page == "Signal History":

    st.subheader("Previous Trading Signals")

    history = load_json(HISTORY_FILE, [])

    if history:
        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True
        )
    else:
        st.info("Signal history is not available yet.")


elif page == "AI Assistant":

    st.subheader("GTI PRO AI Assistant")

    st.info(
        "AI Assistant integration will be connected in a later step."
    )

    question = st.text_input(
        "Ask about your scanner signals"
    )

    if st.button("Submit Question"):

        if question.strip():
            st.warning(
                "AI chat backend is not connected yet. "
                "The assistant will be enabled in a later step."
            )

st.divider()

st.caption(
    "GTI PRO V6 AI | Paper Trading Mode | "
    "Signals are informational and not guaranteed."
)

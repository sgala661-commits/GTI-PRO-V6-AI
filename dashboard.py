
import streamlit as st
import pandas as pd
import json
import os
import logging

from ai_assistant import answer_scanner_question

logging.basicConfig(level=logging.INFO)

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

if not isinstance(report, dict):
    report = {}

signals = report.get("signals", [])

if not isinstance(signals, list):
    signals = []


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
        "Last scan: "
        + str(report.get("scan_time", "Not available"))
    )


elif page == "Trading Signals":

    st.subheader("BUY / SELL Signal Board")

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

    st.subheader("🤖 GTI PRO V6 Gemini AI Assistant")

    st.caption(
        "Ask questions about the latest scanner report."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask about BUY, SELL, score, risk or targets..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Gemini AI is analyzing scanner data..."):

                answer = answer_scanner_question(
                    question=question,
                    report=report
                )

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })


st.divider()

st.caption(
    "GTI PRO V6 AI | Paper Trading Mode | "
    "Signals are informational and not guaranteed."
)

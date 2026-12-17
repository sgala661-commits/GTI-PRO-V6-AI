
import json
import logging
import os
from datetime import datetime, timezone

log = logging.getLogger("GTI_PRO_V6")

LATEST_REPORT = "latest_report.json"
SIGNAL_HISTORY = "signal_history.json"


def save_json(data, file_path):

    temporary_path = file_path + ".tmp"

    try:
        with open(
            temporary_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        os.replace(
            temporary_path,
            file_path
        )

        return True

    except (OSError, TypeError, ValueError):
        log.exception(
            "Unable to save report: %s",
            file_path
        )

        if os.path.exists(temporary_path):
            os.remove(temporary_path)

        return False


def load_json(file_path, default=None):

    if default is None:
        default = []

    if not os.path.exists(file_path):
        return default

    try:
        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (OSError, json.JSONDecodeError):
        log.exception(
            "Unable to read report: %s",
            file_path
        )

        return default


def save_scan_report(report):

    report = dict(report)

    report["saved_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    latest_saved = save_json(
        report,
        LATEST_REPORT
    )

    history = load_json(
        SIGNAL_HISTORY,
        []
    )

    if not isinstance(history, list):
        history = []

    for signal in report.get("signals", []):

        if signal.get("signal") == "NO TRADE":
            continue

        history.append({
            "scan_time": report.get("scan_time"),
            "symbol": signal.get("symbol"),
            "timeframe": signal.get("timeframe"),
            "signal": signal.get("signal"),
            "score": signal.get("score"),
            "entry": signal.get("entry"),
            "stop_loss": signal.get("stop_loss"),
            "target_1": signal.get("target_1"),
            "target_2": signal.get("target_2")
        })

    # Keep recent 1000 records
    history = history[-1000:]

    history_saved = save_json(
        history,
        SIGNAL_HISTORY
    )

    return latest_saved and history_saved

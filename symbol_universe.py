
import logging
import re
import requests
import pandas as pd

from config import MAX_STOCKS

log = logging.getLogger("GTI_PRO_V6")

MASTER_URL = (
    "https://margincalculator.angelone.in/"
    "OpenAPI_File/files/OpenAPIScripMaster.json"
)


def load_fno_universe():

    try:
        response = requests.get(
            MASTER_URL,
            timeout=45
        )
        response.raise_for_status()

        instruments = response.json()

        if not isinstance(instruments, list):
            raise ValueError("Invalid instrument master response")

        df = pd.DataFrame(instruments)

        required = {
            "token",
            "symbol",
            "name",
            "instrumenttype",
            "exch_seg"
        }

        if not required.issubset(df.columns):
            raise ValueError("Instrument master missing required fields")

        for column in required:
            df[column] = (
                df[column]
                .fillna("")
                .astype(str)
                .str.strip()
            )

        # Actual NSE stock futures only
        futures = df[
            (df["exch_seg"] == "NFO") &
            (df["instrumenttype"] == "FUTSTK")
        ].copy()

        futures = futures[
            futures["name"].str.fullmatch(
                r"[A-Z0-9&.-]+",
                na=False
            )
        ]

        futures = futures[
            ~futures["name"].str.contains(
                "TEST",
                case=False,
                na=False
            )
        ]

        fno_names = set(futures["name"].str.upper())

        if not fno_names:
            raise ValueError("No valid F&O stock names found")

        # Actual NSE equity instruments
        equities = df[
            (df["exch_seg"] == "NSE") &
            (df["symbol"].str.endswith("-EQ"))
        ].copy()

        equities = equities[
            equities["name"].str.upper().isin(fno_names)
        ]

        # Reject test and invalid instruments
        equities = equities[
            ~equities["symbol"].str.contains(
                "TEST",
                case=False,
                na=False
            )
        ]

        equities = equities[
            equities["token"].str.fullmatch(r"\d+", na=False)
        ]

        equities = equities[
            equities["name"].str.fullmatch(
                r"[A-Z0-9&.-]+",
                na=False
            )
        ]

        equities = equities.drop_duplicates(
            subset=["name"]
        )

        equities = equities.sort_values("name")

        limit = max(1, int(MAX_STOCKS))
        selected = equities.head(limit)

        universe = []

        for _, row in selected.iterrows():

            universe.append({
                "name": row["name"],
                "symbol": row["symbol"],
                "token": row["token"],
                "exchange": "NSE"
            })

        if not universe:
            raise ValueError(
                "No valid NSE F&O equity instruments found"
            )

        log.info(
            "Loaded %d valid F&O equity symbols",
            len(universe)
        )

        for item in universe:
            log.info(
                "Selected stock: %s | Token: %s",
                item["symbol"],
                item["token"]
            )

        return universe

    except Exception:
        log.exception("Unable to load F&O symbol universe")
        return []


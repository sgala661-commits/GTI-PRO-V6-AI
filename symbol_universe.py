
import logging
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
            raise ValueError(
                "Invalid Angel One instrument master response"
            )

        df = pd.DataFrame(instruments)

        required = {
            "token",
            "symbol",
            "name",
            "instrumenttype",
            "exch_seg"
        }

        if not required.issubset(df.columns):
            raise ValueError(
                "Instrument master is missing required fields"
            )

        # Identify F&O stock names
        futures = df[
            (df["exch_seg"] == "NFO") &
            (df["instrumenttype"] == "FUTSTK")
        ].copy()

        fno_names = set(
            futures["name"].dropna().astype(str)
        )

        # Find matching NSE equity instruments
        equities = df[
            (df["exch_seg"] == "NSE") &
            (df["symbol"].astype(str).str.endswith("-EQ"))
        ].copy()

        equities = equities[
            equities["name"].astype(str).isin(fno_names)
        ]

        equities = equities.drop_duplicates(
            subset=["name"]
        )

        equities = equities.sort_values(
            "name"
        )

        # Initial testing limit
        limit = max(1, int(MAX_STOCKS))

        selected = equities.head(limit)

        universe = []

        for _, row in selected.iterrows():

            universe.append({
                "name": str(row["name"]),
                "symbol": str(row["symbol"]),
                "token": str(row["token"]),
                "exchange": "NSE"
            })

        log.info(
            "Loaded %d F&O equity symbols",
            len(universe)
        )

        return universe

    except Exception:
        log.exception(
            "Unable to load F&O symbol universe"
        )
        return []

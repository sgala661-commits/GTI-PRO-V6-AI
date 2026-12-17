
import logging
import re
import requests
import pandas as pd

log = logging.getLogger("GTI_PRO_V6")

MASTER_URL = (
    "https://margincalculator.angelone.in/"
    "OpenAPI_File/files/OpenAPIScripMaster.json"
)


def load_cash_universe():

    try:
        response = requests.get(
            MASTER_URL,
            timeout=45
        )
        response.raise_for_status()

        instruments = response.json()

        if not isinstance(instruments, list):
            raise ValueError(
                "Invalid Angel One instrument master"
            )

        df = pd.DataFrame(instruments)

        required = {
            "token",
            "symbol",
            "name",
            "exch_seg",
            "instrumenttype"
        }

        if not required.issubset(df.columns):
            raise ValueError(
                "Instrument master missing required fields"
            )

        for column in required:
            df[column] = (
                df[column]
                .fillna("")
                .astype(str)
                .str.strip()
            )

        # NSE cash equity instruments
        equities = df[
            (df["exch_seg"] == "NSE") &
            (df["symbol"].str.endswith("-EQ")) &
            (df["instrumenttype"] == "EQ")
        ].copy()

        # Reject test and invalid symbols
        equities = equities[
            equities["token"].str.fullmatch(
                r"\d+",
                na=False
            )
        ]

        equities = equities[
            equities["symbol"].str.fullmatch(
                r"[A-Z0-9&.-]+-EQ",
                na=False
            )
        ]

        equities = equities[
            ~equities["symbol"].str.contains(
                "TEST",
                case=False,
                na=False
            )
        ]

        equities = equities.drop_duplicates(
            subset=["token"]
        )

        equities = equities.sort_values(
            "symbol"
        )

        universe = []

        for _, row in equities.iterrows():

            universe.append({
                "name": row["name"],
                "symbol": row["symbol"],
                "token": row["token"],
                "exchange": "NSE"
            })

        if not universe:
            raise ValueError(
                "No valid NSE cash equity stocks found"
            )

        log.info(
            "Loaded %d NSE cash equity stocks",
            len(universe)
        )

        return universe

    except Exception:

        log.exception(
            "Unable to load NSE cash universe"
        )

        return []

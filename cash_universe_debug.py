import requests
from collections import Counter

MASTER_URL = (
    "https://margincalculator.angelone.in/"
    "OpenAPI_File/files/OpenAPIScripMaster.json"
)

response = requests.get(MASTER_URL, timeout=45)
response.raise_for_status()

rows = response.json()

print("TOTAL ROWS:", len(rows))

if rows:
    print("AVAILABLE COLUMNS:", sorted(rows[0].keys()))

nse = [
    row for row in rows
    if str(row.get("exch_seg", "")).strip().upper() == "NSE"
]

print("NSE ROWS:", len(nse))

eq = [
    row for row in nse
    if str(row.get("symbol", "")).strip().upper().endswith("-EQ")
]

print("NSE -EQ ROWS:", len(eq))

types = Counter(
    str(row.get("instrumenttype", "<MISSING>")).strip()
    or "<EMPTY>"
    for row in eq
)

print("INSTRUMENT TYPE COUNTS:", dict(types))

for row in eq[:15]:
    print(
        "SAMPLE:",
        row.get("token"),
        row.get("symbol"),
        row.get("name"),
        row.get("exch_seg"),
        repr(row.get("instrumenttype"))
    )

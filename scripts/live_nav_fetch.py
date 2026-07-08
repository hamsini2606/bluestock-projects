import requests
import pandas as pd
from pathlib import Path
from datetime import datetime

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

BASE = Path(__file__).resolve().parent.parent

OUTPUT = BASE / "data" / "raw" / "live_nav.csv"

# -------------------------------------------------------
# Enter AMFI Scheme Code
# Example:
# SBI Bluechip Fund = 119551
# Change this code for any fund
# -------------------------------------------------------

AMFI_CODE = "119551"

URL = f"https://api.mfapi.in/mf/{AMFI_CODE}"

print("Fetching Live NAV...")

try:

    response = requests.get(URL, timeout=20)

    response.raise_for_status()

    data = response.json()

    latest = data["data"][0]

    df = pd.DataFrame({

        "amfi_code":[AMFI_CODE],

        "scheme_name":[data["meta"]["scheme_name"]],

        "date":[latest["date"]],

        "nav":[latest["nav"]],

        "download_time":[datetime.now()]

    })

    df.to_csv(OUTPUT,index=False)

    print("\nLatest NAV")

    print(df)

    print("\nSaved Successfully")

except Exception as e:

    print("\nUnable to fetch NAV")

    print(e)
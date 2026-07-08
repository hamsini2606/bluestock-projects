import pandas as pd
import numpy as np
from pathlib import Path

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

BASE = Path(__file__).resolve().parent.parent

DATA = BASE / "data" / "processed"

OUTPUT = DATA / "performance_metrics.csv"

# -------------------------------------------------------
# Load Data
# -------------------------------------------------------

fund = pd.read_csv(DATA / "fund_master_clean.csv")
nav = pd.read_csv(DATA / "nav_history_clean.csv")

# -------------------------------------------------------
# Data Preparation
# -------------------------------------------------------

nav["date"] = pd.to_datetime(nav["date"])

nav = nav.sort_values(["amfi_code", "date"])

# -------------------------------------------------------
# Daily Return
# -------------------------------------------------------

nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()

# -------------------------------------------------------
# CAGR
# -------------------------------------------------------

def calculate_cagr(group):

    start_nav = group.iloc[0]["nav"]
    end_nav = group.iloc[-1]["nav"]

    trading_days = len(group)

    if trading_days <= 1:
        return np.nan

    years = trading_days / 252

    return (end_nav / start_nav) ** (1 / years) - 1


cagr = nav.groupby("amfi_code").apply(calculate_cagr).reset_index()

cagr.columns = ["amfi_code", "cagr"]

# -------------------------------------------------------
# Annual Volatility
# -------------------------------------------------------

volatility = (

    nav.groupby("amfi_code")["daily_return"]

    .std()

    * np.sqrt(252)

).reset_index()

volatility.columns = ["amfi_code", "volatility"]

# -------------------------------------------------------
# Sharpe Ratio
# -------------------------------------------------------

metrics = cagr.merge(volatility, on="amfi_code")

RISK_FREE_RATE = 0.06

metrics["sharpe_ratio"] = (

    metrics["cagr"] - RISK_FREE_RATE

) / metrics["volatility"]

# -------------------------------------------------------
# Maximum Drawdown
# -------------------------------------------------------

def max_drawdown(group):

    rolling_max = group["nav"].cummax()

    drawdown = (

        group["nav"] - rolling_max

    ) / rolling_max

    return drawdown.min()


drawdown = (

    nav.groupby("amfi_code")

    .apply(max_drawdown)

    .reset_index()

)

drawdown.columns = ["amfi_code", "max_drawdown"]

metrics = metrics.merge(drawdown, on="amfi_code")

# -------------------------------------------------------
# Value at Risk (95%)
# -------------------------------------------------------

var95 = (

    nav.groupby("amfi_code")["daily_return"]

    .quantile(0.05)

    .reset_index()

)

var95.columns = ["amfi_code", "VaR_95"]

metrics = metrics.merge(var95, on="amfi_code")

# -------------------------------------------------------
# Merge Scheme Name
# -------------------------------------------------------

metrics = metrics.merge(

    fund[["amfi_code", "scheme_name"]],

    on="amfi_code",

    how="left"

)

# -------------------------------------------------------
# Rearrange Columns
# -------------------------------------------------------

metrics = metrics[

    [

        "amfi_code",

        "scheme_name",

        "cagr",

        "volatility",

        "sharpe_ratio",

        "max_drawdown",

        "VaR_95",

    ]

]

# -------------------------------------------------------
# Top 10 Funds
# -------------------------------------------------------

print("\nTop 10 Funds by Sharpe Ratio\n")

print(

    metrics.sort_values(

        "sharpe_ratio",

        ascending=False

    ).head(10)

)

# -------------------------------------------------------
# Save CSV
# -------------------------------------------------------

metrics.to_csv(OUTPUT, index=False)

print("\nPerformance metrics saved successfully.")

print("Location:", OUTPUT)
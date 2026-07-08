import pandas as pd
from pathlib import Path

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"

# -------------------------------------------------------
# Load Data
# -------------------------------------------------------

fund = pd.read_csv(DATA / "fund_master_clean.csv")
performance = pd.read_csv(DATA / "performance_clean.csv")

# Merge datasets
df = fund.merge(performance, on="amfi_code", how="inner")

# -------------------------------------------------------
# User Input
# -------------------------------------------------------

print("=" * 50)
print(" MUTUAL FUND RECOMMENDER SYSTEM ")
print("=" * 50)

print("\nRisk Levels:")
print("1. Low")
print("2. Moderate")
print("3. High")

choice = input("\nEnter your choice (1/2/3): ")

# -------------------------------------------------------
# Recommendation Logic
# -------------------------------------------------------

if choice == "1":
    filtered = df[
        df["risk_category"].str.contains("Low", case=False, na=False)
    ]

elif choice == "2":
    filtered = df[
        df["risk_category"].str.contains(
            "Moderate|Medium",
            case=False,
            na=False,
            regex=True
        )
    ]

elif choice == "3":
    filtered = df[
        df["risk_category"].str.contains("High", case=False, na=False)
    ]

else:
    print("Invalid Choice!")
    exit()

# -------------------------------------------------------
# Ranking
# -------------------------------------------------------

recommended = filtered.sort_values(
    by=[
        "morningstar_rating",
        "return_5yr_pct",
        "sharpe_ratio"
    ],
    ascending=[False, False, False]
)

recommended = recommended[
    [
        "scheme_name",
        "fund_house",
        "category",
        "risk_category",
        "return_5yr_pct",
        "expense_ratio_pct",
        "morningstar_rating",
        "sharpe_ratio"
    ]
].head(5)

# -------------------------------------------------------
# Output
# -------------------------------------------------------

print("\nTop 5 Recommended Mutual Funds\n")
print(recommended.to_string(index=False))

# -------------------------------------------------------
# Save Recommendations
# -------------------------------------------------------

recommended.to_csv(
    DATA / "recommended_funds.csv",
    index=False
)

print("\nRecommendations saved to:")
print(DATA / "recommended_funds.csv")
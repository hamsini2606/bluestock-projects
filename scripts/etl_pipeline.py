import pandas as pd
import sqlite3
import logging
from pathlib import Path

# ---------------------------------------------------
# Configure Logging
# ---------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ---------------------------------------------------
# Paths
# ---------------------------------------------------
BASE = Path(__file__).resolve().parent.parent

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
DATABASE = BASE / "data" / "db" / "bluestock_mf.db"

PROCESSED.mkdir(parents=True, exist_ok=True)
DATABASE.parent.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------
# Load CSV
# ---------------------------------------------------
def load_csv(filename):
    path = RAW / filename
    logging.info(f"Loading {filename}")
    return pd.read_csv(path)

# ---------------------------------------------------
# Clean Data
# ---------------------------------------------------
def clean_dataframe(df):
    df = df.copy()

    # Remove duplicate rows
    df.drop_duplicates(inplace=True)

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    return df

# ---------------------------------------------------
# Save Processed CSV
# ---------------------------------------------------
def save_processed(df, filename):
    output = PROCESSED / filename
    df.to_csv(output, index=False)
    logging.info(f"Saved {filename}")

# ---------------------------------------------------
# Save SQLite
# ---------------------------------------------------
def save_database(connection, df, table_name):
    df.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False
    )
    logging.info(f"Inserted {table_name}")

# ---------------------------------------------------
# Main ETL Pipeline
# ---------------------------------------------------
def main():

    files = {
        "01_fund_master.csv":"fund_master",
        "02_nav_history.csv":"nav_history",
        "03_aum_by_fund_house.csv":"aum_by_fund_house",
        "04_monthly_sip_inflows.csv":"monthly_sip_inflows",
        "05_category_inflows.csv":"category_inflows",
        "06_industry_folio_count.csv":"industry_folio_count",
        "07_scheme_performance.csv":"scheme_performance",
        "08_investor_transactions.csv":"investor_transactions",
        "09_portfolio_holdings.csv":"portfolio_holdings",
        "10_benchmark_indices.csv":"benchmark_indices"
    }

    conn = sqlite3.connect(DATABASE)

    for csv_file, table in files.items():

        try:

            df = load_csv(csv_file)

            df = clean_dataframe(df)

            save_processed(
                df,
                csv_file.replace(".csv", "_clean.csv")
            )

            save_database(
                conn,
                df,
                table
            )

        except Exception as e:

            logging.error(f"{csv_file} -> {e}")

    conn.close()

    logging.info("ETL Pipeline Completed Successfully!")

# ---------------------------------------------------
if __name__ == "__main__":
    main()
"""
scripts/insert_to_postgres.py
------------------------------
Run from the project root:
    python scripts/insert_to_postgres.py

Reads data/processed/reviews_with_sentiment_themes.csv and
inserts everything into a local PostgreSQL database.

Prerequisites:
  1. PostgreSQL running locally
  2. Database 'bank_reviews' created:
         CREATE DATABASE bank_reviews;
  3. Schema applied:
         psql -d bank_reviews -f sql/schema.sql
  4. .env file present with DB credentials
"""

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.database import get_connection, insert_banks, insert_reviews, run_verification

INPUT_PATH = "data/processed/reviews_with_sentiment_themes.csv"


def main():
    # --- Load processed data ---
    print(f"Loading data from: {INPUT_PATH}")
    if not os.path.exists(INPUT_PATH):
        print(f"ERROR: {INPUT_PATH} not found. Run analyze_sentiment_themes.py first.")
        return

    df = pd.read_csv(INPUT_PATH)
    print(f"Loaded {len(df)} rows.\n")

    # --- Connect ---
    print("Connecting to PostgreSQL ...")
    try:
        conn = get_connection()
        print("Connected successfully.\n")
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    # --- Insert banks ---
    bank_names  = df["bank"].unique().tolist()
    bank_id_map = insert_banks(conn, bank_names)

    # --- Insert reviews ---
    insert_reviews(conn, df, bank_id_map)

    # --- Verify ---
    run_verification(conn)

    conn.close()
    print("Connection closed.")


if __name__ == "__main__":
    main()

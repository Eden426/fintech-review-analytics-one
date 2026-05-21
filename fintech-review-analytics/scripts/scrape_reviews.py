"""
scripts/scrape_reviews.py
--------------------------
Run from the project root:
    python scripts/scrape_reviews.py

Scrapes Google Play reviews for three Ethiopian banks,
cleans the data, and saves to data/raw/bank_reviews_clean.csv.
"""

import sys
import os
import pandas as pd

# Make sure 'src/' is importable when running from project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.scraper import fetch_reviews
from src.preprocessing import clean_reviews

# ------------------------------------------------------------------
# Bank configuration — edit app IDs here if they ever change
# ------------------------------------------------------------------
BANKS = [
    {
        "name":   "Commercial Bank of Ethiopia",
        "app_id": "com.combanketh.mobilebanking",
    },
    {
        "name":   "Bank of Abyssinia",
        "app_id": "com.boa.boaMobileBanking",
    },
    {
        "name":   "Dashen Bank",
        "app_id": "com.dashen.dashensuperapp",
    },
]

TARGET_REVIEWS = 450   # try to collect this many per bank
OUTPUT_PATH    = "data/raw/bank_reviews_clean.csv"
# ------------------------------------------------------------------


def main():
    all_reviews = []

    for bank in BANKS:
        reviews = fetch_reviews(
            app_id=bank["app_id"],
            bank_name=bank["name"],
            target=TARGET_REVIEWS,
        )
        all_reviews.extend(reviews)

    if not all_reviews:
        print("No reviews collected. Check your internet connection and app IDs.")
        return

    # Combine into one DataFrame
    df_raw = pd.DataFrame(all_reviews)

    print("\n--- Cleaning ---")
    df_clean = clean_reviews(df_raw)

    # Save to CSV
    os.makedirs("data/raw", exist_ok=True)
    df_clean.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved cleaned data to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

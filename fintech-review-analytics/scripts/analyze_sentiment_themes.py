"""
scripts/analyze_sentiment_themes.py
-------------------------------------
Run from the project root:
    python scripts/analyze_sentiment_themes.py

Reads data/raw/bank_reviews_clean.csv,
adds sentiment scores/labels and rule-based themes,
then saves to data/processed/reviews_with_sentiment_themes.csv.
"""

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.sentiment_analysis import add_sentiment
from src.theme_extraction   import add_themes, get_tfidf_keywords

INPUT_PATH  = "data/raw/bank_reviews_clean.csv"
OUTPUT_PATH = "data/processed/reviews_with_sentiment_themes.csv"


def main():
    # --- Load ---
    print(f"Loading data from: {INPUT_PATH}")
    if not os.path.exists(INPUT_PATH):
        print(f"ERROR: {INPUT_PATH} not found. Run scrape_reviews.py first.")
        return

    df = pd.read_csv(INPUT_PATH)
    print(f"Loaded {len(df)} reviews.\n")

    # --- Sentiment ---
    df = add_sentiment(df)

    # --- Themes ---
    df = add_themes(df)

    # --- TF-IDF keywords (printed only, not stored in CSV) ---
    print()
    get_tfidf_keywords(df, top_n=10)

    # --- Save ---
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved results to: {OUTPUT_PATH}")

    # --- Quick summary ---
    print("\n--- Sentiment distribution ---")
    print(df.groupby(["bank", "sentiment_label"]).size().unstack(fill_value=0).to_string())

    print("\n--- Theme distribution ---")
    print(df["identified_theme"].value_counts().to_string())


if __name__ == "__main__":
    main()

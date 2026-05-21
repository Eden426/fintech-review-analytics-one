"""
src/preprocessing.py
--------------------
Cleans raw review data:
  - Removes duplicate reviews
  - Drops rows with missing review text or rating
  - Normalises the date column to YYYY-MM-DD strings
"""

import pandas as pd


def clean_reviews(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean a raw reviews DataFrame.

    Parameters
    ----------
    df : Raw DataFrame with columns [review, rating, date, bank, source]

    Returns
    -------
    Cleaned DataFrame with the same columns plus a normalised date.
    """
    rows_before = len(df)
    print(f"Rows before cleaning : {rows_before}")

    # --- 1. Drop rows missing review text or rating ---
    df = df.dropna(subset=["review", "rating"])

    # --- 2. Remove exact duplicate reviews ---
    df = df.drop_duplicates(subset=["review"])

    # --- 3. Normalise date to YYYY-MM-DD string ---
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")

    # --- 4. Reset index so row numbers are clean ---
    df = df.reset_index(drop=True)

    rows_after   = len(df)
    rows_removed = rows_before - rows_after

    print(f"Rows after cleaning  : {rows_after}")
    print(f"Rows removed         : {rows_removed}")
    print()
    print("Review count per bank:")
    print(df["bank"].value_counts().to_string())

    return df

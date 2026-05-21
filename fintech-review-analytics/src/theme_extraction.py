"""
src/theme_extraction.py
------------------------
Two responsibilities:
  1. TF-IDF keyword extraction  — surfaces top terms per bank
  2. Rule-based theme assignment — maps each review to a named theme
"""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


# ------------------------------------------------------------------
# Theme keyword rules
# Add or change keywords here without touching the rest of the code.
# ------------------------------------------------------------------
THEME_RULES = {
    "Account Access Issues":    ["login", "password", "otp", "pin", "authentication", "account"],
    "Transaction Performance":  ["transfer", "transaction", "payment", "slow", "loading", "failed"],
    "App Reliability":          ["crash", "error", "bug", "update", "not working", "open"],
    "User Experience":          ["easy", "simple", "interface", "design", "ui", "fast"],
    "Customer Support":         ["support", "service", "help", "response", "branch"],
    "Feature Requests":         ["fingerprint", "budget", "notification", "feature", "improve"],
}


def assign_theme(text: str) -> str:
    """
    Return the first matching theme whose keywords appear in the review text.
    Falls back to 'Other' if no keywords match.
    """
    if not isinstance(text, str):
        return "Other"
    text_lower = text.lower()
    for theme, keywords in THEME_RULES.items():
        if any(kw in text_lower for kw in keywords):
            return theme
    return "Other"


def add_themes(df: pd.DataFrame) -> pd.DataFrame:
    """Add an identified_theme column based on rule matching."""
    print("Assigning themes ...")
    df["identified_theme"] = df["review"].apply(assign_theme)
    print("Theme assignment complete.")
    return df


def get_tfidf_keywords(df: pd.DataFrame, top_n: int = 10) -> dict:
    """
    Compute TF-IDF keywords for each bank separately.

    Parameters
    ----------
    df    : DataFrame with 'bank' and 'review' columns
    top_n : How many top keywords to return per bank

    Returns
    -------
    dict  : {bank_name: [keyword1, keyword2, ...]}
    """
    print("Computing TF-IDF keywords per bank ...")
    keywords_per_bank = {}

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=50,
        ngram_range=(1, 2),
    )

    for bank in df["bank"].unique():
        bank_reviews = df.loc[df["bank"] == bank, "review"].dropna().tolist()

        if len(bank_reviews) < 5:
            print(f"  Skipping {bank} — not enough reviews.")
            continue

        tfidf_matrix = vectorizer.fit_transform(bank_reviews)
        feature_names = vectorizer.get_feature_names_out()

        # Mean TF-IDF score across all reviews for this bank
        mean_scores = tfidf_matrix.mean(axis=0).A1
        top_indices = mean_scores.argsort()[::-1][:top_n]
        top_keywords = [feature_names[i] for i in top_indices]

        keywords_per_bank[bank] = top_keywords
        print(f"  {bank}: {top_keywords}")

    return keywords_per_bank

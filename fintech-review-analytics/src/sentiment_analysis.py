"""
src/sentiment_analysis.py
--------------------------
Adds sentiment_score and sentiment_label columns to a reviews DataFrame
using TextBlob polarity scores.

Label rules
-----------
  positive : score >  0.05
  negative : score < -0.05
  neutral  : otherwise
"""

import pandas as pd
from textblob import TextBlob


def get_sentiment(text: str) -> float:
    """Return TextBlob polarity score for a single string (-1 to +1)."""
    if not isinstance(text, str) or text.strip() == "":
        return 0.0
    return TextBlob(text).sentiment.polarity


def label_sentiment(score: float) -> str:
    """Convert a polarity score to a human-readable label."""
    if score > 0.05:
        return "positive"
    elif score < -0.05:
        return "negative"
    else:
        return "neutral"


def add_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add sentiment_score and sentiment_label columns to the DataFrame.

    Parameters
    ----------
    df : DataFrame that contains a 'review' column

    Returns
    -------
    DataFrame with two new columns appended
    """
    print("Running sentiment analysis ...")
    df["sentiment_score"] = df["review"].apply(get_sentiment)
    df["sentiment_label"] = df["sentiment_score"].apply(label_sentiment)
    print("Sentiment analysis complete.")
    return df

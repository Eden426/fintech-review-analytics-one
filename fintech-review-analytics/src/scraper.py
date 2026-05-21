"""
src/scraper.py
--------------
Fetches Google Play reviews for a given app ID using google-play-scraper.
Returns a list of dictionaries ready for conversion to a DataFrame.
"""

from google_play_scraper import reviews, Sort
import time


def fetch_reviews(app_id: str, bank_name: str, target: int = 450) -> list[dict]:
    """
    Fetch up to `target` reviews for a single app from Google Play.

    Parameters
    ----------
    app_id    : Google Play package name, e.g. 'com.combanketh.mobilebanking'
    bank_name : Human-readable bank name stored in the 'bank' column
    target    : How many reviews to try to collect (default 450)

    Returns
    -------
    A list of dicts with keys: review, rating, date, bank, source
    """
    collected = []
    continuation_token = None
    batch_size = 200  # max per API call

    print(f"  Fetching reviews for {bank_name} ({app_id}) ...")

    while len(collected) < target:
        try:
            result, continuation_token = reviews(
                app_id,
                lang="en",
                country="us",
                sort=Sort.NEWEST,
                count=batch_size,
                continuation_token=continuation_token,
            )
        except Exception as e:
            print(f"  [ERROR] Could not fetch reviews for {bank_name}: {e}")
            break

        if not result:
            # No more reviews available
            break

        for r in result:
            collected.append({
                "review": r.get("content", ""),
                "rating": r.get("score", None),
                "date":   r.get("at", None),
                "bank":   bank_name,
                "source": "Google Play",
            })

        print(f"    Collected so far: {len(collected)}")

        # Stop if we have enough
        if len(collected) >= target:
            break

        # Be polite to the API
        time.sleep(1)

    print(f"  Done — {len(collected)} reviews fetched for {bank_name}.")
    return collected

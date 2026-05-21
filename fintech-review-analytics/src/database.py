"""
src/database.py
---------------
Handles all PostgreSQL interactions:
  - Connect using environment variables loaded from .env
  - Insert banks into the banks table (no duplicates)
  - Insert processed reviews into the reviews table
  - Run verification queries and print results
"""

import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_connection():
    """Open and return a psycopg2 connection using .env credentials."""
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME", "bank_reviews"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )
    return conn


def insert_banks(conn, bank_names: list[str]) -> dict:
    """
    Insert bank names into the banks table (skip if already present).

    Returns
    -------
    dict : {bank_name: bank_id}  — maps each name to its primary key
    """
    cursor = conn.cursor()
    bank_id_map = {}

    for name in bank_names:
        # Insert only if the bank doesn't already exist
        cursor.execute(
            """
            INSERT INTO banks (bank_name)
            VALUES (%s)
            ON CONFLICT (bank_name) DO NOTHING;
            """,
            (name,),
        )

        # Fetch the id (works whether we just inserted or it already existed)
        cursor.execute(
            "SELECT bank_id FROM banks WHERE bank_name = %s;",
            (name,),
        )
        row = cursor.fetchone()
        bank_id_map[name] = row[0]

    conn.commit()
    cursor.close()
    print(f"Banks inserted / confirmed: {bank_id_map}")
    return bank_id_map


def insert_reviews(conn, df: pd.DataFrame, bank_id_map: dict) -> None:
    """
    Bulk-insert all rows from df into the reviews table.

    Parameters
    ----------
    conn        : Active psycopg2 connection
    df          : Processed DataFrame with all required columns
    bank_id_map : {bank_name: bank_id} from insert_banks()
    """
    cursor = conn.cursor()

    # Build a list of tuples matching the INSERT column order
    rows = [
        (
            bank_id_map.get(row["bank"]),
            row["review"],
            int(row["rating"]),
            row["date"] if pd.notna(row["date"]) else None,
            row.get("sentiment_label"),
            row.get("sentiment_score"),
            row.get("identified_theme"),
            row.get("source", "Google Play"),
        )
        for _, row in df.iterrows()
    ]

    execute_values(
        cursor,
        """
        INSERT INTO reviews
            (bank_id, review_text, rating, review_date,
             sentiment_label, sentiment_score, identified_theme, source)
        VALUES %s;
        """,
        rows,
    )

    conn.commit()
    cursor.close()
    print(f"{len(rows)} reviews inserted into the database.")


def run_verification(conn) -> None:
    """Run five verification queries and print the results."""
    cursor = conn.cursor()

    queries = {
        "1. Review count per bank": """
            SELECT b.bank_name, COUNT(r.review_id) AS review_count
            FROM   banks b
            LEFT JOIN reviews r USING (bank_id)
            GROUP BY b.bank_name
            ORDER BY review_count DESC;
        """,
        "2. Average rating per bank": """
            SELECT b.bank_name, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating
            FROM   banks b
            JOIN   reviews r USING (bank_id)
            GROUP BY b.bank_name
            ORDER BY avg_rating DESC;
        """,
        "3. Null values in key columns": """
            SELECT
                SUM(CASE WHEN review_text      IS NULL THEN 1 ELSE 0 END) AS null_review_text,
                SUM(CASE WHEN rating           IS NULL THEN 1 ELSE 0 END) AS null_rating,
                SUM(CASE WHEN sentiment_label  IS NULL THEN 1 ELSE 0 END) AS null_sentiment_label,
                SUM(CASE WHEN identified_theme IS NULL THEN 1 ELSE 0 END) AS null_theme
            FROM reviews;
        """,
        "4. Reviews by sentiment label": """
            SELECT sentiment_label, COUNT(*) AS count
            FROM   reviews
            GROUP BY sentiment_label
            ORDER BY count DESC;
        """,
        "5. Reviews by identified theme": """
            SELECT identified_theme, COUNT(*) AS count
            FROM   reviews
            GROUP BY identified_theme
            ORDER BY count DESC;
        """,
    }

    print("\n" + "=" * 60)
    print("DATABASE VERIFICATION")
    print("=" * 60)

    for title, sql in queries.items():
        print(f"\n{title}")
        print("-" * 40)
        cursor.execute(sql)
        rows = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description]
        # Print column headers
        print("  " + " | ".join(col_names))
        for row in rows:
            print("  " + " | ".join(str(v) for v in row))

    cursor.close()
    print("\n" + "=" * 60)

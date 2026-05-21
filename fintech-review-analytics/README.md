# Customer Experience Analytics for Fintech Apps

**Author:** Eden Nigatu  
**Client:** Omega Consultancy  

---

## 1. Project Overview

Ethiopian banks are rapidly expanding their mobile banking platforms, and customer reviews on the Google Play Store represent a rich, untapped source of feedback. This project collects, analyses, and stores those reviews to generate actionable insights about user experience, common pain points, and sentiment trends.

---

## 2. Business Objective

Omega Consultancy is advising three Ethiopian banks on how to improve their mobile banking apps. This project answers:

- What are customers saying and how do they feel about each app?
- Which themes (login issues, crashes, transaction speed, etc.) appear most often?
- How do sentiment and ratings compare across banks?

---

## 3. Banks Analysed

| Bank | Google Play App ID |
|------|--------------------|
| Commercial Bank of Ethiopia | `com.combanketh.mobilebanking` |
| Bank of Abyssinia | `com.boa.boaMobileBanking` |
| Dashen Bank | `com.dashen.dashensuperapp` |

---

## 4. Project Structure

```
fintech-review-analytics/
├── .github/workflows/unittests.yml   # CI: run tests on every push
├── .gitignore
├── requirements.txt
├── README.md
├── data/
│   ├── raw/                          # bank_reviews_clean.csv (gitignored)
│   └── processed/                    # reviews_with_sentiment_themes.csv (gitignored)
├── notebooks/
│   ├── 01_task1_data_collection_preprocessing.ipynb
│   ├── 02_task2_sentiment_theme_analysis.ipynb
│   └── 03_task3_database_storage.ipynb
├── scripts/
│   ├── scrape_reviews.py
│   ├── analyze_sentiment_themes.py
│   └── insert_to_postgres.py
├── src/
│   ├── scraper.py
│   ├── preprocessing.py
│   ├── sentiment_analysis.py
│   ├── theme_extraction.py
│   └── database.py
├── sql/
│   └── schema.sql
└── tests/
    └── test_basic.py
```

---

## 5. Task 1 — Data Collection and Preprocessing

**Script:** `scripts/scrape_reviews.py`  
**Notebook:** `notebooks/01_task1_data_collection_preprocessing.ipynb`

- Fetches ~450 Google Play reviews per bank using `google-play-scraper`.
- Cleaning steps: drop missing reviews/ratings, remove duplicates, normalise dates to `YYYY-MM-DD`.
- Output: `data/raw/bank_reviews_clean.csv`

---

## 6. Task 2 — Sentiment and Thematic Analysis

**Script:** `scripts/analyze_sentiment_themes.py`  
**Notebook:** `notebooks/02_task2_sentiment_theme_analysis.ipynb`

- **Sentiment:** TextBlob polarity → labelled positive / neutral / negative.
- **Themes:** Rule-based keyword matching across 6 categories (Account Access, Transaction Performance, App Reliability, User Experience, Customer Support, Feature Requests).
- **Keywords:** TF-IDF (bigrams, top 50 features) per bank.
- Output: `data/processed/reviews_with_sentiment_themes.csv`

---

## 7. Task 3 — PostgreSQL Database Storage

**Script:** `scripts/insert_to_postgres.py`  
**Notebook:** `notebooks/03_task3_database_storage.ipynb`

- Inserts banks and reviews into a local PostgreSQL database (`bank_reviews`).
- Runs 5 verification queries (review count, avg rating, null check, sentiment breakdown, theme breakdown).

---

## 8. How to Run

### Step 1 — Clone and install

```bash
git clone <your-repo-url>
cd fintech-review-analytics
pip install -r requirements.txt
```

### Step 2 — Collect reviews

```bash
python scripts/scrape_reviews.py
```

### Step 3 — Run sentiment and theme analysis

```bash
python scripts/analyze_sentiment_themes.py
```

### Step 4 — Load into PostgreSQL

```bash
python scripts/insert_to_postgres.py
```

Or open and run the Jupyter notebooks in order:

```bash
jupyter notebook
```

---

## 9. PostgreSQL Setup

```sql
-- In psql or pgAdmin:
CREATE DATABASE bank_reviews;
```

```bash
# Apply the schema
psql -d bank_reviews -f sql/schema.sql
```

Create a `.env` file in the project root (never commit this):

```
DB_NAME=bank_reviews
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

---

## 10. Git Workflow

```bash
# Work on a feature branch
git checkout -b task-1

# Stage and commit
git add .
git commit -m "feat: add scraping and preprocessing for Task 1"

# Push and open a pull request
git push origin task-1
```

Branches: `main`, `task-1`, `task-2`, `task-3`  
GitHub Actions runs `pytest tests/` on every push to these branches.

---

## 11. Data Privacy Note

Raw and processed data files (`data/`) are excluded from version control via `.gitignore`.  
No personal user data is stored beyond what Google Play makes publicly available (review text, star rating, date).  
Database credentials are stored in `.env` and never committed.

---

## 12. Author

**Eden Nigatu**  
Data Analytics Project — Omega Consultancy / Ethiopian Bank Apps

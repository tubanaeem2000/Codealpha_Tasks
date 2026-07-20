"""
Central configuration for the CodeAlpha Data Analytics project.
All scripts import paths from here so there's a single source of truth.
"""

from pathlib import Path

# Project root = the folder this file lives in
ROOT_DIR = Path(__file__).resolve().parent

DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

OUTPUT_DIR = ROOT_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
REPORTS_DIR = OUTPUT_DIR / "reports"

BOOKS_CSV = RAW_DATA_DIR / "books_data.csv"
QUOTES_CSV = RAW_DATA_DIR / "quotes_data.csv"
QUOTES_SENTIMENT_CSV = OUTPUT_DIR / "reports" / "quotes_with_sentiment.csv"

# Scraping targets (sites built specifically for scraping practice)
BOOKS_BASE_URL = "https://books.toscrape.com/"
BOOKS_CATALOG_URL = BOOKS_BASE_URL + "catalogue/page-{}.html"
QUOTES_URL = "https://quotes.toscrape.com/page/{}/"

REQUEST_TIMEOUT = 10          # seconds
REQUEST_DELAY = 0.5           # polite delay between requests, seconds
MAX_RETRIES = 3

for _dir in (RAW_DATA_DIR, FIGURES_DIR, REPORTS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

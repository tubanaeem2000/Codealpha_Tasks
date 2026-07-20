"""
CodeAlpha Data Analytics Internship - Task 1 (part 2): Web Scraping
Scrapes quotes (text, author, tags) from quotes.toscrape.com.
This dataset feeds into Task 4 (Sentiment Analysis).

Usage:
    python -m src.scraping.scrape_quotes --pages 10
"""

import argparse
import logging
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

sys.path.append(str(Path(__file__).resolve().parents[2]))
import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def fetch_with_retry(url: str, retries: int = config.MAX_RETRIES):
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, timeout=config.REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp
        except requests.RequestException as exc:
            logger.warning("Attempt %d/%d failed for %s: %s", attempt, retries, url, exc)
            time.sleep(1.5 * attempt)
    logger.error("Giving up on %s after %d attempts", url, retries)
    return None


def scrape_quotes(max_pages: int = 10) -> pd.DataFrame:
    all_quotes = []

    for page in range(1, max_pages + 1):
        url = config.QUOTES_URL.format(page)
        resp = fetch_with_retry(url)
        if resp is None or resp.status_code != 200:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        quote_blocks = soup.select("div.quote")
        if not quote_blocks:
            break

        for q in quote_blocks:
            try:
                text = q.select_one("span.text").text.strip("\u201c\u201d")
                author = q.select_one("small.author").text
                tags = [t.text for t in q.select("div.tags a.tag")]
                all_quotes.append({"quote": text, "author": author, "tags": ", ".join(tags)})
            except AttributeError as exc:
                logger.warning("Skipped a malformed quote on page %d: %s", page, exc)
                continue

        logger.info("Scraped page %d (%d quotes)", page, len(quote_blocks))
        time.sleep(config.REQUEST_DELAY)

    return pd.DataFrame(all_quotes)


def main():
    parser = argparse.ArgumentParser(description="Scrape quotes from quotes.toscrape.com")
    parser.add_argument("--pages", type=int, default=10, help="Number of pages to scrape")
    args = parser.parse_args()

    df = scrape_quotes(max_pages=args.pages)

    if df.empty:
        logger.error("No data scraped. Check your internet connection or the site structure.")
        sys.exit(1)

    df.to_csv(config.QUOTES_CSV, index=False)
    logger.info("Done. Scraped %d quotes -> %s", len(df), config.QUOTES_CSV)


if __name__ == "__main__":
    main()

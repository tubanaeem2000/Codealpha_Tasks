"""
CodeAlpha Data Analytics Internship - Task 1: Web Scraping
Scrapes book data (title, price, rating, availability, category) from
books.toscrape.com — a site built specifically for scraping practice.

Usage:
    python -m src.scraping.scrape_books --pages 20
    python -m src.scraping.scrape_books --pages 5 --no-category   # faster, skips per-book detail page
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

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def fetch_with_retry(url: str, retries: int = config.MAX_RETRIES) -> requests.Response | None:
    """GET a URL with retry + exponential backoff. Returns None if all attempts fail."""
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


def get_category(book_url: str) -> str:
    """Visit a book's detail page to grab its category from the breadcrumb."""
    resp = fetch_with_retry(book_url)
    if resp is None:
        return "Unknown"
    soup = BeautifulSoup(resp.text, "html.parser")
    breadcrumb = soup.select("ul.breadcrumb li a")
    if len(breadcrumb) >= 3:
        return breadcrumb[2].text.strip()
    return "Unknown"


def scrape_books(max_pages: int = 20, fetch_category: bool = True) -> pd.DataFrame:
    all_books = []

    for page in range(1, max_pages + 1):
        url = config.BOOKS_CATALOG_URL.format(page)
        resp = fetch_with_retry(url)
        if resp is None or resp.status_code != 200:
            logger.info("Stopping at page %d (no more pages or request failed)", page)
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        articles = soup.select("article.product_pod")
        if not articles:
            break

        for art in articles:
            try:
                title = art.h3.a["title"]
                price_text = art.select_one("p.price_color").text
                price = float(price_text.replace("£", "").replace("Â", "").strip())
                rating_class = art.select_one("p.star-rating")["class"][1]
                rating = RATING_MAP.get(rating_class)
                availability = art.select_one("p.instock.availability").text.strip()
                in_stock = "In stock" in availability

                relative_link = art.h3.a["href"].replace("../../../", "")
                book_url = config.BOOKS_BASE_URL + "catalogue/" + relative_link
                category = get_category(book_url) if fetch_category else "Unknown"

                all_books.append({
                    "title": title, "price_gbp": price, "rating": rating,
                    "in_stock": in_stock, "category": category, "url": book_url,
                })
            except (AttributeError, KeyError, ValueError) as exc:
                logger.warning("Skipped a malformed book entry on page %d: %s", page, exc)
                continue

        logger.info("Scraped page %d (%d books)", page, len(articles))
        time.sleep(config.REQUEST_DELAY)

    return pd.DataFrame(all_books)


def main():
    parser = argparse.ArgumentParser(description="Scrape book data from books.toscrape.com")
    parser.add_argument("--pages", type=int, default=20, help="Number of catalog pages to scrape")
    parser.add_argument("--no-category", action="store_true", help="Skip per-book category lookup (faster)")
    args = parser.parse_args()

    df = scrape_books(max_pages=args.pages, fetch_category=not args.no_category)

    if df.empty:
        logger.error("No data scraped. Check your internet connection or the site structure.")
        sys.exit(1)

    df.to_csv(config.BOOKS_CSV, index=False)
    logger.info("Done. Scraped %d books -> %s", len(df), config.BOOKS_CSV)


if __name__ == "__main__":
    main()

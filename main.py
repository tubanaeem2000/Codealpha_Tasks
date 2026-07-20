"""
CodeAlpha Data Analytics Internship — Pipeline Runner
Runs all 4 tasks in sequence: EDA -> Visualization -> Sentiment Analysis.

Note: scraping (Task 1) is NOT included here by default since it needs
live internet access and takes longer. Run it separately first:
    python -m src.scraping.scrape_books
    python -m src.scraping.scrape_quotes

Usage:
    python main.py                # runs EDA, Visualization, Sentiment on existing data
    python main.py --scrape       # also (re)scrapes fresh data first
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Run the full CodeAlpha Data Analytics pipeline")
    parser.add_argument("--scrape", action="store_true", help="Also scrape fresh data before analysis")
    args = parser.parse_args()

    if args.scrape:
        logger.info("STEP 0/3: Scraping fresh data...")
        import sys
        from src.scraping import scrape_books, scrape_quotes
        sys.argv = ["scrape_books.py"]
        scrape_books.main()
        sys.argv = ["scrape_quotes.py"]
        scrape_quotes.main()

    logger.info("STEP 1/3: Running EDA...")
    from src.eda import eda_analysis
    eda_analysis.main()

    logger.info("STEP 2/3: Generating visualizations...")
    from src.visualization import data_visualization
    data_visualization.main()

    logger.info("STEP 3/3: Running sentiment analysis...")
    from src.sentiment import sentiment_analysis
    sentiment_analysis.main()

    logger.info("Pipeline complete. Check the outputs/ folder for all reports and figures.")


if __name__ == "__main__":
    main()

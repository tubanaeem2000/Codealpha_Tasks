"""
CodeAlpha Data Analytics Internship - Task 4: Sentiment Analysis
Dataset: data/raw/quotes_data.csv

Uses NLTK's VADER lexicon (rule-based, no training data needed) to
classify each quote as Positive, Negative, or Neutral.

Produces:
- outputs/reports/quotes_with_sentiment.csv
- outputs/figures/sentiment_dashboard.png  (pie chart + score histogram)
- outputs/figures/wordcloud_positive.png
- outputs/figures/wordcloud_negative.png

Usage:
    python -m src.sentiment.sentiment_analysis
"""

import logging
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import nltk
import pandas as pd
import seaborn as sns
from nltk.sentiment import SentimentIntensityAnalyzer

sys.path.append(str(Path(__file__).resolve().parents[2]))
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)


def ensure_vader():
    try:
        nltk.data.find("sentiment/vader_lexicon.zip")
    except LookupError:
        logger.info("Downloading VADER lexicon (one-time)...")
        nltk.download("vader_lexicon")


def classify(compound_score: float) -> str:
    if compound_score >= 0.05:
        return "Positive"
    elif compound_score <= -0.05:
        return "Negative"
    return "Neutral"


def load_data(path) -> pd.DataFrame:
    if not Path(path).exists():
        logger.error("Dataset not found at %s. Run the scraper first (Task 1).", path)
        sys.exit(1)
    return pd.read_csv(path)


def analyze_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    ensure_vader()
    sia = SentimentIntensityAnalyzer()
    scores = df["quote"].apply(sia.polarity_scores)
    df = df.copy()
    df["compound"] = scores.apply(lambda s: s["compound"])
    df["sentiment"] = df["compound"].apply(classify)
    return df


def plot_dashboard(df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    sentiment_counts = df["sentiment"].value_counts()
    colors = {"Positive": "#5CB85C", "Negative": "#D9534F", "Neutral": "#999999"}
    axes[0].pie(
        sentiment_counts, labels=sentiment_counts.index, autopct="%1.0f%%",
        colors=[colors[s] for s in sentiment_counts.index], startangle=90,
    )
    axes[0].set_title("Sentiment Distribution")

    sns.histplot(df["compound"], bins=15, kde=True, ax=axes[1], color="#4C72B0")
    axes[1].axvline(0, color="black", linestyle="--", linewidth=1)
    axes[1].set_title("Sentiment Score Distribution (Compound)")
    axes[1].set_xlabel("Compound Score (-1 = very negative, +1 = very positive)")

    plt.tight_layout()
    out_path = config.FIGURES_DIR / "sentiment_dashboard.png"
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    logger.info("Saved %s", out_path)


def plot_wordclouds(df: pd.DataFrame):
    try:
        from wordcloud import WordCloud
    except ImportError:
        logger.warning("wordcloud not installed — skipping word clouds. Run: pip install wordcloud")
        return

    for sentiment, fname, cmap in [
        ("Positive", "wordcloud_positive.png", "Greens"),
        ("Negative", "wordcloud_negative.png", "Reds"),
    ]:
        text = " ".join(df[df["sentiment"] == sentiment]["quote"])
        if not text.strip():
            logger.info("No %s quotes to build a word cloud from — skipping.", sentiment)
            continue
        wc = WordCloud(width=900, height=500, background_color="white", colormap=cmap).generate(text)
        plt.figure(figsize=(10, 6))
        plt.imshow(wc, interpolation="bilinear")
        plt.axis("off")
        plt.title(f"{sentiment} Quotes — Word Cloud")
        out_path = config.FIGURES_DIR / fname
        plt.tight_layout()
        plt.savefig(out_path, dpi=150)
        plt.close()
        logger.info("Saved %s", out_path)


def print_top_examples(df: pd.DataFrame, n: int = 3):
    print("\n" + "=" * 60); print(f"TOP {n} MOST POSITIVE QUOTES"); print("=" * 60)
    for _, row in df.nlargest(n, "compound").iterrows():
        print(f"  [{row['compound']:+.3f}] \"{row['quote']}\" — {row['author']}")

    print("\n" + "=" * 60); print(f"TOP {n} MOST NEGATIVE QUOTES"); print("=" * 60)
    for _, row in df.nsmallest(n, "compound").iterrows():
        print(f"  [{row['compound']:+.3f}] \"{row['quote']}\" — {row['author']}")


def main():
    df = load_data(config.QUOTES_CSV)
    df = analyze_sentiment(df)

    print("=" * 60); print("SENTIMENT ANALYSIS RESULTS"); print("=" * 60)
    print(df[["quote", "author", "sentiment", "compound"]].to_string(index=False))

    summary = df["sentiment"].value_counts()
    print("\n" + "=" * 60); print("SUMMARY"); print("=" * 60)
    print(summary)
    print(f"\n{summary.get('Positive', 0)} positive, {summary.get('Negative', 0)} negative, "
          f"{summary.get('Neutral', 0)} neutral (out of {len(df)} quotes)")

    print_top_examples(df)

    df.to_csv(config.QUOTES_SENTIMENT_CSV, index=False)
    logger.info("Saved full results -> %s", config.QUOTES_SENTIMENT_CSV)

    plot_dashboard(df)
    plot_wordclouds(df)


if __name__ == "__main__":
    main()

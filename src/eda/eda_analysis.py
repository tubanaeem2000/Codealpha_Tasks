"""
CodeAlpha Data Analytics Internship - Task 2: Exploratory Data Analysis (EDA)
Dataset: data/raw/books_data.csv

Produces:
- Console output of the full analysis
- outputs/reports/eda_report.md  (formatted findings, ready to paste into a report)
- outputs/reports/eda_summary_stats.csv

Usage:
    python -m src.eda.eda_analysis
"""

import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[2]))
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)


def load_data(path) -> pd.DataFrame:
    if not Path(path).exists():
        logger.error("Dataset not found at %s. Run the scraper first (Task 1).", path)
        sys.exit(1)
    return pd.read_csv(path)


def detect_outliers_iqr(series: pd.Series) -> pd.Series:
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return series[(series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)]


def run_eda(df: pd.DataFrame) -> dict:
    """Runs the full EDA and returns a dict of findings for reporting."""
    findings = {}

    findings["shape"] = df.shape
    findings["missing"] = df.isnull().sum()
    findings["describe"] = df[["price_gbp", "rating"]].describe()
    findings["category_counts"] = df["category"].value_counts()
    findings["avg_price_by_cat"] = df.groupby("category")["price_gbp"].mean().sort_values(ascending=False)
    findings["price_rating_corr"] = df["price_gbp"].corr(df["rating"])
    findings["stock_pct"] = df["in_stock"].mean() * 100
    findings["rating_dist"] = df["rating"].value_counts().sort_index()
    findings["outliers"] = detect_outliers_iqr(df["price_gbp"])
    findings["duplicates"] = df.duplicated(subset=["title"]).sum()

    return findings


def print_findings(findings: dict):
    print("=" * 60); print("1. DATA STRUCTURE"); print("=" * 60)
    print("Shape:", findings["shape"])

    print("\n" + "=" * 60); print("2. MISSING VALUES"); print("=" * 60)
    print(findings["missing"])

    print("\n" + "=" * 60); print("3. DUPLICATE TITLES"); print("=" * 60)
    print(findings["duplicates"])

    print("\n" + "=" * 60); print("4. DESCRIPTIVE STATISTICS"); print("=" * 60)
    print(findings["describe"])

    print("\n" + "=" * 60); print("5. CATEGORY BREAKDOWN"); print("=" * 60)
    print(findings["category_counts"])

    print("\n" + "=" * 60); print("6. KEY QUESTIONS & FINDINGS"); print("=" * 60)
    print("\nTop 3 priciest categories (avg price):")
    print(findings["avg_price_by_cat"].head(3))
    corr = findings["price_rating_corr"]
    strength = "weak/no" if abs(corr) < 0.2 else ("moderate" if abs(corr) < 0.5 else "strong")
    print(f"\nPrice-rating correlation: {corr:.3f} ({strength} relationship)")
    print(f"\nIn-stock percentage: {findings['stock_pct']:.1f}%")
    print("\nRating distribution:")
    print(findings["rating_dist"])
    print(f"\nPrice outliers (IQR method): {len(findings['outliers'])} books")


def save_report(findings: dict):
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = config.REPORTS_DIR / "eda_report.md"

    corr = findings["price_rating_corr"]
    strength = "weak/no" if abs(corr) < 0.2 else ("moderate" if abs(corr) < 0.5 else "strong")

    lines = [
        "# Exploratory Data Analysis Report — Books Dataset",
        "",
        f"**Rows × Columns:** {findings['shape'][0]} × {findings['shape'][1]}  ",
        f"**Duplicate titles:** {findings['duplicates']}  ",
        f"**Missing values:** {'None' if findings['missing'].sum() == 0 else findings['missing'].sum()}",
        "",
        "## Descriptive Statistics",
        "```",
        str(findings["describe"]),
        "```",
        "",
        "## Category Breakdown",
        "```",
        str(findings["category_counts"]),
        "```",
        "",
        "## Key Findings",
        f"- **Highest-priced category:** {findings['avg_price_by_cat'].index[0]} "
        f"(avg £{findings['avg_price_by_cat'].iloc[0]:.2f})",
        f"- **Price–rating correlation:** {corr:.3f} ({strength} relationship) — "
        f"higher-rated books are {'not necessarily' if strength == 'weak/no' else 'somewhat'} priced higher.",
        f"- **Stock availability:** {findings['stock_pct']:.1f}% of books are in stock.",
        f"- **Price outliers (IQR method):** {len(findings['outliers'])} books flagged as unusually priced.",
        "",
        "## Rating Distribution",
        "```",
        str(findings["rating_dist"]),
        "```",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Saved EDA report -> %s", report_path)

    findings["describe"].to_csv(config.REPORTS_DIR / "eda_summary_stats.csv")
    logger.info("Saved summary stats -> %s", config.REPORTS_DIR / "eda_summary_stats.csv")


def main():
    df = load_data(config.BOOKS_CSV)
    findings = run_eda(df)
    print_findings(findings)
    save_report(findings)


if __name__ == "__main__":
    main()

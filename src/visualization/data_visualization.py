"""
CodeAlpha Data Analytics Internship - Task 3: Data Visualization
Dataset: data/raw/books_data.csv

Produces:
- outputs/figures/books_dashboard.png       (static 4-panel matplotlib/seaborn dashboard)
- outputs/figures/stock_by_category.png     (stacked bar chart)
- outputs/figures/correlation_heatmap.png   (numeric correlations)
- outputs/figures/interactive_dashboard.html (interactive Plotly dashboard — open in a browser)

Usage:
    python -m src.visualization.data_visualization
"""

import logging
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sys.path.append(str(Path(__file__).resolve().parents[2]))
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")


def load_data(path) -> pd.DataFrame:
    if not Path(path).exists():
        logger.error("Dataset not found at %s. Run the scraper first (Task 1).", path)
        sys.exit(1)
    return pd.read_csv(path)


def static_dashboard(df: pd.DataFrame):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Books Dataset — Exploratory Visualizations", fontsize=16, fontweight="bold")

    sns.histplot(df["price_gbp"], bins=20, kde=True, ax=axes[0, 0], color="#4C72B0")
    axes[0, 0].set_title("Price Distribution")
    axes[0, 0].set_xlabel("Price (£)")

    avg_price = df.groupby("category")["price_gbp"].mean().sort_values(ascending=False)
    sns.barplot(x=avg_price.values, y=avg_price.index, hue=avg_price.index,
                ax=axes[0, 1], palette="viridis", legend=False)
    axes[0, 1].set_title("Average Price by Category")
    axes[0, 1].set_xlabel("Average Price (£)")

    sns.countplot(x="rating", data=df, hue="rating", ax=axes[1, 0], palette="mako", legend=False)
    axes[1, 0].set_title("Rating Distribution")
    axes[1, 0].set_xlabel("Rating (stars)")

    sns.boxplot(x="rating", y="price_gbp", data=df, hue="rating", ax=axes[1, 1], palette="flare", legend=False)
    axes[1, 1].set_title("Price by Rating")
    axes[1, 1].set_xlabel("Rating (stars)")
    axes[1, 1].set_ylabel("Price (£)")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path = config.FIGURES_DIR / "books_dashboard.png"
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    logger.info("Saved %s", out_path)


def stock_chart(df: pd.DataFrame):
    plt.figure(figsize=(10, 6))
    stock_ct = pd.crosstab(df["category"], df["in_stock"])
    stock_ct.plot(kind="bar", stacked=True, color=["#E07B7B", "#7BAE7B"], ax=plt.gca())
    plt.title("Stock Availability by Category")
    plt.ylabel("Number of Books")
    plt.xticks(rotation=45, ha="right")
    plt.legend(title="In Stock", labels=["Out of Stock", "In Stock"])
    plt.tight_layout()
    out_path = config.FIGURES_DIR / "stock_by_category.png"
    plt.savefig(out_path, dpi=150)
    plt.close()
    logger.info("Saved %s", out_path)


def correlation_heatmap(df: pd.DataFrame):
    plt.figure(figsize=(6, 5))
    numeric_df = df[["price_gbp", "rating"]].copy()
    numeric_df["in_stock"] = df["in_stock"].astype(int)
    corr = numeric_df.corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, fmt=".2f", square=True)
    plt.title("Correlation Heatmap")
    plt.tight_layout()
    out_path = config.FIGURES_DIR / "correlation_heatmap.png"
    plt.savefig(out_path, dpi=150)
    plt.close()
    logger.info("Saved %s", out_path)


def interactive_dashboard(df: pd.DataFrame):
    """Builds an interactive Plotly dashboard. Skips gracefully if plotly isn't installed."""
    try:
        import plotly.express as px
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
    except ImportError:
        logger.warning("plotly not installed — skipping interactive dashboard. "
                        "Run: pip install plotly")
        return

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Price Distribution", "Avg Price by Category",
                         "Rating Distribution", "Price by Rating"),
    )

    fig.add_trace(go.Histogram(x=df["price_gbp"], nbinsx=20, name="Price"), row=1, col=1)

    avg_price = df.groupby("category")["price_gbp"].mean().sort_values(ascending=False)
    fig.add_trace(go.Bar(x=avg_price.index, y=avg_price.values, name="Avg Price"), row=1, col=2)

    rating_counts = df["rating"].value_counts().sort_index()
    fig.add_trace(go.Bar(x=rating_counts.index.astype(str), y=rating_counts.values, name="Rating Count"), row=2, col=1)

    for rating in sorted(df["rating"].unique()):
        fig.add_trace(
            go.Box(y=df[df["rating"] == rating]["price_gbp"], name=f"{rating}★"),
            row=2, col=2,
        )

    fig.update_layout(height=800, width=1100, title_text="Books Dataset — Interactive Dashboard", showlegend=False)
    out_path = config.FIGURES_DIR / "interactive_dashboard.html"
    fig.write_html(out_path)
    logger.info("Saved %s (open in a browser)", out_path)


def main():
    df = load_data(config.BOOKS_CSV)
    static_dashboard(df)
    stock_chart(df)
    correlation_heatmap(df)
    interactive_dashboard(df)


if __name__ == "__main__":
    main()

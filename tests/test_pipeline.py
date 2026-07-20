"""
Basic unit tests for the CodeAlpha Data Analytics pipeline.
Run with: pytest
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config
from src.eda.eda_analysis import detect_outliers_iqr, run_eda
from src.sentiment.sentiment_analysis import classify


@pytest.fixture
def sample_books_df():
    return pd.DataFrame({
        "title": ["Book A", "Book B", "Book C", "Book D"],
        "price_gbp": [10.0, 20.0, 30.0, 1000.0],  # last one is an outlier
        "rating": [3, 4, 5, 2],
        "in_stock": [True, True, False, True],
        "category": ["Fiction", "Fiction", "Mystery", "Mystery"],
    })


def test_detect_outliers_iqr_flags_extreme_value(sample_books_df):
    outliers = detect_outliers_iqr(sample_books_df["price_gbp"])
    assert 1000.0 in outliers.values
    assert 10.0 not in outliers.values


def test_run_eda_returns_expected_keys(sample_books_df):
    findings = run_eda(sample_books_df)
    expected_keys = {
        "shape", "missing", "describe", "category_counts",
        "avg_price_by_cat", "price_rating_corr", "stock_pct",
        "rating_dist", "outliers", "duplicates",
    }
    assert expected_keys.issubset(findings.keys())
    assert findings["shape"] == (4, 5)
    assert findings["stock_pct"] == pytest.approx(75.0)


def test_classify_sentiment_thresholds():
    assert classify(0.5) == "Positive"
    assert classify(-0.5) == "Negative"
    assert classify(0.0) == "Neutral"
    assert classify(0.05) == "Positive"
    assert classify(-0.05) == "Negative"


def test_config_paths_exist():
    assert config.RAW_DATA_DIR.exists()
    assert config.FIGURES_DIR.exists()
    assert config.REPORTS_DIR.exists()

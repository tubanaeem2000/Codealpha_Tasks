# 📊 CodeAlpha Data Analytics Internship — Books & Quotes Analytics

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A complete, end-to-end data analytics pipeline built for the **CodeAlpha Data Analytics Internship**, covering all four task domains: **Web Scraping**, **Exploratory Data Analysis**, **Data Visualization**, and **Sentiment Analysis**.

**Intern:** Tuba | B.S. Software Engineering, Jinnah University for Women

---

## 🗂️ Project Overview

This project scrapes data from two sites built specifically for scraping practice — [books.toscrape.com](https://books.toscrape.com) and [quotes.toscrape.com](https://quotes.toscrape.com) — then runs a full analytics pipeline:

| Task | What it does | Key tech |
|---|---|---|
| 1️⃣ Web Scraping | Extracts book & quote data from live websites | `requests`, `BeautifulSoup`, retry logic, logging |
| 2️⃣ EDA | Explores structure, finds patterns/anomalies, answers data questions | `pandas`, IQR outlier detection |
| 3️⃣ Visualization | Static dashboard + interactive HTML dashboard | `matplotlib`, `seaborn`, `plotly` |
| 4️⃣ Sentiment Analysis | Classifies text as Positive/Negative/Neutral | NLTK VADER, `wordcloud` |

---

## 📁 Folder Structure

```
CodeAlpha_DataAnalytics/
├── main.py                          # one-command pipeline runner
├── config.py                        # central config (paths, URLs, constants)
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
│
├── src/
│   ├── scraping/
│   │   ├── scrape_books.py          # Task 1
│   │   └── scrape_quotes.py         # Task 1
│   ├── eda/
│   │   └── eda_analysis.py          # Task 2
│   ├── visualization/
│   │   └── data_visualization.py    # Task 3
│   └── sentiment/
│       └── sentiment_analysis.py    # Task 4
│
├── data/
│   └── raw/
│       ├── books_data.csv
│       └── quotes_data.csv
│
├── outputs/
│   ├── figures/                     # all generated charts (PNG + interactive HTML)
│   └── reports/                     # EDA markdown report, sentiment CSV, summary stats
│
├── notebooks/
│   └── analysis_walkthrough.ipynb   # full narrated walkthrough — great for demo videos
│
└── tests/
    └── test_pipeline.py             # pytest unit tests
```

---

## 🚀 Quickstart

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Scrape fresh data — needs internet
```bash
python -m src.scraping.scrape_books --pages 20
python -m src.scraping.scrape_quotes --pages 10
```
Sample data is already included in `data/raw/` so you can skip this and run the analysis immediately.

### 3. Run the full pipeline with one command
```bash
python main.py
```
This runs EDA → Visualization → Sentiment Analysis and writes everything to `outputs/`.

Or run any task individually:
```bash
python -m src.eda.eda_analysis
python -m src.visualization.data_visualization
python -m src.sentiment.sentiment_analysis
```

### 4. Run the test suite
```bash
pytest tests/ -v
```

### 5. Explore the notebook
```bash
jupyter notebook notebooks/analysis_walkthrough.ipynb
```

---

## 📈 Sample Outputs

**EDA Dashboard** — `outputs/figures/books_dashboard.png`
Price distribution, average price by category, rating distribution, and price-vs-rating boxplot.

**Correlation Heatmap** — `outputs/figures/correlation_heatmap.png`

**Interactive Dashboard** — `outputs/figures/interactive_dashboard.html`
Open in any browser; hover for exact values, zoom, and pan.

**Sentiment Dashboard** — `outputs/figures/sentiment_dashboard.png`
Sentiment distribution pie chart + compound score histogram.

**Word Clouds** — `outputs/figures/wordcloud_positive.png` / `wordcloud_negative.png`

**Auto-generated EDA report** — `outputs/reports/eda_report.md`
A formatted markdown report with all findings, ready to paste into a submission document.

---

## 🧠 Methodology Notes

- **Scraping** uses retry logic with exponential backoff and a polite delay between requests to avoid overloading the target server. Malformed entries are logged and skipped rather than crashing the run.
- **EDA** uses the IQR method to flag price outliers and checks for duplicate titles and missing values before drawing conclusions.
- **Sentiment Analysis** uses NLTK's VADER lexicon, a rule-based model well suited to short text (quotes, reviews, social posts) since it doesn't require training data and handles negation/intensifiers (e.g. "not good", "really great") out of the box.

---

## 📜 License
MIT — see [LICENSE](LICENSE).

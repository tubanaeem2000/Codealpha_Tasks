# Exploratory Data Analysis Report — Books Dataset

**Rows × Columns:** 120 × 6  
**Duplicate titles:** 0  
**Missing values:** None

## Descriptive Statistics
```
        price_gbp      rating
count  120.000000  120.000000
mean    33.557083    3.816667
std     14.526514    1.068914
min     10.470000    1.000000
25%     20.507500    3.000000
50%     32.610000    4.000000
75%     44.752500    5.000000
max     59.810000    5.000000
```

## Category Breakdown
```
category
Fiction       15
Travel        15
Romance       14
Nonfiction    13
Science       13
History       12
Fantasy       11
Mystery       10
Poetry         9
Business       8
Name: count, dtype: int64
```

## Key Findings
- **Highest-priced category:** Science (avg £38.00)
- **Price–rating correlation:** 0.123 (weak/no relationship) — higher-rated books are not necessarily priced higher.
- **Stock availability:** 85.8% of books are in stock.
- **Price outliers (IQR method):** 0 books flagged as unusually priced.

## Rating Distribution
```
rating
1     5
2    10
3    21
4    50
5    34
Name: count, dtype: int64
```
# RetainIQ

### Customer Segmentation & Retention Intelligence

An end-to-end Data Science project that analyzes customer purchasing behavior, predicts churn, estimates customer lifetime value and recommends business retention strategies.

## Objectives

- Customer behavior analysis
- RFM-based customer segmentation
- Cohort and retention analysis
- Churn prediction
- Customer lifetime value estimation
- Retention decision engine
- Interactive business dashboard

## Dataset

Online Retail II – UCI Machine Learning Repository

- Transaction records: 1,067,371
- Unique identified customers: 5,942
- Countries: 43
- Original features: 8
- Period: December 2009 – December 2011

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## Planned Technology Stack

Python, Pandas, NumPy, SQL, Scikit-learn, XGBoost, SHAP, Plotly and Streamlit.

## Project Progress

- [x] Phase 1: Project Setup and Dataset Collection
- [x] Phase 2: Data Understanding and Cleaning
- [ ] Phase 3: Exploratory Data Analysis
- [ ] Phase 4: RFM and Customer Segmentation
- [ ] Phase 5: Retention and Cohort Analysis
- [ ] Phase 6: Churn Prediction
- [ ] Phase 7: Customer Lifetime Value
- [ ] Phase 8: Retention Decision Engine
- [ ] Phase 9: Interactive Dashboard
- [ ] Phase 10: Deployment and Documentation
- [ ] Phase 11: Resume and Interview Preparation

## Phase 1 – Project Setup and Dataset Collection

- Established a structured project directory.
- Configured Python virtual environment.
- Installed required data science libraries.
- Collected and loaded the Online Retail II dataset.
- Combined both Excel worksheets into a single DataFrame.
- Performed initial dataset exploration.
- Initialized Git and GitHub repository.

**Notebook:** `notebooks/01_data_understanding.ipynb`

## Phase 2 – Data Understanding and Cleaning

Performed systematic data cleaning, preprocessing, feature engineering and validation using Pandas and NumPy.

### Data Cleaning Summary

| Cleaning Operation | Records |
|---|---:|
| Original dataset | 1,067,371 |
| Duplicate records removed | 34,335 |
| Cancelled transactions separated | 19,104 |
| Invalid quantity or price records excluded | 6,019 |
| Missing customer ID records separated | 228,488 |
| Final cleaned dataset | 779,425 |

**Data retention rate:** 73.02%

### Feature Engineering

Seven additional features were created to support customer behavior and time-based analysis.

| Feature | Description |
|---|---|
| TotalAmount | Quantity × Price |
| Year | Transaction year |
| Month | Transaction month |
| Day | Transaction day |
| DayOfWeek | Day of the week |
| Hour | Transaction hour |
| YearMonth | Monthly time period |

### Data Validation

| Validation Check | Result |
|---|---|
| Missing values | 0 |
| Duplicate records | 0 |
| Invalid quantities | 0 |
| Invalid prices | 0 |
| Cancelled transactions | 0 |
| Invalid TotalAmount | 0 |
| Record count reconciliation | Passed |
| TotalAmount calculation | Passed |
| Saved dataset verification | Passed |

### Processed Datasets

| Dataset | Records | Purpose |
|---|---:|---|
| cleaned_transactions.csv | 779,425 | Customer-level analysis and modeling |
| cancelled_transactions.csv | 19,104 | Return behavior analysis |
| excluded_transactions.csv | 6,019 | Data auditing |
| unidentified_transactions.csv | 228,488 | Additional sales analysis |

### Data Cleaning Assumptions

- Identical transaction rows are treated as duplicates.
- Cancelled transactions are preserved separately.
- Transactions with non-positive quantities or prices are excluded from the main purchase dataset.
- Transactions without customer IDs are excluded from customer-level modeling but retained separately.
- TotalAmount represents gross purchase-line value, not profit or net revenue after returns.
- The dataset does not contain explicit churn labels or campaign response information.

### Final Cleaned Dataset

- Records: 779,425
- Features: 15
- Missing values: 0
- Duplicate records: 0

**Notebook:** `notebooks/02_data_cleaning.ipynb`

## Project Structure

```text
RetainIQ/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   └── 02_data_cleaning.ipynb
├── src/
├── models/
├── reports/
│   └── figures/
├── dashboard/
├── .gitignore
├── requirements.txt
└── README.md
```

Raw and processed datasets are excluded from version control to avoid committing large data files.

## Author

Vinayak S Tatti
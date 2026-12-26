# RetainIQ

### Customer Segmentation & Retention Intelligence

An end-to-end Data Science project designed to analyze customer purchasing behavior, predict churn, estimate customer lifetime value and recommend business retention strategies.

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

## Technology Stack

**Currently used:** Python, Pandas, NumPy, Matplotlib, Seaborn, SciPy, Scikit-learn, Joblib, XGBoost, SHAP, Jupyter Notebook, Git and GitHub.

**Planned:** SQL, Plotly and Streamlit.

## Project Progress

- [x] Phase 1: Project Setup and Dataset Collection
- [x] Phase 2: Data Understanding and Cleaning
- [x] Phase 3: Exploratory Data Analysis
- [x] Phase 4: RFM and Customer Segmentation
- [x] Phase 5: Retention and Cohort Analysis
- [x] Phase 6: Churn Prediction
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

## Phase 3 – Exploratory Data Analysis

Performed comprehensive exploratory data analysis on 779,425 cleaned retail transaction records to understand business performance, customer behavior, product demand, geographical trends and cancellation patterns.

### Analysis Performed

- Business KPI analysis
- Monthly and yearly sales trends
- Country-wise sales performance
- Product performance analysis
- Customer spending distribution
- Pareto and revenue concentration analysis
- Customer purchase frequency analysis
- Day-wise and hourly sales patterns
- Cancellation and return analysis
- Exceptional transaction investigation
- Sensitivity analysis
- Business insights and recommendations

### Key Business Metrics

| Metric | Value |
|---|---:|
| Cleaned Transactions | 779,425 |
| Gross Sales | £17,374,804.27 |
| Validated Cancellation Value | £1,023,763.31 |
| Net Sales | £16,351,040.96 |
| Total Customers | 5,878 |
| Total Purchase Orders | 36,969 |
| Unique Stock Codes | 4,631 |
| Countries | 41 |
| Average Gross Order Value | £469.98 |
| Average Net Customer Spending | £2,781.74 |
| Repeat Customers | 4,255 |
| One-Time Customers | 1,623 |
| Repeat Customer Rate | 72.39% |
| Customers With Cancellations | 2,511 |
| Cancellation Value Rate | 5.89% |

### Key Business Findings

#### Customer Retention

- 72.39% of customers made multiple purchases during the observation period.
- 1,623 customers purchased only once.
- One-time customers represent a potential opportunity for second-purchase campaigns.

#### Sales Trends and Seasonality

- Sales increased during September, October and November in both years.
- November 2010 recorded the highest monthly gross sales of approximately £1.17 million.
- Comparable January-to-November gross sales declined by approximately 0.06% from 2010 to 2011.

#### Geographical Performance

- The United Kingdom contributed 82.82% of gross sales.
- International markets contributed 17.18%.
- The Netherlands recorded high average customer spending among countries with at least 10 customers.

#### Product Performance

- Regency Cakestand 3 Tier generated the highest net merchandise sales.
- White Hanging Heart T-Light Holder was purchased by 1,490 unique customers.
- Fully cancelled bulk purchases demonstrated the importance of considering net product sales.

#### Customer Value Concentration

- The top 10% of positive-net-spending customers contributed 63.02% of their combined net spending.
- The top 20% contributed 76.61%.
- Customer spending was highly right-skewed, indicating the need for appropriate feature transformations before clustering.

#### Purchase Frequency

- The median customer placed three purchase orders.
- Frequent buyers represented 22.10% of customers but contributed 73.43% of gross sales.
- Purchase frequency and gross customer spending showed a positive association.

#### Cancellation Behavior

- Validated cancellations accounted for £1,023,763.31.
- 42.72% of customers had at least one validated cancellation.
- Two exceptional fully cancelled bulk purchases contributed £245,653.20, representing 24% of validated cancellation value.
- Sensitivity analysis showed that excluding these two matched purchase-cancellation pairs reduced the cancellation value rate from 5.89% to 4.54%.
- Only 71 customers in the Very High Cancellation category contributed 46.67% of validated cancellation value.

### EDA Visualizations

#### Monthly Gross Sales Trend

![Monthly Gross Sales](reports/figures/monthly_sales.png)

#### Country-wise Sales Performance

![Country Sales](reports/figures/country_sales.png)

#### Customer Purchase Behavior

![Repeat Customers](reports/figures/repeat_customers.png)

#### Log-Transformed Customer Spending Distribution

![Customer Spending](reports/figures/customer_spending.png)

#### Gross Sales vs Net Sales

![Gross vs Net Sales](reports/figures/gross_vs_net_sales.png)

#### Customer Cancellation Behavior

![Cancellation Categories](reports/figures/cancellation_categories.png)

### Business Recommendations

- Develop personalized retention strategies for high-value customers.
- Encourage one-time customers to make additional purchases.
- Prepare inventory and marketing campaigns before historically strong sales months.
- Evaluate international market expansion opportunities.
- Consider net spending and cancellation behavior when evaluating customer value.
- Maintain relationships with frequent buyers.
- Investigate exceptional transactions without automatically removing them.

These recommendations represent opportunities for further evaluation rather than proven campaign outcomes.

### Phase 3 Deliverables

- Comprehensive exploratory data analysis notebook
- Eight generated EDA summary tables
- Six exported business visualizations
- Customer spending and purchase frequency analysis
- Cancellation behavior classification
- Exceptional transaction investigation
- Sensitivity analysis
- Business insights and recommendations

### EDA Summary Tables

| File | Purpose |
|---|---|
| business_kpis.csv | Overall business metrics |
| monthly_sales.csv | Monthly gross sales trends |
| yearly_sales.csv | Annual gross sales performance |
| country_sales.csv | Geographical performance |
| product_sales.csv | Gross product performance |
| customer_spending.csv | Customer spending and purchase behavior |
| customer_cancellation_summary.csv | Customer-level cancellation analysis |
| cancellation_categories.csv | Cancellation category performance |

### Analysis Limitations

- The dataset contains historical transactions from December 2009 to December 2011.
- December 2011 contains partial-month data.
- Transactions without customer IDs are excluded from customer-level analysis.
- Net sales represent gross sales minus validated cancellation values within the analyzed scope, not business profit.
- Cancellation invoices are not explicitly linked to original purchase invoices.
- One-time customers are not necessarily churned customers.
- Historical customer spending is not predicted customer lifetime value.
- Cancellation categories are manually selected exploratory thresholds.
- The dataset does not contain explicit churn labels or campaign response information.
- Observed relationships do not establish causation.

## Phase 4 – RFM Analysis and Customer Segmentation

Segmented 5,878 customers using historical purchasing behaviour and K-Means clustering.

### Methodology

- Calculated Recency (days since last purchase as of 2011-12-10), Frequency (unique purchase invoices), and Monetary (gross spending minus validated cancellations).
- Retained exceptional customers, including zero and negative net spending.
- Applied log1p to Recency and Frequency and signed log1p to Monetary, followed by StandardScaler.
- Evaluated cluster counts using the elbow method, Silhouette Score, Davies-Bouldin Index, Calinski-Harabasz Score and stability across random seeds.
- Selected five clusters for business interpretability and model evaluation; K=2 achieved a higher Silhouette Score.
- Used PCA for visualization only and assigned rule-based business recommendations.
- Saved the fitted model, scaler and preprocessing configuration; validated reloaded predictions and tested a reusable prediction function.

### Model Evaluation

| Metric | Result |
|---|---:|
| Customers | 5,878 |
| Clusters | 5 |
| Silhouette Score | 0.3737 |
| Davies-Bouldin Index | 0.8466 |
| Calinski-Harabasz Score | 4221.76 |
| Inertia | 4550.33 |
| PCA Explained Variance (2 components) | 92.08% |
| Reloaded Prediction Consistency | 100% |

### Customer Segments and Business Strategies

| Segment | Customers | Customer Share | Net Monetary Share | Recommended Strategy |
|---|---:|---:|---:|---|
| Champions | 1,122 | 19.09% | 71.92% | Loyalty rewards and VIP benefits |
| At-Risk Customers | 1,391 | 23.66% | 17.34% | Targeted win-back campaigns |
| Promising Customers | 1,286 | 21.88% | 6.48% | Personalized repeat purchase offers |
| Inactive Customers | 2,036 | 34.64% | 4.45% | Low-cost reactivation campaigns |
| Low Net Value / Review | 43 | 0.73% | -0.19% | Review cancellation and transaction history |

Champions account for £11,759,895.47 in historical net spending, while At-Risk Customers account for £2,835,587.47. These figures describe historical value, not predicted future revenue.

### Segmentation Visualizations

#### Customer Distribution

![Customer Segment Distribution](reports/figures/rfm_segment_distribution.png)

#### Net Monetary Contribution

![Net Monetary Contribution](reports/figures/rfm_monetary_contribution.png)

#### PCA Cluster Visualization

![PCA Cluster Visualization](reports/figures/rfm_pca_clusters.png)

### Saved Artifacts

| Artifact | Location |
|---|---|
| Notebook | notebooks/04_rfm_customer_segmentation.ipynb |
| Customer segments | data/processed/customer_segments.csv |
| Business summary | reports/segmentation/segment_business_summary.csv |
| K-Means model | models/rfm_kmeans_model.pkl |
| StandardScaler | models/rfm_scaler.pkl |
| Preprocessing configuration | models/rfm_preprocessing_config.json |

Customer-level data and model artifacts are stored locally and excluded from version control. The aggregate summary and figures are intended for GitHub.

### Limitations

- Segments describe historical behaviour; at-risk and inactive labels are not confirmed churn outcomes.
- Net monetary value is not profit or predicted customer lifetime value.
- Recency and Frequency use positive purchase invoices, including purchases that may later have been cancelled.
- Campaign recommendations are rule-based and have not been validated against real campaign responses.
- Prediction consistency verifies reproducibility on the original customers, not accuracy on unseen customers.

## Phase 5 – Customer Retention & Cohort Analysis

**Notebook:** `notebooks/05_retention_cohort_analysis.ipynb`

### Methodology

- Identified first observed purchase cohorts and calculated monthly customer and revenue retention.
- Used 24 complete monthly cohorts from December 2009 through November 2011; excluded partial December 2011 from monthly retention matrices.
- Preserved unobserved cohort periods as missing values and calculated weighted retention using eligible cohorts.
- Analyzed repeat purchases within 30, 60 and 90 days using customers with sufficient follow-up.
- Examined purchase intervals, observed customer lifespan, tenure, inactivity and historical reactivation.
- Combined lifecycle features with RFM segments to develop descriptive retention strategies.

### Key Findings

| Metric | Result |
|---|---:|
| Total Customers | 5,878 |
| Repeat Customers | 4,255 |
| One-Time Customers | 1,623 |
| Overall Repeat Purchase Rate | 72.39% |
| 30-Day Repeat Purchase Rate | 23.23% |
| 60-Day Repeat Purchase Rate | 38.20% |
| 90-Day Repeat Purchase Rate | 47.07% |
| Month 1 Customer Retention | 23.45% |
| Month 3 Customer Retention | 24.86% |
| Month 6 Customer Retention | 22.08% |
| Month 12 Customer Retention | 22.69% |
| Month 12 Revenue Retention | 33.50% |
| Median Purchase Interval | 24.74 days |
| Median Observed Customer Lifespan | 221 days |
| Active Customers | 1,628 |
| Long-Term Inactive Customers | 2,401 |
| Repeat Customers Returning After 90+ Days | 3,056 |

### Retention Visualizations

#### Customer Retention Heatmap

![Customer Retention Heatmap](reports/figures/customer_retention_heatmap.png)

#### Revenue Retention Heatmap

![Revenue Retention Heatmap](reports/figures/revenue_retention_heatmap.png)

#### Repeat Purchase Behaviour

![Repeat Purchase Rate](reports/figures/repeat_purchase_rate.png)

#### Customer Inactivity Distribution

![Customer Inactivity Distribution](reports/figures/customer_inactivity_distribution.png)

#### Segment-Wise Retention

![Segment Repeat Purchase Rate](reports/figures/segment_repeat_purchase_rate.png)

### Business Recommendations

- Encourage one-time buyers to make additional purchases within 90 days.
- Provide loyalty rewards and VIP benefits to Champions.
- Test targeted win-back campaigns for At-Risk Customers.
- Personalize purchase reminders based on customer purchasing intervals.
- Use cost-effective reactivation strategies for inactive customers.
- Review cancellation history for Low Net Value / Review customers.

### Deliverables

- Retention and cohort analysis notebook.
- Seven aggregate CSV reports and five PNG visualizations.
- Customer-level retention features: 5,878 rows and 11 columns, stored locally in `data/processed/customer_retention_features.csv`.
- All 13 exported files passed existence and nonempty-file checks.

### Analytical Limitations

- First observed purchase may not represent actual customer acquisition.
- December 2011 is incomplete; later cohort ages contain fewer eligible cohorts.
- Inactivity does not establish permanent churn, and historical reactivation counts do not estimate future return probabilities.
- Revenue retention uses gross purchase value, not profit or net revenue.
- Full-period RFM and lifecycle features are descriptive and must be recalculated at historical cutoff dates for churn modeling to avoid leakage.
- Campaign recommendations require experimental validation.
- The exported KPI summary and some visualizations use static verified values; dynamic generation is planned for dashboard integration.

## Phase 6 – Customer Churn Prediction

**Notebook:** `notebooks/06_customer_churn_prediction.ipynb`

Developed an explainable customer churn classification model using historical retail transactions and a 90-day prediction horizon.

### Target Definition and Temporal Validation

- Churn = 1 when an existing customer makes no positive purchase in the 90 days following a historical cutoff; otherwise Churn = 0.
- Constructed customer snapshots using only transactions strictly before each cutoff. Labels use the subsequent 90-day window.
- Used eight monthly training cutoffs, one validation cutoff and one held-out historical test cutoff, with non-overlapping label windows across the three splits.
- Included only customers observed before each cutoff; new customers appearing in the prediction window are excluded from that snapshot.
- Fitted preprocessing and models on training data, selected models and thresholds using validation data, and evaluated the locked model on the test period.

| Dataset | Cutoff dates | Customer snapshots |
|---|---|---:|
| Training | June 2010 – January 2011 (monthly) | 28,269 |
| Validation | 2011-04-01 | 4,716 |
| Test | 2011-07-01 | 5,041 |
| Total labeled snapshots | | 38,026 |
| Final scoring (unlabeled) | 2011-12-10 | 5,878 |

Customers can appear at multiple historical cutoffs; snapshots are not independent unique customers.

### Feature Engineering and Preprocessing

Engineered 38 numerical features covering recency, frequency, tenure, gross and net spending, cancellation behavior, purchase intervals, recent activity windows (30/60/90/180 days), product diversity and purchase trends.

- Applied log1p to 26 nonnegative features and signed log1p to four signed features; eight features were left unlogged.
- Applied a training-fitted StandardScaler and preserved feature order in the saved configuration.
- Validated missing values, infinite values, duplicate customer-cutoff pairs and historical feature boundaries.

### Model Selection and Hyperparameter Tuning

Compared five initial approaches: majority-class baseline, recency baseline, Logistic Regression, Random Forest and XGBoost.

| Model | Configurations tested | Tuned validation ROC-AUC |
|---|---:|---:|
| Logistic Regression | 12 | 0.7974 |
| Random Forest | 48 | 0.7925 |
| XGBoost | 36 | 0.7918 |
| Total | 96 | |

Selected Logistic Regression (C = 0.001, class_weight = None) based on validation ROC-AUC. Evaluated 17 classification thresholds from 0.10 to 0.90 and selected 0.40 to prioritize recall while accepting additional false positives. This is a validation-based tradeoff, not a proven financial optimum.

### Final Historical Test Performance

| Metric | Result |
|---|---:|
| Accuracy | 77.58% |
| Precision | 77.61% |
| Recall | 92.78% |
| F1-Score | 84.52% |
| Balanced Accuracy | 70.46% |
| ROC-AUC | Approximately 0.8211 |
| Classification threshold | 0.40 |
| Test customers | 5,041 |

The model identified 3,085 of 3,325 actual churn cases, missed 240, and incorrectly flagged 890 non-churn customers. There were 826 true negatives.

### Model Explainability

Analyzed Logistic Regression coefficients and SHAP explanations on the validation set. Verified SHAP additivity and examined both global feature importance and individual high- and low-risk examples.

| Feature | Mean absolute SHAP value |
|---|---:|
| ActiveMonths | 0.2193 |
| MaximumPurchaseInterval | 0.2164 |
| OrdersLast180Days | 0.1341 |
| Frequency | 0.1105 |
| OrdersLast90Days | 0.1062 |

Feature importance describes model behavior, not causal effects.

### Final Customer Risk Predictions

Generated scores for all 5,878 observed customers as of December 10, 2011, for the following 90 days.

| Risk category | Score range | Customers | Customer share | Recommended strategy |
|---|---|---:|---:|---|
| Low Risk | 0–<0.40 | 1,426 | 24.26% | Loyalty and engagement |
| Medium Risk | 0.40–<0.60 | 942 | 16.03% | Personalized reminders |
| High Risk | 0.60–<0.80 | 1,967 | 33.46% | Targeted retention offers |
| Critical Risk | 0.80–1.00 | 1,543 | 26.25% | Selective win-back campaigns |

- Predicted churn: 4,452 customers (75.74%); predicted non-churn: 1,426 (24.26%).
- High and critical risk: 3,510 customers (59.71%).
- Predicted churn customers account for £4,115,607.11 (25.17%) of £16,351,040.96 in historical net monetary value.
- Historical spending is not predicted future revenue loss. Future value and intervention cost will be considered in subsequent phases.

### Churn Visualizations

#### Initial Model Comparison

![Initial Model Comparison](reports/figures/churn_model_comparison.png)

#### Tuned Model Comparison

![Tuned Model Comparison](reports/figures/churn_tuned_model_comparison.png)

#### Threshold Optimization

![Threshold Optimization](reports/figures/churn_threshold_optimization.png)

#### Final Test Confusion Matrix

![Final Test Confusion Matrix](reports/figures/churn_test_confusion_matrix.png)

#### SHAP Feature Importance

![SHAP Feature Importance](reports/figures/churn_shap_feature_importance.png)

#### Customer Risk Distribution

![Customer Risk Distribution](reports/figures/churn_risk_distribution.png)

### Saved Artifacts and Reproducibility

| Artifact | Location |
|---|---|
| Trained Logistic Regression | `models/churn_logistic_model.pkl` |
| Fitted scaler | `models/churn_scaler.pkl` |
| Preprocessing configuration | `models/churn_preprocessing_config.json` |
| Customer predictions (5,878 × 47) | `data/processed/customer_churn_predictions.csv` |
| Aggregate reports (14 CSVs) | `reports/churn/` |
| Visualizations (6 PNGs) | `reports/figures/` |

All 24 exported files passed existence and nonempty-file checks. Reloaded model, scaler and configuration reproduced all 5,878 predictions with zero observed probability difference. This verifies reproducibility on prepared features, not predictive accuracy.

Customer-level datasets and trained models are intended to remain local under the existing ignore rules. To regenerate them, obtain the source dataset, install the dependencies and execute the notebooks in order. A standalone raw-transaction inference pipeline is not yet provided.

### Limitations

- The 90-day inactivity definition is an operational proxy, not permanent churn; the horizon has not been established as optimal.
- The final December 2011 scores have no observed future labels in this dataset.
- Model probabilities have not been separately calibrated, and risk bands are manually defined.
- Evaluation uses one held-out historical cutoff; performance may change over time.
- The dataset has no campaign response labels, so proposed interventions are not experimentally validated.
- Historical net monetary value is not profit or future customer lifetime value.

## Project Structure

```text
RetainIQ/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   ├── 04_rfm_customer_segmentation.ipynb
│   ├── 05_retention_cohort_analysis.ipynb
│   └── 06_customer_churn_prediction.ipynb
├── src/
├── models/
├── reports/
│   ├── eda/
│   │   ├── business_kpis.csv
│   │   ├── monthly_sales.csv
│   │   ├── yearly_sales.csv
│   │   ├── country_sales.csv
│   │   ├── product_sales.csv
│   │   ├── customer_spending.csv
│   │   ├── customer_cancellation_summary.csv
│   │   └── cancellation_categories.csv
│   ├── segmentation/
│   │   └── segment_business_summary.csv
│   ├── retention/
│   │   ├── retention_kpis.csv
│   │   ├── customer_retention_matrix.csv
│   │   ├── revenue_retention_matrix.csv
│   │   ├── monthly_acquisition.csv
│   │   ├── cohort_sizes.csv
│   │   ├── reactivation_summary.csv
│   │   └── segment_retention_summary.csv
│   ├── churn/
│   │   ├── churn_prediction_summary.csv
│   │   ├── churn_risk_summary.csv
│   │   ├── churn_prediction_distribution.csv
│   │   ├── churn_feature_coefficients.csv
│   │   ├── churn_shap_feature_importance.csv
│   │   ├── churn_explainability_summary.csv
│   │   ├── churn_model_comparison.csv
│   │   ├── churn_logistic_tuning.csv
│   │   ├── churn_rf_tuning.csv
│   │   ├── churn_xgb_tuning.csv
│   │   ├── churn_tuned_model_comparison.csv
│   │   ├── churn_threshold_analysis.csv
│   │   ├── churn_final_threshold_comparison.csv
│   │   └── churn_final_model_performance.csv
│   └── figures/
│       ├── monthly_sales.png
│       ├── country_sales.png
│       ├── repeat_customers.png
│       ├── customer_spending.png
│       ├── gross_vs_net_sales.png
│       ├── cancellation_categories.png
│       ├── rfm_segment_distribution.png
│       ├── rfm_monetary_contribution.png
│       ├── rfm_pca_clusters.png
│       ├── customer_retention_heatmap.png
│       ├── revenue_retention_heatmap.png
│       ├── repeat_purchase_rate.png
│       ├── customer_inactivity_distribution.png
│       ├── segment_repeat_purchase_rate.png
│       ├── churn_model_comparison.png
│       ├── churn_tuned_model_comparison.png
│       ├── churn_threshold_optimization.png
│       ├── churn_test_confusion_matrix.png
│       ├── churn_shap_feature_importance.png
│       └── churn_risk_distribution.png
├── dashboard/
├── .gitignore
├── requirements.txt
└── README.md
```

Raw and processed datasets are excluded from version control to avoid committing large data files. Customer-level EDA exports are intended for local analysis.

## Next Phase

### Phase 7 – Customer Lifetime Value (CLV)

- Define future customer value and an appropriate prediction horizon.
- Prepare customer-level purchase and monetary features.
- Evaluate probabilistic CLV methods such as BG/NBD and Gamma-Gamma, subject to their assumptions.
- Validate forecasts against historical holdout data.
- Combine estimated customer value with churn risk for the planned retention decision engine.

## Author

Vinayak S Tatti
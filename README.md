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

**Currently used:** Python, Pandas, NumPy, Matplotlib, Seaborn, SciPy, Scikit-learn, Joblib, XGBoost, SHAP, Lifetimes, Dill, Autograd, Jupyter Notebook, Plotly, Streamlit, Git and GitHub.

**Planned:** SQL.

## Project Progress

- [x] Phase 1: Project Setup and Dataset Collection
- [x] Phase 2: Data Understanding and Cleaning
- [x] Phase 3: Exploratory Data Analysis
- [x] Phase 4: RFM and Customer Segmentation
- [x] Phase 5: Retention and Cohort Analysis
- [x] Phase 6: Churn Prediction
- [x] Phase 7: Customer Lifetime Value
- [x] Phase 8: Retention Decision Engine
- [x] Phase 9: Interactive Dashboard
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

## Phase 7 – Customer Lifetime Value (CLV)

Estimated future customer spending over a 90-day horizon using purchase behaviour and cancellation history.

### Methodology

- Aggregated 36,969 purchase invoices into 33,107 customer purchase days for 5,878 customers.
- Engineered frequency (repeat purchase days), recency (days between first and last purchase), T (customer age) and average repeat-day monetary value, excluding the first purchase.
- Fitted BG/NBD on all 5,878 customers and Gamma-Gamma on 4,189 repeat-day customers. Both final models used zero penalization; Gamma-Gamma q = 3.4841 satisfies the finite population mean condition.
- Compared five forecasting strategies using historical temporal evaluation. Selected Recency_Adjusted with a 90-day recency half-life based on the lowest evaluation RMSE.
- Refit probabilistic models using history strictly before December 10, 2011, and forecast the following 90 days (ending March 9, 2012, exclusive).
- Adjusted gross forecasts using customer-specific historical cancellation rates capped at 100%.
- Segmented customers using the 50th, 75th and 90th percentiles of positive adjusted CLV, with separate single-day and cancellation-review groups.

### Temporal Strategy Comparison

| Strategy | MAE (£) | RMSE (£) | Aggregate Bias |
|---|---:|---:|---:|
| Recency_Adjusted | 255.33 | 1,309.89 | -23.38% |
| Hybrid_Balanced | 264.46 | 1,316.50 | -17.39% |
| Hybrid_RMSE | 275.15 | 1,327.39 | -11.39% |
| BGNBD_Historical | 291.68 | 1,348.39 | -3.40% |
| BGNBD_GammaGamma | 296.20 | 1,360.99 | -2.99% |

The comparison covers 5,041 customers. Hybrid_RMSE won on validation, while Recency_Adjusted won on the subsequent historical evaluation. Because the latter results were used for strategy selection, no untouched final test remains. These metrics describe historical gross spending forecasts, not independently validated cancellation-adjusted forecasts.

### Final Business KPIs

| Metric | Result |
|---|---:|
| Customers | 5,878 |
| Prediction horizon | 90 days |
| Expected purchase days (BG/NBD) | 4,654.09 |
| Gross CLV | £2,013,822.10 |
| Expected cancellation deduction | £145,935.76 |
| Cancellation-adjusted CLV | £1,867,886.34 |
| Alternative adjusted probabilistic CLV | £2,182,290.96 |
| Cancellation adjustment impact | 7.25% |
| Average adjusted CLV | £317.78 |
| Median adjusted CLV | £26.78 |
| Positive adjusted CLV customers | 4,184 |
| Zero adjusted CLV customers | 1,694 |
| VIP and high-value customers | 1,046 |
| VIP and high-value contribution | 84.55% |
| Top 20% customer contribution | 86.93% |

### Customer Value Segmentation

Positive adjusted CLV percentile thresholds: p50 = £108.03, p75 = £365.41, p90 = £898.57 (rounded for display).

| Segment | Customers | Adjusted CLV Contribution | Recommended Action |
|---|---:|---:|---|
| VIP Value | 419 | 65.45% | Personalized retention and premium support |
| High Value | 627 | 19.10% | Loyalty rewards and targeted offers |
| Medium Value | 1,046 | 12.11% | Cross-selling and frequency improvement |
| Low Value | 2,092 | 3.34% | Low-cost automated engagement |
| Single-Day / Uncertain | 1,689 | 0.00% | Encourage a second purchase |
| Cancellation Review | 5 | 0.00% | Review cancellation history |

### Business Insights

- VIP and high-value customers represent 17.80% of customers and £1,579,326.02 in predicted adjusted value (84.55% of the total).
- The top 1% of customers account for 35.72% of predicted adjusted value.
- Customer 16446 falls from £73,038.54 gross forecast to zero adjusted value because of historical cancellations, illustrating the importance of reviewing exceptional purchases.
- Single-day customers receive zero primary forecasts but collectively have £151,958.05 in alternative adjusted probabilistic forecasts; zero primary value does not establish zero future spending.
- Combine predicted value with churn risk and intervention cost in Phase 8; proposed campaigns require validation.

### Business Visualization

![90-Day Customer Lifetime Value Analysis](reports/figures/clv_retainiq_90_day_customer_lifetime_value_analysis.png)

### Saved Artifacts and Reproducibility

| Artifact | Location |
|---|---|
| Customer predictions (5,878 × 33) | `data/processed/customer_clv_predictions.csv` |
| Business KPIs | `reports/clv/clv_business_kpis.csv` |
| Business insights | `reports/clv/clv_business_insights.csv` |
| Model limitations | `reports/clv/clv_model_limitations.csv` |
| Segment summary | `reports/clv/clv_segment_summary.csv` |
| Concentration summary | `reports/clv/clv_concentration_summary.csv` |
| BG/NBD model | `models/clv_bgnbd_model.pkl` |
| Gamma-Gamma model | `models/clv_gamma_gamma_model.pkl` |
| Model configuration | `models/clv_model_config.json` |
| Business visualization | `reports/figures/clv_retainiq_90_day_customer_lifetime_value_analysis.png` |

All ten artifacts passed existence and nonempty-file checks. Models were serialized using Dill because standard Joblib serialization could not pickle the fitted BG/NBD object's local lambda. Reloaded models reproduced expected purchase days, monetary estimates and probabilistic gross CLV for all 5,878 customers. This verifies reproducibility of the probabilistic components, not future predictive accuracy or independent verification of the complete decision pipeline. Only load trusted serialized models.

### Limitations

- CLV is a 90-day spending estimate, not complete lifetime profit or discounted cash flow.
- The primary strategy assigns zero to single-day customers and underestimated aggregate gross spending by 23.38% in historical evaluation.
- Historical cancellation rates are assumed to remain relevant; the adjustment is a heuristic rather than a validated cancellation forecast.
- No untouched final test remains after strategy selection; external validation is needed.
- Actual spending after the final prediction date is unavailable.
- Customer value concentration depends on model assumptions and exceptional historical purchases.
- Customer-level predictions and trained models remain local under existing ignore rules.

## Phase 8 – Retention Decision Engine

**Notebook:** `notebooks/08_retention_decision_engine.ipynb`

Integrated predictive analytics with business rules and Mixed-Integer Linear Programming (MILP) to recommend customer-specific retention actions under a fixed campaign budget.

### Decision Pipeline

1. Merge RFM segmentation, retention features, churn scores and 90-day CLV predictions by customer ID.
2. Construct risk-value matrices and retention priority scores for 5,878 customers.
3. Use adjusted CLV as an opportunity-value proxy, with alternative probabilistic estimates for single-day customers and mandatory review for exceptional cancellation cases.
4. Define nine actions, eligibility rules, campaign costs and simulated incremental revenue uplift.
5. Calculate candidate-level financial estimates and optimize campaign allocation using SciPy MILP.
6. Compare four baseline strategies, evaluate three financial scenarios and test sensitivity to assumptions and budget.
7. Export customer decisions, aggregate reports, configuration and a reusable optimization module.

### Financial Framework

- Adjusted uplift = assumed campaign uplift × risk multiplier × value multiplier.
- Expected incremental revenue = opportunity value × adjusted uplift.
- Expected contribution = incremental revenue × assumed contribution margin (30% in the primary scenario).
- Expected net benefit = expected contribution − campaign cost.
- Expected ROI (%) = expected net benefit / campaign cost × 100, where cost is positive.

The opportunity value is a forecasting proxy, not guaranteed recoverable revenue. Uplift and multipliers are simulated assumptions, not causal estimates learned from campaign responses.

### MILP Budget Optimization

The optimization maximizes total simulated expected net benefit using binary customer-action decisions. Each customer receives exactly one eligible action, total campaign cost cannot exceed the available budget, unprofitable active campaigns are filtered, and mandatory manual reviews are preserved. No intervention has zero cost and benefit.

- Candidate customer-action records: 23,739
- Unique customers: 5,878
- Primary budget: £10,000
- Solver status: successful; reported MIP gap: 0.00
- Best evaluated baseline: Value-Based strategy

### Final Simulated Business KPIs

| Metric | Result |
|---|---:|
| Total customers | 5,878 |
| Active campaign customers | 4,682 |
| No intervention | 1,191 |
| Mandatory manual reviews | 5 |
| Campaign coverage | 79.65% |
| Available budget | £10,000.00 |
| Campaign cost | £9,999.90 |
| Remaining budget | £0.10 |
| Expected incremental revenue | £179,378.00 |
| Expected contribution | £53,813.40 |
| Expected net benefit | £43,813.50 |
| Expected ROI | 438.14% |
| Best baseline net benefit | £41,900.53 |
| Additional net benefit over best baseline | £1,912.97 |
| Baseline improvement | 4.57% |
| Unconstrained net benefit | £43,880.13 |
| Unconstrained net benefit preserved | 99.85% |

### Selected Campaign Actions

| Action | Customers |
|---|---:|
| Personalized Reminder | 2,104 |
| Automated Email | 1,559 |
| No Intervention | 1,191 |
| Second Purchase Offer | 299 |
| Discount Coupon | 273 |
| Premium Support | 241 |
| Loyalty Rewards | 203 |
| Manual Review | 5 |
| Personalized Win-Back | 3 |

### Scenario and Sensitivity Analysis

| Scenario | Expected net benefit (rounded) |
|---|---:|
| Pessimistic | £7,096 |
| Realistic | £43,814 |
| Optimistic | £80,270 |

| Available budget | Optimized net benefit (rounded) | Active campaign coverage |
|---|---:|---:|
| £1,000 | £30,295 | 38.52% |
| £2,500 | £37,074 | 51.97% |
| £10,000 | £43,814 | 79.65% |
| £20,000 | £43,880 | 80.64% |
| £30,000 | £43,880 | 80.64% |

- Break-even incremental revenue: £33,333.00.
- Break-even campaign effectiveness: 18.58% of assumed base effectiveness.
- Break-even contribution margin: 5.57%.
- Effectiveness, margin and cost sensitivity hold decisions fixed; budget sensitivity reoptimizes decisions.
- Under the modeled assumptions, increasing the budget beyond £10,000 produces little additional benefit.

### Business Dashboard

![Retention Decision Engine Business Dashboard](reports/figures/decision_engine_final_business_dashboard.png)

### Business Recommendations

- Evaluate campaign costs and expected contribution together rather than ranking customers solely by churn risk or value.
- Prioritize cost-effective personalized engagement and selective premium support.
- Avoid unnecessary interventions and review exceptional cancellation histories separately.
- Validate uplift through randomized A/B tests before using the simulated financial estimates for operational decisions.

### Saved Artifacts and Reproducibility

| Artifact | Location |
|---|---|
| Unified customer intelligence (5,878 × 65) | `data/processed/customer_intelligence.csv` |
| Final customer decisions (5,878 × 41) | `data/processed/customer_retention_decisions.csv` |
| Campaign candidates (23,739 × 40) | `data/processed/retention_campaign_candidates.csv` |
| Aggregate reports (25 CSVs) | `reports/decision_engine/` |
| Verified visualizations (4 PNGs) | `reports/figures/` |
| Reusable optimization engine | `src/retention_decision_engine.py` |
| Configuration | `models/decision_engine_config.json` |

The reusable function `optimize_retention_campaigns(candidates, budget)` supports custom budgets using prepared candidate records. Testing with the saved candidate CSV reproduced all 5,878 customer decisions and the original financial metrics. Final decision validation passed 25/25 checks, aggregate export validation passed 11/11, and saved-dataset integration passed 10/10. All 34 inventoried artifacts were verified.

### Assumptions and Limitations

- Historical retail transactions are real; churn and CLV are predictive estimates, not observed future outcomes.
- Campaign effectiveness, costs and risk/value multipliers are assumed; actual customer response data is unavailable.
- A uniform 30% contribution margin is assumed in the primary scenario.
- Churn scores are not separately calibrated; 90-day inactivity does not establish permanent churn.
- Single-day customer forecasts and historical cancellation adjustments are uncertain.
- The optimization permits one action per customer and does not model all operational capacity or contact constraints.
- Historical UK retail behavior may not generalize to current businesses.
- Individual sensitivity tests do not capture all joint uncertainty.
- The reported ROI and net benefit are simulated, not realized business profits. Reproducibility and solver success do not establish real-world effectiveness.
- Customer-level datasets and generated configuration remain local under existing ignore rules; the reusable source module and aggregate reports are intended for version control.

## Phase 9 – Interactive Streamlit Dashboard

Developed a multi-page business intelligence application integrating the analytical and predictive outputs of Phases 1–8 for 5,878 customers.

### Dashboard Modules

| Module | Functionality |
|---|---|
| Executive Overview | Business KPIs and executive insights |
| Sales Analytics | Sales trends, products and geographical performance |
| Customer Segmentation | RFM and K-Means segmentation |
| Retention Analysis | Cohorts, repeat purchases and lifecycle analysis |
| Churn Intelligence | 90-day inactivity predictions and risk analysis |
| Customer Lifetime Value | Forecast customer spending and value segments |
| Customer Explorer | Individual customer intelligence and recommendations |
| Retention Campaigns | Campaign allocations and simulated profitability |
| Budget Optimization | Live MILP optimization using prepared campaign candidates |
| Scenario & Sensitivity | Financial simulations and break-even analysis |
| System Health | Dataset integrity and business consistency validation |

### Key Features

- Interactive Plotly charts, KPI cards, filters and customer search.
- Centralized data loading, caching and reusable dashboard components.
- Live budget optimization and interactive financial sensitivity simulation.
- CSV report downloads and system validation.
- Historical snapshot dated December 10, 2011, with a 90-day prediction horizon and GBP reporting.

### Application Testing

| Validation category | Result |
|---|---|
| Initial automated dashboard tests | 10/10 passed |
| Data and KPI consistency | 32/32 passed |
| Filters and customer search | 12/12 passed (manual) |
| Live budget optimization | 11/11 passed (manual) |
| Financial simulator | 15/15 passed (manual) |
| CSV downloads | Manually verified |
| Final automated application verification | 11/11 passed |
| System Health | 43/43 passed |

Updated 60 deprecated Streamlit parameter occurrences and successfully reran the main application and all ten business pages. Environment dependency and syntax checks also passed. These checks verify local application behavior, not production readiness or predictive accuracy.

### Run the Dashboard Locally

From the project root, install dependencies and regenerate the required datasets and configuration by executing the Phase 1–8 notebooks in order using the original dataset. Then launch:

```bash
python -m streamlit run dashboard/app.py
```

Open http://localhost:8501 in your browser.

### Limitations

- Churn represents predicted 90-day purchase inactivity, not permanent customer loss.
- CLV is a forecast of spending, not lifetime profit.
- Campaign effectiveness, incremental revenue, net benefit and ROI are simulated, not experimentally validated or realized outcomes.
- The financial simulator holds campaign assignments fixed; live budget optimization recomputes assignments using prepared candidates.
- Generated customer-level datasets and model artifacts remain local under existing ignore rules. A fresh clone requires artifact regeneration before the dashboard can run.
- Deployment and reproducibility improvements remain for Phase 10.

**Phase 9 status:** Dashboard implementation and local testing completed.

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
│   ├── 06_customer_churn_prediction.ipynb
│   ├── 07_customer_lifetime_value.ipynb
│   └── 08_retention_decision_engine.ipynb
├── src/
│   └── retention_decision_engine.py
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
│   ├── clv/
│   │   ├── clv_business_kpis.csv
│   │   ├── clv_business_insights.csv
│   │   ├── clv_model_limitations.csv
│   │   ├── clv_segment_summary.csv
│   │   └── clv_concentration_summary.csv
│   ├── decision_engine/ (25 aggregate CSV reports)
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
│       ├── churn_risk_distribution.png
│       ├── clv_retainiq_90_day_customer_lifetime_value_analysis.png
│       └── decision_engine_*.png (Phase 8 visualizations)
├── dashboard/
│   ├── app.py
│   ├── components/
│   ├── pages/ (10 business pages)
│   └── utils/
├── .streamlit/
├── .gitignore
├── requirements.txt
└── README.md
```

Raw and processed datasets are excluded from version control to avoid committing large data files. Customer-level EDA exports are intended for local analysis.

## Next Phase

### Phase 10 – Deployment and Documentation

- Prepare a reproducible application setup and artifact regeneration workflow.
- Review deployment dependencies, data handling and configuration.
- Deploy the dashboard and verify its behavior in the target environment.
- Document setup instructions, limitations and deployment details.

## Author

Vinayak S Tatti
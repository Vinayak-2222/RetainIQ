from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports" / "churn"
FIGURES = ROOT / "reports" / "figures"

RISK_ORDER = [
    "Low Risk",
    "Medium Risk",
    "High Risk",
    "Critical Risk"
]

RISK_COLORS = {
    "Low Risk": "#16A34A",
    "Medium Risk": "#EAB308",
    "High Risk": "#F97316",
    "Critical Risk": "#DC2626"
}


# --------------------------------------------------
# Data loading
# --------------------------------------------------

@st.cache_data
def load_churn_data():
    return pd.read_csv(
        DATA / "customer_churn_predictions.csv",
        dtype={"Customer ID": str}
    )


@st.cache_data
def load_report(filename):
    return pd.read_csv(REPORTS / filename)


def money(value):
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:,.2f}M"
    return f"£{value:,.2f}"


def download_csv(label, data, filename):
    st.download_button(
        label,
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        width="stretch"
    )


def render():

    # --------------------------------------------------
    # Page header
    # --------------------------------------------------

    st.title("Churn Intelligence")

    st.caption(
        "Identify customers at risk of inactivity using "
        "machine learning-powered churn predictions."
    )

    st.divider()

    st.caption(
        "Historical snapshot: 10 December 2011 | "
        "Model: Logistic Regression | "
        "Prediction horizon: 90 days"
    )

    try:
        df = load_churn_data()

        performance = load_report(
            "churn_final_model_performance.csv"
        )

        model_comparison = load_report(
            "churn_model_comparison.csv"
        )

        tuned_comparison = load_report(
            "churn_tuned_model_comparison.csv"
        )

        threshold_report = load_report(
            "churn_threshold_analysis.csv"
        )

        shap_report = load_report(
            "churn_shap_feature_importance.csv"
        )

        coefficients = load_report(
            "churn_feature_coefficients.csv"
        )

    except (FileNotFoundError, ValueError) as error:
        st.error(f"Unable to load churn data: {error}")
        return

    df["PredictionStatus"] = df["PredictedChurn"].map({
        0: "Predicted Non-Churn",
        1: "Predicted Churn"
    })

    # --------------------------------------------------
    # Filters
    # --------------------------------------------------

    st.subheader("Churn Filters")

    col1, col2 = st.columns(2)

    with col1:
        selected_risks = st.multiselect(
            "Risk Categories",
            RISK_ORDER,
            default=RISK_ORDER
        )

    with col2:
        statuses = [
            "Predicted Non-Churn",
            "Predicted Churn"
        ]

        selected_statuses = st.multiselect(
            "Prediction Status",
            statuses,
            default=statuses
        )

    probability_range = st.slider(
        "Churn Probability Range",
        min_value=0.0,
        max_value=100.0,
        value=(0.0, 100.0),
        step=1.0,
        format="%.0f%%"
    )

    filtered = df[
        df["RiskCategory"].isin(selected_risks)
        & df["PredictionStatus"].isin(selected_statuses)
        & df["ChurnProbability"].between(
            probability_range[0] / 100,
            probability_range[1] / 100
        )
    ].copy()

    if filtered.empty:
        st.warning("No customers match the selected filters.")
        return

    st.caption(
        f"Showing {len(filtered):,} of {len(df):,} customers"
    )

    st.divider()

    # --------------------------------------------------
    # Churn overview
    # --------------------------------------------------

    st.subheader("Churn Overview")

    total = len(filtered)

    churned = int(filtered["PredictedChurn"].sum())

    non_churned = total - churned

    churn_rate = churned / total * 100

    average_probability = (
        filtered["ChurnProbability"].mean() * 100
    )

    churn_revenue = filtered.loc[
        filtered["PredictedChurn"] == 1,
        "NetMonetary"
    ].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Customers",
        f"{total:,}",
        border=True
    )

    col2.metric(
        "Predicted Churn",
        f"{churned:,}",
        border=True
    )

    col3.metric(
        "Predicted Non-Churn",
        f"{non_churned:,}",
        border=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Predicted Churn Rate",
        f"{churn_rate:.2f}%",
        border=True
    )

    col2.metric(
        "Average Churn Probability",
        f"{average_probability:.2f}%",
        border=True
    )

    col3.metric(
        "Historical Net Revenue of Predicted Churn",
        money(churn_revenue),
        border=True
    )

    st.caption(
        "Predicted churn means no purchase expected within "
        "the next 90 days. Historical revenue is not a "
        "forecast of future revenue loss. Model probabilities "
        "have not been independently calibrated."
    )

    st.divider()

    # --------------------------------------------------
    # Prediction and risk distributions
    # --------------------------------------------------

    st.subheader("Churn Prediction Analysis")

    distribution = (
        filtered["PredictionStatus"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Customers")
    )

    risk_summary = (
        filtered.groupby("RiskCategory")
        .agg(
            Customers=("Customer ID", "count"),
            AverageChurnProbability=(
                "ChurnProbability", "mean"
            ),
            AverageRecency=("Recency", "mean"),
            AverageFrequency=("Frequency", "mean"),
            AverageNetMonetary=("NetMonetary", "mean"),
            TotalNetMonetary=("NetMonetary", "sum")
        )
        .reindex(RISK_ORDER)
        .dropna(subset=["Customers"])
        .reset_index()
    )

    risk_summary["Customers"] = (
        risk_summary["Customers"].astype(int)
    )

    risk_summary["CustomerPercentage"] = (
        risk_summary["Customers"] / total * 100
    )

    risk_summary["AverageChurnProbability"] *= 100

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            distribution,
            names="Status",
            values="Customers",
            hole=0.55,
            title="Predicted Churn Distribution",
            color="Status",
            color_discrete_map={
                "Predicted Churn": "#DC2626",
                "Predicted Non-Churn": "#16A34A"
            }
        )

        fig.update_traces(
            textinfo="percent+label"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with col2:

        fig = px.bar(
            risk_summary,
            x="RiskCategory",
            y="Customers",
            color="RiskCategory",
            color_discrete_map=RISK_COLORS,
            category_orders={
                "RiskCategory": RISK_ORDER
            },
            text="Customers",
            title="Customer Risk Distribution"
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Risk Category"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.divider()

    # --------------------------------------------------
    # Churn probability distribution
    # --------------------------------------------------

    st.subheader("Churn Probability Distribution")

    filtered["ChurnProbabilityPercent"] = (
        filtered["ChurnProbability"] * 100
    )

    fig = px.histogram(
        filtered,
        x="ChurnProbabilityPercent",
        color="RiskCategory",
        color_discrete_map=RISK_COLORS,
        category_orders={
            "RiskCategory": RISK_ORDER
        },
        nbins=40,
        title="Distribution of Customer Churn Scores",
        labels={
            "ChurnProbabilityPercent":
                "Churn Probability (%)"
        }
    )

    fig.add_vline(
        x=40,
        line_dash="dash",
        line_color="#334155",
        annotation_text="Decision threshold: 40%"
    )

    fig.update_layout(
        yaxis_title="Customers",
        bargap=0.05
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "Low Risk: below 40% | Medium Risk: 40–<60% | "
        "High Risk: 60–<80% | Critical Risk: 80–100%"
    )

    st.divider()

    # --------------------------------------------------
    # Revenue associated with churn risk
    # --------------------------------------------------

    st.subheader("Revenue Exposure Analysis")

    fig = px.bar(
        risk_summary,
        x="RiskCategory",
        y="TotalNetMonetary",
        color="RiskCategory",
        color_discrete_map=RISK_COLORS,
        category_orders={
            "RiskCategory": RISK_ORDER
        },
        title="Historical Net Revenue by Risk Category",
        labels={
            "TotalNetMonetary": "Net Revenue (GBP)",
            "RiskCategory": "Risk Category"
        }
    )

    fig.update_layout(
        showlegend=False,
        yaxis_tickprefix="£"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.dataframe(
        risk_summary.round(2),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Revenue exposure represents historical customer "
        "spending, not confirmed future financial losses."
    )

    st.divider()

    # --------------------------------------------------
    # Model performance
    # --------------------------------------------------

    st.subheader("Machine Learning Model Performance")

    st.info(
        "Model evaluation and explainability reports use "
        "the original evaluation datasets. Customer filters "
        "do not change these results."
    )

    test = performance.loc[
        performance["Dataset"] == "Test"
    ].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Test Accuracy",
        f"{test['Accuracy']:.2%}",
        border=True
    )

    col2.metric(
        "Test Precision",
        f"{test['Precision']:.2%}",
        border=True
    )

    col3.metric(
        "Test Recall",
        f"{test['Recall']:.2%}",
        border=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "F1 Score",
        f"{test['F1Score']:.2%}",
        border=True
    )

    col2.metric(
        "ROC-AUC",
        f"{test['ROC_AUC']:.4f}",
        border=True
    )

    col3.metric(
        "PR-AUC",
        f"{test['PR_AUC']:.4f}",
        border=True
    )

    st.dataframe(
        performance.round(4),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "The model uses 38 input features and a "
        "validation-selected classification threshold of 0.40."
    )

    # --------------------------------------------------
    # Confusion matrix
    # --------------------------------------------------

    st.subheader("Test Confusion Matrix")

    confusion_path = (
        FIGURES / "churn_test_confusion_matrix.png"
    )

    if confusion_path.exists():
        st.image(
            str(confusion_path),
            width="stretch"
        )
    else:
        st.warning("Confusion matrix figure unavailable.")

    st.divider()

    # --------------------------------------------------
    # Model comparison
    # --------------------------------------------------

    st.subheader("Model Comparison")

    tab1, tab2 = st.tabs([
        "Original Models",
        "Tuned Models"
    ])

    for tab, comparison in [
        (tab1, model_comparison),
        (tab2, tuned_comparison)
    ]:

        with tab:

            fig = px.bar(
                comparison.sort_values("ROC_AUC"),
                x="ROC_AUC",
                y="Model",
                orientation="h",
                color="Model",
                text_auto=".4f",
                title="Validation ROC-AUC Comparison"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_range=[0, 1]
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.dataframe(
                comparison.round(4),
                hide_index=True,
                width="stretch"
            )

    st.divider()

    # --------------------------------------------------
    # Threshold optimization
    # --------------------------------------------------

    st.subheader("Classification Threshold Analysis")

    fig = px.line(
        threshold_report,
        x="Threshold",
        y=[
            "Accuracy",
            "Precision",
            "Recall",
            "F1Score"
        ],
        markers=True,
        title="Validation Performance Across Thresholds"
    )

    fig.add_vline(
        x=0.40,
        line_dash="dash",
        line_color="#0F766E",
        annotation_text="Selected: 0.40"
    )

    fig.update_layout(
        yaxis_title="Performance Score",
        yaxis_tickformat=".0%",
        legend_title="Metric"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "The 0.40 threshold was selected using validation "
        "data to prioritize identifying customers at risk. "
        "The final test dataset was not used to select it."
    )

    st.divider()

    # --------------------------------------------------
    # SHAP explainability
    # --------------------------------------------------

    st.subheader("Model Explainability")

    st.caption(
        "SHAP measures how strongly input features "
        "contribute to model predictions."
    )

    top_n = st.slider(
        "Number of Features",
        min_value=5,
        max_value=len(shap_report),
        value=10
    )

    top_features = (
        shap_report
        .nlargest(top_n, "MeanAbsoluteSHAP")
        .sort_values("MeanAbsoluteSHAP")
    )

    fig = px.bar(
        top_features,
        x="MeanAbsoluteSHAP",
        y="Feature",
        orientation="h",
        title="SHAP Feature Importance",
        color_discrete_sequence=["#0F766E"],
        labels={
            "MeanAbsoluteSHAP":
                "Mean Absolute SHAP Value"
        }
    )

    fig.update_layout(
        height=max(400, top_n * 28)
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "Feature importance explains model associations. "
        "It does not establish causal effects."
    )

    with st.expander("View Logistic Regression Coefficients"):

        fig = px.bar(
            coefficients
            .nlargest(15, "AbsoluteCoefficient")
            .sort_values("Coefficient"),
            x="Coefficient",
            y="Feature",
            orientation="h",
            color="Direction",
            color_discrete_map={
                "Increases Churn Risk": "#DC2626",
                "Decreases Churn Risk": "#16A34A"
            },
            title="Top 15 Model Coefficients"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.dataframe(
            coefficients.round(4),
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Coefficients represent associations in "
            "the transformed and standardized feature space."
        )

    st.divider()

    # --------------------------------------------------
    # Customer-level predictions
    # --------------------------------------------------

    st.subheader("Customer-Level Churn Predictions")

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search Customer ID",
            placeholder="Example: 12347"
        )

    with col2:

        sort_column = st.selectbox(
            "Sort Customers By",
            [
                "ChurnProbability",
                "NetMonetary",
                "Recency",
                "Frequency"
            ]
        )

    customer_view = filtered.copy()

    if search.strip():

        customer_view = customer_view[
            customer_view["Customer ID"].str.contains(
                search.strip(),
                regex=False,
                na=False
            )
        ]

    customer_view = customer_view.sort_values(
        sort_column,
        ascending=False
    )

    display_columns = [
        "Customer ID",
        "Recency",
        "Frequency",
        "NetMonetary",
        "ChurnProbability",
        "PredictionStatus",
        "RiskCategory"
    ]

    customer_table = customer_view[
        display_columns
    ].copy()

    customer_table["ChurnProbability"] *= 100

    st.caption(
        f"Matching customers: {len(customer_table):,}"
    )

    if customer_table.empty:

        st.warning("No matching customer IDs found.")

    else:

        st.dataframe(
            customer_table,
            hide_index=True,
            width="stretch",
            column_config={
                "Recency": "Recency (Days)",
                "Frequency": "Frequency (Orders)",
                "NetMonetary": st.column_config.NumberColumn(
                    "Historical Net Revenue",
                    format="£%.2f"
                ),
                "ChurnProbability":
                    st.column_config.ProgressColumn(
                        "Churn Probability",
                        min_value=0,
                        max_value=100,
                        format="%.2f%%"
                    ),
                "PredictionStatus": "Prediction",
                "RiskCategory": "Risk Category"
            }
        )

    st.divider()

    # --------------------------------------------------
    # Export reports
    # --------------------------------------------------

    st.subheader("Export Churn Reports")

    st.caption(
        "Customer and risk exports respect the selected "
        "filters. Model reports contain original results."
    )

    col1, col2 = st.columns(2)

    with col1:

        download_csv(
            "Download Customer Predictions",
            customer_view,
            "retainiq_churn_predictions.csv"
        )

        download_csv(
            "Download Model Performance",
            performance,
            "retainiq_churn_model_performance.csv"
        )

        download_csv(
            "Download SHAP Feature Importance",
            shap_report,
            "retainiq_churn_shap_importance.csv"
        )

    with col2:

        download_csv(
            "Download Risk Summary",
            risk_summary,
            "retainiq_churn_risk_summary.csv"
        )

        download_csv(
            "Download Model Comparison",
            tuned_comparison,
            "retainiq_churn_model_comparison.csv"
        )

        download_csv(
            "Download Threshold Analysis",
            threshold_report,
            "retainiq_churn_threshold_analysis.csv"
        )
render()
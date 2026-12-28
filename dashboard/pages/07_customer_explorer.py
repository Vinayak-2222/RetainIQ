
from pathlib import Path

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# =========================================================
# 1. CONFIGURATION
# =========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "processed"

PRIMARY = "#0F766E"
SECONDARY = "#0891B2"

RISK_COLORS = {
    "Low Risk": "#16A34A",
    "Medium Risk": "#EAB308",
    "High Risk": "#F97316",
    "Critical Risk": "#DC2626",
}


# =========================================================
# 2. DATA LOADING AND VALIDATION
# =========================================================

@st.cache_data(show_spinner=False)
def load_customer_data():

    intelligence = pd.read_csv(
        DATA_DIR / "customer_intelligence.csv",
        dtype={"Customer ID": str},
    )

    decisions = pd.read_csv(
        DATA_DIR / "customer_retention_decisions.csv",
        dtype={"Customer ID": str},
    )

    for df in [intelligence, decisions]:

        if df["Customer ID"].isna().any():
            raise ValueError("Missing customer IDs detected.")

        if df["Customer ID"].duplicated().any():
            raise ValueError("Duplicate customer IDs detected.")

    if set(intelligence["Customer ID"]) != set(decisions["Customer ID"]):
        raise ValueError("Customer IDs do not match across datasets.")

    shared_numeric = [
        "ChurnProbability",
        "OpportunityValue_90D",
        "RetentionPriorityScore",
    ]

    shared_categories = [
        "RiskCategory",
        "CLVSegment",
        "RetentionPriorityCategory",
    ]

    check = intelligence.merge(
        decisions,
        on="Customer ID",
        suffixes=("_intel", "_decision"),
        validate="one_to_one",
    )

    for col in shared_numeric:

        if not np.allclose(
            check[f"{col}_intel"],
            check[f"{col}_decision"],
            rtol=1e-8,
            atol=1e-8,
        ):
            raise ValueError(f"Inconsistent values: {col}")

    for col in shared_categories:

        if not check[f"{col}_intel"].equals(
            check[f"{col}_decision"]
        ):
            raise ValueError(f"Inconsistent categories: {col}")

    decision_columns = [
        "Customer ID",
        "ActionID",
        "CampaignAction",
        "CostPerCustomer",
        "AdjustedPessimisticUplift",
        "AdjustedRealisticUplift",
        "AdjustedOptimisticUplift",
        "ExpectedIncrementalRevenue",
        "ExpectedContribution",
        "ExpectedNetBenefit",
        "ExpectedROI",
        "ExpectedPessimisticNetBenefit",
        "ExpectedOptimisticNetBenefit",
        "EffectivenessSource",
        "IsEligible",
        "DecisionStrategy",
    ]

    customers = intelligence.merge(
        decisions[decision_columns],
        on="Customer ID",
        how="inner",
        validate="one_to_one",
    )

    return customers


try:
    customers = load_customer_data()

except Exception as error:
    st.error(f"Unable to load customer intelligence: {error}")
    st.stop()


# =========================================================
# 3. HELPER FUNCTIONS
# =========================================================

def money(value):

    if pd.isna(value):
        return "N/A"

    return f"£{value:,.2f}"


def compact_money(value):

    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:,.2f}M"

    if abs(value) >= 1_000:
        return f"£{value / 1_000:,.2f}K"

    return money(value)


def percentage(value):

    if pd.isna(value):
        return "N/A"

    return f"{value * 100:.2f}%"


def number(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.0f}"


def metric_cards(items, columns=3):

    for start in range(0, len(items), columns):

        cols = st.columns(columns)

        for col, item in zip(
            cols, items[start:start + columns]
        ):
            col.metric(
                label=item[0],
                value=item[1],
                border=True,
            )


def show_chart(fig):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=50, b=20),
        font=dict(size=12),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displaylogo": False},
    )


def download_csv(label, df, filename, key):

    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
        width="stretch",
    )


# =========================================================
# 4. PAGE HEADER
# =========================================================

st.title("Customer Explorer")

st.caption(
    "Explore individual customer behaviour, churn risk, "
    "predicted value and optimized retention recommendations."
)

st.divider()

st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Prediction horizon: 90 days | Currency: GBP"
)


# =========================================================
# 5. CUSTOMER FILTERS
# =========================================================

st.header("Customer Filters")

col1, col2 = st.columns(2)

rfm_options = sorted(customers["RFMSegment"].unique())

risk_options = [
    "Low Risk",
    "Medium Risk",
    "High Risk",
    "Critical Risk",
]

clv_options = sorted(customers["CLVSegment"].unique())

priority_options = sorted(
    customers["RetentionPriorityCategory"].unique()
)

with col1:

    selected_rfm = st.multiselect(
        "RFM Segments",
        options=rfm_options,
        default=rfm_options,
    )

    selected_clv = st.multiselect(
        "CLV Segments",
        options=clv_options,
        default=clv_options,
    )

with col2:

    selected_risk = st.multiselect(
        "Churn Risk Categories",
        options=risk_options,
        default=risk_options,
    )

    selected_priority = st.multiselect(
        "Retention Priority",
        options=priority_options,
        default=priority_options,
    )

action_options = sorted(
    customers["CampaignAction"].unique()
)

selected_actions = st.multiselect(
    "Recommended Campaign Actions",
    options=action_options,
    default=action_options,
)

probability_range = st.slider(
    "Churn Probability Range (%)",
    min_value=0,
    max_value=100,
    value=(0, 100),
)

search_id = st.text_input(
    "Search Customer ID",
    placeholder="Example: 12347",
).strip()

filtered = customers[
    customers["RFMSegment"].isin(selected_rfm)
    & customers["RiskCategory"].isin(selected_risk)
    & customers["CLVSegment"].isin(selected_clv)
    & customers["RetentionPriorityCategory"].isin(
        selected_priority
    )
    & customers["CampaignAction"].isin(selected_actions)
    & customers["ChurnProbability"].between(
        probability_range[0] / 100,
        probability_range[1] / 100,
    )
].copy()

if search_id:

    filtered = filtered[
        filtered["Customer ID"].str.contains(
            search_id,
            regex=False,
            na=False,
        )
    ]

st.caption(
    f"Showing {len(filtered):,} of "
    f"{len(customers):,} customers"
)

if filtered.empty:

    st.warning(
        "No customers match the selected filters. "
        "Adjust your filters or customer search."
    )

    st.stop()

st.divider()


# =========================================================
# 6. CUSTOMER POPULATION OVERVIEW
# =========================================================

st.header("Customer Population Overview")

high_risk_count = filtered["RiskCategory"].isin(
    ["High Risk", "Critical Risk"]
).sum()

metric_cards([
    (
        "Matching Customers",
        number(len(filtered)),
    ),
    (
        "Historical Net Revenue",
        compact_money(
            filtered["HistoricalNetMonetary"].sum()
        ),
    ),
    (
        "90-Day Adjusted CLV",
        compact_money(
            filtered["AdjustedCLV_90D"].sum()
        ),
    ),
    (
        "Average Churn Probability",
        percentage(
            filtered["ChurnProbability"].mean()
        ),
    ),
    (
        "High & Critical Risk Customers",
        number(high_risk_count),
    ),
    (
        "Retention Opportunity Value",
        compact_money(
            filtered["OpportunityValue_90D"].sum()
        ),
    ),
])

st.caption(
    "Predicted customer value is not guaranteed revenue. "
    "Opportunity value may use alternative CLV estimates "
    "for single-day customers."
)

col1, col2 = st.columns(2)

with col1:

    risk_summary = (
        filtered["RiskCategory"]
        .value_counts()
        .rename_axis("RiskCategory")
        .reset_index(name="Customers")
    )

    fig = px.pie(
        risk_summary,
        names="RiskCategory",
        values="Customers",
        hole=0.55,
        title="Customer Risk Distribution",
        color="RiskCategory",
        color_discrete_map=RISK_COLORS,
    )

    show_chart(fig)

with col2:

    value_summary = (
        filtered.groupby(
            "RFMSegment", as_index=False
        )["AdjustedCLV_90D"]
        .sum()
        .sort_values(
            "AdjustedCLV_90D",
            ascending=True,
        )
    )

    fig = px.bar(
        value_summary,
        x="AdjustedCLV_90D",
        y="RFMSegment",
        orientation="h",
        title="Predicted Value by RFM Segment",
        color_discrete_sequence=[PRIMARY],
        labels={
            "AdjustedCLV_90D": "Adjusted CLV (GBP)",
            "RFMSegment": "RFM Segment",
        },
    )

    show_chart(fig)

st.divider()


# =========================================================
# 7. CUSTOMER INTELLIGENCE TABLE
# =========================================================

st.header("Customer Intelligence Directory")

sort_options = {
    "Retention Priority": "RetentionPriorityScore",
    "Churn Probability": "ChurnProbability",
    "Predicted Customer Value": "AdjustedCLV_90D",
    "Historical Net Revenue": "HistoricalNetMonetary",
    "Expected Net Benefit": "ExpectedNetBenefit",
    "Purchase Frequency": "RFMFrequency",
}

col1, col2 = st.columns(2)

with col1:

    sort_label = st.selectbox(
        "Sort Customers By",
        options=list(sort_options),
    )

with col2:

    sort_direction = st.radio(
        "Sort Direction",
        ["Descending", "Ascending"],
        horizontal=True,
    )

filtered = filtered.sort_values(
    sort_options[sort_label],
    ascending=(sort_direction == "Ascending"),
)

directory_columns = [
    "Customer ID",
    "RFMSegment",
    "HistoricalNetMonetary",
    "ChurnProbability",
    "RiskCategory",
    "AdjustedCLV_90D",
    "CLVSegment",
    "RetentionPriorityCategory",
    "RetentionPriorityScore",
    "CampaignAction",
    "CostPerCustomer",
    "ExpectedNetBenefit",
]

directory = filtered[directory_columns].copy()

directory["ChurnProbability"] *= 100

st.dataframe(
    directory,
    hide_index=True,
    width="stretch",
    height=380,
    column_config={
        "RFMSegment": "RFM Segment",
        "HistoricalNetMonetary": st.column_config.NumberColumn(
            "Historical Net Revenue",
            format="£%.2f",
        ),
        "ChurnProbability": st.column_config.NumberColumn(
            "Churn Probability",
            format="%.2f%%",
        ),
        "RiskCategory": "Risk Category",
        "AdjustedCLV_90D": st.column_config.NumberColumn(
            "90-Day CLV",
            format="£%.2f",
        ),
        "CLVSegment": "Value Segment",
        "RetentionPriorityCategory": "Priority",
        "RetentionPriorityScore": st.column_config.NumberColumn(
            "Priority Score",
            format="%.2f",
        ),
        "CampaignAction": "Recommended Action",
        "CostPerCustomer": st.column_config.NumberColumn(
            "Campaign Cost",
            format="£%.2f",
        ),
        "ExpectedNetBenefit": st.column_config.NumberColumn(
            "Simulated Net Benefit",
            format="£%.2f",
        ),
    },
)

st.divider()


# =========================================================
# 8. INDIVIDUAL CUSTOMER PROFILE
# =========================================================

st.header("Individual Customer Profile")

customer_ids = filtered["Customer ID"].tolist()

selected_customer = st.selectbox(
    "Select Customer",
    options=customer_ids,
    key="customer_profile_selector",
)

customer = filtered.loc[
    filtered["Customer ID"] == selected_customer
].iloc[0]

st.subheader(f"Customer #{selected_customer}")

st.caption(
    f"{customer['RFMSegment']} | "
    f"{customer['RiskCategory']} | "
    f"{customer['CLVSegment']} | "
    f"{customer['RetentionPriorityCategory']}"
)

metric_cards([
    (
        "Historical Net Revenue",
        money(customer["HistoricalNetMonetary"]),
    ),
    (
        "Churn Probability",
        percentage(customer["ChurnProbability"]),
    ),
    (
        "90-Day Adjusted CLV",
        money(customer["AdjustedCLV_90D"]),
    ),
    (
        "Retention Priority Score",
        f"{customer['RetentionPriorityScore']:.2f}/100",
    ),
])

tabs = st.tabs([
    "Purchase Behaviour",
    "Churn Intelligence",
    "Customer Value",
    "Retention Recommendation",
])


# =========================================================
# 9. PURCHASE BEHAVIOUR
# =========================================================

with tabs[0]:

    st.subheader("Purchase Behaviour")

    metric_cards([
        (
            "Recency",
            f"{number(customer['RFMRecency'])} days",
        ),
        (
            "Total Orders",
            number(customer["RFMFrequency"]),
        ),
        (
            "Average Order Value",
            money(customer["AverageOrderValue"]),
        ),
        (
            "Customer Tenure",
            f"{number(customer['CustomerTenure'])} days",
        ),
        (
            "Customer Lifespan",
            f"{number(customer['CustomerLifespan'])} days",
        ),
        (
            "Average Purchase Interval",
            (
                f"{customer['AveragePurchaseInterval']:.2f} days"
                if pd.notna(customer["AveragePurchaseInterval"])
                and customer["RFMFrequency"] > 1
                else "N/A"
            ),
        ),
    ])

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Customer History**")

        st.write(
            "First observed purchase:",
            str(customer["FirstPurchase"])[:10],
        )

        st.write(
            "Last observed purchase:",
            str(customer["LastPurchase"])[:10],
        )

        st.write(
            "Customer type:",
            customer["InvoiceCustomerType"],
        )

        st.write(
            "Inactivity status:",
            customer["InactivityStatus"],
        )

    with col2:

        st.markdown("**Cancellation History**")

        st.write(
            "Historical gross revenue:",
            money(customer["HistoricalGrossMonetary"]),
        )

        st.write(
            "Cancellation value:",
            money(customer["CancellationValue"]),
        )

        st.write(
            "Cancellation frequency:",
            number(customer["CancellationFrequency"]),
        )

        st.write(
            "Historical cancellation rate:",
            percentage(customer["HistoricalCancellationRate"]),
        )

    # Convert cumulative windows into separate periods.

    recent_activity = pd.DataFrame({
        "Period": [
            "61–90 days ago",
            "31–60 days ago",
            "Last 30 days",
        ],
        "Orders": [
            customer["OrdersLast90Days"]
            - customer["OrdersLast60Days"],

            customer["OrdersLast60Days"]
            - customer["OrdersLast30Days"],

            customer["OrdersLast30Days"],
        ],
        "Spending": [
            customer["SpendingLast90Days"]
            - customer["SpendingLast60Days"],

            customer["SpendingLast60Days"]
            - customer["SpendingLast30Days"],

            customer["SpendingLast30Days"],
        ],
    })

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            recent_activity,
            x="Period",
            y="Orders",
            title="Recent Purchase Activity",
            color_discrete_sequence=[PRIMARY],
        )

        show_chart(fig)

    with col2:

        fig = px.bar(
            recent_activity,
            x="Period",
            y="Spending",
            title="Recent Gross Spending",
            color_discrete_sequence=[SECONDARY],
            labels={"Spending": "Spending (GBP)"},
        )

        show_chart(fig)

    st.info(customer["RFMRecommendedAction"])


# =========================================================
# 10. CHURN INTELLIGENCE
# =========================================================

with tabs[1]:

    st.subheader("Customer Churn Intelligence")

    churn_probability = float(
        customer["ChurnProbability"]
    )

    metric_cards([
        (
            "Churn Probability",
            percentage(churn_probability),
        ),
        (
            "Risk Category",
            customer["RiskCategory"],
        ),
        (
            "Predicted Outcome",
            (
                "90-Day Inactivity"
                if int(customer["PredictedChurn"]) == 1
                else "Purchase Expected"
            ),
        ),
    ])

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=churn_probability * 100,
            number={"suffix": "%"},
            title={"text": "Predicted Churn Probability"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#164E63"},
                "steps": [
                    {
                        "range": [0, 40],
                        "color": "#DCFCE7",
                    },
                    {
                        "range": [40, 60],
                        "color": "#FEF9C3",
                    },
                    {
                        "range": [60, 80],
                        "color": "#FFEDD5",
                    },
                    {
                        "range": [80, 100],
                        "color": "#FEE2E2",
                    },
                ],
                "threshold": {
                    "line": {
                        "color": "#DC2626",
                        "width": 3,
                    },
                    "thickness": 0.8,
                    "value": 40,
                },
            },
        )
    )

    fig.update_layout(height=330)

    show_chart(fig)

    st.caption(
        "Classification threshold: 40%. "
        "Churn means no observed purchase within the next "
        "90 days, not permanent customer loss."
    )

    st.warning(
        "Model probabilities are not independently calibrated "
        "and should be interpreted as risk estimates."
    )


# =========================================================
# 11. CUSTOMER LIFETIME VALUE
# =========================================================

with tabs[2]:

    st.subheader("Customer Value Intelligence")

    metric_cards([
        (
            "90-Day Gross CLV",
            money(customer["GrossCLV_90D"]),
        ),
        (
            "Expected Cancellation Deduction",
            money(customer["ExpectedCancellationValue_90D"]),
        ),
        (
            "90-Day Adjusted CLV",
            money(customer["AdjustedCLV_90D"]),
        ),
        (
            "Alternative Probabilistic CLV",
            money(customer["AdjustedProbabilisticCLV_90D"]),
        ),
        (
            "Expected Purchase Days",
            f"{customer['ExpectedPurchases_90D']:.2f}",
        ),
        (
            "Customer Value Rank",
            number(customer["AdjustedCLVRank"]),
        ),
    ])

    value_comparison = pd.DataFrame({
        "Value Type": [
            "Gross CLV",
            "Adjusted CLV",
            "Alternative CLV",
            "Retention Opportunity",
        ],
        "Predicted Value": [
            customer["GrossCLV_90D"],
            customer["AdjustedCLV_90D"],
            customer["AdjustedProbabilisticCLV_90D"],
            customer["OpportunityValue_90D"],
        ],
    })

    fig = px.bar(
        value_comparison,
        x="Value Type",
        y="Predicted Value",
        title="Customer Value Comparison",
        color_discrete_sequence=[PRIMARY],
        labels={
            "Predicted Value": "Predicted Value (GBP)"
        },
    )

    show_chart(fig)

    st.write(
        "**Value segment:**",
        customer["CLVSegment"],
    )

    st.write(
        "**Purchase-day customer type:**",
        customer["PurchaseDayCustomerType"],
    )

    st.write(
        "**Opportunity value source:**",
        customer["OpportunityValueSource"],
    )

    st.info(customer["CLVRecommendedAction"])

    if (
        customer["PurchaseDayCustomerType"]
        == "Single-Day Customer"
    ):

        st.warning(
            "The primary CLV strategy assigns zero value "
            "to single-day customers because repeat-day "
            "spending is unavailable. The alternative "
            "probabilistic estimate represents an "
            "uncertain future opportunity."
        )

    st.caption(
        "All CLV estimates represent a 90-day horizon, "
        "not guaranteed revenue or entire lifetime profit."
    )


# =========================================================
# 12. RETENTION RECOMMENDATION
# =========================================================

with tabs[3]:

    st.subheader("Optimized Retention Recommendation")

    st.caption(
        "Campaign effectiveness and financial outcomes "
        "are based on simulated business assumptions."
    )

    st.markdown(
        f"### {customer['CampaignAction']}"
    )

    metric_cards([
        (
            "Retention Priority",
            customer["RetentionPriorityCategory"],
        ),
        (
            "Priority Score",
            f"{customer['RetentionPriorityScore']:.2f}/100",
        ),
        (
            "Opportunity Value",
            money(customer["OpportunityValue_90D"]),
        ),
        (
            "Campaign Cost",
            money(customer["CostPerCustomer"]),
        ),
        (
            "Expected Incremental Revenue",
            money(customer["ExpectedIncrementalRevenue"]),
        ),
        (
            "Expected Net Benefit",
            money(customer["ExpectedNetBenefit"]),
        ),
    ])

    metric_cards([
        (
            "Expected Contribution",
            money(customer["ExpectedContribution"]),
        ),
        (
            "Expected ROI",
            (
                f"{customer['ExpectedROI']:.2f}%"
                if customer["CostPerCustomer"] > 0
                else "N/A"
            ),
        ),
        (
            "Adjusted Revenue Uplift",
            percentage(
                customer["AdjustedRealisticUplift"]
            ),
        ),
    ])

    scenario = pd.DataFrame({
        "Scenario": [
            "Pessimistic",
            "Base Assumption",
            "Optimistic",
        ],
        "Net Benefit": [
            customer["ExpectedPessimisticNetBenefit"],
            customer["ExpectedNetBenefit"],
            customer["ExpectedOptimisticNetBenefit"],
        ],
    })

    fig = px.bar(
        scenario,
        x="Scenario",
        y="Net Benefit",
        color="Scenario",
        color_discrete_map={
            "Pessimistic": "#DC2626",
            "Base Assumption": PRIMARY,
            "Optimistic": "#16A34A",
        },
        title="Simulated Campaign Scenario Comparison",
        labels={"Net Benefit": "Net Benefit (GBP)"},
    )

    fig.update_layout(showlegend=False)

    show_chart(fig)

    if customer["ActionID"] == "A08":

        st.warning(
            "Manual review is required because of "
            "cancellation-related concerns. The review "
            "cost is included even when direct financial "
            "benefit is zero."
        )

    elif customer["ActionID"] == "A00":

        st.info(
            "No paid intervention was selected under "
            "the original budget optimization."
        )

    else:

        st.info(
            "This action was selected by the MILP "
            "optimization engine under the original "
            "£10,000 campaign budget."
        )

    st.caption(
        "These are previously optimized decisions, "
        "not newly optimized decisions for the current filters. "
        "Actual campaign effectiveness requires A/B testing."
    )


# =========================================================
# 13. CUSTOMER COMPARISON
# =========================================================

st.divider()

st.header("Customer Comparison")

st.caption(
    "Compare up to five customers from the "
    "currently filtered customer population."
)

comparison_ids = st.multiselect(
    "Select Customers to Compare",
    options=customer_ids,
    default=[selected_customer],
    max_selections=5,
    key="comparison_customers",
)

if comparison_ids:

    comparison = filtered[
        filtered["Customer ID"].isin(comparison_ids)
    ].copy()

    comparison_columns = [
        "Customer ID",
        "RFMSegment",
        "RFMRecency",
        "RFMFrequency",
        "HistoricalNetMonetary",
        "ChurnProbability",
        "RiskCategory",
        "AdjustedCLV_90D",
        "CLVSegment",
        "RetentionPriorityScore",
        "CampaignAction",
        "CostPerCustomer",
        "ExpectedNetBenefit",
    ]

    comparison_table = comparison[
        comparison_columns
    ].copy()

    comparison_table["ChurnProbability"] *= 100

    st.dataframe(
        comparison_table,
        hide_index=True,
        width="stretch",
        column_config={
            "ChurnProbability":
                st.column_config.NumberColumn(
                    "Churn Probability",
                    format="%.2f%%",
                ),
            "HistoricalNetMonetary":
                st.column_config.NumberColumn(
                    "Historical Net Revenue",
                    format="£%.2f",
                ),
            "AdjustedCLV_90D":
                st.column_config.NumberColumn(
                    "Adjusted CLV",
                    format="£%.2f",
                ),
            "CostPerCustomer":
                st.column_config.NumberColumn(
                    "Campaign Cost",
                    format="£%.2f",
                ),
            "ExpectedNetBenefit":
                st.column_config.NumberColumn(
                    "Simulated Net Benefit",
                    format="£%.2f",
                ),
        },
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            comparison_table,
            x="Customer ID",
            y="ChurnProbability",
            color="RiskCategory",
            color_discrete_map=RISK_COLORS,
            title="Churn Risk Comparison",
            labels={
                "ChurnProbability": "Churn Probability (%)"
            },
        )

        fig.update_yaxes(range=[0, 100])
        fig.update_xaxes(type="category")

        show_chart(fig)

    with col2:

        fig = px.bar(
            comparison,
            x="Customer ID",
            y="AdjustedCLV_90D",
            title="Predicted Customer Value Comparison",
            color_discrete_sequence=[PRIMARY],
            labels={
                "AdjustedCLV_90D": "Adjusted CLV (GBP)"
            },
        )

        fig.update_xaxes(type="category")

        show_chart(fig)

    download_csv(
        "Download Customer Comparison",
        comparison,
        "customer_comparison.csv",
        "download_comparison",
    )

else:

    st.info(
        "Select customers to display comparison results."
    )


# =========================================================
# 14. EXPORT CUSTOMER INTELLIGENCE
# =========================================================

st.divider()

st.header("Export Customer Intelligence")

st.caption(
    "Customer exports respect the selected filters "
    "and customer search."
)

col1, col2 = st.columns(2)

with col1:

    download_csv(
        "Download Filtered Customer Intelligence",
        filtered,
        "filtered_customer_intelligence.csv",
        "download_filtered_intelligence",
    )

    download_csv(
        "Download Customer Directory",
        filtered[directory_columns],
        "customer_directory.csv",
        "download_directory",
    )

with col2:

    download_csv(
        "Download Individual Customer Profile",
        filtered[
            filtered["Customer ID"] == selected_customer
        ],
        f"customer_{selected_customer}_profile.csv",
        "download_customer_profile",
    )

    campaign_columns = [
        "Customer ID",
        "RiskCategory",
        "CLVSegment",
        "RetentionPriorityCategory",
        "CampaignAction",
        "CostPerCustomer",
        "ExpectedIncrementalRevenue",
        "ExpectedContribution",
        "ExpectedNetBenefit",
        "ExpectedROI",
        "EffectivenessSource",
    ]

    download_csv(
        "Download Customer Retention Recommendations",
        filtered[campaign_columns],
        "customer_retention_recommendations.csv",
        "download_customer_recommendations",
    )


# =========================================================
# 15. LIMITATIONS
# =========================================================

st.divider()

with st.expander("Customer Intelligence Assumptions and Limitations"):

    st.markdown("""
- Customer intelligence is based on historical UK retail data.
- The prediction snapshot is 10 December 2011.
- Churn represents predicted 90-day purchase inactivity.
- Churn probabilities are not independently calibrated.
- CLV represents predicted 90-day spending.
- Campaign effectiveness is simulated, not experimentally measured.
- Retention recommendations use the original optimized budget.
- Filtering customers does not rerun campaign optimization.
- Actual business deployment requires updated data and campaign testing.
""")

st.divider()

st.caption(
    "RetainIQ v1.0.0 | Customer Intelligence & "
    "Retention Analytics | Historical retail data"
)

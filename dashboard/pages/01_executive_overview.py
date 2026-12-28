
import streamlit as st

from components.layout import render_page_header
from components.kpi_cards import render_kpi_cards

from components.charts import (
    line_chart,
    bar_chart,
    donut_chart,
    display_chart,
)

from utils.data_loader import load_dataset

from utils.constants import (
    RISK_COLORS,
    RFM_COLORS,
    DEFAULT_BUDGET,
)

from utils.formatters import (
    format_currency,
    format_number,
    format_percentage,
)


render_page_header(
    "Executive Overview",
    "Monitor business performance, customer health "
    "and retention opportunities.",
)


# Load datasets
try:
    transactions = load_dataset("transactions")
    intelligence = load_dataset("intelligence")
    decisions = load_dataset("decisions")

except Exception as error:
    st.error(f"Unable to load executive dashboard: {error}")
    st.stop()


st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Prediction horizon: 90 days | Currency: GBP"
)


# =====================================================
# 1. BUSINESS KPI CALCULATIONS
# =====================================================

gross_revenue = transactions["TotalAmount"].sum()

net_revenue = intelligence["HistoricalNetMonetary"].sum()

total_customers = intelligence["Customer ID"].nunique()

total_orders = transactions["Invoice"].nunique()

average_order_value = gross_revenue / total_orders

orders_per_customer = transactions.groupby(
    "Customer ID"
)["Invoice"].nunique()

repeat_customers = orders_per_customer.gt(1).sum()

repeat_rate = repeat_customers / total_customers * 100

total_clv = intelligence["AdjustedCLV_90D"].sum()

predicted_churn_rate = (
    intelligence["ChurnProbability"].ge(0.40).mean() * 100
)


# =====================================================
# 2. EXECUTIVE KPI CARDS
# =====================================================

st.subheader("Business Performance")

render_kpi_cards([
    {
        "label": "Gross Revenue",
        "value": gross_revenue,
        "format": "compact_currency",
        "help": format_currency(gross_revenue),
    },
    {
        "label": "Net Revenue",
        "value": net_revenue,
        "format": "compact_currency",
        "help": format_currency(net_revenue),
    },
    {
        "label": "Total Customers",
        "value": total_customers,
        "format": "number",
    },
    {
        "label": "Total Orders",
        "value": total_orders,
        "format": "number",
    },
    {
        "label": "Average Order Value",
        "value": average_order_value,
        "format": "currency",
    },
    {
        "label": "Repeat Purchase Rate",
        "value": repeat_rate,
        "format": "percentage",
    },
    {
        "label": "90-Day Adjusted CLV",
        "value": total_clv,
        "format": "compact_currency",
        "help": format_currency(total_clv),
    },
    {
        "label": "Predicted Churn Rate",
        "value": predicted_churn_rate,
        "format": "percentage",
        "help": (
            "Share of customers classified as unlikely "
            "to purchase within the next 90 days. "
            "Classification threshold: 0.40."
        ),
    },
])

st.divider()


# =====================================================
# 3. MONTHLY REVENUE AND CUSTOMER RISK
# =====================================================

st.subheader("Revenue Trends & Customer Health")

monthly_sales = (
    transactions
    .groupby("YearMonth", as_index=False)
    .agg(GrossRevenue=("TotalAmount", "sum"))
    .sort_values("YearMonth")
)

risk_summary = (
    intelligence
    .groupby("RiskCategory")
    .size()
    .reset_index(name="Customers")
)

col1, col2 = st.columns([2, 1])

with col1:

    fig = line_chart(
        monthly_sales,
        x="YearMonth",
        y="GrossRevenue",
        title="Monthly Gross Revenue",
        labels={
            "YearMonth": "Month",
            "GrossRevenue": "Gross Revenue (GBP)",
        },
        height=400,
    )

    fig.update_yaxes(tickprefix="£")

    display_chart(fig, key="overview_monthly_sales")

    st.caption(
        "December 2011 contains only partial-month data."
    )

with col2:

    fig = donut_chart(
        risk_summary,
        names="RiskCategory",
        values="Customers",
        title="Customer Risk Distribution",
        color_map=RISK_COLORS,
        height=400,
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.15,
        )
    )

    display_chart(fig, key="overview_risk_distribution")


# =====================================================
# 4. CUSTOMER SEGMENTATION
# =====================================================

st.divider()
st.subheader("Customer Segmentation")

segment_summary = (
    intelligence
    .groupby("RFMSegment", as_index=False)
    .agg(
        Customers=("Customer ID", "nunique"),
        NetRevenue=("HistoricalNetMonetary", "sum"),
    )
)

col1, col2 = st.columns(2)

with col1:

    fig = bar_chart(
        segment_summary.sort_values("Customers"),
        x="Customers",
        y="RFMSegment",
        color="RFMSegment",
        orientation="h",
        title="Customers by RFM Segment",
        color_map=RFM_COLORS,
        labels={"RFMSegment": "Segment"},
    )

    fig.update_layout(showlegend=False)

    display_chart(fig, key="overview_segment_count")

with col2:

    fig = bar_chart(
        segment_summary.sort_values("NetRevenue"),
        x="NetRevenue",
        y="RFMSegment",
        color="RFMSegment",
        orientation="h",
        title="Net Revenue by RFM Segment",
        color_map=RFM_COLORS,
        labels={
            "RFMSegment": "Segment",
            "NetRevenue": "Net Revenue (GBP)",
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickprefix="£")

    display_chart(fig, key="overview_segment_revenue")


# =====================================================
# 5. RETENTION CAMPAIGN PERFORMANCE
# =====================================================

st.divider()
st.subheader("Retention Campaign Performance")

st.info(
    "Campaign costs, effectiveness and financial outcomes "
    "are modeled estimates, not realized business results."
)

campaign_cost = decisions["CostPerCustomer"].sum()

incremental_revenue = decisions[
    "ExpectedIncrementalRevenue"
].sum()

expected_net_benefit = decisions[
    "ExpectedNetBenefit"
].sum()

expected_roi = (
    expected_net_benefit / campaign_cost * 100
    if campaign_cost > 0 else 0
)

active_campaigns = (
    ~decisions["ActionID"].isin(["A00", "A08"])
).sum()

budget_utilization = (
    campaign_cost / DEFAULT_BUDGET * 100
)

render_kpi_cards([
    {
        "label": "Campaign Budget",
        "value": DEFAULT_BUDGET,
        "format": "currency",
    },
    {
        "label": "Campaign Cost",
        "value": campaign_cost,
        "format": "currency",
    },
    {
        "label": "Expected Net Benefit",
        "value": expected_net_benefit,
        "format": "compact_currency",
        "help": format_currency(expected_net_benefit),
    },
    {
        "label": "Expected ROI",
        "value": expected_roi,
        "format": "percentage",
    },
    {
        "label": "Active Campaign Customers",
        "value": active_campaigns,
        "format": "number",
    },
    {
        "label": "Incremental Revenue",
        "value": incremental_revenue,
        "format": "compact_currency",
    },
    {
        "label": "Budget Remaining",
        "value": DEFAULT_BUDGET - campaign_cost,
        "format": "currency",
    },
    {
        "label": "Budget Utilization",
        "value": budget_utilization,
        "format": "percentage",
    },
])

st.progress(
    min(max(campaign_cost / DEFAULT_BUDGET, 0), 1)
)

st.caption(
    f"Budget utilized: {format_percentage(budget_utilization)}"
)

campaign_summary = (
    decisions
    .groupby("CampaignAction", as_index=False)
    .agg(
        Customers=("Customer ID", "nunique"),
        CampaignCost=("CostPerCustomer", "sum"),
        ExpectedNetBenefit=("ExpectedNetBenefit", "sum"),
    )
)

fig = bar_chart(
    campaign_summary.sort_values("ExpectedNetBenefit"),
    x="ExpectedNetBenefit",
    y="CampaignAction",
    orientation="h",
    title="Expected Net Benefit by Campaign",
    labels={
        "ExpectedNetBenefit": "Expected Net Benefit (GBP)",
        "CampaignAction": "Campaign",
    },
    height=440,
)

fig.update_xaxes(tickprefix="£")

display_chart(fig, key="overview_campaign_performance")


# =====================================================
# 6. AUTOMATED BUSINESS INSIGHTS
# =====================================================

st.divider()
st.subheader("Key Business Insights")

champions = intelligence[
    intelligence["RFMSegment"] == "Champions"
]

champion_revenue_share = (
    champions["HistoricalNetMonetary"].sum()
    / net_revenue * 100
)

high_risk_customers = intelligence[
    intelligence["RiskCategory"].isin(
        ["High Risk", "Critical Risk"]
    )
].shape[0]

high_risk_share = (
    high_risk_customers / total_customers * 100
)

col1, col2 = st.columns(2)

with col1:

    st.success(
        f"Customer loyalty: {repeat_rate:.2f}% of customers "
        "have placed more than one observed order."
    )

    st.info(
        f"Revenue concentration: Champions contribute "
        f"{champion_revenue_share:.2f}% of historical net revenue."
    )

with col2:

    st.warning(
        f"Retention opportunity: {format_number(high_risk_customers)} "
        f"customers ({high_risk_share:.2f}%) fall into high "
        "or critical risk categories."
    )

    st.success(
        f"Campaign optimization: The modeled strategy "
        f"produces {format_currency(expected_net_benefit)} "
        "in expected net benefit under the selected assumptions."
    )


from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "processed"
REPORT_DIR = ROOT_DIR / "reports" / "decision_engine"

PRIMARY_COLOR = "#0F766E"
SECONDARY_COLOR = "#0891B2"
NAVY_COLOR = "#164E63"
GRAY_COLOR = "#94A3B8"
RED_COLOR = "#DC2626"

CAMPAIGN_BUDGET = 10000.0

RISK_ORDER = [
    "Low Risk",
    "Medium Risk",
    "High Risk",
    "Critical Risk",
]

CLV_ORDER = [
    "VIP Value",
    "High Value",
    "Medium Value",
    "Low Value",
    "Single-Day / Uncertain",
    "Cancellation Review",
]

PRIORITY_ORDER = [
    "Urgent Priority",
    "High Priority",
    "Medium Priority",
    "Low Priority",
    "Minimal Priority",
    "Manual Review",
]

ACTION_ORDER = [
    "No Intervention",
    "Automated Email",
    "Personalized Reminder",
    "Second Purchase Offer",
    "Discount Coupon",
    "Loyalty Rewards",
    "Personalized Win-Back",
    "Premium Support",
    "Manual Review",
]

ACTION_COLORS = {
    "No Intervention": "#94A3B8",
    "Automated Email": "#60A5FA",
    "Personalized Reminder": "#0891B2",
    "Second Purchase Offer": "#EAB308",
    "Discount Coupon": "#F97316",
    "Loyalty Rewards": "#0D9488",
    "Personalized Win-Back": "#8B5CF6",
    "Premium Support": "#0F766E",
    "Manual Review": "#DC2626",
}

PRIORITY_COLORS = {
    "Urgent Priority": "#DC2626",
    "High Priority": "#F97316",
    "Medium Priority": "#EAB308",
    "Low Priority": "#60A5FA",
    "Minimal Priority": "#94A3B8",
    "Manual Review": "#8B5CF6",
}


# ============================================================
# 2. DATA LOADING
# ============================================================

@st.cache_data(show_spinner=False)
def load_campaign_data():

    intelligence = pd.read_csv(
        DATA_DIR / "customer_intelligence.csv",
        dtype={"Customer ID": str},
    )

    decisions = pd.read_csv(
        DATA_DIR / "customer_retention_decisions.csv",
        dtype={"Customer ID": str},
    )

    intelligence["Customer ID"] = (
        intelligence["Customer ID"]
        .str.replace(r"\.0$", "", regex=True)
        .str.strip()
    )

    decisions["Customer ID"] = (
        decisions["Customer ID"]
        .str.replace(r"\.0$", "", regex=True)
        .str.strip()
    )

    additional_columns = [
        column
        for column in intelligence.columns
        if column not in decisions.columns
    ]

    merged = decisions.merge(
        intelligence[["Customer ID"] + additional_columns],
        on="Customer ID",
        how="inner",
        validate="one_to_one",
    )

    if len(merged) != len(intelligence) or len(merged) != len(decisions):
        raise ValueError("Customer integration mismatch.")

    reports = {}

    report_names = [
        "risk_value_summary",
        "risk_value_matrix",
        "risk_value_clv_matrix",
        "retention_priority_summary",
        "campaign_actions",
        "campaign_eligibility_summary",
        "campaign_profitability_summary",
        "optimized_campaign_summary",
        "strategy_performance_summary",
        "decision_engine_kpis",
        "decision_engine_insights",
        "decision_engine_limitations",
    ]

    for name in report_names:
        reports[name] = pd.read_csv(
            REPORT_DIR / f"{name}.csv"
        )

    return merged, reports


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def format_currency(value):

    value = float(value)

    sign = "-" if value < 0 else ""
    amount = abs(value)

    if amount >= 1_000_000:
        return f"{sign}£{amount / 1_000_000:,.2f}M"

    if amount >= 1_000:
        return f"{sign}£{amount / 1_000:,.2f}K"

    return f"{sign}£{amount:,.2f}"


def safe_divide(numerator, denominator):

    return numerator / denominator if denominator else 0.0


def metric_card(container, label, value):

    with container:
        st.metric(
            label=label,
            value=value,
            border=True,
        )


def style_chart(fig, height=380):

    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=55, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
        title_font=dict(size=15),
        legend_title_text="",
        hoverlabel=dict(namelength=-1),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
    )

    fig.update_yaxes(
        gridcolor="rgba(148,163,184,0.18)",
        zeroline=False,
    )

    return fig


def show_chart(fig, height=380):

    st.plotly_chart(
        style_chart(fig, height),
        width="stretch",
        config={"displaylogo": False},
    )


def download_csv(label, dataframe, filename, key):

    st.download_button(
        label=label,
        data=dataframe.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
        width="stretch",
    )


def calculate_campaign_summary(data):

    summary = (
        data.groupby(
            ["ActionID", "CampaignAction"],
            as_index=False,
        )
        .agg(
            SelectedCustomers=("Customer ID", "count"),
            TotalCampaignCost=("CostPerCustomer", "sum"),
            TotalIncrementalRevenue=(
                "ExpectedIncrementalRevenue", "sum"
            ),
            TotalContribution=("ExpectedContribution", "sum"),
            TotalNetBenefit=("ExpectedNetBenefit", "sum"),
        )
    )

    summary["AverageNetBenefit"] = (
        summary["TotalNetBenefit"]
        / summary["SelectedCustomers"]
    )

    summary["CustomerSharePct"] = (
        summary["SelectedCustomers"] / len(data) * 100
    )

    summary["CampaignROI"] = np.nan

    paid = summary["TotalCampaignCost"] > 0

    summary.loc[paid, "CampaignROI"] = (
        summary.loc[paid, "TotalNetBenefit"]
        / summary.loc[paid, "TotalCampaignCost"]
        * 100
    )

    summary = summary.sort_values("ActionID")

    return summary


# ============================================================
# 4. PAGE HEADER AND DATA VALIDATION
# ============================================================

st.title("Retention Campaigns")

st.caption(
    "Explore optimized retention recommendations, "
    "campaign allocation and simulated financial outcomes."
)

st.divider()

st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Prediction horizon: 90 days | Currency: GBP"
)

try:
    customers, reports = load_campaign_data()

except Exception as error:

    st.error(f"Unable to load campaign data: {error}")
    st.stop()


st.warning(
    "Campaign effectiveness, incremental revenue, net benefit "
    "and ROI are simulated estimates based on Phase 8 assumptions. "
    "They do not represent actual campaign results."
)


# ============================================================
# 5. CAMPAIGN FILTERS
# ============================================================

st.header("Campaign Filters")

col1, col2 = st.columns(2)

with col1:

    risk_options = [
        value for value in RISK_ORDER
        if value in customers["RiskCategory"].unique()
    ]

    selected_risks = st.multiselect(
        "Churn Risk Categories",
        options=risk_options,
        default=risk_options,
    )

with col2:

    clv_options = [
        value for value in CLV_ORDER
        if value in customers["CLVSegment"].unique()
    ]

    selected_clv = st.multiselect(
        "Customer Value Segments",
        options=clv_options,
        default=clv_options,
    )


col3, col4 = st.columns(2)

with col3:

    priority_options = sorted(
        customers["RetentionPriorityCategory"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_priorities = st.multiselect(
        "Retention Priority",
        options=priority_options,
        default=priority_options,
    )

with col4:

    action_options = [
        value for value in ACTION_ORDER
        if value in customers["CampaignAction"].unique()
    ]

    selected_actions = st.multiselect(
        "Campaign Actions",
        options=action_options,
        default=action_options,
    )


probability_range = st.slider(
    "Churn Probability Range (%)",
    min_value=0,
    max_value=100,
    value=(0, 100),
)


filtered = customers[
    customers["RiskCategory"].isin(selected_risks)
    & customers["CLVSegment"].isin(selected_clv)
    & customers["RetentionPriorityCategory"].isin(
        selected_priorities
    )
    & customers["CampaignAction"].isin(selected_actions)
    & (
        customers["ChurnProbability"] * 100
    ).between(
        probability_range[0],
        probability_range[1],
    )
].copy()


st.caption(
    f"Showing {len(filtered):,} of "
    f"{len(customers):,} customers."
)

st.caption(
    "Filters explore the existing optimized campaign plan. "
    "They do not rerun the budget optimization engine."
)

if filtered.empty:

    st.info(
        "No customers match the selected filters. "
        "Adjust the filters to continue."
    )

    st.stop()


# ============================================================
# 6. CAMPAIGN PERFORMANCE OVERVIEW
# ============================================================

st.divider()

st.header("Campaign Performance Overview")

total_customers = len(filtered)

active_customers = (
    ~filtered["CampaignAction"].isin(
        ["No Intervention", "Manual Review"]
    )
).sum()

no_intervention = (
    filtered["CampaignAction"] == "No Intervention"
).sum()

manual_review = (
    filtered["CampaignAction"] == "Manual Review"
).sum()

total_cost = filtered["CostPerCustomer"].sum()

incremental_revenue = (
    filtered["ExpectedIncrementalRevenue"].sum()
)

total_contribution = (
    filtered["ExpectedContribution"].sum()
)

net_benefit = filtered["ExpectedNetBenefit"].sum()

roi = (
    net_benefit / total_cost * 100
    if total_cost > 0
    else None
)

coverage = safe_divide(
    active_customers,
    total_customers,
) * 100


row1 = st.columns(3)

metric_card(
    row1[0],
    "Total Customers",
    f"{total_customers:,}",
)

metric_card(
    row1[1],
    "Active Campaign Customers",
    f"{active_customers:,}",
)

metric_card(
    row1[2],
    "Campaign Coverage",
    f"{coverage:.2f}%",
)


row2 = st.columns(3)

metric_card(
    row2[0],
    "Campaign Cost",
    f"£{total_cost:,.2f}",
)

metric_card(
    row2[1],
    "Simulated Incremental Revenue",
    format_currency(incremental_revenue),
)

metric_card(
    row2[2],
    "Simulated Contribution",
    format_currency(total_contribution),
)


row3 = st.columns(3)

metric_card(
    row3[0],
    "Simulated Net Benefit",
    format_currency(net_benefit),
)

metric_card(
    row3[1],
    "Simulated ROI",
    f"{roi:,.2f}%" if roi is not None else "N/A",
)

metric_card(
    row3[2],
    "Manual Review Customers",
    f"{manual_review:,}",
)


st.subheader("Original Campaign Budget Utilization")

full_cost = customers["CostPerCustomer"].sum()

remaining_budget = CAMPAIGN_BUDGET - full_cost

budget_utilization = (
    full_cost / CAMPAIGN_BUDGET * 100
)

budget_cols = st.columns(3)

metric_card(
    budget_cols[0],
    "Original Budget",
    f"£{CAMPAIGN_BUDGET:,.2f}",
)

metric_card(
    budget_cols[1],
    "Original Budget Used",
    f"£{full_cost:,.2f}",
)

metric_card(
    budget_cols[2],
    "Remaining Budget",
    f"£{remaining_budget:,.2f}",
)

st.progress(
    min(max(full_cost / CAMPAIGN_BUDGET, 0.0), 1.0)
)

st.caption(
    f"Budget utilization: {budget_utilization:.3f}%. "
    "Budget metrics describe the original full-population plan."
)


# ============================================================
# 7. RISK-VALUE MATRIX
# ============================================================

st.divider()

st.header("Customer Risk-Value Matrix")

st.caption(
    "Identify customers by predicted churn risk "
    "and estimated future customer value."
)

risk_matrix = pd.crosstab(
    filtered["RiskCategory"],
    filtered["CLVSegment"],
).reindex(
    index=RISK_ORDER,
    columns=CLV_ORDER,
    fill_value=0,
)

value_matrix = pd.pivot_table(
    filtered,
    index="RiskCategory",
    columns="CLVSegment",
    values="AdjustedCLV_90D",
    aggfunc="sum",
    fill_value=0,
).reindex(
    index=RISK_ORDER,
    columns=CLV_ORDER,
    fill_value=0,
)

opportunity_matrix = pd.pivot_table(
    filtered,
    index="RiskCategory",
    columns="CLVSegment",
    values="OpportunityValue_90D",
    aggfunc="sum",
    fill_value=0,
).reindex(
    index=RISK_ORDER,
    columns=CLV_ORDER,
    fill_value=0,
)

matrix_type = st.radio(
    "Matrix Metric",
    [
        "Customer Count",
        "Adjusted CLV",
        "Retention Opportunity Value",
    ],
    horizontal=True,
)

if matrix_type == "Customer Count":

    matrix = risk_matrix
    text_format = ",.0f"
    hover_format = "%{z:,.0f}"

elif matrix_type == "Adjusted CLV":

    matrix = value_matrix
    text_format = "£,.0f"
    hover_format = "£%{z:,.2f}"

else:

    matrix = opportunity_matrix
    text_format = "£,.0f"
    hover_format = "£%{z:,.2f}"


if matrix_type == "Customer Count":

    matrix_text = matrix.map(
        lambda value: f"{value:,.0f}"
    ).values

else:

    matrix_text = matrix.map(
        lambda value: format_currency(value)
    ).values


fig = go.Figure(
    go.Heatmap(
        z=matrix.values,
        x=matrix.columns.tolist(),
        y=matrix.index.tolist(),
        text=matrix_text,
        texttemplate="%{text}",
        colorscale=[
            [0, "#F0FDFA"],
            [0.4, "#5EEAD4"],
            [0.7, "#0D9488"],
            [1, "#134E4A"],
        ],
        hovertemplate=(
            "Risk: %{y}<br>"
            "Value segment: %{x}<br>"
            "Value: " + hover_format +
            "<extra></extra>"
        ),
    )
)

fig.update_layout(
    title=f"Risk-Value Matrix: {matrix_type}",
    xaxis_title="Customer Value Segment",
    yaxis_title="Churn Risk Category",
)

fig.update_yaxes(autorange="reversed")

show_chart(fig, height=420)


priority_opportunity = filtered[
    filtered["RiskCategory"].isin(
        ["High Risk", "Critical Risk"]
    )
    & filtered["CLVSegment"].isin(
        ["VIP Value", "High Value"]
    )
]

risk_cols = st.columns(3)

metric_card(
    risk_cols[0],
    "High-Risk High-Value Customers",
    f"{len(priority_opportunity):,}",
)

metric_card(
    risk_cols[1],
    "Their Adjusted CLV",
    format_currency(
        priority_opportunity["AdjustedCLV_90D"].sum()
    ),
)

metric_card(
    risk_cols[2],
    "Their Opportunity Value",
    format_currency(
        priority_opportunity["OpportunityValue_90D"].sum()
    ),
)

st.caption(
    "Opportunity value may include alternative CLV estimates "
    "for single-day customers. It is not guaranteed recoverable revenue."
)


# ============================================================
# 8. RETENTION PRIORITY ANALYSIS
# ============================================================

st.divider()

st.header("Retention Priority Analysis")

priority_summary = (
    filtered.groupby(
        "RetentionPriorityCategory",
        as_index=False,
    )
    .agg(
        TotalCustomers=("Customer ID", "count"),
        AveragePriorityScore=(
            "RetentionPriorityScore", "mean"
        ),
        AverageChurnProbability=(
            "ChurnProbability", "mean"
        ),
        HistoricalNetRevenue=(
            "HistoricalNetMonetary", "sum"
        ),
        TotalAdjustedCLV=("AdjustedCLV_90D", "sum"),
        TotalOpportunityValue=(
            "OpportunityValue_90D", "sum"
        ),
    )
)

priority_summary["CustomerSharePct"] = (
    priority_summary["TotalCustomers"]
    / len(filtered)
    * 100
)

priority_summary["AverageChurnProbabilityPct"] = (
    priority_summary["AverageChurnProbability"] * 100
)

priority_summary = priority_summary.merge(
    reports["retention_priority_summary"][
        [
            "RetentionPriorityCategory",
            "BusinessRecommendation",
        ]
    ],
    on="RetentionPriorityCategory",
    how="left",
    validate="one_to_one",
)

left, right = st.columns(2)

with left:

    fig = px.pie(
        priority_summary,
        names="RetentionPriorityCategory",
        values="TotalCustomers",
        hole=0.55,
        color="RetentionPriorityCategory",
        color_discrete_map=PRIORITY_COLORS,
        title="Customer Distribution by Priority",
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
    )

    show_chart(fig, height=380)


with right:

    fig = px.bar(
        priority_summary,
        x="RetentionPriorityCategory",
        y="TotalOpportunityValue",
        color="RetentionPriorityCategory",
        color_discrete_map=PRIORITY_COLORS,
        category_orders={
            "RetentionPriorityCategory": PRIORITY_ORDER
        },
        title="Opportunity Value by Retention Priority",
        labels={
            "RetentionPriorityCategory": "Priority",
            "TotalOpportunityValue": "Opportunity Value (GBP)",
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickprefix="£")

    show_chart(fig, height=380)


st.dataframe(
    priority_summary.drop(
        columns=["AverageChurnProbability"]
    ).round(2),
    hide_index=True,
    width="stretch",
)

st.caption(
    "Priority categories were assigned during Phase 8 "
    "and remain unchanged when filters are applied."
)


# ============================================================
# 9. CAMPAIGN ACTION ALLOCATION
# ============================================================

st.divider()

st.header("Optimized Campaign Allocation")

campaign_summary = calculate_campaign_summary(filtered)

left, right = st.columns(2)

with left:

    fig = px.pie(
        campaign_summary,
        names="CampaignAction",
        values="SelectedCustomers",
        hole=0.55,
        color="CampaignAction",
        color_discrete_map=ACTION_COLORS,
        title="Customer Distribution by Campaign",
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
    )

    show_chart(fig, height=420)


with right:

    sorted_campaigns = campaign_summary.sort_values(
        "SelectedCustomers"
    )

    fig = px.bar(
        sorted_campaigns,
        x="SelectedCustomers",
        y="CampaignAction",
        orientation="h",
        color="CampaignAction",
        color_discrete_map=ACTION_COLORS,
        title="Customers Assigned to Each Action",
        labels={
            "SelectedCustomers": "Customers",
            "CampaignAction": "Campaign",
        },
        text="SelectedCustomers",
    )

    fig.update_layout(showlegend=False)
    fig.update_traces(textposition="outside")
    fig.update_xaxes(rangemode="tozero")

    show_chart(fig, height=420)


allocation_cols = st.columns(3)

metric_card(
    allocation_cols[0],
    "Active Interventions",
    f"{active_customers:,}",
)

metric_card(
    allocation_cols[1],
    "No Intervention",
    f"{no_intervention:,}",
)

metric_card(
    allocation_cols[2],
    "Manual Review",
    f"{manual_review:,}",
)


# ============================================================
# 10. CAMPAIGN FINANCIAL PERFORMANCE
# ============================================================

st.divider()

st.header("Campaign Financial Performance")

st.caption(
    "All financial outcomes in this section are simulated."
)

fig = go.Figure()

fig.add_trace(
    go.Bar(
        x=campaign_summary["CampaignAction"],
        y=campaign_summary["TotalCampaignCost"],
        name="Campaign Cost",
        marker_color=GRAY_COLOR,
    )
)

fig.add_trace(
    go.Bar(
        x=campaign_summary["CampaignAction"],
        y=campaign_summary["TotalContribution"],
        name="Expected Contribution",
        marker_color=PRIMARY_COLOR,
    )
)

fig.add_trace(
    go.Bar(
        x=campaign_summary["CampaignAction"],
        y=campaign_summary["TotalNetBenefit"],
        name="Expected Net Benefit",
        marker_color=SECONDARY_COLOR,
    )
)

fig.update_layout(
    title="Campaign Cost, Contribution and Net Benefit",
    barmode="group",
    xaxis_title="Campaign Action",
    yaxis_title="Simulated Financial Value (GBP)",
)

fig.update_yaxes(tickprefix="£")

show_chart(fig, height=450)


left, right = st.columns(2)

with left:

    fig = px.bar(
        campaign_summary.sort_values("TotalNetBenefit"),
        x="TotalNetBenefit",
        y="CampaignAction",
        orientation="h",
        color="CampaignAction",
        color_discrete_map=ACTION_COLORS,
        title="Simulated Net Benefit by Campaign",
        labels={
            "TotalNetBenefit": "Net Benefit (GBP)",
            "CampaignAction": "Campaign",
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickprefix="£")

    show_chart(fig, height=420)


with right:

    roi_data = campaign_summary[
        campaign_summary["TotalCampaignCost"] > 0
    ].sort_values("CampaignROI")

    if roi_data.empty:

        st.info("No paid campaigns in the selected population.")

    else:

        fig = px.bar(
            roi_data,
            x="CampaignROI",
            y="CampaignAction",
            orientation="h",
            color="CampaignAction",
            color_discrete_map=ACTION_COLORS,
            title="Simulated ROI by Paid Campaign",
            labels={
                "CampaignROI": "ROI (%)",
                "CampaignAction": "Campaign",
            },
        )

        fig.update_layout(showlegend=False)
        fig.update_xaxes(ticksuffix="%")

        show_chart(fig, height=420)


st.dataframe(
    campaign_summary.round(2),
    hide_index=True,
    width="stretch",
    column_config={
        "TotalCampaignCost": st.column_config.NumberColumn(
            "Campaign Cost",
            format="£%.2f",
        ),
        "TotalIncrementalRevenue": st.column_config.NumberColumn(
            "Incremental Revenue",
            format="£%.2f",
        ),
        "TotalContribution": st.column_config.NumberColumn(
            "Contribution",
            format="£%.2f",
        ),
        "TotalNetBenefit": st.column_config.NumberColumn(
            "Net Benefit",
            format="£%.2f",
        ),
        "CampaignROI": st.column_config.NumberColumn(
            "ROI",
            format="%.2f%%",
        ),
    },
)


st.subheader("Campaign Financial Reconciliation")

fig = go.Figure(
    go.Waterfall(
        measure=[
            "absolute",
            "relative",
            "total",
        ],
        x=[
            "Expected Contribution",
            "Campaign Cost",
            "Expected Net Benefit",
        ],
        y=[
            total_contribution,
            -total_cost,
            0,
        ],
        text=[
            format_currency(total_contribution),
            format_currency(-total_cost),
            format_currency(net_benefit),
        ],
        textposition="outside",
        connector={
            "line": {"color": GRAY_COLOR}
        },
        increasing={
            "marker": {"color": PRIMARY_COLOR}
        },
        decreasing={
            "marker": {"color": RED_COLOR}
        },
        totals={
            "marker": {"color": NAVY_COLOR}
        },
    )
)

fig.update_layout(
    title="Contribution to Simulated Net Benefit",
    yaxis_title="Financial Value (GBP)",
    showlegend=False,
)

fig.update_yaxes(tickprefix="£")

show_chart(fig, height=400)

st.caption(
    "Net benefit = Expected contribution − Campaign cost. "
    "ROI = Net benefit ÷ Campaign cost × 100."
)


# ============================================================
# 11. CAMPAIGN ELIGIBILITY AND ACTION CATALOGUE
# ============================================================

st.divider()

st.header("Campaign Eligibility & Action Catalogue")

st.caption(
    "This section uses full-population Phase 8 reports. "
    "Main customer filters do not change campaign eligibility rules."
)

eligibility = reports["campaign_eligibility_summary"].copy()

eligibility = eligibility.merge(
    reports["campaign_actions"][
        [
            "ActionID",
            "CampaignObjective",
            "ActionType",
        ]
    ],
    on="ActionID",
    how="left",
    validate="one_to_one",
)

fig = go.Figure()

fig.add_trace(
    go.Bar(
        x=eligibility["CampaignAction"],
        y=eligibility["EligibleCustomers"],
        name="Eligible Customers",
        marker_color=PRIMARY_COLOR,
    )
)

fig.add_trace(
    go.Bar(
        x=eligibility["CampaignAction"],
        y=eligibility["IneligibleCustomers"],
        name="Ineligible Customers",
        marker_color=GRAY_COLOR,
    )
)

fig.update_layout(
    title="Customer Eligibility by Campaign Action",
    barmode="stack",
    xaxis_title="Campaign Action",
    yaxis_title="Customers",
)

show_chart(fig, height=420)

st.dataframe(
    eligibility,
    hide_index=True,
    width="stretch",
)

st.caption(
    "A customer may be eligible for multiple actions. "
    "The optimizer selects exactly one action per customer."
)

with st.expander("View Complete Campaign Action Catalogue"):

    st.dataframe(
        reports["campaign_actions"],
        hide_index=True,
        width="stretch",
    )


with st.expander("View Candidate Campaign Profitability"):

    st.caption(
        "These metrics describe eligible candidate combinations, "
        "not the final optimized campaign allocation."
    )

    st.dataframe(
        reports["campaign_profitability_summary"].round(2),
        hide_index=True,
        width="stretch",
    )


# ============================================================
# 12. CAMPAIGN STRATEGY COMPARISON
# ============================================================

st.divider()

st.header("Campaign Strategy Comparison")

st.caption(
    "Comparison of the five original full-population strategies "
    "under the Phase 8 budget and simulation assumptions."
)

strategy = reports["strategy_performance_summary"].copy()

strategy = strategy.sort_values("StrategyRank")

best_strategy = strategy.iloc[0]
second_strategy = strategy.iloc[1]

improvement = (
    best_strategy["ExpectedNetBenefit"]
    - second_strategy["ExpectedNetBenefit"]
)

improvement_pct = safe_divide(
    improvement,
    second_strategy["ExpectedNetBenefit"],
) * 100


strategy_cols = st.columns(3)

metric_card(
    strategy_cols[0],
    "Best Strategy",
    str(best_strategy["Strategy"]),
)

metric_card(
    strategy_cols[1],
    "Additional Net Benefit",
    format_currency(improvement),
)

metric_card(
    strategy_cols[2],
    "Improvement vs Runner-Up",
    f"{improvement_pct:.2f}%",
)


strategy["StrategyType"] = np.where(
    strategy["StrategyRank"] == 1,
    "Best Strategy",
    "Baseline",
)

fig = px.bar(
    strategy.sort_values("ExpectedNetBenefit"),
    x="ExpectedNetBenefit",
    y="Strategy",
    orientation="h",
    color="StrategyType",
    color_discrete_map={
        "Best Strategy": PRIMARY_COLOR,
        "Baseline": GRAY_COLOR,
    },
    title="Simulated Net Benefit Across Strategies",
    labels={
        "ExpectedNetBenefit": "Net Benefit (GBP)",
    },
)

fig.update_xaxes(tickprefix="£")

show_chart(fig, height=400)


left, right = st.columns(2)

with left:

    fig = px.bar(
        strategy,
        x="Strategy",
        y="ExpectedROI",
        color="StrategyType",
        color_discrete_map={
            "Best Strategy": PRIMARY_COLOR,
            "Baseline": GRAY_COLOR,
        },
        title="Simulated ROI by Strategy",
        labels={"ExpectedROI": "ROI (%)"},
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(ticksuffix="%")

    show_chart(fig, height=380)


with right:

    fig = px.bar(
        strategy,
        x="Strategy",
        y="CampaignCoveragePct",
        color="StrategyType",
        color_discrete_map={
            "Best Strategy": PRIMARY_COLOR,
            "Baseline": GRAY_COLOR,
        },
        title="Campaign Coverage by Strategy",
        labels={
            "CampaignCoveragePct": "Coverage (%)"
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(ticksuffix="%", range=[0, 100])

    show_chart(fig, height=380)


st.dataframe(
    strategy.drop(columns=["StrategyType"]).round(2),
    hide_index=True,
    width="stretch",
)

st.info(
    "The original MILP optimizer maximizes simulated net benefit "
    "subject to the budget, campaign eligibility, mandatory manual "
    "reviews and one-action-per-customer constraints."
)


# ============================================================
# 13. CUSTOMER-LEVEL CAMPAIGN RECOMMENDATIONS
# ============================================================

st.divider()

st.header("Customer-Level Campaign Recommendations")

search_col, sort_col = st.columns([2, 1])

with search_col:

    search_id = st.text_input(
        "Search Customer ID",
        placeholder="Example: 18102",
    )

with sort_col:

    sort_column = st.selectbox(
        "Sort Customers By",
        [
            "ExpectedNetBenefit",
            "RetentionPriorityScore",
            "OpportunityValue_90D",
            "ChurnProbability",
            "AdjustedCLV_90D",
            "CostPerCustomer",
        ],
    )


customer_results = filtered.copy()

if search_id.strip():

    customer_results = customer_results[
        customer_results["Customer ID"].str.contains(
            search_id.strip(),
            regex=False,
            na=False,
        )
    ]

customer_results = customer_results.sort_values(
    sort_column,
    ascending=False,
)

st.caption(
    f"Matching customers: {len(customer_results):,}"
)

display_columns = [
    "Customer ID",
    "RFMSegment",
    "RiskCategory",
    "CLVSegment",
    "RetentionPriorityCategory",
    "ChurnProbability",
    "AdjustedCLV_90D",
    "OpportunityValue_90D",
    "CampaignAction",
    "CostPerCustomer",
    "ExpectedIncrementalRevenue",
    "ExpectedContribution",
    "ExpectedNetBenefit",
    "ExpectedROI",
]

display_data = customer_results[display_columns].copy()

display_data["ChurnProbability"] *= 100

display_data.loc[
    display_data["CostPerCustomer"] == 0,
    "ExpectedROI",
] = np.nan

if customer_results.empty:

    st.info("No matching customer IDs found.")

else:

    st.dataframe(
        display_data,
        hide_index=True,
        width="stretch",
        height=420,
        column_config={
            "RFMSegment": "RFM Segment",
            "RiskCategory": "Churn Risk",
            "CLVSegment": "Value Segment",
            "RetentionPriorityCategory": "Priority",
            "CampaignAction": "Recommended Campaign",
            "ChurnProbability": st.column_config.NumberColumn(
                "Churn Probability",
                format="%.2f%%",
            ),
            "AdjustedCLV_90D": st.column_config.NumberColumn(
                "Adjusted CLV",
                format="£%.2f",
            ),
            "OpportunityValue_90D": st.column_config.NumberColumn(
                "Opportunity Value",
                format="£%.2f",
            ),
            "CostPerCustomer": st.column_config.NumberColumn(
                "Campaign Cost",
                format="£%.2f",
            ),
            "ExpectedIncrementalRevenue": st.column_config.NumberColumn(
                "Incremental Revenue",
                format="£%.2f",
            ),
            "ExpectedContribution": st.column_config.NumberColumn(
                "Contribution",
                format="£%.2f",
            ),
            "ExpectedNetBenefit": st.column_config.NumberColumn(
                "Net Benefit",
                format="£%.2f",
            ),
            "ExpectedROI": st.column_config.NumberColumn(
                "ROI",
                format="%.2f%%",
            ),
        },
    )


# ============================================================
# 14. INDIVIDUAL CAMPAIGN DETAILS
# ============================================================

if not customer_results.empty:

    st.subheader("Individual Campaign Decision")

    selected_customer_id = st.selectbox(
        "Select Customer",
        options=customer_results["Customer ID"].tolist(),
    )

    customer = customer_results[
        customer_results["Customer ID"]
        == selected_customer_id
    ].iloc[0]

    st.markdown(
        f"**Recommended Action:** {customer['CampaignAction']}"
    )

    action_details = reports["campaign_actions"][
        reports["campaign_actions"]["ActionID"]
        == customer["ActionID"]
    ]

    if not action_details.empty:

        st.caption(
            str(action_details.iloc[0]["CampaignObjective"])
        )

    detail_cols = st.columns(3)

    metric_card(
        detail_cols[0],
        "Campaign Cost",
        f"£{customer['CostPerCustomer']:,.2f}",
    )

    metric_card(
        detail_cols[1],
        "Simulated Incremental Revenue",
        format_currency(
            customer["ExpectedIncrementalRevenue"]
        ),
    )

    metric_card(
        detail_cols[2],
        "Simulated Net Benefit",
        format_currency(
            customer["ExpectedNetBenefit"]
        ),
    )

    detail_cols2 = st.columns(3)

    metric_card(
        detail_cols2[0],
        "Churn Probability",
        f"{customer['ChurnProbability'] * 100:.2f}%",
    )

    metric_card(
        detail_cols2[1],
        "Retention Priority",
        str(customer["RetentionPriorityCategory"]),
    )

    metric_card(
        detail_cols2[2],
        "Opportunity Value",
        format_currency(
            customer["OpportunityValue_90D"]
        ),
    )

    scenario_data = pd.DataFrame(
        {
            "Scenario": [
                "Pessimistic",
                "Realistic",
                "Optimistic",
            ],
            "NetBenefit": [
                customer["ExpectedPessimisticNetBenefit"],
                customer["ExpectedRealisticNetBenefit"],
                customer["ExpectedOptimisticNetBenefit"],
            ],
        }
    )

    fig = px.bar(
        scenario_data,
        x="Scenario",
        y="NetBenefit",
        color="Scenario",
        color_discrete_map={
            "Pessimistic": "#F97316",
            "Realistic": PRIMARY_COLOR,
            "Optimistic": "#16A34A",
        },
        title="Individual Campaign Scenario Estimates",
        labels={
            "NetBenefit": "Simulated Net Benefit (GBP)"
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickprefix="£")

    show_chart(fig, height=320)

    if customer["CampaignAction"] == "Manual Review":

        st.warning(
            "Manual review is required before campaign investment. "
            "The review cost is included in the optimized budget."
        )

    elif customer["CampaignAction"] == "No Intervention":

        st.info(
            "No paid intervention was selected for this customer "
            "under the original optimization assumptions."
        )

    else:

        st.caption(
            "This is a simulated campaign recommendation, "
            "not an observed individual treatment effect."
        )


# ============================================================
# 15. BUSINESS INSIGHTS
# ============================================================

st.divider()

st.header("Business Insights")

st.caption(
    "These insights describe the original full-population "
    "Phase 8 analysis."
)

insights = reports["decision_engine_insights"]

for _, insight in insights.iterrows():

    with st.expander(
        f"{insight['Category']} — {insight['Priority']} Priority"
    ):

        st.markdown(
            f"**Insight:** {insight['Insight']}"
        )

        st.markdown(
            f"**Recommendation:** {insight['Recommendation']}"
        )

        st.caption(
            f"Estimate type: {insight['EstimateType']}"
        )


# ============================================================
# 16. ASSUMPTIONS AND LIMITATIONS
# ============================================================

st.header("Assumptions & Limitations")

with st.expander("View Decision Engine Assumptions and Limitations"):

    limitations = reports["decision_engine_limitations"]

    for _, limitation in limitations.iterrows():

        st.markdown(
            f"**{limitation['Category']}**"
        )

        st.write(
            f"Assumption: {limitation['Assumption']}"
        )

        st.write(
            f"Limitation: {limitation['Limitation']}"
        )

        st.write(
            f"Future improvement: "
            f"{limitation['FutureImprovement']}"
        )

        st.divider()


st.info(
    "Real-world deployment requires controlled A/B testing, "
    "validated campaign uplift, actual intervention costs "
    "and business-specific contribution margins."
)


# ============================================================
# 17. EXPORT REPORTS
# ============================================================

st.divider()

st.header("Export Campaign Reports")

st.caption(
    "Customer exports respect filters and customer search. "
    "Campaign, priority and matrix exports respect the main filters. "
    "Strategy, eligibility and business reports retain the "
    "original full-population results."
)

exports = [
    (
        "Download Customer Campaign Decisions",
        customer_results,
        "customer_campaign_decisions_filtered.csv",
    ),
    (
        "Download Campaign Performance",
        campaign_summary,
        "campaign_performance_filtered.csv",
    ),
    (
        "Download Risk-Value Matrix",
        risk_matrix.reset_index(),
        "risk_value_matrix_filtered.csv",
    ),
    (
        "Download Risk-Value CLV Matrix",
        value_matrix.reset_index(),
        "risk_value_clv_matrix_filtered.csv",
    ),
    (
        "Download Opportunity Value Matrix",
        opportunity_matrix.reset_index(),
        "opportunity_value_matrix_filtered.csv",
    ),
    (
        "Download Retention Priority Summary",
        priority_summary,
        "retention_priority_filtered.csv",
    ),
    (
        "Download Campaign Eligibility",
        eligibility,
        "campaign_eligibility.csv",
    ),
    (
        "Download Strategy Comparison",
        reports["strategy_performance_summary"],
        "strategy_performance_summary.csv",
    ),
    (
        "Download Decision Engine KPIs",
        reports["decision_engine_kpis"],
        "decision_engine_kpis.csv",
    ),
    (
        "Download Business Insights",
        insights,
        "decision_engine_insights.csv",
    ),
    (
        "Download Assumptions and Limitations",
        reports["decision_engine_limitations"],
        "decision_engine_limitations.csv",
    ),
]

export_cols = st.columns(2)

for index, (label, data, filename) in enumerate(exports):

    with export_cols[index % 2]:

        download_csv(
            label,
            data,
            filename,
            key=f"campaign_export_{index}",
        )


# ============================================================
# 18. FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748B;
        font-size:12px;
        padding:10px;
    ">
        RetainIQ v1.0.0 |
        Customer Intelligence & Retention Analytics |
        Historical retail data |
        Simulated campaign outcomes
    </div>
    """,
    unsafe_allow_html=True,
)

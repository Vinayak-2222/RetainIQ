
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==================================================
# CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "retention"

PRIMARY_COLOR = "#0F766E"

SEGMENT_COLORS = {
    "Champions": "#16A34A",
    "At-Risk Customers": "#F97316",
    "Promising Customers": "#2563EB",
    "Inactive Customers": "#64748B",
    "Low Net Value / Review": "#DC2626",
}

INACTIVITY_COLORS = {
    "Active": "#16A34A",
    "Recently Inactive": "#2563EB",
    "At Risk": "#F59E0B",
    "Dormant": "#F97316",
    "Long-Term Inactive": "#DC2626",
}


# ==================================================
# DATA LOADING
# ==================================================

@st.cache_data
def load_retention_data():
    customers = pd.read_csv(
        DATA_DIR / "customer_retention_features.csv",
        dtype={"Customer ID": str},
        parse_dates=["FirstPurchase", "LastPurchase"],
    )

    reports = {}

    for path in REPORT_DIR.glob("*.csv"):
        reports[path.stem] = pd.read_csv(path)

    return customers, reports


try:
    customers, reports = load_retention_data()

except Exception as error:
    st.error(f"Unable to load retention data: {error}")
    st.stop()


# ==================================================
# PAGE HEADER
# ==================================================

st.title("Retention & Cohort Analysis")

st.caption(
    "Understand repeat purchasing, customer retention, "
    "inactivity and reactivation opportunities."
)

st.divider()

st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Currency: GBP"
)


# ==================================================
# FILTERS
# ==================================================

st.subheader("Retention Filters")

segments = list(SEGMENT_COLORS.keys())

col1, col2 = st.columns(2)

with col1:
    selected_segments = st.multiselect(
        "Customer Segments",
        options=segments,
        default=segments,
    )

with col2:
    customer_types = sorted(
        customers["CustomerType"].unique()
    )

    selected_types = st.multiselect(
        "Customer Type",
        options=customer_types,
        default=customer_types,
    )

filtered = customers[
    customers["Segment"].isin(selected_segments)
    & customers["CustomerType"].isin(selected_types)
].copy()

if filtered.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

st.caption(
    f"Showing {len(filtered):,} of "
    f"{len(customers):,} customers"
)

st.divider()


# ==================================================
# RETENTION KPIs
# ==================================================

st.subheader("Retention Overview")

total = len(filtered)

repeat = int(
    (filtered["TotalOrders"] > 1).sum()
)

one_time = total - repeat

repeat_rate = repeat / total * 100

cols = st.columns(3)

cols[0].metric("Total Customers", f"{total:,}")
cols[1].metric("Repeat Customers", f"{repeat:,}")
cols[2].metric("One-Time Customers", f"{one_time:,}")

cols = st.columns(3)

cols[0].metric(
    "Repeat Purchase Rate",
    f"{repeat_rate:.2f}%",
)

cols[1].metric(
    "Average Customer Lifespan",
    f"{filtered['CustomerLifespan'].mean():.2f} days",
)

cols[2].metric(
    "Average Customer Tenure",
    f"{filtered['CustomerTenure'].mean():.2f} days",
)

st.caption(
    "Repeat customers have more than one observed "
    "purchase invoice. Lifespan measures the period "
    "between first and last observed purchases."
)

st.divider()


# ==================================================
# REPEAT PURCHASE ANALYSIS
# ==================================================

st.subheader("Repeat Purchase Analysis")

col1, col2 = st.columns(2)

with col1:
    buyer_summary = pd.DataFrame({
        "Customer Type": [
            "Repeat Buyers",
            "One-Time Buyers",
        ],
        "Customers": [repeat, one_time],
    })

    fig = px.pie(
        buyer_summary,
        names="Customer Type",
        values="Customers",
        hole=0.55,
        title="Customer Purchase Behavior",
        color="Customer Type",
        color_discrete_map={
            "Repeat Buyers": PRIMARY_COLOR,
            "One-Time Buyers": "#94A3B8",
        },
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
    )

    st.plotly_chart(fig, width="stretch")

with col2:
    segment_data = filtered.assign(
        IsRepeat=filtered["TotalOrders"] > 1
    )

    segment_repeat = (
        segment_data.groupby("Segment")
        .agg(
            Customers=("Customer ID", "count"),
            RepeatCustomers=("IsRepeat", "sum"),
        )
        .reset_index()
    )

    segment_repeat["RepeatPurchaseRate"] = (
        segment_repeat["RepeatCustomers"]
        / segment_repeat["Customers"] * 100
    )

    segment_repeat = segment_repeat.sort_values(
        "RepeatPurchaseRate"
    )

    fig = px.bar(
        segment_repeat,
        x="RepeatPurchaseRate",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=SEGMENT_COLORS,
        title="Repeat Purchase Rate by Segment",
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Repeat Purchase Rate (%)",
        yaxis_title="",
    )

    fig.update_xaxes(range=[0, 105])

    st.plotly_chart(fig, width="stretch")

st.caption(
    "Historical repeat purchase rate is not the "
    "probability of a future purchase."
)

st.divider()


# ==================================================
# CUSTOMER INACTIVITY
# ==================================================

st.subheader("Customer Inactivity Analysis")

inactivity = (
    filtered["InactivityStatus"]
    .value_counts()
    .rename_axis("Status")
    .reset_index(name="Customers")
)

inactivity["Percentage"] = (
    inactivity["Customers"] / total * 100
)

status_order = list(INACTIVITY_COLORS.keys())

fig = px.bar(
    inactivity,
    x="Status",
    y="Customers",
    color="Status",
    color_discrete_map=INACTIVITY_COLORS,
    category_orders={"Status": status_order},
    text="Customers",
    title="Customer Inactivity Distribution",
)

fig.update_layout(
    showlegend=False,
    xaxis_title="Inactivity Status",
    yaxis_title="Customers",
)

st.plotly_chart(fig, width="stretch")

st.dataframe(
    inactivity,
    hide_index=True,
    width="stretch",
    column_config={
        "Percentage": st.column_config.NumberColumn(
            format="%.2f%%"
        )
    },
)

st.caption(
    "Inactivity categories describe historical "
    "purchase behavior, not confirmed permanent churn."
)

st.divider()


# ==================================================
# CUSTOMER LIFECYCLE
# ==================================================

st.subheader("Customer Lifecycle Analysis")

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(
        filtered,
        x="CustomerLifespan",
        nbins=40,
        title="Customer Lifespan Distribution",
        color_discrete_sequence=[PRIMARY_COLOR],
    )

    fig.update_layout(
        xaxis_title="Customer Lifespan (Days)",
        yaxis_title="Customers",
    )

    st.plotly_chart(fig, width="stretch")

with col2:
    fig = px.histogram(
        filtered,
        x="DaysSinceLastPurchase",
        nbins=40,
        title="Days Since Last Purchase",
        color_discrete_sequence=["#64748B"],
    )

    fig.update_layout(
        xaxis_title="Days Since Last Purchase",
        yaxis_title="Customers",
    )

    st.plotly_chart(fig, width="stretch")

lifecycle = (
    filtered.groupby("Segment")
    .agg(
        Customers=("Customer ID", "count"),
        AverageLifespan=("CustomerLifespan", "mean"),
        AverageRecency=("DaysSinceLastPurchase", "mean"),
        AverageTenure=("CustomerTenure", "mean"),
        AverageOrders=("TotalOrders", "mean"),
        NetRevenue=("Monetary", "sum"),
    )
    .reset_index()
)

st.dataframe(
    lifecycle.round(2),
    hide_index=True,
    width="stretch",
)

st.divider()


# ==================================================
# HISTORICAL COHORT ANALYSIS
# ==================================================

st.subheader("Cohort Retention Analysis")

st.info(
    "Cohort charts, acquisition and reactivation "
    "reports use the full historical population. "
    "The customer filters above do not change "
    "these precomputed reports."
)

st.caption(
    "A cohort groups customers by their first "
    "observed purchase month. December 2011 is "
    "excluded from retention matrices because "
    "it is an incomplete month."
)

max_month = st.slider(
    "Maximum Cohort Age (Months)",
    min_value=3,
    max_value=23,
    value=12,
)

tab1, tab2 = st.tabs([
    "Customer Retention",
    "Revenue Retention",
])


def show_cohort_heatmap(report_name, title):
    matrix = (
        reports[report_name]
        .set_index("CohortMonth")
        .copy()
    )

    columns = [
        str(month)
        for month in range(max_month + 1)
    ]

    matrix = matrix[columns]

    fig = px.imshow(
        matrix,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="Teal",
        labels={
            "x": "Months Since First Purchase",
            "y": "Cohort Month",
            "color": "Retention (%)",
        },
        title=title,
    )

    fig.update_layout(height=760)

    fig.update_traces(
        hovertemplate=(
            "Cohort: %{y}<br>"
            "Month: %{x}<br>"
            "Retention: %{z:.2f}%"
            "<extra></extra>"
        )
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "Blank cells represent months that were "
        "not observed. They are not zero retention."
    )


with tab1:
    show_cohort_heatmap(
        "customer_retention_matrix",
        "Customer Retention by Cohort",
    )

    st.caption(
        "Percentage of the original cohort "
        "that purchased during each month."
    )

with tab2:
    show_cohort_heatmap(
        "revenue_retention_matrix",
        "Revenue Retention by Cohort",
    )

    st.caption(
        "Monthly gross purchase revenue relative "
        "to the cohort's first-month revenue. "
        "Values may exceed 100%."
    )

st.divider()


# ==================================================
# MONTHLY CUSTOMER ACQUISITION
# ==================================================

st.subheader("Monthly Customer Acquisition")

acquisition = reports["monthly_acquisition"]

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        acquisition,
        x="AcquisitionMonth",
        y="NewCustomers",
        title="First Observed Customers by Month",
        color_discrete_sequence=[PRIMARY_COLOR],
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Customers",
    )

    st.plotly_chart(fig, width="stretch")

with col2:
    fig = px.line(
        acquisition,
        x="AcquisitionMonth",
        y="CumulativeCustomers",
        markers=True,
        title="Cumulative Customer Growth",
        color_discrete_sequence=[PRIMARY_COLOR],
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Cumulative Customers",
    )

    st.plotly_chart(fig, width="stretch")

st.caption(
    "Acquisition means first observed purchase, "
    "not necessarily the customer's actual "
    "first-ever purchase. December 2011 is partial."
)

st.divider()


# ==================================================
# REACTIVATION ANALYSIS
# ==================================================

st.subheader("Customer Reactivation Analysis")

reactivation = reports["reactivation_summary"].copy()

cols = st.columns(len(reactivation))

for col, (_, row) in zip(
    cols, reactivation.iterrows()
):
    col.metric(
        f"Returned After {int(row['InactivityDays'])}+ Days",
        f"{int(row['ReactivatedCustomers']):,}",
    )

reactivation["InactivityPeriod"] = (
    reactivation["InactivityDays"]
    .astype(str) + "+ Days"
)

fig = px.bar(
    reactivation,
    x="InactivityPeriod",
    y="ReactivatedCustomers",
    text="ReactivatedCustomers",
    title="Customers Returning After Inactivity",
    color_discrete_sequence=[PRIMARY_COLOR],
)

fig.update_layout(
    xaxis_title="Inactivity Period",
    yaxis_title="Reactivated Customers",
)

st.plotly_chart(fig, width="stretch")

st.dataframe(
    reactivation.drop(columns="InactivityPeriod"),
    hide_index=True,
    width="stretch",
    column_config={
        "RepeatCustomerPercentage":
            st.column_config.NumberColumn(
                format="%.2f%%"
            )
    },
)

st.caption(
    "These are historical return events. "
    "The thresholds overlap, and percentages "
    "use repeat customers as the denominator. "
    "They are not future reactivation probabilities."
)

st.divider()


# ==================================================
# SEGMENT RETENTION SUMMARY
# ==================================================

st.subheader("Segment Retention Summary")

summary = (
    filtered.assign(
        IsRepeat=filtered["TotalOrders"] > 1
    )
    .groupby("Segment")
    .agg(
        TotalCustomers=("Customer ID", "count"),
        RepeatCustomers=("IsRepeat", "sum"),
        AverageLifespan=("CustomerLifespan", "mean"),
        AverageRecency=("DaysSinceLastPurchase", "mean"),
        AverageTenure=("CustomerTenure", "mean"),
        AverageOrders=("TotalOrders", "mean"),
        TotalMonetary=("Monetary", "sum"),
    )
    .reset_index()
)

summary["OneTimeCustomers"] = (
    summary["TotalCustomers"]
    - summary["RepeatCustomers"]
)

summary["RepeatPurchaseRate"] = (
    summary["RepeatCustomers"]
    / summary["TotalCustomers"] * 100
)

st.dataframe(
    summary.round(2),
    hide_index=True,
    width="stretch",
)

st.divider()


# ==================================================
# CUSTOMER-LEVEL RETENTION
# ==================================================

st.subheader("Customer-Level Retention")

search_id = st.text_input(
    "Search Customer ID",
    placeholder="Example: 12347",
)

customer_table = filtered.copy()

if search_id.strip():
    customer_table = customer_table[
        customer_table["Customer ID"].str.contains(
            search_id.strip(),
            regex=False,
            na=False,
        )
    ]

st.caption(
    f"Matching customers: {len(customer_table):,}"
)

st.dataframe(
    customer_table,
    hide_index=True,
    width="stretch",
    height=400,
)

st.divider()


# ==================================================
# REPORT EXPORTS
# ==================================================

st.subheader("Export Retention Reports")

st.caption(
    "Customer and segment exports respect the "
    "selected filters. Cohort and reactivation "
    "exports contain full historical reports."
)


def download_report(label, dataframe, filename):
    st.download_button(
        label=label,
        data=dataframe.to_csv(index=False),
        file_name=filename,
        mime="text/csv",
        width="stretch",
    )


col1, col2 = st.columns(2)

with col1:
    download_report(
        "Download Customer Retention",
        customer_table,
        "retainiq_customer_retention.csv",
    )

    download_report(
        "Download Customer Cohorts",
        reports["customer_retention_matrix"],
        "retainiq_customer_cohorts.csv",
    )

    download_report(
        "Download Reactivation Report",
        reports["reactivation_summary"],
        "retainiq_reactivation.csv",
    )

with col2:
    download_report(
        "Download Segment Retention",
        summary,
        "retainiq_segment_retention.csv",
    )

    download_report(
        "Download Revenue Cohorts",
        reports["revenue_retention_matrix"],
        "retainiq_revenue_cohorts.csv",
    )

    download_report(
        "Download Monthly Acquisition",
        acquisition,
        "retainiq_monthly_acquisition.csv",
    )

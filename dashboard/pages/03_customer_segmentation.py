
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.formatters import (
    format_compact_currency,
    format_number,
)

# --------------------------------------------------
# Configuration
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

SEGMENT_COLORS = {
    "Champions": "#16A34A",
    "At-Risk Customers": "#F97316",
    "Promising Customers": "#2563EB",
    "Inactive Customers": "#64748B",
    "Low Net Value / Review": "#DC2626",
}

SEGMENT_ORDER = list(SEGMENT_COLORS.keys())


# --------------------------------------------------
# Data loading
# --------------------------------------------------

@st.cache_data
def load_segmentation_data():

    customers = pd.read_csv(
        ROOT_DIR / "data/processed/customer_segments.csv",
        dtype={"Customer ID": str},
    )

    summary = pd.read_csv(
        ROOT_DIR / "reports/segmentation/segment_business_summary.csv"
    )

    return customers, summary


customers, summary = load_segmentation_data()


# --------------------------------------------------
# Page header
# --------------------------------------------------

st.title("Customer Segmentation")

st.caption(
    "Understand customer behavior, customer value "
    "and retention opportunities using RFM analysis."
)

st.divider()

st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Segmentation method: K-Means | Currency: GBP"
)


# --------------------------------------------------
# Filters
# --------------------------------------------------

st.subheader("Segmentation Filters")

selected_segments = st.multiselect(
    "Customer Segments",
    options=SEGMENT_ORDER,
    default=SEGMENT_ORDER,
)

if not selected_segments:
    st.warning("Please select at least one customer segment.")
    st.stop()

filtered = customers[
    customers["Segment"].isin(selected_segments)
].copy()

filtered_summary = summary[
    summary["Segment"].isin(selected_segments)
].copy()

st.caption(
    f"Showing {len(filtered):,} of "
    f"{len(customers):,} customers"
)

if filtered.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

st.divider()


# --------------------------------------------------
# KPI cards
# --------------------------------------------------

st.subheader("Segmentation Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Customers",
    format_number(len(filtered)),
    border=True,
)

col2.metric(
    "Customer Segments",
    filtered["Segment"].nunique(),
    border=True,
)

col3.metric(
    "Historical Net Revenue",
    format_compact_currency(filtered["Monetary"].sum()),
    border=True,
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Recency",
    f'{filtered["Recency"].mean():.2f} days',
    border=True,
)

col5.metric(
    "Average Frequency",
    f'{filtered["Frequency"].mean():.2f}',
    border=True,
)

col6.metric(
    "Average Monetary Value",
    f'£{filtered["Monetary"].mean():,.2f}',
    border=True,
)

st.caption(
    "Recency: days since last observed purchase. "
    "Frequency: unique purchase invoices. "
    "Monetary: historical spending after eligible cancellations."
)

st.divider()


# --------------------------------------------------
# Customer distribution and revenue
# --------------------------------------------------

st.subheader("Customer Distribution & Revenue Contribution")

left, right = st.columns(2)

distribution = filtered_summary.sort_values(
    "TotalCustomers"
)

fig = px.bar(
    distribution,
    x="TotalCustomers",
    y="Segment",
    color="Segment",
    orientation="h",
    color_discrete_map=SEGMENT_COLORS,
    text="TotalCustomers",
    title="Customers by Segment",
)

fig.update_traces(textposition="outside")

fig.update_layout(
    showlegend=False,
    template="plotly_white",
    height=400,
    xaxis_title="Customers",
    yaxis_title="",
    margin=dict(l=10, r=45, t=50, b=20),
)

left.plotly_chart(fig, width="stretch")

revenue = filtered_summary.sort_values(
    "TotalMonetary"
)

fig = px.bar(
    revenue,
    x="TotalMonetary",
    y="Segment",
    color="Segment",
    orientation="h",
    color_discrete_map=SEGMENT_COLORS,
    title="Historical Net Revenue by Segment",
)

fig.update_layout(
    showlegend=False,
    template="plotly_white",
    height=400,
    xaxis_title="Net Revenue (GBP)",
    yaxis_title="",
    margin=dict(l=10, r=20, t=50, b=20),
)

fig.update_xaxes(tickprefix="£")

right.plotly_chart(fig, width="stretch")

st.caption(
    "Negative net revenue is retained for customers whose "
    "eligible cancellations exceed recorded purchases."
)

st.divider()


# --------------------------------------------------
# RFM characteristics
# --------------------------------------------------

st.subheader("RFM Segment Characteristics")

metrics = [
    ("AvgRecency", "Average Recency", "Days"),
    ("AvgFrequency", "Average Frequency", "Orders"),
    ("AvgMonetary", "Average Monetary Value", "GBP"),
]

columns = st.columns(3)

for column, (metric, title, axis_label) in zip(
    columns, metrics
):

    chart_data = filtered_summary.sort_values(metric)

    fig = px.bar(
        chart_data,
        x=metric,
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=SEGMENT_COLORS,
        title=title,
    )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=350,
        xaxis_title=axis_label,
        yaxis_title="",
        margin=dict(l=5, r=15, t=50, b=20),
    )

    if metric == "AvgMonetary":
        fig.update_xaxes(tickprefix="£")

    column.plotly_chart(fig, width="stretch")

st.divider()


# --------------------------------------------------
# Interactive customer scatter plot
# --------------------------------------------------

st.subheader("Interactive RFM Customer Analysis")

st.caption(
    "Each point represents one customer. "
    "Hover over a point to explore their RFM values."
)

axis_options = {
    "Recency (Days)": "Recency",
    "Frequency (Orders)": "Frequency",
    "Monetary Value (GBP)": "Monetary",
}

left, right = st.columns(2)

x_label = left.selectbox(
    "X-Axis",
    options=list(axis_options.keys()),
    index=0,
)

y_label = right.selectbox(
    "Y-Axis",
    options=list(axis_options.keys()),
    index=1,
)

x_axis = axis_options[x_label]
y_axis = axis_options[y_label]

fig = px.scatter(
    filtered,
    x=x_axis,
    y=y_axis,
    color="Segment",
    color_discrete_map=SEGMENT_COLORS,
    hover_name="Customer ID",
    hover_data=[
        field for field in ["Recency", "Frequency", "Monetary"]
        if field not in [x_axis, y_axis]
    ],
    opacity=0.65,
    render_mode="webgl",
    title=f"{x_label} vs {y_label}",
)

fig.update_traces(marker=dict(size=7))

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title=x_label,
    yaxis_title=y_label,
    legend_title="Customer Segment",
)

st.plotly_chart(fig, width="stretch")

st.caption(
    "RFM segments describe historical purchasing behavior. "
    "They are not confirmed churn outcomes."
)

st.divider()


# --------------------------------------------------
# Segment business summary
# --------------------------------------------------

st.subheader("Segment Business Summary")

display_summary = filtered_summary[
    [
        "Segment",
        "TotalCustomers",
        "CustomerPercentage",
        "AvgRecency",
        "AvgFrequency",
        "AvgMonetary",
        "TotalMonetary",
        "MonetaryPercentage",
    ]
].copy()

st.dataframe(
    display_summary,
    hide_index=True,
    width="stretch",
    column_config={
        "Segment": "Customer Segment",
        "TotalCustomers": "Customers",
        "CustomerPercentage": st.column_config.NumberColumn(
            "Customer Share",
            format="%.2f%%",
        ),
        "AvgRecency": st.column_config.NumberColumn(
            "Avg. Recency",
            format="%.2f",
        ),
        "AvgFrequency": st.column_config.NumberColumn(
            "Avg. Frequency",
            format="%.2f",
        ),
        "AvgMonetary": st.column_config.NumberColumn(
            "Avg. Monetary",
            format="£%.2f",
        ),
        "TotalMonetary": st.column_config.NumberColumn(
            "Net Revenue",
            format="£%.2f",
        ),
        "MonetaryPercentage": st.column_config.NumberColumn(
            "Revenue Share",
            format="%.2f%%",
        ),
    },
)

st.caption(
    "Customer share and revenue share use the entire "
    "customer population as their denominator."
)

st.divider()


# --------------------------------------------------
# Recommended business actions
# --------------------------------------------------

st.subheader("Recommended Business Actions")

for segment in SEGMENT_ORDER:

    if segment not in selected_segments:
        continue

    row = filtered_summary[
        filtered_summary["Segment"] == segment
    ].iloc[0]

    with st.container(border=True):

        left, right = st.columns([3, 1])

        with left:
            st.markdown(f"**{segment}**")
            st.write(row["RecommendedAction"])

        with right:
            st.metric(
                "Customers",
                format_number(row["TotalCustomers"]),
            )

st.caption(
    "These are descriptive segment-level recommendations, "
    "not the optimized individual campaign decisions."
)

st.divider()


# --------------------------------------------------
# Clustering visualization
# --------------------------------------------------

st.subheader("K-Means Clustering Visualization")

with st.expander("View PCA Cluster Visualization"):

    figure_path = (
        ROOT_DIR
        / "reports/figures/rfm_pca_clusters.png"
    )

    if figure_path.exists():

        st.image(
            str(figure_path),
            width="stretch",
        )

        st.caption(
            "Original Phase 4 PCA visualization showing "
            "all five clusters. This figure is not filtered."
        )

    else:
        st.warning("PCA visualization is unavailable.")

st.divider()


# --------------------------------------------------
# Customer-level records
# --------------------------------------------------

st.subheader("Customer-Level Segmentation")

left, right = st.columns([2, 1])

customer_search = left.text_input(
    "Search Customer ID",
    placeholder="Example: 12347",
)

sort_by = right.selectbox(
    "Sort Customers By",
    options=["Monetary", "Frequency", "Recency"],
)

customer_table = filtered.copy()

if customer_search.strip():

    customer_table = customer_table[
        customer_table["Customer ID"].str.contains(
            customer_search.strip(),
            regex=False,
            na=False,
        )
    ]

customer_table = customer_table.sort_values(
    sort_by,
    ascending=(sort_by == "Recency"),
)

st.caption(
    f"Matching customers: {len(customer_table):,}"
)

if customer_table.empty:

    st.warning("No customers match the search.")

else:

    st.dataframe(
        customer_table,
        hide_index=True,
        width="stretch",
        height=400,
        column_config={
            "Monetary": st.column_config.NumberColumn(
                "Monetary (GBP)",
                format="£%.2f",
            ),
            "Recency": "Recency (Days)",
            "Frequency": "Frequency (Orders)",
            "RecommendedAction": "Recommended Action",
        },
    )

st.divider()


# --------------------------------------------------
# Export reports
# --------------------------------------------------

st.subheader("Export Segmentation Reports")

left, right = st.columns(2)

left.download_button(
    label="Download Customer Segments",
    data=customer_table.to_csv(index=False).encode("utf-8"),
    file_name="retainiq_customer_segments.csv",
    mime="text/csv",
    width="stretch",
    disabled=customer_table.empty,
)

right.download_button(
    label="Download Segment Summary",
    data=filtered_summary.to_csv(index=False).encode("utf-8"),
    file_name="retainiq_segment_summary.csv",
    mime="text/csv",
    width="stretch",
)

st.caption(
    "RetainIQ v1.0.0 | Customer Intelligence & "
    "Retention Analytics | Historical retail data"
)

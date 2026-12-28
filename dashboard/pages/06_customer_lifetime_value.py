
from pathlib import Path
import math

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# Configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "clv"

TEAL = "#0F766E"
NAVY = "#164E63"

SEGMENT_ORDER = [
    "VIP Value",
    "High Value",
    "Medium Value",
    "Low Value",
    "Single-Day / Uncertain",
    "Cancellation Review",
]

SEGMENT_COLORS = {
    "VIP Value": "#0F766E",
    "High Value": "#0891B2",
    "Medium Value": "#60A5FA",
    "Low Value": "#94A3B8",
    "Single-Day / Uncertain": "#EAB308",
    "Cancellation Review": "#DC2626",
}


# ============================================================
# Data loading
# ============================================================

@st.cache_data
def load_clv_data():
    customers = pd.read_csv(
        DATA_DIR / "customer_clv_predictions.csv",
        dtype={"Customer ID": str},
    )

    reports = {
        "kpis": pd.read_csv(
            REPORT_DIR / "clv_business_kpis.csv"
        ),
        "segments": pd.read_csv(
            REPORT_DIR / "clv_segment_summary.csv"
        ),
        "concentration": pd.read_csv(
            REPORT_DIR / "clv_concentration_summary.csv"
        ),
        "insights": pd.read_csv(
            REPORT_DIR / "clv_business_insights.csv"
        ),
        "limitations": pd.read_csv(
            REPORT_DIR / "clv_model_limitations.csv"
        ),
    }

    return customers, reports


# ============================================================
# Helper functions
# ============================================================

def currency(value):
    return f"£{value:,.2f}"


def compact_currency(value):
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:,.2f}M"

    if abs(value) >= 1_000:
        return f"£{value / 1_000:,.2f}K"

    return currency(value)


def show_chart(fig):
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=55, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displaylogo": False},
    )


def download_csv(label, dataframe, filename):
    st.download_button(
        label=label,
        data=dataframe.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        width="stretch",
    )


def create_segment_summary(data):
    summary = (
        data.groupby("CLVSegment", observed=True)
        .agg(
            Customers=("Customer ID", "count"),
            AverageFrequency=("frequency", "mean"),
            AverageInactivity=("DaysSinceLastPurchase", "mean"),
            TotalGrossCLV=("GrossCLV_90D", "sum"),
            TotalAdjustedCLV=("AdjustedCLV_90D", "sum"),
            AverageAdjustedCLV=("AdjustedCLV_90D", "mean"),
            MedianAdjustedCLV=("AdjustedCLV_90D", "median"),
            AlternativeAdjustedCLV=(
                "AdjustedProbabilisticCLV_90D", "sum"
            ),
            RecommendedAction=("CLVRecommendedAction", "first"),
        )
        .reset_index()
    )

    summary["CustomerPercentage"] = (
        summary["Customers"] / len(data) * 100
    )

    total_value = data["AdjustedCLV_90D"].sum()

    summary["CLVContributionPercentage"] = (
        summary["TotalAdjustedCLV"] / total_value * 100
        if total_value > 0 else 0.0
    )

    summary["CLVSegment"] = pd.Categorical(
        summary["CLVSegment"],
        categories=SEGMENT_ORDER,
        ordered=True,
    )

    return summary.sort_values("CLVSegment").reset_index(drop=True)


def create_concentration_summary(data):
    ranked = data.sort_values(
        "AdjustedCLV_90D",
        ascending=False,
    )

    total_value = ranked["AdjustedCLV_90D"].sum()
    rows = []

    for percentage in [1, 5, 10, 20, 25, 50]:
        count = math.ceil(len(ranked) * percentage / 100)

        value = ranked.head(count)["AdjustedCLV_90D"].sum()

        rows.append({
            "TopCustomerPercentage": percentage,
            "Customers": count,
            "AdjustedCLV": value,
            "CLVContributionPercentage": (
                value / total_value * 100
                if total_value > 0 else 0.0
            ),
        })

    return pd.DataFrame(rows)


# ============================================================
# Main page
# ============================================================

def render():

    st.title("Customer Lifetime Value")

    st.caption(
        "Estimate future customer spending, identify valuable "
        "customers and support retention investment decisions."
    )

    st.divider()

    st.caption(
        "Historical snapshot: 10 December 2011 | "
        "Prediction horizon: 90 days | Currency: GBP"
    )

    try:
        customers, reports = load_clv_data()

    except Exception as error:
        st.error(f"Unable to load CLV data: {error}")
        st.stop()

    required_columns = [
        "Customer ID",
        "CLVSegment",
        "CustomerType",
        "GrossCLV_90D",
        "AdjustedCLV_90D",
        "AdjustedProbabilisticCLV_90D",
        "HistoricalCancellationRate",
        "ExpectedCancellationValue_90D",
    ]

    missing = [
        column for column in required_columns
        if column not in customers.columns
    ]

    if missing:
        st.error(f"Missing required columns: {missing}")
        st.stop()

    # ========================================================
    # 1. Filters
    # ========================================================

    st.header("Customer Value Filters")

    available_segments = [
        segment for segment in SEGMENT_ORDER
        if segment in customers["CLVSegment"].unique()
    ]

    customer_types = sorted(
        customers["CustomerType"].dropna().unique().tolist()
    )

    col1, col2 = st.columns(2)

    with col1:
        selected_segments = st.multiselect(
            "CLV Segments",
            options=available_segments,
            default=available_segments,
        )

    with col2:
        selected_types = st.multiselect(
            "Customer Type",
            options=customer_types,
            default=customer_types,
        )

    max_clv = max(
        1,
        math.ceil(customers["AdjustedCLV_90D"].max())
    )

    value_range = st.slider(
        "Adjusted 90-Day CLV Range (£)",
        min_value=0,
        max_value=max_clv,
        value=(0, max_clv),
    )

    filtered = customers[
        customers["CLVSegment"].isin(selected_segments)
        & customers["CustomerType"].isin(selected_types)
        & customers["AdjustedCLV_90D"].between(
            value_range[0], value_range[1]
        )
    ].copy()

    if filtered.empty:
        st.warning("No customers match the selected filters.")
        st.stop()

    st.caption(
        f"Showing {len(filtered):,} of "
        f"{len(customers):,} customers"
    )

    segment_summary = create_segment_summary(filtered)
    concentration = create_concentration_summary(filtered)

    st.divider()

    # ========================================================
    # 2. CLV overview
    # ========================================================

    st.header("Customer Value Overview")

    total_customers = len(filtered)

    gross_clv = filtered["GrossCLV_90D"].sum()

    adjusted_clv = filtered["AdjustedCLV_90D"].sum()

    average_clv = filtered["AdjustedCLV_90D"].mean()

    vip_count = (
        filtered["CLVSegment"] == "VIP Value"
    ).sum()

    priority_value = filtered.loc[
        filtered["CLVSegment"].isin(
            ["VIP Value", "High Value"]
        ),
        "AdjustedCLV_90D",
    ].sum()

    priority_share = (
        priority_value / adjusted_clv * 100
        if adjusted_clv > 0 else 0.0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Customers",
        f"{total_customers:,}",
        border=True,
    )

    col2.metric(
        "90-Day Gross CLV",
        compact_currency(gross_clv),
        border=True,
    )

    col3.metric(
        "90-Day Adjusted CLV",
        compact_currency(adjusted_clv),
        border=True,
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Adjusted CLV",
        currency(average_clv),
        border=True,
    )

    col2.metric(
        "VIP Customers",
        f"{vip_count:,}",
        border=True,
    )

    col3.metric(
        "VIP + High Value Share",
        f"{priority_share:.2f}%",
        border=True,
    )

    st.caption(
        "CLV represents predicted spending over the next 90 days, "
        "not guaranteed revenue or entire lifetime profit."
    )

    st.divider()

    # ========================================================
    # 3. Customer value segmentation
    # ========================================================

    st.header("Customer Value Segmentation")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            segment_summary,
            names="CLVSegment",
            values="Customers",
            hole=0.55,
            title="Customer Distribution by Value Segment",
            color="CLVSegment",
            color_discrete_map=SEGMENT_COLORS,
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
        )

        show_chart(fig)

    with col2:

        fig = px.bar(
            segment_summary,
            x="CLVSegment",
            y="TotalAdjustedCLV",
            color="CLVSegment",
            color_discrete_map=SEGMENT_COLORS,
            category_orders={
                "CLVSegment": SEGMENT_ORDER
            },
            title="Predicted Value by Customer Segment",
            labels={
                "CLVSegment": "Value Segment",
                "TotalAdjustedCLV": "Adjusted CLV (GBP)",
            },
        )

        fig.update_layout(showlegend=False)
        fig.update_yaxes(tickprefix="£", tickformat="~s")

        show_chart(fig)

    fig = px.bar(
        segment_summary,
        x="CLVSegment",
        y="AverageAdjustedCLV",
        color="CLVSegment",
        color_discrete_map=SEGMENT_COLORS,
        category_orders={
            "CLVSegment": SEGMENT_ORDER
        },
        title="Average Predicted Value per Customer",
        labels={
            "CLVSegment": "Value Segment",
            "AverageAdjustedCLV": "Average CLV (GBP)",
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickprefix="£")

    show_chart(fig)

    st.dataframe(
        segment_summary.round(2),
        hide_index=True,
        width="stretch",
    )

    st.caption(
        "Value segment labels were assigned during Phase 7 "
        "and remain unchanged when filters are applied."
    )

    st.divider()

    # ========================================================
    # 4. CLV distribution
    # ========================================================

    st.header("Customer Lifetime Value Distribution")

    positive = filtered[
        filtered["AdjustedCLV_90D"] > 0
    ]

    zero_count = (
        filtered["AdjustedCLV_90D"] == 0
    ).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Positive CLV Customers",
        f"{len(positive):,}",
        border=True,
    )

    col2.metric(
        "Zero CLV Customers",
        f"{zero_count:,}",
        border=True,
    )

    col3.metric(
        "Median Adjusted CLV",
        currency(filtered["AdjustedCLV_90D"].median()),
        border=True,
    )

    if not positive.empty:

        log_scale = st.checkbox(
            "Use logarithmic value scale",
            value=True,
        )

        values = positive["AdjustedCLV_90D"].to_numpy(dtype=float)

        if log_scale:
            log_values = np.log10(values)
            counts, edges = np.histogram(log_values, bins=50)
            centers = (edges[:-1] + edges[1:]) / 2
            lower = 10 ** edges[:-1]
            upper = 10 ** edges[1:]

            fig = go.Figure(go.Bar(
                x=centers.tolist(),
                y=counts.tolist(),
                width=np.diff(edges).tolist(),
                marker_color=TEAL,
                customdata=np.column_stack([lower, upper]).tolist(),
                hovertemplate=(
                    "CLV: £%{customdata[0]:,.2f} – "
                    "£%{customdata[1]:,.2f}<br>"
                    "Customers: %{y:,}<extra></extra>"
                ),
            ))

            ticks = list(range(
                math.floor(edges[0]), math.ceil(edges[-1]) + 1
            ))
            fig.update_xaxes(
                tickmode="array",
                tickvals=ticks,
                ticktext=[f"£{10.0 ** t:,.2f}" if t < 0
                          else f"£{10.0 ** t:,.0f}" for t in ticks],
                title="Adjusted CLV (GBP, logarithmic scale)",
            )
        else:
            counts, edges = np.histogram(values, bins=50)
            centers = (edges[:-1] + edges[1:]) / 2

            fig = go.Figure(go.Bar(
                x=centers.tolist(),
                y=counts.tolist(),
                width=np.diff(edges).tolist(),
                marker_color=TEAL,
                customdata=np.column_stack(
                    [edges[:-1], edges[1:]]
                ).tolist(),
                hovertemplate=(
                    "CLV: £%{customdata[0]:,.2f} – "
                    "£%{customdata[1]:,.2f}<br>"
                    "Customers: %{y:,}<extra></extra>"
                ),
            ))
            fig.update_xaxes(title="Adjusted CLV (GBP)", tickprefix="£")

        fig.update_layout(
            title="Distribution of Positive Predicted CLV",
            bargap=0,
        )
        fig.update_yaxes(title="Customers", rangemode="tozero")

        show_chart(fig)

    else:
        st.info(
            "No positive CLV values exist in the selected group."
        )

    st.caption(
        "Zero-valued customers are excluded from the histogram "
        "but included in the overview metrics."
    )

    st.divider()

    # ========================================================
    # 5. Customer value concentration
    # ========================================================

    st.header("Customer Value Concentration")

    if adjusted_clv > 0:

        top20 = concentration.loc[
            concentration["TopCustomerPercentage"] == 20
        ].iloc[0]

        col1, col2 = st.columns(2)

        col1.metric(
            "Top 20% CLV Contribution",
            f"{top20['CLVContributionPercentage']:.2f}%",
            border=True,
        )

        col2.metric(
            "Top 20% Predicted Value",
            compact_currency(top20["AdjustedCLV"]),
            border=True,
        )

        fig = px.bar(
            concentration,
            x="TopCustomerPercentage",
            y="CLVContributionPercentage",
            text="CLVContributionPercentage",
            title="Predicted Value Concentration",
            labels={
                "TopCustomerPercentage": "Top Customers (%)",
                "CLVContributionPercentage": "CLV Contribution (%)",
            },
            color_discrete_sequence=[TEAL],
        )

        fig.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside",
        )

        fig.update_xaxes(
            type="category",
            ticksuffix="%",
        )

        fig.update_yaxes(
            range=[0, 110],
            ticksuffix="%",
        )

        show_chart(fig)

        ranked = filtered.sort_values(
            "AdjustedCLV_90D",
            ascending=False,
        ).reset_index(drop=True)

        ranked["CustomerShare"] = (
            (ranked.index + 1) / len(ranked) * 100
        )

        ranked["CumulativeCLVShare"] = (
            ranked["AdjustedCLV_90D"].cumsum()
            / adjusted_clv * 100
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=[0] + ranked["CustomerShare"].tolist(),
            y=[0] + ranked["CumulativeCLVShare"].tolist(),
            mode="lines",
            name="Predicted CLV",
            line=dict(color=TEAL, width=3),
        ))

        fig.add_trace(go.Scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            name="Equal Distribution",
            line=dict(
                color="#94A3B8",
                dash="dash",
            ),
        ))

        fig.update_layout(
            title="Cumulative Customer Value Curve",
            xaxis_title="Cumulative Customers (%)",
            yaxis_title="Cumulative Adjusted CLV (%)",
        )

        show_chart(fig)

    else:
        st.info(
            "Concentration analysis requires positive "
            "total adjusted CLV."
        )

    st.dataframe(
        concentration.round(2),
        hide_index=True,
        width="stretch",
    )

    st.divider()

    # ========================================================
    # 6. Cancellation adjustment
    # ========================================================

    st.header("Cancellation Adjustment Analysis")

    cancellation_deduction = filtered[
        "ExpectedCancellationValue_90D"
    ].sum()

    reduction_percentage = (
        cancellation_deduction / gross_clv * 100
        if gross_clv > 0 else 0.0
    )

    affected_customers = (
        filtered["ExpectedCancellationValue_90D"] > 0
    ).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Expected Cancellation Deduction",
        compact_currency(cancellation_deduction),
        border=True,
    )

    col2.metric(
        "Predicted Value Reduction",
        f"{reduction_percentage:.2f}%",
        border=True,
    )

    col3.metric(
        "Affected Customers",
        f"{affected_customers:,}",
        border=True,
    )

    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=["absolute", "relative", "total"],
        x=[
            "Gross CLV",
            "Cancellation Adjustment",
            "Adjusted CLV",
        ],
        y=[
            gross_clv,
            -cancellation_deduction,
            0,
        ],
        text=[
            compact_currency(gross_clv),
            f"-{compact_currency(cancellation_deduction)}",
            compact_currency(adjusted_clv),
        ],
        textposition="outside",
        decreasing={
            "marker": {"color": "#DC2626"}
        },
        increasing={
            "marker": {"color": TEAL}
        },
        totals={
            "marker": {"color": NAVY}
        },
    ))

    fig.update_layout(
        title="Gross to Adjusted CLV",
        yaxis_title="Predicted Value (GBP)",
    )

    fig.update_yaxes(tickprefix="£", tickformat="~s")

    show_chart(fig)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=segment_summary["CLVSegment"],
        y=segment_summary["TotalGrossCLV"],
        name="Gross CLV",
        marker_color="#94A3B8",
    ))

    fig.add_trace(go.Bar(
        x=segment_summary["CLVSegment"],
        y=segment_summary["TotalAdjustedCLV"],
        name="Adjusted CLV",
        marker_color=TEAL,
    ))

    fig.update_layout(
        barmode="group",
        title="Cancellation Adjustment by Value Segment",
        yaxis_title="Predicted Value (GBP)",
    )

    fig.update_yaxes(tickprefix="£", tickformat="~s")

    show_chart(fig)

    st.caption(
        "Future cancellation adjustments are estimated using "
        "historical cancellation rates clipped between 0% and 100%. "
        "Actual future cancellation behaviour may differ."
    )

    st.divider()

    # ========================================================
    # 7. CLV prediction strategy comparison
    # ========================================================

    st.header("CLV Prediction Strategy Comparison")

    st.info(
        "The primary prediction strategy is Recency Adjusted. "
        "BG/NBD and Gamma-Gamma provide an alternative "
        "probabilistic estimate."
    )

    strategies = {
        "BGNBD_Historical": "BG/NBD + Historical Spending",
        "BGNBD_GammaGamma": "BG/NBD + Gamma-Gamma",
        "Recency_Adjusted": "Recency Adjusted",
        "Hybrid_RMSE": "Hybrid RMSE",
        "Hybrid_Balanced": "Hybrid Balanced",
    }

    comparison = pd.DataFrame([
        {
            "Strategy": label,
            "TotalGrossCLV": filtered[column].sum(),
            "AverageGrossCLV": filtered[column].mean(),
            "SelectedStrategy": (
                "Primary"
                if column == "Recency_Adjusted"
                else "Alternative"
            ),
        }
        for column, label in strategies.items()
    ])

    fig = px.bar(
        comparison.sort_values("TotalGrossCLV"),
        x="TotalGrossCLV",
        y="Strategy",
        orientation="h",
        color="SelectedStrategy",
        color_discrete_map={
            "Primary": TEAL,
            "Alternative": "#94A3B8",
        },
        title="Gross Prediction Comparison Across Strategies",
        labels={
            "TotalGrossCLV": "Predicted Gross Value (GBP)"
        },
    )

    fig.update_xaxes(tickprefix="£", tickformat="~s")

    show_chart(fig)

    st.dataframe(
        comparison.round(2),
        hide_index=True,
        width="stretch",
    )

    alternative_clv = filtered[
        "AdjustedProbabilisticCLV_90D"
    ].sum()

    col1, col2 = st.columns(2)

    col1.metric(
        "Primary Adjusted CLV",
        compact_currency(adjusted_clv),
        border=True,
    )

    col2.metric(
        "Alternative Probabilistic CLV",
        compact_currency(alternative_clv),
        border=True,
    )

    single_day = filtered[
        filtered["CustomerType"] == "Single-Day Customer"
    ]

    # Identify the group through its fixed CLV segment
    # if the customer-type label differs.
    single_day = filtered[
        filtered["CLVSegment"] == "Single-Day / Uncertain"
    ]

    st.subheader("Single-Day Customer Opportunity")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Single-Day Customers",
        f"{len(single_day):,}",
        border=True,
    )

    col2.metric(
        "Primary Adjusted CLV",
        compact_currency(
            single_day["AdjustedCLV_90D"].sum()
        ),
        border=True,
    )

    col3.metric(
        "Alternative Adjusted CLV",
        compact_currency(
            single_day["AdjustedProbabilisticCLV_90D"].sum()
        ),
        border=True,
    )

    st.caption(
        "The primary strategy assigns zero CLV to single-day "
        "customers because repeat-day spending is unavailable. "
        "This does not mean they have no future value."
    )

    st.warning(
        "The prediction strategy was selected using temporal "
        "evaluation results. No separate untouched final test "
        "was available after strategy selection. Prediction "
        "totals alone do not measure model accuracy."
    )

    st.divider()

    # ========================================================
    # 8. Customer-level CLV predictions
    # ========================================================

    st.header("Customer-Level CLV Predictions")

    col1, col2 = st.columns([2, 1])

    with col1:
        search_id = st.text_input(
            "Search Customer ID",
            placeholder="Example: 12347",
        )

    with col2:
        sort_column = st.selectbox(
            "Sort Customers By",
            options=[
                "AdjustedCLV_90D",
                "GrossCLV_90D",
                "AdjustedProbabilisticCLV_90D",
                "NetMonetary",
                "HistoricalCancellationRate",
                "ExpectedPurchases_90D",
            ],
        )

    customer_view = filtered.copy()

    if search_id.strip():
        customer_view = customer_view[
            customer_view["Customer ID"].str.contains(
                search_id.strip(),
                regex=False,
                na=False,
            )
        ]

    customer_view = customer_view.sort_values(
        sort_column,
        ascending=False,
    )

    st.caption(
        f"Matching customers: {len(customer_view):,}"
    )

    display_columns = [
        "Customer ID",
        "CustomerType",
        "CLVSegment",
        "DaysSinceLastPurchase",
        "NetMonetary",
        "ExpectedPurchases_90D",
        "GrossCLV_90D",
        "HistoricalCancellationRate",
        "AdjustedCLV_90D",
        "AdjustedProbabilisticCLV_90D",
        "CLVRecommendedAction",
    ]

    display_data = customer_view[display_columns].copy()

    display_data["HistoricalCancellationRate"] *= 100

    st.dataframe(
        display_data,
        hide_index=True,
        width="stretch",
        height=400,
        column_config={
            "Customer ID": "Customer ID",
            "CustomerType": "Customer Type",
            "CLVSegment": "Value Segment",
            "DaysSinceLastPurchase": "Inactivity (Days)",
            "NetMonetary": st.column_config.NumberColumn(
                "Historical Net Revenue",
                format="£%.2f",
            ),
            "ExpectedPurchases_90D": (
                st.column_config.NumberColumn(
                    "Expected Purchase Days",
                    format="%.2f",
                )
            ),
            "GrossCLV_90D": st.column_config.NumberColumn(
                "Gross CLV",
                format="£%.2f",
            ),
            "AdjustedCLV_90D": (
                st.column_config.NumberColumn(
                    "Adjusted CLV",
                    format="£%.2f",
                )
            ),
            "AdjustedProbabilisticCLV_90D": (
                st.column_config.NumberColumn(
                    "Alternative CLV",
                    format="£%.2f",
                )
            ),
            "HistoricalCancellationRate": (
                st.column_config.NumberColumn(
                    "Cancellation Rate",
                    format="%.2f%%",
                )
            ),
            "CLVRecommendedAction": "Recommended Action",
        },
    )

    if customer_view.empty:
        st.warning("No matching customer IDs found.")

    st.divider()

    # ========================================================
    # 9. Business insights and limitations
    # ========================================================

    st.header("Business Insights")

    st.caption(
        "These insights describe the full historical "
        "customer population, not the selected filters."
    )

    for _, insight in reports["insights"].iterrows():

        with st.expander(str(insight["Insight"])):

            st.markdown("**Finding**")
            st.write(insight["Finding"])

            st.markdown("**Recommended Action**")
            st.write(insight["RecommendedAction"])

    st.header("Model Limitations")

    with st.expander("View CLV assumptions and limitations"):

        for _, limitation in reports["limitations"].iterrows():

            st.markdown(
                f"**{limitation['Limitation']}**"
            )

            st.write(limitation["Description"])

    st.divider()

    # ========================================================
    # 10. Export reports
    # ========================================================

    st.header("Export CLV Reports")

    st.caption(
        "Customer exports respect filters and customer search. "
        "Segment, concentration and strategy exports respect "
        "the main filters. Business reports retain full "
        "historical results."
    )

    col1, col2 = st.columns(2)

    with col1:

        download_csv(
            "Download Customer CLV Predictions",
            customer_view,
            "retainiq_customer_clv.csv",
        )

        download_csv(
            "Download CLV Concentration",
            concentration,
            "retainiq_clv_concentration.csv",
        )

        download_csv(
            "Download Business KPIs",
            reports["kpis"],
            "retainiq_clv_kpis.csv",
        )

        download_csv(
            "Download Model Limitations",
            reports["limitations"],
            "retainiq_clv_limitations.csv",
        )

    with col2:

        download_csv(
            "Download CLV Segment Summary",
            segment_summary,
            "retainiq_clv_segments.csv",
        )

        download_csv(
            "Download Strategy Comparison",
            comparison,
            "retainiq_clv_strategy_comparison.csv",
        )

        download_csv(
            "Download Business Insights",
            reports["insights"],
            "retainiq_clv_insights.csv",
        )


render()

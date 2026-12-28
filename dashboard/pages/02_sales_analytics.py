
import pandas as pd
import streamlit as st

from components.layout import render_page_header
from components.kpi_cards import render_kpi_cards

from components.charts import (
    line_chart,
    bar_chart,
    display_chart,
)

from utils.data_loader import load_dataset
from utils.formatters import format_currency, format_number


render_page_header(
    "Sales Analytics",
    "Explore revenue trends, geographical markets, "
    "product performance and purchasing behavior.",
)


# =====================================================
# 1. LOAD AND PREPARE DATA
# =====================================================

try:
    transactions = load_dataset("transactions").copy()
    cancellations = load_dataset("cancellations").copy()

except Exception as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()


transactions["InvoiceDate"] = pd.to_datetime(
    transactions["InvoiceDate"]
)

cancellations["InvoiceDate"] = pd.to_datetime(
    cancellations["InvoiceDate"]
)

# Normalize customer IDs
for df in [transactions, cancellations]:
    df["Customer ID"] = (
        df["Customer ID"]
        .astype("string")
        .str.replace(r"\.0$", "", regex=True)
    )

# Match Phase 3 cancellation rules
valid_customers = transactions["Customer ID"].unique()

cancellations = cancellations[
    cancellations["Customer ID"].isin(valid_customers)
    & cancellations["Quantity"].lt(0)
    & cancellations["Price"].gt(0)
].copy()

cancellations["CancellationValue"] = (
    -cancellations["Quantity"] * cancellations["Price"]
)


# =====================================================
# 2. INTERACTIVE FILTERS
# =====================================================

st.subheader("Sales Filters")

min_date = transactions["InvoiceDate"].min().date()
max_date = transactions["InvoiceDate"].max().date()

countries = sorted(
    transactions["Country"].dropna().unique().tolist()
)

col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    selected_dates = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="sales_date_range",
    )

with col2:
    selected_countries = st.multiselect(
        "Country",
        options=countries,
        default=[],
        placeholder="All countries",
        key="sales_country_filter",
    )

with col3:
    top_n = st.selectbox(
        "Top Results",
        options=[5, 10, 15, 20],
        index=1,
        key="sales_top_n",
    )

if len(selected_dates) != 2:
    st.info("Please select a start and end date.")
    st.stop()

start_date = pd.Timestamp(selected_dates[0])

end_date = (
    pd.Timestamp(selected_dates[1])
    + pd.Timedelta(days=1)
)

sales = transactions[
    transactions["InvoiceDate"].ge(start_date)
    & transactions["InvoiceDate"].lt(end_date)
].copy()

returns = cancellations[
    cancellations["InvoiceDate"].ge(start_date)
    & cancellations["InvoiceDate"].lt(end_date)
].copy()

if selected_countries:
    sales = sales[
        sales["Country"].isin(selected_countries)
    ]

    returns = returns[
        returns["Country"].isin(selected_countries)
    ]

st.caption(
    f"Selected period: {selected_dates[0]} to "
    f"{selected_dates[1]} | "
    f"{len(sales):,} purchase records"
)

if sales.empty and returns.empty:
    st.warning("No transactions match the selected filters.")
    st.stop()


# =====================================================
# 3. SALES KPI CALCULATIONS
# =====================================================

gross_revenue = sales["TotalAmount"].sum()

cancellation_value = returns["CancellationValue"].sum()

net_revenue = gross_revenue - cancellation_value

total_orders = sales["Invoice"].nunique()

total_customers = sales["Customer ID"].nunique()

total_units = sales["Quantity"].sum()

total_countries = sales["Country"].nunique()

average_order_value = (
    gross_revenue / total_orders
    if total_orders > 0 else 0
)

cancellation_rate = (
    cancellation_value / gross_revenue * 100
    if gross_revenue > 0 else None
)


# =====================================================
# 4. SALES KPI CARDS
# =====================================================

st.divider()
st.subheader("Sales Performance")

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
        "label": "Total Orders",
        "value": total_orders,
        "format": "number",
    },
    {
        "label": "Total Customers",
        "value": total_customers,
        "format": "number",
    },
    {
        "label": "Units Sold",
        "value": total_units,
        "format": "number",
    },
    {
        "label": "Average Order Value",
        "value": average_order_value,
        "format": "currency",
    },
    {
        "label": "Countries",
        "value": total_countries,
        "format": "number",
    },
    {
        "label": "Cancellation Value",
        "value": cancellation_value,
        "format": "compact_currency",
        "help": format_currency(cancellation_value),
    },
])

st.caption(
    "Revenue represents identified-customer transactions. "
    "Net revenue deducts eligible recorded cancellations; "
    "it is not business profit."
)


# =====================================================
# 5. MONTHLY AND YEARLY SALES TRENDS
# =====================================================

st.divider()
st.subheader("Revenue Trends")

monthly_sales = (
    sales.groupby("YearMonth", as_index=False)
    .agg(
        GrossRevenue=("TotalAmount", "sum"),
        Orders=("Invoice", "nunique"),
    )
)

returns["YearMonth"] = (
    returns["InvoiceDate"].dt.strftime("%Y-%m")
)

monthly_returns = (
    returns.groupby("YearMonth", as_index=False)
    .agg(
        CancellationValue=("CancellationValue", "sum")
    )
)

monthly_summary = monthly_sales.merge(
    monthly_returns,
    on="YearMonth",
    how="outer",
).fillna(0)

monthly_summary = monthly_summary.sort_values(
    "YearMonth"
)

monthly_summary["NetRevenue"] = (
    monthly_summary["GrossRevenue"]
    - monthly_summary["CancellationValue"]
)

monthly_long = monthly_summary.melt(
    id_vars="YearMonth",
    value_vars=["GrossRevenue", "NetRevenue"],
    var_name="RevenueType",
    value_name="Revenue",
)

import plotly.express as px

fig = px.line(
    monthly_long,
    x="YearMonth",
    y="Revenue",
    color="RevenueType",
    markers=True,
    title="Monthly Gross vs Net Revenue",
    color_discrete_map={
        "GrossRevenue": "#0F766E",
        "NetRevenue": "#2563EB",
    },
    labels={
        "YearMonth": "Month",
        "Revenue": "Revenue (GBP)",
        "RevenueType": "Revenue Type",
    },
)

fig.update_layout(
    height=420,
    legend=dict(orientation="h", y=1.12),
)

fig.update_yaxes(tickprefix="£")

display_chart(fig, key="sales_monthly_revenue")

st.caption(
    "December 2011 contains partial-month data. "
    "Cancellations are recorded in the month they occurred."
)

yearly_summary = monthly_summary.copy()

yearly_summary["Year"] = (
    yearly_summary["YearMonth"].str[:4]
)

yearly_summary = (
    yearly_summary.groupby("Year", as_index=False)
    [["GrossRevenue", "NetRevenue"]]
    .sum()
)

yearly_long = yearly_summary.melt(
    id_vars="Year",
    var_name="RevenueType",
    value_name="Revenue",
)

fig = px.bar(
    yearly_long,
    x="Year",
    y="Revenue",
    color="RevenueType",
    barmode="group",
    title="Yearly Revenue Comparison",
    color_discrete_map={
        "GrossRevenue": "#0F766E",
        "NetRevenue": "#2563EB",
    },
)

fig.update_yaxes(tickprefix="£")

display_chart(fig, key="sales_yearly_revenue")

st.caption(
    "2009 and 2011 are incomplete calendar years. "
    "Selected filters may also create partial periods."
)


# =====================================================
# 6. GEOGRAPHICAL SALES ANALYSIS
# =====================================================

st.divider()
st.subheader("Geographical Performance")

country_summary = (
    sales.groupby("Country", as_index=False)
    .agg(
        GrossRevenue=("TotalAmount", "sum"),
        Orders=("Invoice", "nunique"),
        Customers=("Customer ID", "nunique"),
        Units=("Quantity", "sum"),
    )
    .sort_values("GrossRevenue", ascending=False)
)

country_summary["RevenueShare"] = (
    country_summary["GrossRevenue"] / gross_revenue * 100
    if gross_revenue > 0 else 0
)

col1, col2 = st.columns([3, 2])

with col1:
    fig = bar_chart(
        country_summary.head(top_n).sort_values(
            "GrossRevenue"
        ),
        x="GrossRevenue",
        y="Country",
        orientation="h",
        title=f"Top {top_n} Countries by Gross Revenue",
        height=420,
    )

    fig.update_xaxes(tickprefix="£")

    display_chart(fig, key="sales_country_revenue")

with col2:
    st.markdown("**Country Performance Summary**")

    st.dataframe(
        country_summary.head(top_n),
        hide_index=True,
        height=380,
        width="stretch",
        column_config={
            "GrossRevenue": st.column_config.NumberColumn(
                "Gross Revenue", format="£%.2f"
            ),
            "RevenueShare": st.column_config.NumberColumn(
                "Revenue Share", format="%.2f%%"
            ),
        },
    )

if not country_summary.empty:
    leading_country = country_summary.iloc[0]

    st.info(
        f"{leading_country['Country']} contributes "
        f"{leading_country['RevenueShare']:.2f}% "
        "of gross revenue in the selected period."
    )


# =====================================================
# 7. PRODUCT PERFORMANCE
# =====================================================

st.divider()
st.subheader("Product Performance")

# Exclude non-merchandise transaction codes
excluded_codes = {
    "M", "POST", "C2", "DOT",
    "ADJUST", "ADJUST2", "BANK CHARGES",
    "D", "TEST001", "TEST002",
}

products = sales[
    ~sales["StockCode"].astype(str).str.upper().isin(
        excluded_codes
    )
].copy()

product_returns = returns[
    ~returns["StockCode"].astype(str).str.upper().isin(
        excluded_codes
    )
].copy()

# Select a consistent description per stock code
descriptions = (
    pd.concat([
        products[["StockCode", "Description"]],
        product_returns[["StockCode", "Description"]],
    ])
    .dropna(subset=["Description"])
    .drop_duplicates("StockCode")
)

product_summary = (
    products.groupby("StockCode", as_index=False)
    .agg(
        GrossRevenue=("TotalAmount", "sum"),
        UnitsSold=("Quantity", "sum"),
        Orders=("Invoice", "nunique"),
        Customers=("Customer ID", "nunique"),
    )
)

product_cancellations = (
    product_returns.groupby("StockCode", as_index=False)
    .agg(
        CancellationValue=("CancellationValue", "sum")
    )
)

product_summary = product_summary.merge(
    product_cancellations,
    on="StockCode",
    how="outer",
).merge(
    descriptions,
    on="StockCode",
    how="left",
)

numeric_columns = [
    "GrossRevenue",
    "UnitsSold",
    "Orders",
    "Customers",
    "CancellationValue",
]

product_summary[numeric_columns] = (
    product_summary[numeric_columns].fillna(0)
)

product_summary["Description"] = (
    product_summary["Description"].fillna("Unknown product")
)

product_summary["NetRevenue"] = (
    product_summary["GrossRevenue"]
    - product_summary["CancellationValue"]
)

product_summary["Product"] = (
    product_summary["StockCode"].astype(str)
    + " - "
    + product_summary["Description"]
)

ranking_metric = st.selectbox(
    "Rank Products By",
    options=[
        "NetRevenue",
        "GrossRevenue",
        "UnitsSold",
        "Orders",
        "Customers",
    ],
    format_func=lambda value: {
        "NetRevenue": "Net Revenue",
        "GrossRevenue": "Gross Revenue",
        "UnitsSold": "Units Sold",
        "Orders": "Orders",
        "Customers": "Customers",
    }[value],
)

top_products = (
    product_summary.sort_values(
        ranking_metric,
        ascending=False,
    )
    .head(top_n)
)

fig = bar_chart(
    top_products.sort_values(ranking_metric),
    x=ranking_metric,
    y="Product",
    orientation="h",
    title=f"Top {top_n} Products by {ranking_metric}",
    height=500,
)

fig.update_layout(
    margin=dict(l=20, r=20, t=60, b=30)
)

if ranking_metric in ["NetRevenue", "GrossRevenue"]:
    fig.update_xaxes(tickprefix="£")

display_chart(fig, key="sales_top_products")

st.dataframe(
    top_products[[
        "StockCode",
        "Description",
        "GrossRevenue",
        "CancellationValue",
        "NetRevenue",
        "UnitsSold",
        "Orders",
        "Customers",
    ]],
    hide_index=True,
    width="stretch",
)

st.caption(
    "Non-merchandise charges are excluded from product "
    "rankings but retained in overall sales metrics."
)


# =====================================================
# 8. PURCHASING BEHAVIOR
# =====================================================

st.divider()
st.subheader("Purchasing Behavior")

day_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

daily_sales = (
    sales.groupby("DayOfWeek")["TotalAmount"]
    .sum()
    .reindex(day_order, fill_value=0)
    .reset_index(name="GrossRevenue")
)

hourly_sales = (
    sales.groupby("Hour")["TotalAmount"]
    .sum()
    .reindex(range(24), fill_value=0)
    .reset_index(name="GrossRevenue")
)

col1, col2 = st.columns(2)

with col1:
    fig = bar_chart(
        daily_sales,
        x="DayOfWeek",
        y="GrossRevenue",
        title="Revenue by Day of Week",
    )

    fig.update_yaxes(tickprefix="£")

    display_chart(fig, key="sales_day_pattern")

with col2:
    fig = line_chart(
        hourly_sales,
        x="Hour",
        y="GrossRevenue",
        title="Revenue by Hour of Day",
    )

    fig.update_yaxes(tickprefix="£")

    display_chart(fig, key="sales_hour_pattern")

heatmap_data = sales.pivot_table(
    index="DayOfWeek",
    columns="Hour",
    values="TotalAmount",
    aggfunc="sum",
    fill_value=0,
).reindex(
    index=day_order,
    columns=range(24),
    fill_value=0,
)

fig = px.imshow(
    heatmap_data,
    aspect="auto",
    color_continuous_scale="Teal",
    labels={
        "x": "Hour of Day",
        "y": "Day of Week",
        "color": "Gross Revenue",
    },
    title="Purchasing Activity Heatmap",
)

fig.update_layout(height=380)

display_chart(fig, key="sales_activity_heatmap")


# =====================================================
# 9. CANCELLATION ANALYSIS
# =====================================================

st.divider()
st.subheader("Cancellation Analysis")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Cancellation Value",
    format_currency(cancellation_value),
)

col2.metric(
    "Cancellation Rate",
    f"{cancellation_rate:.2f}%"
    if cancellation_rate is not None else "N/A",
)

col3.metric(
    "Cancellation Invoices",
    format_number(returns["Invoice"].nunique()),
)

col4.metric(
    "Customers with Cancellations",
    format_number(returns["Customer ID"].nunique()),
)

fig = bar_chart(
    monthly_summary,
    x="YearMonth",
    y="CancellationValue",
    title="Monthly Cancellation Value",
    height=380,
)

fig.update_yaxes(tickprefix="£")

display_chart(fig, key="sales_monthly_cancellations")

st.caption(
    "Cancellation rate is cancellation value divided "
    "by gross revenue in the selected period. "
    "It is not the percentage of orders cancelled."
)

st.info(
    "Some large purchases were subsequently cancelled. "
    "Net product revenue provides a more informative "
    "measure than gross revenue alone."
)


# =====================================================
# 10. DOWNLOAD REPORTS
# =====================================================

st.divider()
st.subheader("Export Sales Reports")

st.caption(
    "Download aggregated reports based on the "
    "currently selected date and country filters."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.download_button(
        "Download Monthly Sales",
        data=monthly_summary.to_csv(index=False),
        file_name="retainiq_monthly_sales.csv",
        mime="text/csv",
        key="download_monthly_sales",
        width="stretch",
    )

with col2:
    st.download_button(
        "Download Country Sales",
        data=country_summary.to_csv(index=False),
        file_name="retainiq_country_sales.csv",
        mime="text/csv",
        key="download_country_sales",
        width="stretch",
    )

with col3:
    st.download_button(
        "Download Product Sales",
        data=product_summary.to_csv(index=False),
        file_name="retainiq_product_sales.csv",
        mime="text/csv",
        key="download_product_sales",
        width="stretch",
    )

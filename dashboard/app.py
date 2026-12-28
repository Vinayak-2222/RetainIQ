
import streamlit as st

from components.layout import (
    load_custom_css,
    render_sidebar,
    render_page_header,
    render_footer,
)

from utils.data_loader import (
    get_data_inventory,
    load_dataset,
)

from utils.data_validation import validate_all_datasets


# Application configuration
st.set_page_config(
    page_title="RetainIQ",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_custom_css()
render_sidebar()


def foundation_page():
    """Temporary dashboard foundation page."""

    render_page_header(
        "RetainIQ",
        "Customer Intelligence & Retention Analytics Platform",
    )

    st.success("RetainIQ dashboard foundation is running.")

    try:
        intelligence = load_dataset("intelligence")
        decisions = load_dataset("decisions")

        # Live KPIs from existing datasets
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Customers",
            f"{len(intelligence):,}",
        )

        col2.metric(
            "Historical Net Revenue",
            f"£{intelligence['HistoricalNetMonetary'].sum():,.2f}",
        )

        col3.metric(
            "90-Day Adjusted CLV",
            f"£{intelligence['AdjustedCLV_90D'].sum():,.2f}",
        )

        col4.metric(
            "Simulated Net Benefit",
            f"£{decisions['ExpectedNetBenefit'].sum():,.2f}",
        )

        st.caption(
            "Historical data as of December 2011. "
            "Campaign financial outcomes are simulated estimates."
        )

    except Exception as error:
        st.error(f"Unable to load dashboard metrics: {error}")

    st.divider()

    st.subheader("Data Source Status")

    inventory = get_data_inventory()

    available = int(inventory["Available"].sum())
    total = len(inventory)

    st.progress(available / total)

    st.write(f"Available data sources: {available}/{total}")

    st.dataframe(
        inventory,
        hide_index=True,
        width="stretch",
    )

    st.divider()

    st.subheader("System Validation")

    if st.button(
        "Run Data Validation",
        type="primary",
    ):
        try:
            with st.spinner("Validating RetainIQ datasets..."):
                results = validate_all_datasets()

            passed = int(results["Status"].eq("PASS").sum())
            failed = int(results["Status"].eq("FAIL").sum())

            a, b, c = st.columns(3)

            a.metric("Total Checks", len(results))
            b.metric("Passed", passed)
            c.metric("Failed", failed)

            if failed == 0:
                st.success("All data validation checks passed.")
            else:
                st.error("Data validation issues detected.")

            st.dataframe(
                results,
                hide_index=True,
                width="stretch",
            )

        except Exception as error:
            st.error(f"Validation could not complete: {error}")


# Register the foundation page
# Register dashboard pages
navigation = st.navigation({
    "Business Analytics": [
        st.Page(
            "pages/01_executive_overview.py",
            title="Executive Overview",
            icon="📊",
            default=True,
        ),
        st.Page(
            "pages/02_sales_analytics.py",
            title="Sales Analytics",
            icon="📈",
        ),
        st.Page(
           "pages/03_customer_segmentation.py",
            title="Customer Segmentation",
            icon="👥",
       ),
       st.Page(
           "pages/04_retention_analysis.py",
            title="Retention & Cohort Analysis",
            icon="🔄",
       ),
       st.Page(
           "pages/05_churn_intelligence.py",
            title="Churn Intelligence",
            icon="🎯"
      ),
      st.Page(
           "pages/06_customer_lifetime_value.py",
            title="Customer Lifetime Value",
            icon="💰",
            url_path="customer_lifetime_value",
     ),
      st.Page(
           "pages/07_customer_explorer.py",
            title="Customer Explorer",
            icon="👤",

    ),
     st.Page(
           "pages/08_retention_campaigns.py",
            title="Retention Campaigns",
            icon="📢",
   ),
   st.Page(
           "pages/09_budget_optimization.py",
            title="Budget Optimization",
            icon="💰"
   ),
   st.Page(
           "pages/10_scenario_analysis.py",
            title="Scenario & Sensitivity",
            icon="📉"
),
],
    "System": [
        st.Page(
            foundation_page,
            title="System Health",
            icon="⚙️",
        ),
    ],
})

navigation.run()

render_footer()
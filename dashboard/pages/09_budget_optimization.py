
import sys
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# PROJECT PATHS
# =========================================================

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.retention_decision_engine import optimize_retention_campaigns

DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "decision_engine"
MODEL_DIR = ROOT / "models"

TEAL = "#0F766E"
BLUE = "#0891B2"
GRAY = "#94A3B8"
ORANGE = "#F97316"


# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data(show_spinner=False)
def load_optimization_data():

    candidates = pd.read_csv(
        DATA_DIR / "retention_campaign_candidates.csv",
        dtype={"Customer ID": str}
    )

    original_decisions = pd.read_csv(
        DATA_DIR / "customer_retention_decisions.csv",
        dtype={"Customer ID": str}
    )

    budget_report = pd.read_csv(
        REPORT_DIR / "budget_sensitivity.csv"
    )

    with open(
        MODEL_DIR / "decision_engine_config.json",
        encoding="utf-8"
    ) as file:
        config = json.load(file)

    return candidates, original_decisions, budget_report, config


try:
    candidates, original_decisions, budget_report, config = (
        load_optimization_data()
    )
except Exception as error:
    st.error(f"Unable to load optimization data: {error}")
    st.stop()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def money(value):
    return f"£{value:,.2f}"


def percentage(value):
    return f"{value:,.2f}%"


def show_metrics(items, columns=3):

    for start in range(0, len(items), columns):

        cols = st.columns(columns)

        for col, (label, value) in zip(
            cols, items[start:start + columns]
        ):
            with col:
                st.metric(label, value, border=True)


def campaign_summary(decisions):

    result = (
        decisions.groupby(
            ["ActionID", "CampaignAction"],
            as_index=False
        )
        .agg(
            SelectedCustomers=("Customer ID", "count"),
            TotalCampaignCost=("CostPerCustomer", "sum"),
            TotalIncrementalRevenue=(
                "ExpectedIncrementalRevenue", "sum"
            ),
            TotalContribution=("ExpectedContribution", "sum"),
            TotalNetBenefit=("ExpectedNetBenefit", "sum")
        )
    )

    result["CampaignROI"] = np.where(
        result["TotalCampaignCost"] > 0,
        result["TotalNetBenefit"]
        / result["TotalCampaignCost"] * 100,
        np.nan
    )

    result["CustomerSharePct"] = (
        result["SelectedCustomers"] / len(decisions) * 100
    )

    return result.sort_values("ActionID")


def style_chart(fig):

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    return fig


def download_csv(label, dataframe, filename):

    st.download_button(
        label=label,
        data=dataframe.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        width="stretch"
    )


# =========================================================
# PAGE HEADER
# =========================================================

st.title("Live Budget Optimization")

st.caption(
    "Generate an optimized customer retention campaign "
    "plan using Mixed Integer Linear Programming."
)

st.divider()

st.caption(
    "Historical snapshot: 10 December 2011 | "
    "Prediction horizon: 90 days | Currency: GBP"
)

st.warning(
    "All campaign effectiveness and financial outcomes "
    "are simulated estimates. They do not represent "
    "actual campaign results or guaranteed profits."
)


# =========================================================
# OPTIMIZATION CONFIGURATION
# =========================================================

assumptions = config["business_assumptions"]

original_budget = float(assumptions["primary_budget"])

margin = float(assumptions["contribution_margin"])

mandatory_reviews = candidates.loc[
    candidates["ActionID"].eq("A08")
    & candidates["IsEligible"].eq(True)
]

mandatory_ids = set(mandatory_reviews["Customer ID"])

minimum_budget = float(
    mandatory_reviews.groupby("Customer ID")[
        "CostPerCustomer"
    ].min().sum()
)

total_customers = candidates["Customer ID"].nunique()

st.header("Optimization Configuration")

show_metrics([
    ("Available Customers", f"{total_customers:,}"),
    ("Campaign Candidates", f"{len(candidates):,}"),
    ("Available Actions", f"{candidates['ActionID'].nunique()}"),
    ("Contribution Margin", percentage(margin * 100)),
    ("Mandatory Reviews", f"{len(mandatory_ids):,}"),
    ("Minimum Feasible Budget", money(minimum_budget))
])

st.info(
    "The optimizer maximizes simulated net benefit while "
    "respecting campaign eligibility, budget limits and "
    "mandatory manual reviews."
)


# =========================================================
# BUDGET INPUT
# =========================================================

st.subheader("Set Your Campaign Budget")

budget_options = {
    "Very Limited — £1,000": 1000.0,
    "Conservative — £2,500": 2500.0,
    "Balanced — £10,000": 10000.0,
    "Growth Focused — £20,000": 20000.0,
    "Aggressive — £30,000": 30000.0,
    "Custom Budget": None
}

selected_preset = st.selectbox(
    "Budget Scenario",
    options=list(budget_options.keys()),
    index=2
)

preset_budget = budget_options[selected_preset]

with st.form("optimization_form"):

    if preset_budget is None:

        budget = st.number_input(
            "Enter Custom Campaign Budget (£)",
            min_value=minimum_budget,
            max_value=1000000.0,
            value=max(original_budget, minimum_budget),
            step=100.0,
            format="%.2f"
        )

    else:
        budget = preset_budget

        st.metric(
            "Selected Campaign Budget",
            money(budget)
        )

    run_optimization = st.form_submit_button(
        "Run Live Optimization",
        type="primary",
        width="stretch"
    )

st.caption(
    "Optimization runs only when the button is clicked. "
    "The existing Phase 8 campaign assumptions remain fixed."
)


# =========================================================
# EXECUTE ACTUAL MILP ENGINE
# =========================================================

if run_optimization:

    st.session_state.pop("retainiq_live_result", None)

    if budget < minimum_budget:

        st.error(
            f"Budget must be at least {money(minimum_budget)}."
        )

    else:

        try:

            start_time = time.perf_counter()

            with st.spinner(
                "Running MILP optimization. "
                "Evaluating customer campaign combinations..."
            ):

                decisions, summary = (
                    optimize_retention_campaigns(
                        candidates.copy(),
                        budget=float(budget)
                    )
                )

            elapsed = time.perf_counter() - start_time

            st.session_state["retainiq_live_result"] = {
                "decisions": decisions,
                "summary": summary,
                "elapsed": elapsed
            }

        except Exception as error:

            st.error(f"Optimization failed: {error}")


# =========================================================
# ORIGINAL BUDGET EXPERIMENTS
# =========================================================

st.divider()

st.header("Historical Budget Experiments")

st.caption(
    "Previously computed Phase 8 optimization experiments. "
    "These are reference simulations, not the current live result."
)

reference = budget_report.sort_values("TotalBudget")

col1, col2 = st.columns(2)

with col1:

    fig = px.line(
        reference,
        x="TotalBudget",
        y="ExpectedNetBenefit",
        markers=True,
        title="Budget vs Simulated Net Benefit",
        labels={
            "TotalBudget": "Available Budget (£)",
            "ExpectedNetBenefit": "Net Benefit (£)"
        },
        color_discrete_sequence=[TEAL]
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

with col2:

    fig = px.line(
        reference,
        x="TotalBudget",
        y="CampaignCoveragePct",
        markers=True,
        title="Budget vs Campaign Coverage",
        labels={
            "TotalBudget": "Available Budget (£)",
            "CampaignCoveragePct": "Coverage (%)"
        },
        color_discrete_sequence=[BLUE]
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

with st.expander("View Reference Budget Experiments"):

    st.dataframe(
        reference.round(2),
        width="stretch",
        hide_index=True
    )

st.info(
    "A larger budget does not necessarily produce "
    "proportionally higher benefits. The original experiments "
    "show diminishing returns beyond the primary budget."
)


# =========================================================
# LIVE OPTIMIZATION RESULTS
# =========================================================

result = st.session_state.get("retainiq_live_result")

if result is None:

    st.info(
        "Select a budget and click Run Live Optimization "
        "to generate a new campaign plan."
    )

    st.stop()

decisions = result["decisions"]
summary = result["summary"]
elapsed = result["elapsed"]

solved_budget = summary["TotalBudget"]
total_cost = summary["TotalCampaignCost"]
remaining_budget = summary["RemainingBudget"]

st.divider()

st.header("Live Optimization Results")

st.success(
    f"Optimization completed successfully in {elapsed:.2f} seconds."
)

st.caption(
    f"Displayed results belong to the last executed budget: "
    f"{money(solved_budget)}."
)

if not np.isclose(float(budget), solved_budget):

    st.warning(
        "The selected budget differs from the last executed "
        "budget. Run optimization again to update the results."
    )

show_metrics([
    ("Total Customers", f"{summary['TotalCustomers']:,}"),
    ("Active Campaign Customers",
     f"{summary['ActiveCampaignCustomers']:,}"),
    ("Campaign Coverage",
     percentage(summary["CampaignCoveragePct"])),
    ("Campaign Budget", money(solved_budget)),
    ("Budget Utilized", money(total_cost)),
    ("Remaining Budget", money(remaining_budget)),
    ("Simulated Incremental Revenue",
     money(summary["ExpectedIncrementalRevenue"])),
    ("Simulated Contribution",
     money(summary["ExpectedContribution"])),
    ("Simulated Net Benefit",
     money(summary["ExpectedNetBenefit"])),
    ("Simulated ROI", percentage(summary["ExpectedROI"])),
    ("No Intervention",
     f"{summary['NoInterventionCustomers']:,}"),
    ("Manual Review",
     f"{summary['ManualReviewCustomers']:,}")
])

utilization = (
    total_cost / solved_budget * 100
    if solved_budget > 0 else 0
)

st.subheader("Budget Utilization")

st.progress(
    min(max(utilization / 100, 0.0), 1.0)
)

st.caption(
    f"{utilization:.3f}% of the available budget utilized."
)


# =========================================================
# CAMPAIGN ALLOCATION
# =========================================================

st.divider()

st.header("Optimized Campaign Allocation")

allocation = campaign_summary(decisions)

col1, col2 = st.columns(2)

with col1:

    fig = px.pie(
        allocation,
        names="CampaignAction",
        values="SelectedCustomers",
        hole=0.55,
        title="Customer Distribution by Campaign"
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

with col2:

    fig = px.bar(
        allocation.sort_values("SelectedCustomers"),
        x="SelectedCustomers",
        y="CampaignAction",
        orientation="h",
        title="Customers Assigned to Each Action",
        color_discrete_sequence=[TEAL],
        text_auto=True
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

fig = px.bar(
    allocation,
    x="CampaignAction",
    y=[
        "TotalCampaignCost",
        "TotalContribution",
        "TotalNetBenefit"
    ],
    barmode="group",
    title="Campaign Financial Performance",
    color_discrete_sequence=[GRAY, TEAL, BLUE],
    labels={
        "value": "Simulated Financial Value (£)",
        "variable": "Financial Metric"
    }
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)

st.dataframe(
    allocation.round(2),
    width="stretch",
    hide_index=True
)


# =========================================================
# COMPARISON WITH ORIGINAL STRATEGY
# =========================================================

st.divider()

st.header("Comparison with Original Strategy")

original_active = (
    ~original_decisions["ActionID"].isin(["A00", "A08"])
).sum()

original_cost = original_decisions["CostPerCustomer"].sum()

original_benefit = (
    original_decisions["ExpectedNetBenefit"].sum()
)

original_roi = (
    original_benefit / original_cost * 100
    if original_cost > 0 else np.nan
)

comparison = pd.DataFrame({
    "Metric": [
        "Available Budget (£)",
        "Campaign Cost (£)",
        "Incremental Revenue (£)",
        "Contribution (£)",
        "Net Benefit (£)",
        "ROI (%)",
        "Active Campaign Customers",
        "Campaign Coverage (%)"
    ],
    "Original Strategy": [
        original_budget,
        original_cost,
        original_decisions["ExpectedIncrementalRevenue"].sum(),
        original_decisions["ExpectedContribution"].sum(),
        original_benefit,
        original_roi,
        original_active,
        original_active / len(original_decisions) * 100
    ],
    "Live Optimized Strategy": [
        solved_budget,
        total_cost,
        summary["ExpectedIncrementalRevenue"],
        summary["ExpectedContribution"],
        summary["ExpectedNetBenefit"],
        summary["ExpectedROI"],
        summary["ActiveCampaignCustomers"],
        summary["CampaignCoveragePct"]
    ]
})

comparison["Difference"] = (
    comparison["Live Optimized Strategy"]
    - comparison["Original Strategy"]
)

st.dataframe(
    comparison.round(2),
    width="stretch",
    hide_index=True
)

financial_comparison = pd.DataFrame({
    "Metric": [
        "Campaign Cost",
        "Incremental Revenue",
        "Contribution",
        "Net Benefit"
    ],
    "Original Strategy": [
        original_cost,
        original_decisions["ExpectedIncrementalRevenue"].sum(),
        original_decisions["ExpectedContribution"].sum(),
        original_benefit
    ],
    "Live Strategy": [
        total_cost,
        summary["ExpectedIncrementalRevenue"],
        summary["ExpectedContribution"],
        summary["ExpectedNetBenefit"]
    ]
})

fig = px.bar(
    financial_comparison,
    x="Metric",
    y=["Original Strategy", "Live Strategy"],
    barmode="group",
    title="Original vs Live Financial Performance",
    color_discrete_sequence=[GRAY, TEAL],
    labels={"value": "Simulated Value (£)"}
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)

original_allocation = campaign_summary(original_decisions)

allocation_comparison = original_allocation[
    ["ActionID", "CampaignAction", "SelectedCustomers"]
].merge(
    allocation[["ActionID", "SelectedCustomers"]],
    on="ActionID",
    how="outer",
    suffixes=("_Original", "_Live")
)

action_names = config["campaign_actions"]

allocation_comparison["CampaignAction"] = (
    allocation_comparison["ActionID"].map(action_names)
)

allocation_comparison = allocation_comparison.fillna(0)

fig = px.bar(
    allocation_comparison,
    x="CampaignAction",
    y=[
        "SelectedCustomers_Original",
        "SelectedCustomers_Live"
    ],
    barmode="group",
    title="Campaign Allocation Comparison",
    color_discrete_sequence=[GRAY, TEAL]
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)

st.caption(
    "The original and live strategies may have different "
    "budget limits. Differences are not necessarily evidence "
    "of improved optimization efficiency."
)


# =========================================================
# FINANCIAL RECONCILIATION
# =========================================================

st.divider()

st.header("Financial Reconciliation")

fig = go.Figure(
    go.Waterfall(
        measure=["absolute", "relative", "total"],
        x=[
            "Expected Contribution",
            "Campaign Cost",
            "Expected Net Benefit"
        ],
        y=[
            summary["ExpectedContribution"],
            -total_cost,
            0
        ],
        text=[
            money(summary["ExpectedContribution"]),
            f"-{money(total_cost)}",
            money(summary["ExpectedNetBenefit"])
        ],
        textposition="outside",
        increasing={"marker": {"color": TEAL}},
        decreasing={"marker": {"color": "#DC2626"}},
        totals={"marker": {"color": BLUE}}
    )
)

fig.update_layout(
    title="Contribution to Simulated Net Benefit",
    yaxis_title="Financial Value (£)"
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)


# =========================================================
# OPTIMIZATION VALIDATION
# =========================================================

st.divider()

st.header("Optimization Constraint Validation")

active_mask = ~decisions["ActionID"].isin(["A00", "A08"])

selected_review_ids = set(
    decisions.loc[
        decisions["ActionID"].eq("A08"),
        "Customer ID"
    ]
)

validations = {
    "Solver completed successfully":
        bool(summary["SolverSuccess"]),

    "All customers preserved":
        set(decisions["Customer ID"])
        == set(candidates["Customer ID"]),

    "Exactly one action per customer":
        decisions["Customer ID"].is_unique
        and len(decisions) == total_customers,

    "Campaign budget respected":
        total_cost <= solved_budget + 1e-6,

    "All selected campaigns are eligible":
        decisions["IsEligible"].eq(True).all(),

    "Mandatory manual reviews preserved":
        selected_review_ids == mandatory_ids,

    "Active campaigns have positive net benefit":
        decisions.loc[
            active_mask, "ExpectedNetBenefit"
        ].gt(0).all(),

    "Financial calculations reconcile":
        np.isclose(
            summary["ExpectedContribution"] - total_cost,
            summary["ExpectedNetBenefit"]
        ),

    "Customer allocation reconciles":
        summary["ActiveCampaignCustomers"]
        + summary["NoInterventionCustomers"]
        + summary["ManualReviewCustomers"]
        == total_customers
}

validation_df = pd.DataFrame([
    {
        "Validation": name,
        "Status": "PASS" if passed else "FAIL"
    }
    for name, passed in validations.items()
])

passed_count = sum(bool(v) for v in validations.values())

show_metrics([
    ("Validation Checks", str(len(validations))),
    ("Passed Checks", str(passed_count)),
    ("Solver MIP Gap",
     f"{summary['MIPGap']:.8f}")
])

st.dataframe(
    validation_df,
    width="stretch",
    hide_index=True
)

if all(validations.values()):

    st.success("All optimization constraint checks passed.")

else:

    st.error(
        "One or more validation checks failed. "
        "The campaign plan should not be used."
    )

    st.stop()


# =========================================================
# CUSTOMER-LEVEL DECISIONS
# =========================================================

st.divider()

st.header("Live Customer Campaign Recommendations")

col1, col2, col3 = st.columns(3)

with col1:

    search_id = st.text_input(
        "Search Customer ID",
        placeholder="Example: 18102"
    )

with col2:

    campaign_options = sorted(
        decisions["CampaignAction"].unique()
    )

    selected_campaigns = st.multiselect(
        "Filter Campaign Actions",
        options=campaign_options,
        default=campaign_options
    )

with col3:

    sort_column = st.selectbox(
        "Sort By",
        [
            "ExpectedNetBenefit",
            "OpportunityValue_90D",
            "ChurnProbability",
            "CostPerCustomer",
            "RetentionPriorityScore"
        ]
    )

filtered = decisions[
    decisions["CampaignAction"].isin(selected_campaigns)
].copy()

if search_id.strip():

    filtered = filtered[
        filtered["Customer ID"].str.contains(
            search_id.strip(),
            regex=False,
            na=False
        )
    ]

filtered = filtered.sort_values(
    sort_column,
    ascending=False
)

st.caption(
    f"Showing {len(filtered):,} of {len(decisions):,} customers."
)

display_columns = [
    "Customer ID",
    "RiskCategory",
    "CLVSegment",
    "RetentionPriorityCategory",
    "ChurnProbability",
    "OpportunityValue_90D",
    "CampaignAction",
    "CostPerCustomer",
    "ExpectedIncrementalRevenue",
    "ExpectedContribution",
    "ExpectedNetBenefit",
    "ExpectedROI"
]

display_df = filtered[display_columns].copy()

display_df["ChurnProbability"] *= 100

display_df = display_df.rename(columns={
    "ChurnProbability": "ChurnProbabilityPct"
})

st.dataframe(
    display_df.round(2),
    width="stretch",
    hide_index=True,
    height=450
)


# =========================================================
# CUSTOMER DECISION CHANGES
# =========================================================

st.divider()

st.header("Customer Campaign Decision Changes")

changes = original_decisions[
    ["Customer ID", "CampaignAction"]
].merge(
    decisions[["Customer ID", "CampaignAction"]],
    on="Customer ID",
    validate="one_to_one",
    suffixes=("_Original", "_Live")
)

changes["DecisionChanged"] = (
    changes["CampaignAction_Original"]
    != changes["CampaignAction_Live"]
)

changed_count = int(changes["DecisionChanged"].sum())

show_metrics([
    ("Changed Decisions", f"{changed_count:,}"),
    ("Unchanged Decisions",
     f"{len(changes) - changed_count:,}"),
    ("Decision Change Rate",
     percentage(changed_count / len(changes) * 100))
])

transition_matrix = pd.crosstab(
    changes["CampaignAction_Original"],
    changes["CampaignAction_Live"]
)

fig = px.imshow(
    transition_matrix,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="Teal",
    title="Original to Live Campaign Transitions",
    labels={
        "x": "Live Campaign",
        "y": "Original Campaign",
        "color": "Customers"
    }
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)


# =========================================================
# EXPORT RESULTS
# =========================================================

st.divider()

st.header("Export Optimization Results")

st.caption(
    "Full-plan exports contain all optimized customers. "
    "The filtered export respects customer search and "
    "campaign filters."
)

summary_df = pd.DataFrame([summary])

col1, col2 = st.columns(2)

with col1:

    download_csv(
        "Download Complete Optimized Campaign Plan",
        decisions,
        "live_optimized_campaign_plan.csv"
    )

    download_csv(
        "Download Campaign Allocation",
        allocation,
        "live_campaign_allocation.csv"
    )

    download_csv(
        "Download Strategy Comparison",
        comparison,
        "live_strategy_comparison.csv"
    )

    download_csv(
        "Download Customer Decision Changes",
        changes,
        "live_customer_decision_changes.csv"
    )

with col2:

    download_csv(
        "Download Filtered Customer Decisions",
        filtered,
        "live_filtered_customer_decisions.csv"
    )

    download_csv(
        "Download Optimization Summary",
        summary_df,
        "live_optimization_summary.csv"
    )

    download_csv(
        "Download Validation Report",
        validation_df,
        "live_optimization_validation.csv"
    )

    download_csv(
        "Download Campaign Transition Matrix",
        transition_matrix.reset_index(),
        "live_campaign_transition_matrix.csv"
    )


# =========================================================
# LIMITATIONS
# =========================================================

st.divider()

st.header("Assumptions & Limitations")

with st.expander("View Optimization Assumptions"):

    st.write(
        "The optimization uses fixed campaign costs, "
        "simulated campaign uplift and a uniform "
        "30% contribution margin."
    )

    st.write(
        "Only the campaign budget changes during live "
        "optimization. Churn predictions, CLV estimates "
        "and campaign eligibility remain unchanged."
    )

    st.write(
        "Each customer receives exactly one selected action."
    )

    st.write(
        "Mandatory manual review customers are always preserved."
    )

    for limitation in config["limitations"]:
        st.write(f"• {limitation}")

st.info(
    "Real-world implementation requires controlled A/B "
    "testing, validated campaign effectiveness and actual "
    "business cost and margin information."
)

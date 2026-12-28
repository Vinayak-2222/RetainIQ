
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT_DIR / "reports" / "decision_engine"

PRIMARY_BUDGET = 10000.0
BASE_MARGIN = 0.30

TEAL = "#0F766E"
BLUE = "#0891B2"
GREY = "#94A3B8"
ORANGE = "#F97316"
GREEN = "#16A34A"
RED = "#DC2626"

SCENARIO_ORDER = [
    "Pessimistic",
    "Realistic",
    "Optimistic"
]

SCENARIO_COLORS = {
    "Pessimistic": ORANGE,
    "Realistic": TEAL,
    "Optimistic": GREEN
}


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data(show_spinner=False)
def load_report(filename):
    return pd.read_csv(REPORT_DIR / filename)


def money(value):
    if abs(value) < 0.005:
        value = 0.0
    return f"£{value:,.2f}"


def percentage(value):
    if abs(value) < 0.005:
        value = 0.0
    return f"{value:,.2f}%"


def show_chart(fig):
    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=55, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
        legend_title_text=""
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


def metric_grid(items, columns=3):
    for start in range(0, len(items), columns):
        cols = st.columns(columns)

        for col, (label, value) in zip(
            cols,
            items[start:start + columns]
        ):
            with col:
                with st.container(border=True):
                    st.metric(label, value)


def download_report(label, df, filename):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        width="stretch"
    )


try:
    scenarios = load_report(
        "scenario_performance_summary.csv"
    )

    campaign_scenarios = load_report(
        "scenario_campaign_summary.csv"
    )

    effectiveness = load_report(
        "effectiveness_sensitivity.csv"
    )

    margins = load_report(
        "margin_sensitivity.csv"
    )

    costs = load_report(
        "cost_sensitivity.csv"
    )

    budgets = load_report(
        "budget_sensitivity.csv"
    )

    kpis = load_report(
        "decision_engine_kpis.csv"
    )

    insights = load_report(
        "decision_engine_insights.csv"
    )

    limitations = load_report(
        "decision_engine_limitations.csv"
    )

except Exception as error:
    st.error(f"Unable to load scenario reports: {error}")
    st.stop()


scenarios = (
    scenarios.set_index("Scenario")
    .loc[SCENARIO_ORDER]
    .reset_index()
)

baseline = scenarios.loc[
    scenarios["Scenario"] == "Realistic"
].iloc[0]

pessimistic = scenarios.loc[
    scenarios["Scenario"] == "Pessimistic"
].iloc[0]

optimistic = scenarios.loc[
    scenarios["Scenario"] == "Optimistic"
].iloc[0]

BASE_REVENUE = float(
    baseline["ExpectedIncrementalRevenue"]
)

BASE_COST = float(
    baseline["TotalCampaignCost"]
)

BASE_CONTRIBUTION = float(
    baseline["ExpectedContribution"]
)

BASE_NET_BENEFIT = float(
    baseline["ExpectedNetBenefit"]
)


# ============================================================
# PAGE HEADER
# ============================================================

st.title("Scenario & Sensitivity Analysis")

st.caption(
    "Evaluate financial uncertainty, campaign assumptions "
    "and retention strategy robustness."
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


# ============================================================
# SECTION 1: SCENARIO OVERVIEW
# ============================================================

st.header("Scenario Performance Overview")

st.caption(
    "The original optimized campaign allocation remains "
    "fixed across all three scenarios."
)

cols = st.columns(3)

for col, (_, row) in zip(
    cols,
    scenarios.iterrows()
):
    with col:
        with st.container(border=True):

            st.subheader(row["Scenario"])

            st.metric(
                "Simulated Net Benefit",
                money(row["ExpectedNetBenefit"])
            )

            st.metric(
                "Simulated ROI",
                percentage(row["ExpectedROI"])
            )

            st.caption(
                f"Financial status: "
                f"{row['FinancialStatus']}"
            )


metric_grid([
    (
        "Downside vs Realistic",
        money(pessimistic["NetBenefitChange"])
    ),
    (
        "Upside vs Realistic",
        money(optimistic["NetBenefitChange"])
    ),
    (
        "Profitable Scenarios",
        f"{(scenarios['ExpectedNetBenefit'] > 0).sum()}/3"
    )
])

st.info(
    "All three predefined scenarios generate positive "
    "simulated net benefit. This does not guarantee "
    "profitability under other assumptions."
)

st.divider()


# ============================================================
# SECTION 2: SCENARIO COMPARISON
# ============================================================

st.header("Financial Scenario Comparison")

financial_metrics = {
    "ExpectedIncrementalRevenue": "Incremental Revenue",
    "ExpectedContribution": "Contribution",
    "ExpectedNetBenefit": "Net Benefit",
    "TotalCampaignCost": "Campaign Cost"
}

scenario_long = scenarios.melt(
    id_vars="Scenario",
    value_vars=list(financial_metrics.keys()),
    var_name="Metric",
    value_name="Value"
)

scenario_long["Metric"] = (
    scenario_long["Metric"].map(financial_metrics)
)

fig = px.bar(
    scenario_long,
    x="Metric",
    y="Value",
    color="Scenario",
    barmode="group",
    color_discrete_map=SCENARIO_COLORS,
    category_orders={"Scenario": SCENARIO_ORDER},
    title="Financial Outcomes Across Scenarios",
    labels={"Value": "Simulated Financial Value (£)"}
)

fig.update_yaxes(tickprefix="£")
show_chart(fig)


left, right = st.columns(2)

with left:
    fig = px.bar(
        scenarios,
        x="Scenario",
        y="ExpectedNetBenefit",
        color="Scenario",
        color_discrete_map=SCENARIO_COLORS,
        title="Simulated Net Benefit",
        labels={
            "ExpectedNetBenefit": "Net Benefit (£)"
        }
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickprefix="£")
    show_chart(fig)

with right:
    fig = px.bar(
        scenarios,
        x="Scenario",
        y="ExpectedROI",
        color="Scenario",
        color_discrete_map=SCENARIO_COLORS,
        title="Simulated ROI",
        labels={"ExpectedROI": "ROI (%)"}
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(ticksuffix="%")
    show_chart(fig)


st.dataframe(
    scenarios.round(2),
    hide_index=True,
    width="stretch"
)

st.divider()


# ============================================================
# SECTION 3: CAMPAIGN-LEVEL SCENARIOS
# ============================================================

st.header("Campaign-Level Scenario Analysis")

campaign_long = campaign_scenarios.melt(
    id_vars=["ActionID", "CampaignAction"],
    value_vars=[
        "PessimisticNetBenefit",
        "RealisticNetBenefit",
        "OptimisticNetBenefit"
    ],
    var_name="Scenario",
    value_name="NetBenefit"
)

campaign_long["Scenario"] = (
    campaign_long["Scenario"]
    .str.replace("NetBenefit", "", regex=False)
)

fig = px.bar(
    campaign_long,
    x="CampaignAction",
    y="NetBenefit",
    color="Scenario",
    barmode="group",
    color_discrete_map=SCENARIO_COLORS,
    category_orders={"Scenario": SCENARIO_ORDER},
    title="Campaign Profitability Under Uncertainty",
    labels={
        "CampaignAction": "Campaign",
        "NetBenefit": "Simulated Net Benefit (£)"
    }
)

fig.add_hline(y=0, line_dash="dash")
fig.update_yaxes(tickprefix="£")
show_chart(fig)


selected_campaign = st.selectbox(
    "Inspect Individual Campaign",
    campaign_scenarios["CampaignAction"].tolist(),
    index=campaign_scenarios[
        "CampaignAction"
    ].tolist().index("Premium Support")
)

selected = campaign_scenarios.loc[
    campaign_scenarios["CampaignAction"]
    == selected_campaign
].iloc[0]

metric_grid([
    (
        "Assigned Customers",
        f"{selected['SelectedCustomers']:,.0f}"
    ),
    (
        "Campaign Cost",
        money(selected["TotalCampaignCost"])
    ),
    (
        "Realistic Net Benefit",
        money(selected["RealisticNetBenefit"])
    )
])

selected_scenarios = campaign_long.loc[
    campaign_long["CampaignAction"] == selected_campaign
]

fig = px.bar(
    selected_scenarios,
    x="Scenario",
    y="NetBenefit",
    color="Scenario",
    color_discrete_map=SCENARIO_COLORS,
    title=f"Scenario Outcomes: {selected_campaign}",
    labels={"NetBenefit": "Net Benefit (£)"}
)

fig.update_layout(showlegend=False)
fig.add_hline(y=0, line_dash="dash")
show_chart(fig)


negative_campaigns = campaign_scenarios.loc[
    campaign_scenarios["PessimisticNetBenefit"] < 0
]

if not negative_campaigns.empty:
    st.warning(
        "Some campaign actions have negative net benefit "
        "under pessimistic assumptions, even though the "
        "overall campaign portfolio remains profitable."
    )

    st.dataframe(
        negative_campaigns[
            [
                "CampaignAction",
                "SelectedCustomers",
                "PessimisticNetBenefit"
            ]
        ].round(2),
        hide_index=True,
        width="stretch"
    )

st.dataframe(
    campaign_scenarios.round(2),
    hide_index=True,
    width="stretch"
)

st.divider()


# ============================================================
# SECTION 4: BREAK-EVEN ANALYSIS
# ============================================================

st.header("Break-Even Analysis")

break_even_effectiveness = (
    BASE_COST / BASE_CONTRIBUTION
) * 100

break_even_margin = (
    BASE_COST / BASE_REVENUE
) * 100

break_even_revenue = BASE_COST / BASE_MARGIN

break_even_cost_multiplier = (
    BASE_CONTRIBUTION / BASE_COST
)

metric_grid([
    (
        "Minimum Relative Effectiveness",
        percentage(break_even_effectiveness)
    ),
    (
        "Minimum Contribution Margin",
        percentage(break_even_margin)
    ),
    (
        "Break-Even Incremental Revenue",
        money(break_even_revenue)
    ),
    (
        "Maximum Break-Even Campaign Cost",
        money(BASE_CONTRIBUTION)
    ),
    (
        "Break-Even Cost Multiplier",
        f"{break_even_cost_multiplier:.2f}×"
    ),
    (
        "Effectiveness Reduction Tolerance",
        percentage(100 - break_even_effectiveness)
    )
])

st.caption(
    "Each break-even threshold changes one assumption "
    "at a time while keeping the other baseline "
    "assumptions fixed."
)

st.divider()


# ============================================================
# SECTION 5: SENSITIVITY ANALYSIS
# ============================================================

st.header("Financial Sensitivity Analysis")

st.caption(
    "Explore how individual business assumptions affect "
    "the original campaign plan."
)


def sensitivity_charts(
    df,
    x_column,
    x_label,
    title,
    break_even=None,
    baseline_x=None
):
    df = df.sort_values(x_column)

    left, right = st.columns(2)

    with left:
        fig = px.line(
            df,
            x=x_column,
            y="ExpectedNetBenefit",
            markers=True,
            title=f"{title} vs Net Benefit",
            labels={
                x_column: x_label,
                "ExpectedNetBenefit": "Net Benefit (£)"
            },
            color_discrete_sequence=[TEAL]
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=RED
        )

        if (
            break_even is not None
            and df[x_column].min()
            <= break_even
            <= df[x_column].max()
        ):
            fig.add_vline(
                x=break_even,
                line_dash="dot",
                line_color=RED,
                annotation_text="Break-even"
            )

        if baseline_x is not None:
            fig.add_vline(
                x=baseline_x,
                line_dash="dot",
                line_color=GREY
            )

        fig.update_yaxes(tickprefix="£")
        show_chart(fig)

    with right:
        fig = px.line(
            df,
            x=x_column,
            y="ExpectedROI",
            markers=True,
            title=f"{title} vs ROI",
            labels={
                x_column: x_label,
                "ExpectedROI": "ROI (%)"
            },
            color_discrete_sequence=[BLUE]
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=RED
        )

        fig.update_yaxes(ticksuffix="%")
        show_chart(fig)

    st.dataframe(
        df.round(2),
        hide_index=True,
        width="stretch"
    )


tab1, tab2, tab3, tab4 = st.tabs([
    "Campaign Effectiveness",
    "Contribution Margin",
    "Campaign Cost",
    "Budget Allocation"
])


# ------------------------------------------------------------
# Effectiveness sensitivity
# ------------------------------------------------------------

with tab1:

    st.subheader("Campaign Effectiveness Sensitivity")

    metric_grid([
        ("Baseline Effectiveness", "100%"),
        (
            "Break-Even Effectiveness",
            percentage(break_even_effectiveness)
        ),
        (
            "Maximum Reduction Before Loss",
            percentage(100 - break_even_effectiveness)
        )
    ])

    sensitivity_charts(
        effectiveness,
        "EffectivenessPct",
        "Relative Effectiveness (%)",
        "Effectiveness",
        break_even=break_even_effectiveness,
        baseline_x=100
    )

    st.info(
        "Effectiveness is expressed relative to the "
        "original assumed campaign uplift. It is not "
        "a customer conversion probability."
    )


# ------------------------------------------------------------
# Margin sensitivity
# ------------------------------------------------------------

with tab2:

    st.subheader("Contribution Margin Sensitivity")

    metric_grid([
        ("Baseline Margin", "30.00%"),
        (
            "Break-Even Margin",
            percentage(break_even_margin)
        ),
        (
            "Margin Safety Buffer",
            f"{30 - break_even_margin:.2f} pp"
        )
    ])

    sensitivity_charts(
        margins,
        "ContributionMarginPct",
        "Contribution Margin (%)",
        "Margin",
        break_even=break_even_margin,
        baseline_x=30
    )


# ------------------------------------------------------------
# Cost sensitivity
# ------------------------------------------------------------

with tab3:

    st.subheader("Campaign Cost Sensitivity")

    metric_grid([
        ("Baseline Cost", money(BASE_COST)),
        (
            "Break-Even Cost",
            money(BASE_CONTRIBUTION)
        ),
        (
            "Break-Even Cost Multiplier",
            f"{break_even_cost_multiplier:.2f}×"
        )
    ])

    sensitivity_charts(
        costs,
        "CostMultiplier",
        "Campaign Cost Multiplier",
        "Campaign Cost",
        break_even=break_even_cost_multiplier,
        baseline_x=1
    )

    fig = px.bar(
        costs,
        x="CostMultiplier",
        y="TotalCampaignCost",
        color="BudgetStatus",
        color_discrete_map={
            "Within Budget": TEAL,
            "Over Budget": RED,
            "Exceeds Budget": RED
        },
        title="Campaign Cost vs Original Budget",
        labels={
            "CostMultiplier": "Cost Multiplier",
            "TotalCampaignCost": "Campaign Cost (£)"
        }
    )

    fig.add_hline(
        y=PRIMARY_BUDGET,
        line_dash="dash",
        line_color=RED,
        annotation_text="Original £10,000 budget"
    )

    show_chart(fig)

    st.warning(
        "A campaign plan can remain profitable while "
        "exceeding the available budget. Profitability "
        "and budget feasibility are different conditions."
    )


# ------------------------------------------------------------
# Budget sensitivity
# ------------------------------------------------------------

with tab4:

    st.subheader("Budget Allocation Sensitivity")

    st.caption(
        "Unlike the other sensitivity experiments, "
        "these Phase 8 results were generated by "
        "reoptimizing the campaign allocation for "
        "each budget."
    )

    budgets = budgets.sort_values("TotalBudget")

    left, right = st.columns(2)

    with left:
        fig = px.line(
            budgets,
            x="TotalBudget",
            y="ExpectedNetBenefit",
            markers=True,
            title="Budget vs Simulated Net Benefit",
            color_discrete_sequence=[TEAL],
            labels={
                "TotalBudget": "Available Budget (£)",
                "ExpectedNetBenefit": "Net Benefit (£)"
            }
        )

        show_chart(fig)

    with right:
        fig = px.line(
            budgets,
            x="TotalBudget",
            y="CampaignCoveragePct",
            markers=True,
            title="Budget vs Campaign Coverage",
            color_discrete_sequence=[BLUE],
            labels={
                "TotalBudget": "Available Budget (£)",
                "CampaignCoveragePct": "Coverage (%)"
            }
        )

        show_chart(fig)

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            budgets,
            x="BudgetScenario",
            y=[
                "TotalCampaignCost",
                "RemainingBudget"
            ],
            title="Budget Utilization by Scenario",
            color_discrete_sequence=[TEAL, GREY],
            labels={"value": "Budget (£)"}
        )

        show_chart(fig)

    with right:
        marginal = budgets.dropna(
            subset=["MarginalBenefitPerPound"]
        )

        fig = px.bar(
            marginal,
            x="BudgetScenario",
            y="MarginalBenefitPerPound",
            title="Marginal Benefit per Additional Pound",
            color_discrete_sequence=[TEAL],
            labels={
                "MarginalBenefitPerPound":
                    "Additional Net Benefit (£)"
            }
        )

        show_chart(fig)

    st.dataframe(
        budgets.round(4),
        hide_index=True,
        width="stretch"
    )

    st.info(
        "The original experiments show diminishing "
        "returns beyond the £10,000 primary budget. "
        "A larger budget does not necessarily produce "
        "proportionally higher net benefit."
    )

st.divider()


# ============================================================
# SECTION 6: INTERACTIVE FINANCIAL SIMULATOR
# ============================================================

st.header("Interactive Financial Simulator")

st.caption(
    "Change multiple financial assumptions together "
    "and instantly estimate the impact on the "
    "original campaign allocation."
)


def reset_simulator():
    st.session_state["scenario_effectiveness"] = 100
    st.session_state["scenario_margin"] = 30
    st.session_state["scenario_cost"] = 1.0


st.button(
    "Reset to Original Assumptions",
    on_click=reset_simulator
)

col1, col2, col3 = st.columns(3)

with col1:
    effect_pct = st.slider(
        "Relative Campaign Effectiveness (%)",
        min_value=0,
        max_value=150,
        value=100,
        step=5,
        key="scenario_effectiveness"
    )

with col2:
    margin_pct = st.slider(
        "Contribution Margin (%)",
        min_value=0,
        max_value=60,
        value=30,
        step=1,
        key="scenario_margin"
    )

with col3:
    cost_multiplier = st.slider(
        "Campaign Cost Multiplier",
        min_value=0.50,
        max_value=2.00,
        value=1.00,
        step=0.05,
        key="scenario_cost"
    )


sim_revenue = BASE_REVENUE * effect_pct / 100

sim_contribution = (
    sim_revenue * margin_pct / 100
)

sim_cost = BASE_COST * cost_multiplier

sim_net_benefit = sim_contribution - sim_cost

sim_roi = (
    sim_net_benefit / sim_cost * 100
    if sim_cost > 0 else np.nan
)

sim_remaining_budget = PRIMARY_BUDGET - sim_cost

sim_change = sim_net_benefit - BASE_NET_BENEFIT

sim_change_pct = (
    sim_change / BASE_NET_BENEFIT * 100
)

financial_status = (
    "Profitable"
    if sim_net_benefit > 1e-6
    else "Loss"
    if sim_net_benefit < -1e-6
    else "Break-even"
)

budget_status = (
    "Within Budget"
    if sim_remaining_budget >= -1e-6
    else "Over Budget"
)


metric_grid([
    (
        "Simulated Incremental Revenue",
        money(sim_revenue)
    ),
    (
        "Simulated Contribution",
        money(sim_contribution)
    ),
    (
        "Adjusted Campaign Cost",
        money(sim_cost)
    ),
    (
        "Simulated Net Benefit",
        money(sim_net_benefit)
    ),
    (
        "Simulated ROI",
        percentage(sim_roi)
    ),
    (
        "Remaining Budget",
        money(sim_remaining_budget)
    ),
    (
        "Change in Net Benefit",
        money(sim_change)
    ),
    (
        "Change vs Baseline",
        percentage(sim_change_pct)
    ),
    (
        "Financial Status",
        financial_status
    )
])


if sim_net_benefit > 1e-6:
    st.success(
        "The selected assumptions produce positive "
        "simulated net benefit."
    )

elif sim_net_benefit < -1e-6:
    st.error(
        "The selected assumptions produce a "
        "simulated financial loss."
    )

else:
    st.info(
        "The selected assumptions are at break-even."
    )


if budget_status == "Over Budget":
    st.warning(
        f"The original campaign allocation exceeds "
        f"the available budget by "
        f"{money(abs(sim_remaining_budget))}."
    )

else:
    st.success(
        "The simulated campaign cost remains within "
        "the original £10,000 budget."
    )


# ------------------------------------------------------------
# Original vs simulated financial performance
# ------------------------------------------------------------

comparison = pd.DataFrame({
    "Metric": [
        "Incremental Revenue",
        "Contribution",
        "Campaign Cost",
        "Net Benefit"
    ],
    "Original": [
        BASE_REVENUE,
        BASE_CONTRIBUTION,
        BASE_COST,
        BASE_NET_BENEFIT
    ],
    "Simulated": [
        sim_revenue,
        sim_contribution,
        sim_cost,
        sim_net_benefit
    ]
})

comparison["Difference"] = (
    comparison["Simulated"] - comparison["Original"]
)

fig = px.bar(
    comparison,
    x="Metric",
    y=["Original", "Simulated"],
    barmode="group",
    title="Original vs Simulated Financial Performance",
    color_discrete_sequence=[GREY, TEAL],
    labels={"value": "Financial Value (£)"}
)

fig.update_yaxes(tickprefix="£")
show_chart(fig)

st.dataframe(
    comparison.round(2),
    hide_index=True,
    width="stretch"
)


# ------------------------------------------------------------
# Financial reconciliation
# ------------------------------------------------------------

fig = go.Figure(
    go.Waterfall(
        measure=["absolute", "relative", "total"],
        x=[
            "Simulated Contribution",
            "Campaign Cost",
            "Simulated Net Benefit"
        ],
        y=[
            sim_contribution,
            -sim_cost,
            0
        ],
        text=[
            money(sim_contribution),
            money(-sim_cost),
            money(sim_net_benefit)
        ],
        textposition="outside",
        increasing={
            "marker": {"color": TEAL}
        },
        decreasing={
            "marker": {"color": RED}
        },
        totals={
            "marker": {"color": BLUE}
        }
    )
)

fig.update_layout(
    title="Simulated Financial Reconciliation",
    yaxis_title="Financial Value (£)"
)

show_chart(fig)


# ------------------------------------------------------------
# Dynamic break-even requirements
# ------------------------------------------------------------

st.subheader("Dynamic Break-Even Requirements")

required_effectiveness = (
    sim_cost / (BASE_REVENUE * margin_pct / 100)
    * 100
    if margin_pct > 0 else np.inf
)

required_margin = (
    sim_cost / sim_revenue * 100
    if sim_revenue > 0 else np.inf
)

metric_grid([
    (
        "Required Relative Effectiveness",
        percentage(required_effectiveness)
        if np.isfinite(required_effectiveness)
        else "Not achievable"
    ),
    (
        "Required Contribution Margin",
        percentage(required_margin)
        if np.isfinite(required_margin)
        else "Not achievable"
    ),
    (
        "Maximum Break-Even Cost",
        money(sim_contribution)
    )
])

st.caption(
    "Each dynamic threshold holds the other selected "
    "assumptions constant. Required percentages may "
    "exceed the available simulator range."
)


simulation_report = pd.DataFrame([{
    "EffectivenessPct": effect_pct,
    "ContributionMarginPct": margin_pct,
    "CostMultiplier": cost_multiplier,
    "OriginalBudget": PRIMARY_BUDGET,
    "ExpectedIncrementalRevenue": sim_revenue,
    "ExpectedContribution": sim_contribution,
    "TotalCampaignCost": sim_cost,
    "ExpectedNetBenefit": sim_net_benefit,
    "ExpectedROI": sim_roi,
    "RemainingBudget": sim_remaining_budget,
    "NetBenefitChange": sim_change,
    "NetBenefitChangePct": sim_change_pct,
    "FinancialStatus": financial_status,
    "BudgetStatus": budget_status,
    "EstimateType": "Simulated - Fixed Allocation"
}])

download_report(
    "Download Current Simulation Results",
    simulation_report,
    "retainiq_custom_simulation.csv"
)

st.info(
    "This simulator recalculates financial outcomes "
    "without changing customer-level campaign "
    "assignments. Use the Live Budget Optimization "
    "page to generate a new campaign allocation."
)

st.divider()


# ============================================================
# SECTION 7: VALIDATION
# ============================================================

st.header("Financial Simulation Validation")

checks = {
    "All three scenarios available":
        len(scenarios) == 3,

    "Scenario allocation cost remains fixed":
        np.allclose(
            scenarios["TotalCampaignCost"],
            BASE_COST
        ),

    "Scenario financial calculations reconcile":
        np.allclose(
            scenarios["ExpectedContribution"]
            - scenarios["TotalCampaignCost"],
            scenarios["ExpectedNetBenefit"]
        ),

    "Scenario ROI calculations reconcile":
        np.allclose(
            scenarios["ExpectedNetBenefit"]
            / scenarios["TotalCampaignCost"] * 100,
            scenarios["ExpectedROI"]
        ),

    "Campaign scenario totals reconcile":
        np.allclose(
            campaign_scenarios[
                [
                    "PessimisticNetBenefit",
                    "RealisticNetBenefit",
                    "OptimisticNetBenefit"
                ]
            ].sum().to_numpy(),
            scenarios["ExpectedNetBenefit"].to_numpy()
        ),

    "Original contribution margin reconciles":
        np.isclose(
            BASE_REVENUE * BASE_MARGIN,
            BASE_CONTRIBUTION
        ),

    "Simulator financial calculations reconcile":
        np.isclose(
            sim_contribution - sim_cost,
            sim_net_benefit
        ),

    "Simulator ROI reconciles":
        np.isclose(
            sim_net_benefit / sim_cost * 100,
            sim_roi
        ),

    "Simulator budget calculations reconcile":
        np.isclose(
            PRIMARY_BUDGET - sim_cost,
            sim_remaining_budget
        )
}

validation = pd.DataFrame([
    {
        "Validation": name,
        "Status": "PASS" if passed else "FAIL"
    }
    for name, passed in checks.items()
])

passed_count = int(sum(checks.values()))

metric_grid([
    ("Validation Checks", str(len(checks))),
    ("Passed Checks", str(passed_count)),
    ("Failed Checks", str(len(checks) - passed_count))
])

st.dataframe(
    validation,
    hide_index=True,
    width="stretch"
)

if all(checks.values()):
    st.success(
        "All financial simulation validation checks passed."
    )
else:
    st.error(
        "One or more financial validation checks failed."
    )

st.divider()


# ============================================================
# SECTION 8: BUSINESS INSIGHTS
# ============================================================

st.header("Business Insights")

st.caption(
    "These insights describe the original Phase 8 "
    "simulation rather than the current slider settings."
)

for _, row in insights.iterrows():

    with st.expander(
        f"{row['Category']} — "
        f"{row['Priority']} Priority"
    ):
        st.markdown("**Finding**")
        st.write(row["Insight"])

        st.markdown("**Recommendation**")
        st.write(row["Recommendation"])

        st.caption(row["EstimateType"])


st.header("Assumptions & Limitations")

with st.expander(
    "View Simulation Assumptions and Limitations"
):
    st.dataframe(
        limitations,
        hide_index=True,
        width="stretch"
    )

st.warning(
    "Sensitivity analysis measures robustness under "
    "assumed inputs. It does not establish actual "
    "campaign effectiveness. Real-world deployment "
    "requires controlled A/B testing and validated "
    "business costs and contribution margins."
)

st.divider()


# ============================================================
# SECTION 9: EXPORT REPORTS
# ============================================================

st.header("Export Scenario & Sensitivity Reports")

exports = [
    (
        "Download Scenario Performance",
        scenarios,
        "scenario_performance_summary.csv"
    ),
    (
        "Download Campaign Scenarios",
        campaign_scenarios,
        "scenario_campaign_summary.csv"
    ),
    (
        "Download Effectiveness Sensitivity",
        effectiveness,
        "effectiveness_sensitivity.csv"
    ),
    (
        "Download Margin Sensitivity",
        margins,
        "margin_sensitivity.csv"
    ),
    (
        "Download Cost Sensitivity",
        costs,
        "cost_sensitivity.csv"
    ),
    (
        "Download Budget Sensitivity",
        budgets,
        "budget_sensitivity.csv"
    ),
    (
        "Download Current Simulation",
        simulation_report,
        "retainiq_custom_simulation.csv"
    ),
    (
        "Download Validation Report",
        validation,
        "scenario_validation_report.csv"
    ),
    (
        "Download Decision Engine KPIs",
        kpis,
        "decision_engine_kpis.csv"
    ),
    (
        "Download Business Insights",
        insights,
        "decision_engine_insights.csv"
    ),
    (
        "Download Assumptions and Limitations",
        limitations,
        "decision_engine_limitations.csv"
    )
]

for start in range(0, len(exports), 2):

    cols = st.columns(2)

    for col, (label, df, filename) in zip(
        cols,
        exports[start:start + 2]
    ):
        with col:
            download_report(label, df, filename)


st.divider()

st.caption(
    "RetainIQ | Customer Intelligence Platform | "
    "Scenario & Sensitivity Analysis"
)

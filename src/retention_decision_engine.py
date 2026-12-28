
"""
RetainIQ - Reusable Retention Decision Engine

Budget-constrained campaign allocation using Mixed Integer
Linear Programming (MILP).

Financial outcomes are based on simulated business assumptions.
"""

import numpy as np
import pandas as pd

from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix, csr_matrix, vstack


def optimize_retention_campaigns(candidates, budget=10000):

    """
    Maximize expected net benefit subject to a campaign budget.

    Parameters
    ----------
    candidates : pandas.DataFrame
        Customer-level campaign options and financial estimates.

    budget : float
        Maximum available campaign budget in GBP.

    Returns
    -------
    decisions : pandas.DataFrame
        One selected campaign action per customer.

    summary : dict
        Optimization and financial performance metrics.
    """

    required_columns = [
        "Customer ID",
        "ActionID",
        "CampaignAction",
        "IsEligible",
        "CostPerCustomer",
        "ExpectedIncrementalRevenue",
        "ExpectedContribution",
        "ExpectedNetBenefit"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in candidates.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if not np.isfinite(budget) or budget < 0:
        raise ValueError("Budget must be finite and non-negative.")

    data = candidates.copy()

    if data["Customer ID"].isna().any():
        raise ValueError("Missing customer IDs.")

    original_customer_ids = set(data["Customer ID"])

    if not original_customer_ids:
        raise ValueError("No customers available.")

    # Preserve eligible campaign options
    data = data[data["IsEligible"].eq(True)].copy()

    # Identify mandatory manual review customers
    manual_review_ids = set(
        data.loc[
            data["ActionID"].eq("A08"),
            "Customer ID"
        ]
    )

    # Remove unprofitable active campaigns
    # Preserve no intervention and mandatory manual review
    data = data[
        data["ExpectedNetBenefit"].gt(0)
        | data["ActionID"].isin(["A00", "A08"])
    ].copy()

    # Mandatory review customers must receive manual review
    data = data[
        (
            ~data["Customer ID"].isin(manual_review_ids)
            & data["ActionID"].ne("A08")
        )
        |
        (
            data["Customer ID"].isin(manual_review_ids)
            & data["ActionID"].eq("A08")
        )
    ].reset_index(drop=True)

    if set(data["Customer ID"]) != original_customer_ids:
        raise ValueError(
            "Some customers have no feasible campaign options."
        )

    if data.duplicated(["Customer ID", "ActionID"]).any():
        raise ValueError("Duplicate customer campaign options.")

    financial_columns = [
        "CostPerCustomer",
        "ExpectedIncrementalRevenue",
        "ExpectedContribution",
        "ExpectedNetBenefit"
    ]

    if not np.isfinite(
        data[financial_columns].to_numpy(dtype=float)
    ).all():
        raise ValueError("Invalid financial estimates.")

    if data["CostPerCustomer"].lt(0).any():
        raise ValueError("Negative campaign costs.")

    if not np.allclose(
        data["ExpectedContribution"] - data["CostPerCustomer"],
        data["ExpectedNetBenefit"],
        atol=1e-6
    ):
        raise ValueError("Inconsistent net benefit calculations.")

    # Encode customer IDs
    customer_codes, customer_ids = pd.factorize(
        data["Customer ID"]
    )

    total_customers = len(customer_ids)
    total_variables = len(data)

    costs = data["CostPerCustomer"].to_numpy(dtype=float)

    net_benefits = data[
        "ExpectedNetBenefit"
    ].to_numpy(dtype=float)

    # Maximize net benefit by minimizing its negative
    objective = -net_benefits

    # Each customer must receive exactly one action
    customer_constraints = coo_matrix(
        (
            np.ones(total_variables),
            (
                customer_codes,
                np.arange(total_variables)
            )
        ),
        shape=(total_customers, total_variables)
    ).tocsr()

    # Total campaign cost must remain within budget
    budget_constraint = csr_matrix(
        costs.reshape(1, -1)
    )

    constraint_matrix = vstack([
        customer_constraints,
        budget_constraint
    ]).tocsr()

    lower_bounds = np.concatenate([
        np.ones(total_customers),
        [-np.inf]
    ])

    upper_bounds = np.concatenate([
        np.ones(total_customers),
        [budget]
    ])

    constraints = LinearConstraint(
        constraint_matrix,
        lower_bounds,
        upper_bounds
    )

    # Binary decision variables
    variable_bounds = Bounds(
        np.zeros(total_variables),
        np.ones(total_variables)
    )

    integrality = np.ones(
        total_variables,
        dtype=int
    )

    # Execute MILP optimization
    result = milp(
        c=objective,
        integrality=integrality,
        bounds=variable_bounds,
        constraints=constraints,
        options={"mip_rel_gap": 1e-6}
    )

    if not result.success or result.x is None:
        raise RuntimeError(
            f"Optimization failed: {result.message}"
        )

    # Extract selected campaigns
    decisions = data.loc[
        result.x > 0.5
    ].copy()

    decisions = decisions.sort_values(
        "Customer ID"
    ).reset_index(drop=True)

    decisions["DecisionStrategy"] = (
        "MILP Budget Optimized Strategy"
    )

    # Financial performance
    total_cost = decisions["CostPerCustomer"].sum()

    total_revenue = decisions[
        "ExpectedIncrementalRevenue"
    ].sum()

    total_contribution = decisions[
        "ExpectedContribution"
    ].sum()

    total_net_benefit = decisions[
        "ExpectedNetBenefit"
    ].sum()

    expected_roi = (
        total_net_benefit / total_cost * 100
        if total_cost > 0 else np.nan
    )

    active_customers = (
        ~decisions["ActionID"].isin(["A00", "A08"])
    ).sum()

    no_intervention_customers = (
        decisions["ActionID"].eq("A00")
    ).sum()

    manual_review_customers = (
        decisions["ActionID"].eq("A08")
    ).sum()

    # Final safety validations
    if len(decisions) != total_customers:
        raise RuntimeError("Customer count mismatch.")

    if not decisions["Customer ID"].is_unique:
        raise RuntimeError("Duplicate customer decisions.")

    if set(decisions["Customer ID"]) != original_customer_ids:
        raise RuntimeError("Customer IDs not preserved.")

    if total_cost > budget + 1e-6:
        raise RuntimeError("Campaign budget exceeded.")

    selected_review_ids = set(
        decisions.loc[
            decisions["ActionID"].eq("A08"),
            "Customer ID"
        ]
    )

    if selected_review_ids != manual_review_ids:
        raise RuntimeError("Mandatory reviews not preserved.")

    summary = {
        "TotalCustomers": int(total_customers),
        "TotalBudget": float(budget),
        "TotalCampaignCost": float(total_cost),
        "RemainingBudget": float(budget - total_cost),
        "ExpectedIncrementalRevenue": float(total_revenue),
        "ExpectedContribution": float(total_contribution),
        "ExpectedNetBenefit": float(total_net_benefit),
        "ExpectedROI": float(expected_roi),
        "ActiveCampaignCustomers": int(active_customers),
        "NoInterventionCustomers": int(
            no_intervention_customers
        ),
        "ManualReviewCustomers": int(
            manual_review_customers
        ),
        "CampaignCoveragePct": float(
            active_customers / total_customers * 100
        ),
        "SolverSuccess": bool(result.success),
        "MIPGap": float(
            getattr(result, "mip_gap", np.nan)
        ),
        "FinancialEstimateType": "Simulated"
    }

    return decisions, summary

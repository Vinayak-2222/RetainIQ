
import numpy as np
import pandas as pd

from .data_loader import load_dataset
from .constants import DEFAULT_BUDGET


EXPECTED_SHAPES = {
    "transactions": (779425, 15),
    "cancellations": (19104, 8),
    "segments": (5878, 7),
    "retention": (5878, 11),
    "churn": (5878, 47),
    "clv": (5878, 33),
    "intelligence": (5878, 65),
    "decisions": (5878, 41),
    "candidates": (23739, 40),
}


def validate_all_datasets():
    """Validate dataset structure and business consistency."""

    results = []
    datasets = {}

    def add_check(category, check, passed, actual, expected):
        results.append({
            "Category": category,
            "Check": check,
            "Status": "PASS" if passed else "FAIL",
            "Actual": str(actual),
            "Expected": str(expected),
        })

    # 1. Dataset dimensions
    for name, expected_shape in EXPECTED_SHAPES.items():
        df = load_dataset(name)
        datasets[name] = df

        add_check(
            "Structure",
            f"{name} dimensions",
            df.shape == expected_shape,
            df.shape,
            expected_shape,
        )

    # 2. Customer ID consistency
    transactions = datasets["transactions"]

    reference_ids = set(
        transactions["Customer ID"].dropna()
    )

    add_check(
        "Customer",
        "Unique transaction customers",
        len(reference_ids) == 5878,
        len(reference_ids),
        5878,
    )

    customer_datasets = [
        "segments",
        "retention",
        "churn",
        "clv",
        "intelligence",
        "decisions",
    ]

    for name in customer_datasets:
        df = datasets[name]
        customer_ids = df["Customer ID"]

        add_check(
            "Customer",
            f"{name} missing IDs",
            customer_ids.isna().sum() == 0,
            customer_ids.isna().sum(),
            0,
        )

        add_check(
            "Customer",
            f"{name} duplicate IDs",
            customer_ids.duplicated().sum() == 0,
            customer_ids.duplicated().sum(),
            0,
        )

        matching_ids = set(customer_ids.dropna()) == reference_ids

        add_check(
            "Customer",
            f"{name} customer alignment",
            matching_ids,
            matching_ids,
            True,
        )

    # 3. Transaction validation
    add_check(
        "Transactions",
        "Positive quantities",
        transactions["Quantity"].gt(0).all(),
        transactions["Quantity"].le(0).sum(),
        0,
    )

    add_check(
        "Transactions",
        "Positive prices",
        transactions["Price"].gt(0).all(),
        transactions["Price"].le(0).sum(),
        0,
    )

    gross_revenue = transactions["TotalAmount"].sum()

    add_check(
        "Business",
        "Historical gross revenue",
        np.isclose(gross_revenue, 17374804.27,
                   rtol=0, atol=0.01),
        round(gross_revenue, 2),
        17374804.27,
    )

    order_count = transactions["Invoice"].nunique()

    add_check(
        "Business",
        "Unique orders",
        order_count == 36969,
        order_count,
        36969,
    )

    # 4. Integrated intelligence validation
    intelligence = datasets["intelligence"]

    net_revenue = intelligence["HistoricalNetMonetary"].sum()

    add_check(
        "Business",
        "Historical net revenue",
        np.isclose(net_revenue, 16351040.96,
                   rtol=0, atol=0.01),
        round(net_revenue, 2),
        16351040.96,
    )

    churn_scores = intelligence["ChurnProbability"]

    add_check(
        "Churn",
        "Probability range",
        churn_scores.between(0, 1).all(),
        f"{churn_scores.min():.4f} to {churn_scores.max():.4f}",
        "0 to 1",
    )

    adjusted_clv = intelligence["AdjustedCLV_90D"].sum()

    add_check(
        "CLV",
        "Total adjusted 90-day CLV",
        np.isclose(adjusted_clv, 1867886.34,
                   rtol=0, atol=0.01),
        round(adjusted_clv, 2),
        1867886.34,
    )

    # 5. Campaign decision validation
    decisions = datasets["decisions"]
    candidates = datasets["candidates"]

    campaign_cost = decisions["CostPerCustomer"].sum()
    net_benefit = decisions["ExpectedNetBenefit"].sum()
    incremental_revenue = decisions["ExpectedIncrementalRevenue"].sum()

    add_check(
        "Decision",
        "Budget constraint",
        campaign_cost <= DEFAULT_BUDGET + 0.000001,
        round(campaign_cost, 2),
        f"<= {DEFAULT_BUDGET}",
    )

    add_check(
        "Decision",
        "Optimized campaign cost",
        np.isclose(campaign_cost, 9999.90,
                   rtol=0, atol=0.01),
        round(campaign_cost, 2),
        9999.90,
    )

    add_check(
        "Decision",
        "Expected net benefit",
        np.isclose(net_benefit, 43813.50,
                   rtol=0, atol=0.01),
        round(net_benefit, 2),
        43813.50,
    )

    add_check(
        "Decision",
        "Expected incremental revenue",
        np.isclose(incremental_revenue, 179378.00,
                   rtol=0, atol=0.01),
        round(incremental_revenue, 2),
        179378.00,
    )

    eligible = (
        decisions["IsEligible"]
        .astype(str)
        .str.lower()
        .eq("true")
    )

    add_check(
        "Decision",
        "All selected actions eligible",
        eligible.all(),
        eligible.sum(),
        len(decisions),
    )

    candidate_ids = set(candidates["Customer ID"].dropna())

    add_check(
        "Decision",
        "Candidate customer coverage",
        candidate_ids == reference_ids,
        len(candidate_ids),
        len(reference_ids),
    )

    candidate_duplicates = candidates.duplicated(
        subset=["Customer ID", "ActionID"]
    ).sum()

    add_check(
        "Decision",
        "Duplicate customer-action pairs",
        candidate_duplicates == 0,
        candidate_duplicates,
        0,
    )

    manual_reviews = decisions["ActionID"].eq("A08").sum()

    add_check(
        "Decision",
        "Mandatory manual reviews",
        manual_reviews == 5,
        manual_reviews,
        5,
    )

    return pd.DataFrame(results)

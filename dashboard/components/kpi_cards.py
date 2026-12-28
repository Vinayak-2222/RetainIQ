
import streamlit as st

from utils.formatters import (
    format_currency,
    format_compact_currency,
    format_number,
    format_percentage,
    format_probability,
    format_days,
)


def render_kpi_cards(metrics, columns=4):
    """Display reusable KPI cards in a responsive grid."""

    formatters = {
        "currency": format_currency,
        "compact_currency": format_compact_currency,
        "number": format_number,
        "percentage": format_percentage,
        "probability": format_probability,
        "days": format_days,
        "text": str,
    }

    for start in range(0, len(metrics), columns):

        row_metrics = metrics[start:start + columns]
        row_columns = st.columns(columns)

        for column, metric in zip(row_columns, row_metrics):

            formatter = formatters.get(
                metric.get("format", "text"),
                str,
            )

            value = formatter(metric["value"])

            with column:
                st.metric(
                    label=metric["label"],
                    value=value,
                    delta=metric.get("delta"),
                    delta_color=metric.get("delta_color", "normal"),
                    help=metric.get("help"),
                )

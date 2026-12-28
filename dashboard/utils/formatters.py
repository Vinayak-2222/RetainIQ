
import math


def format_currency(value, decimals=2):
    """Format a value as GBP."""
    return f"£{value:,.{decimals}f}"


def format_compact_currency(value):
    """Format large currency values for KPI cards."""

    value = float(value)

    if not math.isfinite(value):
        return "N/A"

    sign = "-" if value < 0 else ""
    amount = abs(value)

    if amount >= 1_000_000_000:
        return f"{sign}£{amount / 1_000_000_000:.2f}B"

    if amount >= 1_000_000:
        return f"{sign}£{amount / 1_000_000:.2f}M"

    if amount >= 1_000:
        return f"{sign}£{amount / 1_000:.2f}K"

    return f"{sign}£{amount:,.2f}"


def format_number(value):
    """Format counts with comma separators."""
    return f"{value:,.0f}"


def format_percentage(value, decimals=2):
    """Format a value already expressed as a percentage."""
    return f"{value:.{decimals}f}%"


def format_probability(value, decimals=2):
    """Convert a probability between 0 and 1 to a percentage."""
    return f"{value * 100:.{decimals}f}%"


def format_days(value):
    """Format duration in days."""
    return f"{value:,.0f} days"

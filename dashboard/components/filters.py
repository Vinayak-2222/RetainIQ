
import pandas as pd
import streamlit as st


def category_filter(df, column, label, key):
    """Filter a dataset using selected categories."""

    options = sorted(df[column].dropna().unique().tolist())

    selected = st.multiselect(
        label,
        options=options,
        default=options,
        key=key,
    )

    return df[df[column].isin(selected)].copy()


def date_range_filter(df, column, key):
    """Filter records within a selected date range."""

    dates = pd.to_datetime(df[column])

    min_date = dates.min().date()
    max_date = dates.max().date()

    selected = st.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key=key,
    )

    if len(selected) != 2:
        st.info("Please select both start and end dates.")
        return df.iloc[0:0].copy()

    start_date, end_date = selected

    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date) + pd.Timedelta(days=1)

    mask = (dates >= start) & (dates < end)

    return df.loc[mask].copy()


def download_csv(df, filename, key):
    """Download a filtered dataset as CSV."""

    st.download_button(
        label="Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
    )

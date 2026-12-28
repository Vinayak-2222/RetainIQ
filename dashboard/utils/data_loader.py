
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from .constants import DATA_FILES, REPORT_DIRS, CONFIG_FILES


def validate_file(path):
    """Check whether a required file exists."""

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Required file not found: {path}")

    return path


@st.cache_data(show_spinner=False)
def _read_csv(path, modified_time, file_size, preserve_na=True):
    """Read and cache a CSV file."""

    header = pd.read_csv(path, nrows=0)

    id_columns = [
        "Customer ID",
        "Invoice",
        "StockCode",
        "ActionID",
        "YearMonth",
    ]

    dtype_mapping = {
        column: str
        for column in id_columns
        if column in header.columns
    }

    df = pd.read_csv(
        path,
        dtype=dtype_mapping,
        keep_default_na=preserve_na,
        low_memory=False,
    )

    date_columns = [
        "InvoiceDate",
        "FirstPurchase",
        "LastPurchase",
        "CutoffDate",
        "PredictionDate",
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="raise",
            )

    return df


def load_csv(path, preserve_na=True):
    """Load a CSV and refresh cache when the file changes."""

    path = validate_file(path)
    file_info = path.stat()

    return _read_csv(
        str(path),
        file_info.st_mtime_ns,
        file_info.st_size,
        preserve_na,
    )


def load_dataset(dataset_name):
    """Load a registered processed dataset."""

    if dataset_name not in DATA_FILES:
        raise KeyError(f"Unknown dataset: {dataset_name}")

    return load_csv(DATA_FILES[dataset_name])


def load_report(report_group, report_name):
    """Load an analytical report from a previous phase."""

    if report_group not in REPORT_DIRS:
        raise KeyError(f"Unknown report group: {report_group}")

    if not report_name.endswith(".csv"):
        report_name += ".csv"

    report_path = REPORT_DIRS[report_group] / report_name

    # Preserve literal text such as "None" in decision reports.
    # Retention reports retain NaN for unobserved cohort periods.
    return load_csv(
        report_path,
        preserve_na=(report_group != "decision_engine"),
    )


@st.cache_data(show_spinner=False)
def _read_json(path, modified_time, file_size):
    """Read and cache a JSON configuration file."""

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_config(config_name):
    """Load a registered model configuration."""

    if config_name not in CONFIG_FILES:
        raise KeyError(f"Unknown configuration: {config_name}")

    path = validate_file(CONFIG_FILES[config_name])
    file_info = path.stat()

    return _read_json(
        str(path),
        file_info.st_mtime_ns,
        file_info.st_size,
    )


def get_data_inventory():
    """Return availability and size of registered files."""

    inventory = []

    for category, files in [
        ("Dataset", DATA_FILES),
        ("Configuration", CONFIG_FILES),
    ]:
        for name, path in files.items():

            exists = path.is_file()

            inventory.append({
                "Category": category,
                "Name": name,
                "File": path.name,
                "Available": exists,
                "Size_MB": (
                    round(path.stat().st_size / (1024 ** 2), 3)
                    if exists else 0
                ),
            })

    return pd.DataFrame(inventory)


def clear_data_cache():
    """Clear cached dashboard data."""

    _read_csv.clear()
    _read_json.clear()

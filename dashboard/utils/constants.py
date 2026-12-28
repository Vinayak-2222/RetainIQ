
from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"
FIGURES_DIR = REPORTS_DIR / "figures"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
ASSETS_DIR = DASHBOARD_DIR / "assets"

# Application information
APP_NAME = "RetainIQ"
APP_SUBTITLE = "Customer Intelligence & Retention Analytics"
APP_VERSION = "1.0.0"

# Business configuration
CURRENCY = "GBP"
CURRENCY_SYMBOL = "£"
REFERENCE_DATE = "2011-12-10"
PREDICTION_HORIZON = 90
DEFAULT_BUDGET = 10000
CONTRIBUTION_MARGIN = 0.30

# Processed datasets
DATA_FILES = {
    "transactions": PROCESSED_DIR / "cleaned_transactions.csv",
    "cancellations": PROCESSED_DIR / "cancelled_transactions.csv",
    "segments": PROCESSED_DIR / "customer_segments.csv",
    "retention": PROCESSED_DIR / "customer_retention_features.csv",
    "churn": PROCESSED_DIR / "customer_churn_predictions.csv",
    "clv": PROCESSED_DIR / "customer_clv_predictions.csv",
    "intelligence": PROCESSED_DIR / "customer_intelligence.csv",
    "decisions": PROCESSED_DIR / "customer_retention_decisions.csv",
    "candidates": PROCESSED_DIR / "retention_campaign_candidates.csv",
}

# Report directories
REPORT_DIRS = {
    "eda": REPORTS_DIR / "eda",
    "segmentation": REPORTS_DIR / "segmentation",
    "retention": REPORTS_DIR / "retention",
    "churn": REPORTS_DIR / "churn",
    "clv": REPORTS_DIR / "clv",
    "decision_engine": REPORTS_DIR / "decision_engine",
}

# Model configuration files
CONFIG_FILES = {
    "rfm": MODELS_DIR / "rfm_preprocessing_config.json",
    "churn": MODELS_DIR / "churn_preprocessing_config.json",
    "clv": MODELS_DIR / "clv_model_config.json",
    "decision_engine": MODELS_DIR / "decision_engine_config.json",
}

# Consistent dashboard colors
COLORS = {
    "primary": "#0F766E",
    "secondary": "#2563EB",
    "success": "#16A34A",
    "warning": "#F59E0B",
    "danger": "#DC2626",
    "neutral": "#64748B",
    "background": "#F8FAFC",
    "text": "#0F172A",
}

RISK_COLORS = {
    "Low Risk": "#16A34A",
    "Medium Risk": "#EAB308",
    "High Risk": "#F97316",
    "Critical Risk": "#DC2626",
}

RFM_COLORS = {
    "Champions": "#16A34A",
    "Promising Customers": "#2563EB",
    "At-Risk Customers": "#F97316",
    "Inactive Customers": "#64748B",
    "Low Net Value / Review": "#DC2626",
}

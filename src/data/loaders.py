"""CSV data loading functions with validation and clear errors."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.validators import require_columns, require_non_empty


CRM_COLUMNS = [
    "customer_id",
    "company_name",
    "industry",
    "region",
    "account_owner",
    "company_size",
    "annual_recurring_revenue",
    "lifecycle_stage",
    "renewal_date",
    "last_sales_touch",
]

SUPPORT_COLUMNS = [
    "ticket_id",
    "customer_id",
    "ticket_type",
    "priority",
    "status",
    "sentiment",
    "created_date",
    "days_open",
]

USAGE_COLUMNS = [
    "customer_id",
    "active_users",
    "licensed_users",
    "monthly_logins",
    "feature_adoption_score",
    "spend_under_management",
    "usage_trend",
    "last_login_date",
]

NOTES_COLUMNS = [
    "note_id",
    "customer_id",
    "note_date",
    "source",
    "intent",
    "note",
    "follow_up_due",
]


def _read_csv(path: Path, required_columns: list[str], dataset_name: str) -> pd.DataFrame:
    """Read and validate a CSV file."""

    if not path.exists():
        raise FileNotFoundError(f"{dataset_name} was not found at {path}.")

    frame = pd.read_csv(path)
    require_non_empty(frame, dataset_name)
    require_columns(frame, required_columns, dataset_name)
    return frame


def load_crm_accounts(data_dir: Path) -> pd.DataFrame:
    """Load CRM account records."""

    return _read_csv(data_dir / "crm_accounts.csv", CRM_COLUMNS, "CRM accounts")


def load_support_tickets(data_dir: Path) -> pd.DataFrame:
    """Load support ticket records."""

    return _read_csv(data_dir / "support_tickets.csv", SUPPORT_COLUMNS, "Support tickets")


def load_product_usage(data_dir: Path) -> pd.DataFrame:
    """Load product usage records."""

    return _read_csv(data_dir / "product_usage.csv", USAGE_COLUMNS, "Product usage")


def load_team_notes(data_dir: Path) -> pd.DataFrame:
    """Load team notes and follow-up records."""

    return _read_csv(data_dir / "team_notes.csv", NOTES_COLUMNS, "Team notes")


def load_all_sources(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load every configured customer data source."""

    return {
        "crm": load_crm_accounts(data_dir),
        "support": load_support_tickets(data_dir),
        "usage": load_product_usage(data_dir),
        "notes": load_team_notes(data_dir),
    }

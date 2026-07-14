"""Create unified customer profiles from multiple business systems."""

from __future__ import annotations

import pandas as pd

from src.processing.transformers import aggregate_notes, aggregate_support, fill_profile_defaults


def build_customer_profiles(
    crm_accounts: pd.DataFrame,
    support_tickets: pd.DataFrame,
    product_usage: pd.DataFrame,
    team_notes: pd.DataFrame,
) -> pd.DataFrame:
    """Merge source data into a single account-level customer profile."""

    support_summary = aggregate_support(support_tickets)
    notes_summary = aggregate_notes(team_notes)

    profiles = (
        crm_accounts.merge(product_usage, on="customer_id", how="left")
        .merge(support_summary, on="customer_id", how="left")
        .merge(notes_summary, on="customer_id", how="left")
    )

    profiles = fill_profile_defaults(profiles)
    profiles["seat_utilization"] = (
        profiles["active_users"] / profiles["licensed_users"].replace({0: pd.NA})
    ).fillna(0)
    profiles["ticket_pressure"] = profiles["open_tickets"] + profiles["high_priority_tickets"]
    return profiles

"""Transform raw source datasets into account-level signals."""

from __future__ import annotations

from datetime import date

import pandas as pd


def parse_dates(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Return a copy with selected columns parsed as dates."""

    result = frame.copy()
    for column in columns:
        result[column] = pd.to_datetime(result[column], errors="coerce").dt.date
    return result


def days_until(value: object, today: date | None = None) -> int | None:
    """Return days until a date-like value, or None when unavailable."""

    if pd.isna(value):
        return None
    current_day = today or date.today()
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return None
    return (parsed.date() - current_day).days


def aggregate_support(support: pd.DataFrame) -> pd.DataFrame:
    """Aggregate support tickets into account-level support signals."""

    support_frame = support.copy()
    support_frame["is_open"] = support_frame["status"].isin(["Open", "In Progress", "Escalated"])
    support_frame["is_high_priority"] = support_frame["priority"].isin(["High", "Critical"])
    support_frame["is_negative"] = support_frame["sentiment"].isin(["Negative", "Frustrated"])

    grouped = support_frame.groupby("customer_id").agg(
        total_tickets=("ticket_id", "count"),
        open_tickets=("is_open", "sum"),
        high_priority_tickets=("is_high_priority", "sum"),
        negative_tickets=("is_negative", "sum"),
        average_days_open=("days_open", "mean"),
    )

    return grouped.reset_index()


def aggregate_notes(notes: pd.DataFrame) -> pd.DataFrame:
    """Aggregate internal notes into account-level intent and follow-up signals."""

    notes_frame = parse_dates(notes, ["note_date", "follow_up_due"])
    today = date.today()
    notes_frame["follow_up_overdue"] = notes_frame["follow_up_due"].apply(
        lambda value: bool(pd.notna(value) and value < today)
    )

    latest_notes = (
        notes_frame.sort_values("note_date")
        .groupby("customer_id")
        .tail(1)[["customer_id", "intent", "note", "source", "note_date"]]
        .rename(
            columns={
                "intent": "latest_intent",
                "note": "latest_note",
                "source": "latest_note_source",
                "note_date": "latest_note_date",
            }
        )
    )

    note_counts = notes_frame.groupby("customer_id").agg(
        total_notes=("note_id", "count"),
        overdue_follow_ups=("follow_up_overdue", "sum"),
    )

    return note_counts.reset_index().merge(latest_notes, on="customer_id", how="left")


def fill_profile_defaults(profiles: pd.DataFrame) -> pd.DataFrame:
    """Fill null values created by left joins with sensible defaults."""

    result = profiles.copy()
    numeric_defaults = {
        "total_tickets": 0,
        "open_tickets": 0,
        "high_priority_tickets": 0,
        "negative_tickets": 0,
        "average_days_open": 0,
        "total_notes": 0,
        "overdue_follow_ups": 0,
        "active_users": 0,
        "licensed_users": 0,
        "monthly_logins": 0,
        "feature_adoption_score": 0,
        "spend_under_management": 0,
    }
    for column, default in numeric_defaults.items():
        if column in result.columns:
            result[column] = result[column].fillna(default)

    text_defaults = {
        "usage_trend": "Unknown",
        "latest_intent": "No recent intent captured",
        "latest_note": "No internal note available",
        "latest_note_source": "N/A",
    }
    for column, default in text_defaults.items():
        if column in result.columns:
            result[column] = result[column].fillna(default)

    return result

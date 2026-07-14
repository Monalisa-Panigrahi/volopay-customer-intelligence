"""Risk scoring and risk signal detection."""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from src.processing.transformers import days_until


def detect_risks(profile: pd.Series) -> list[str]:
    """Return human-readable risks for a customer profile."""

    risks: list[str] = []
    renewal_days = days_until(profile.get("renewal_date"), date.today())

    if int(profile.get("open_tickets", 0)) >= 2:
        risks.append("Multiple open support tickets may slow expansion or renewal confidence.")
    if int(profile.get("high_priority_tickets", 0)) >= 1:
        risks.append("High-priority support issue needs leadership visibility.")
    if int(profile.get("negative_tickets", 0)) >= 1:
        risks.append("Negative support sentiment suggests customer frustration.")
    if str(profile.get("usage_trend", "")).lower() == "declining":
        risks.append("Product usage is declining compared with previous period.")
    if float(profile.get("seat_utilization", 0)) < 0.45:
        risks.append("Seat utilization is low, indicating adoption risk.")
    if int(profile.get("overdue_follow_ups", 0)) > 0:
        risks.append("There are overdue internal follow-ups.")
    if renewal_days is not None and 0 <= renewal_days <= 60:
        risks.append("Renewal is within 60 days and should be actively managed.")

    return risks or ["No material risk signals detected from the available data."]


def calculate_health_score(profile: pd.Series) -> int:
    """Calculate a 0-100 account health score from usage, support, and follow-up signals."""

    score = 72

    utilization = float(profile.get("seat_utilization", 0))
    adoption = float(profile.get("feature_adoption_score", 0))

    score += min(12, int(utilization * 12))
    score += min(10, int(adoption / 10))

    if str(profile.get("usage_trend", "")).lower() == "growing":
        score += 8
    elif str(profile.get("usage_trend", "")).lower() == "declining":
        score -= 14

    score -= int(profile.get("open_tickets", 0)) * 4
    score -= int(profile.get("high_priority_tickets", 0)) * 8
    score -= int(profile.get("negative_tickets", 0)) * 6
    score -= int(profile.get("overdue_follow_ups", 0)) * 5

    renewal_days = days_until(profile.get("renewal_date"), date.today())
    if renewal_days is not None and 0 <= renewal_days <= 45:
        score -= 6

    return max(0, min(100, score))


def health_label(score: int) -> str:
    """Return a business-friendly health label."""

    if score >= 80:
        return "Healthy"
    if score >= 60:
        return "Watch"
    return "At Risk"


def risk_summary(profile: pd.Series) -> dict[str, Any]:
    """Return score, label, and risk reasons."""

    score = calculate_health_score(profile)
    return {"health_score": score, "health_label": health_label(score), "risks": detect_risks(profile)}

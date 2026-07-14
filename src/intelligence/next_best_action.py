"""Next Best Action recommendation engine."""

from __future__ import annotations

import pandas as pd


def recommend_next_best_action(profile: pd.Series, health_score: int, risks: list[str], opportunities: list[str]) -> str:
    """Recommend a practical next action based on account signals."""

    if int(profile.get("high_priority_tickets", 0)) > 0 or int(profile.get("negative_tickets", 0)) > 0:
        return "Escalate support resolution and send the customer a clear recovery plan within 24 hours."

    if int(profile.get("overdue_follow_ups", 0)) > 0:
        return "Complete overdue follow-up and log the outcome so Sales and Success have current context."

    if health_score < 60:
        return "Schedule a customer success check-in focused on adoption blockers and renewal confidence."

    latest_intent = str(profile.get("latest_intent", "")).lower()
    if latest_intent in {"expansion", "partnership", "integration"}:
        return f"Create a targeted {latest_intent} follow-up with a named owner, timeline, and commercial next step."

    if float(profile.get("seat_utilization", 0)) >= 0.82 and health_score >= 70:
        return "Run a value review and introduce an expansion conversation based on high usage."

    if str(profile.get("usage_trend", "")).lower() == "declining":
        return "Send an adoption health review and identify the team or workflow where usage dropped."

    return "Maintain proactive account management with a monthly value check-in and updated stakeholder map."

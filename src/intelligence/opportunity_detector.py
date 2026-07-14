"""Opportunity detection for growth and customer success teams."""

from __future__ import annotations

import pandas as pd


def detect_opportunities(profile: pd.Series) -> list[str]:
    """Return expansion and engagement opportunities for a customer profile."""

    opportunities: list[str] = []

    if float(profile.get("seat_utilization", 0)) >= 0.82:
        opportunities.append("High seat utilization indicates potential for license expansion.")
    if int(profile.get("feature_adoption_score", 0)) >= 78:
        opportunities.append("Strong feature adoption supports a case study, referral, or expansion motion.")
    if str(profile.get("usage_trend", "")).lower() == "growing":
        opportunities.append("Usage is growing, creating a timely window for value review.")
    if int(profile.get("spend_under_management", 0)) >= 500000:
        opportunities.append("Large spend under management may justify a strategic account plan.")
    if str(profile.get("latest_intent", "")).lower() in {"expansion", "partnership", "integration"}:
        opportunities.append(f"Recent {profile.get('latest_intent')} intent should be converted into a concrete next step.")
    if int(profile.get("open_tickets", 0)) == 0 and int(profile.get("total_tickets", 0)) <= 2:
        opportunities.append("Low support burden suggests the account may be ready for proactive engagement.")

    return opportunities or ["No clear expansion opportunity detected yet; continue monitoring engagement signals."]

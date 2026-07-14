"""AI summary generation with a reliable rule-based fallback."""

from __future__ import annotations

import logging

import pandas as pd

from src.config.settings import settings

LOGGER = logging.getLogger(__name__)


def generate_rule_based_summary(
    profile: pd.Series,
    risks: list[str],
    opportunities: list[str],
    next_best_action: str,
) -> str:
    """Generate an executive-style customer summary without external API calls."""

    company = profile.get("company_name", "This account")
    industry = profile.get("industry", "unknown industry")
    owner = profile.get("account_owner", "unassigned owner")
    stage = profile.get("lifecycle_stage", "unknown stage")
    usage_trend = profile.get("usage_trend", "unknown")
    health_score = int(profile.get("health_score", 0))
    arr = int(profile.get("annual_recurring_revenue", 0))

    primary_risk = risks[0] if risks else "No material risk detected."
    primary_opportunity = opportunities[0] if opportunities else "No immediate opportunity detected."

    return (
        f"{company} is a {stage.lower()} account in {industry}, owned by {owner}, with "
        f"${arr:,.0f} in ARR and a health score of {health_score}/100. Product usage is "
        f"{str(usage_trend).lower()}, with {int(profile.get('active_users', 0))} active users out of "
        f"{int(profile.get('licensed_users', 0))} licensed users. The most important risk is: "
        f"{primary_risk} The strongest opportunity is: {primary_opportunity} Recommended action: "
        f"{next_best_action}"
    )


def generate_openai_summary(
    profile: pd.Series,
    risks: list[str],
    opportunities: list[str],
    next_best_action: str,
) -> str | None:
    """Generate a summary using OpenAI when credentials are available."""

    if not settings.enable_openai or not settings.openai_api_key:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        prompt = (
            "Write a concise business summary for a customer intelligence dashboard. "
            "Use plain language for Sales, Growth, and Customer Success leaders.\n\n"
            f"Customer profile:\n{profile.to_dict()}\n\n"
            f"Risks: {risks}\n"
            f"Opportunities: {opportunities}\n"
            f"Next Best Action: {next_best_action}\n"
        )
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are a practical B2B customer intelligence analyst."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=220,
        )
        return response.choices[0].message.content
    except Exception as exc:  # pragma: no cover - external dependency path
        LOGGER.warning("OpenAI summary failed; falling back to rule-based summary: %s", exc)
        return None


def generate_customer_summary(
    profile: pd.Series,
    risks: list[str],
    opportunities: list[str],
    next_best_action: str,
) -> str:
    """Generate an AI summary, using OpenAI when available and fallback otherwise."""

    openai_summary = generate_openai_summary(profile, risks, opportunities, next_best_action)
    if openai_summary:
        return openai_summary
    return generate_rule_based_summary(profile, risks, opportunities, next_best_action)

"""Streamlit dashboard for unified customer intelligence."""

from __future__ import annotations

import logging

import pandas as pd
import streamlit as st

from src.config.settings import settings
from src.data.loaders import load_all_sources
from src.data.validators import DataValidationError
from src.intelligence.next_best_action import recommend_next_best_action
from src.intelligence.opportunity_detector import detect_opportunities
from src.intelligence.risk_detector import calculate_health_score, detect_risks, health_label
from src.intelligence.summarizer import generate_customer_summary
from src.processing.merger import build_customer_profiles
from src.ui.charts import (
    arr_by_health_chart,
    health_distribution_chart,
    industry_arr_chart,
    usage_vs_support_chart,
)
from src.ui.components import health_badge, inject_global_styles, metric_card, signal_list


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)


@st.cache_data(show_spinner=False)
def load_profiles() -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """Load source data and enrich customer profiles."""

    sources = load_all_sources(settings.data_dir)
    profiles = build_customer_profiles(
        sources["crm"],
        sources["support"],
        sources["usage"],
        sources["notes"],
    )

    profiles["health_score"] = profiles.apply(calculate_health_score, axis=1)
    profiles["health_label"] = profiles["health_score"].apply(health_label)
    profiles["risk_count"] = profiles.apply(lambda row: len([r for r in detect_risks(row) if not r.startswith("No material")]), axis=1)
    profiles["opportunity_count"] = profiles.apply(
        lambda row: len([o for o in detect_opportunities(row) if not o.startswith("No clear")]), axis=1
    )
    return profiles, sources


def format_currency(value: float | int) -> str:
    """Format currency for executive dashboard display."""

    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    return f"${value / 1_000:.0f}K"


def render_sidebar(profiles: pd.DataFrame) -> pd.DataFrame:
    """Render sidebar filters and return the filtered profile set."""

    st.sidebar.header("Filters")
    regions = st.sidebar.multiselect("Region", sorted(profiles["region"].unique()), default=sorted(profiles["region"].unique()))
    health = st.sidebar.multiselect(
        "Health",
        ["Healthy", "Watch", "At Risk"],
        default=["Healthy", "Watch", "At Risk"],
    )
    owner = st.sidebar.multiselect(
        "Account owner",
        sorted(profiles["account_owner"].unique()),
        default=sorted(profiles["account_owner"].unique()),
    )

    return profiles[
        profiles["region"].isin(regions)
        & profiles["health_label"].isin(health)
        & profiles["account_owner"].isin(owner)
    ].copy()


def render_kpis(profiles: pd.DataFrame) -> None:
    """Render top-line account portfolio metrics."""

    total_arr = int(profiles["annual_recurring_revenue"].sum())
    average_health = int(round(profiles["health_score"].mean())) if not profiles.empty else 0
    at_risk = int((profiles["health_label"] == "At Risk").sum())
    open_tickets = int(profiles["open_tickets"].sum())

    columns = st.columns(4)
    with columns[0]:
        metric_card("Accounts", f"{len(profiles)}", "Filtered customer profiles")
    with columns[1]:
        metric_card("Portfolio ARR", format_currency(total_arr), "Annual recurring revenue")
    with columns[2]:
        metric_card("Avg. Health", f"{average_health}/100", "Usage, support, and follow-up score")
    with columns[3]:
        metric_card("Open Risks", f"{at_risk}", f"{open_tickets} open support tickets")


def render_customer_profile(profile: pd.Series, sources: dict[str, pd.DataFrame]) -> None:
    """Render the selected customer's unified profile and source details."""

    risks = detect_risks(profile)
    opportunities = detect_opportunities(profile)
    next_action = recommend_next_best_action(profile, int(profile["health_score"]), risks, opportunities)
    summary = generate_customer_summary(profile, risks, opportunities, next_action)

    header_cols = st.columns([2.1, 1, 1, 1])
    with header_cols[0]:
        st.subheader(str(profile["company_name"]))
        st.caption(f"{profile['industry']} | {profile['region']} | Owner: {profile['account_owner']}")
        health_badge(str(profile["health_label"]))
    with header_cols[1]:
        st.metric("Health Score", f"{int(profile['health_score'])}/100")
    with header_cols[2]:
        st.metric("ARR", format_currency(int(profile["annual_recurring_revenue"])))
    with header_cols[3]:
        st.metric("Seat Utilization", f"{float(profile['seat_utilization']):.0%}")

    st.markdown("#### AI Customer Summary")
    st.info(summary)

    action_col, context_col = st.columns([1.1, 1])
    with action_col:
        st.markdown("#### Next Best Action")
        st.success(next_action)
        signal_list("Risk Indicators", risks)
    with context_col:
        signal_list("Opportunity Indicators", opportunities)
        st.markdown("#### Latest Internal Context")
        st.write(str(profile["latest_note"]))
        st.caption(f"Source: {profile['latest_note_source']} | Intent: {profile['latest_intent']}")

    customer_id = profile["customer_id"]
    with st.expander("Raw source data for this customer"):
        tabs = st.tabs(["CRM", "Support", "Usage", "Notes"])
        with tabs[0]:
            st.dataframe(sources["crm"][sources["crm"]["customer_id"] == customer_id], use_container_width=True)
        with tabs[1]:
            st.dataframe(sources["support"][sources["support"]["customer_id"] == customer_id], use_container_width=True)
        with tabs[2]:
            st.dataframe(sources["usage"][sources["usage"]["customer_id"] == customer_id], use_container_width=True)
        with tabs[3]:
            st.dataframe(sources["notes"][sources["notes"]["customer_id"] == customer_id], use_container_width=True)


def main() -> None:
    """Run the Streamlit application."""

    st.set_page_config(
        page_title=settings.app_name,
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_global_styles()

    st.title("Volopay Customer Intelligence Dashboard")
    st.caption("Unified account context from CRM, support, product usage, and internal notes.")

    try:
        profiles, sources = load_profiles()
    except (FileNotFoundError, DataValidationError) as exc:
        st.error(str(exc))
        st.stop()
    except Exception as exc:  # pragma: no cover - defensive UI boundary
        LOGGER.exception("Unexpected application error")
        st.error(f"Unexpected error while loading customer intelligence data: {exc}")
        st.stop()

    filtered_profiles = render_sidebar(profiles)
    if filtered_profiles.empty:
        st.warning("No customer profiles match the selected filters.")
        st.stop()

    render_kpis(filtered_profiles)

    chart_col_1, chart_col_2 = st.columns(2)
    with chart_col_1:
        st.plotly_chart(health_distribution_chart(filtered_profiles), use_container_width=True)
    with chart_col_2:
        st.plotly_chart(arr_by_health_chart(filtered_profiles), use_container_width=True)

    chart_col_3, chart_col_4 = st.columns([1.2, 1])
    with chart_col_3:
        st.plotly_chart(usage_vs_support_chart(filtered_profiles), use_container_width=True)
    with chart_col_4:
        st.plotly_chart(industry_arr_chart(filtered_profiles), use_container_width=True)

    st.divider()
    st.header("Unified Customer Profile")

    customer_options = filtered_profiles.sort_values("company_name")["company_name"].tolist()
    selected_company = st.selectbox("Select customer", customer_options)
    selected_profile = filtered_profiles[filtered_profiles["company_name"] == selected_company].iloc[0]
    render_customer_profile(selected_profile, sources)

    with st.expander("All unified customer profiles"):
        display_columns = [
            "customer_id",
            "company_name",
            "industry",
            "region",
            "account_owner",
            "annual_recurring_revenue",
            "health_score",
            "health_label",
            "open_tickets",
            "usage_trend",
            "latest_intent",
        ]
        st.dataframe(filtered_profiles[display_columns], use_container_width=True)


if __name__ == "__main__":
    main()

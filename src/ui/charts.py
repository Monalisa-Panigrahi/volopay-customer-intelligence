"""Plotly chart builders for the dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def health_distribution_chart(profiles: pd.DataFrame) -> go.Figure:
    """Build a health score distribution chart."""

    figure = px.histogram(
        profiles,
        x="health_score",
        nbins=10,
        color="health_label",
        color_discrete_map={"Healthy": "#16A34A", "Watch": "#D97706", "At Risk": "#DC2626"},
        labels={"health_score": "Health Score", "health_label": "Health"},
    )
    figure.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=300, bargap=0.08)
    return figure


def arr_by_health_chart(profiles: pd.DataFrame) -> go.Figure:
    """Build ARR by health category chart."""

    grouped = (
        profiles.groupby("health_label", as_index=False)["annual_recurring_revenue"]
        .sum()
        .sort_values("annual_recurring_revenue", ascending=False)
    )
    figure = px.bar(
        grouped,
        x="health_label",
        y="annual_recurring_revenue",
        color="health_label",
        color_discrete_map={"Healthy": "#16A34A", "Watch": "#D97706", "At Risk": "#DC2626"},
        labels={"annual_recurring_revenue": "ARR", "health_label": "Health"},
    )
    figure.update_layout(showlegend=False, margin=dict(l=10, r=10, t=30, b=10), height=300)
    return figure


def usage_vs_support_chart(profiles: pd.DataFrame) -> go.Figure:
    """Build a bubble chart comparing usage, support pressure, and ARR."""

    figure = px.scatter(
        profiles,
        x="seat_utilization",
        y="open_tickets",
        size="annual_recurring_revenue",
        color="health_label",
        hover_name="company_name",
        color_discrete_map={"Healthy": "#16A34A", "Watch": "#D97706", "At Risk": "#DC2626"},
        labels={
            "seat_utilization": "Seat Utilization",
            "open_tickets": "Open Tickets",
            "health_label": "Health",
        },
    )
    figure.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=360)
    figure.update_xaxes(tickformat=".0%")
    return figure


def industry_arr_chart(profiles: pd.DataFrame) -> go.Figure:
    """Build ARR by industry chart."""

    grouped = profiles.groupby("industry", as_index=False)["annual_recurring_revenue"].sum()
    figure = px.bar(
        grouped.sort_values("annual_recurring_revenue", ascending=True),
        x="annual_recurring_revenue",
        y="industry",
        orientation="h",
        labels={"annual_recurring_revenue": "ARR", "industry": "Industry"},
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=320)
    return figure

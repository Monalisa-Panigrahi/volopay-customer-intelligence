"""Reusable Streamlit presentation components."""

from __future__ import annotations

import streamlit as st


def inject_global_styles() -> None:
    """Apply lightweight dashboard styling."""

    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2rem;
            max-width: 1280px;
        }
        .metric-card {
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 14px 16px;
            background: #FFFFFF;
            min-height: 106px;
        }
        .metric-label {
            color: #6B7280;
            font-size: 0.82rem;
            margin-bottom: 0.35rem;
        }
        .metric-value {
            color: #111827;
            font-size: 1.65rem;
            font-weight: 700;
            line-height: 1.1;
        }
        .metric-help {
            color: #6B7280;
            font-size: 0.78rem;
            margin-top: 0.45rem;
        }
        .status-pill {
            display: inline-block;
            border-radius: 999px;
            padding: 4px 10px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-right: 6px;
            margin-bottom: 6px;
        }
        .pill-healthy { background: #DCFCE7; color: #166534; }
        .pill-watch { background: #FEF3C7; color: #92400E; }
        .pill-risk { background: #FEE2E2; color: #991B1B; }
        .section-box {
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 16px;
            background: #FFFFFF;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, help_text: str = "") -> None:
    """Render a compact dashboard KPI card."""

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-help">{help_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def health_badge(label: str) -> None:
    """Render an account health badge."""

    css_class = {
        "Healthy": "pill-healthy",
        "Watch": "pill-watch",
        "At Risk": "pill-risk",
    }.get(label, "pill-watch")
    st.markdown(f'<span class="status-pill {css_class}">{label}</span>', unsafe_allow_html=True)


def signal_list(title: str, signals: list[str]) -> None:
    """Render a list of risk or opportunity signals."""

    st.subheader(title)
    for signal in signals:
        st.write(f"- {signal}")

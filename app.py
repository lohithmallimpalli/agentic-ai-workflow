"""AgentPilot AI 2.0 — Streamlit Application Shell."""

from __future__ import annotations

import streamlit as st

from config.settings import get_settings
from core.llm import check_gemini_readiness
from ui.components import render_sidebar_brand, render_sidebar_footer, render_top_header
from ui.pages import (
    render_ai_workspace,
    render_dashboard,
    render_evaluation_lab,
    render_execution_traces,
    render_project_info,
    render_tool_library,
)
from ui.theme import inject_theme

st.set_page_config(
    page_title="AgentPilot AI",
    page_icon="AP",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

settings = get_settings(reload_env=True)
gemini_ready, gemini_msg = check_gemini_readiness(settings)

NAV_ITEMS = [
    "Dashboard",
    "AI Workspace",
    "Tool Library",
    "Execution Traces",
    "Evaluation Lab",
    "Project Information",
]

with st.sidebar:
    render_sidebar_brand(settings.app_tagline)
    st.markdown('<div class="ap-nav-section">Workspace</div>', unsafe_allow_html=True)
    selected_page = st.radio(
        "Navigation",
        NAV_ITEMS,
        label_visibility="collapsed",
    )
    render_sidebar_footer(
        gemini_ready=gemini_ready,
        model_name=settings.gemini_model,
        search_provider=settings.search_provider,
        has_tavily=settings.has_tavily_api_key,
        execution_mode="LIVE",
    )

render_top_header(
    title=selected_page,
    breadcrumb=f"AgentPilot AI  /  {selected_page}",
    gemini_ready=gemini_ready,
    model_name=settings.gemini_model,
    mode_label="LIVE",
)

if selected_page == "Dashboard":
    render_dashboard(settings, gemini_ready, gemini_msg)
elif selected_page == "AI Workspace":
    render_ai_workspace(settings, gemini_ready)
elif selected_page == "Tool Library":
    render_tool_library(settings)
elif selected_page == "Execution Traces":
    render_execution_traces(settings)
elif selected_page == "Evaluation Lab":
    render_evaluation_lab(settings, gemini_ready)
else:
    render_project_info(settings)

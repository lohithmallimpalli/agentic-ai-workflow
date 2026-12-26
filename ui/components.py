"""Reusable UI components for AgentPilot AI 2.0."""

from __future__ import annotations

import html
import json
import re

import plotly.graph_objects as go
import streamlit as st

from core.schemas import ToolTraceEvent

LOGO_SVG = (
    '<svg class="ap-logo-svg" width="32" height="32" viewBox="0 0 32 32" '
    'fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs><linearGradient id="apGrad" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#8B5CF6"/>'
    '<stop offset="100%" stop-color="#22D3EE"/>'
    '</linearGradient></defs>'
    '<rect x="1" y="1" width="30" height="30" rx="8" fill="#151B2B" stroke="url(#apGrad)" stroke-width="1.5"/>'
    '<path d="M16 7.5L23.5 23H20L16 14.3L12 23H8.5L16 7.5Z" fill="url(#apGrad)"/>'
    '<circle cx="16" cy="21.5" r="2.1" fill="#22D3EE"/>'
    '</svg>'
)


def _compact_html(markup: str) -> str:
    """Strip leading indentation and blank lines so CommonMark never parses HTML as a code block."""
    lines = [line.strip() for line in markup.splitlines() if line.strip()]
    joined = "".join(lines)
    return re.sub(r">\s+<", "><", joined)


def render_html(markup: str) -> None:
    """Safely render raw HTML markup in Streamlit without Markdown code-block escaping."""
    st.markdown(_compact_html(markup), unsafe_allow_html=True)


def status_pill_html(status: str, label: str | None = None) -> str:
    """Return compact HTML markup for a crisp status indicator pill."""
    raw = (status or "").strip().lower()
    display = html.escape(label or status.upper())

    if raw in {"success", "pass", "passed", "ready", "connected", "available"}:
        cls = "ap-pill-success"
    elif raw in {"error", "fail", "failed", "missing", "unavailable"}:
        cls = "ap-pill-failed"
    elif raw in {"running", "live", "integration"}:
        cls = "ap-pill-running"
    elif raw in {"partial", "max_iterations", "warning", "configured"}:
        cls = "ap-pill-warning"
    elif raw in {"mock"}:
        cls = "ap-pill-mock"
    else:
        cls = "ap-pill-skipped"

    return f'<span class="ap-pill {cls}"><span class="ap-pill-dot"></span>{display}</span>'


def render_sidebar_brand(tagline: str) -> None:
    """Render the polished AgentPilot AI logo mark, title, and short tagline in the sidebar."""
    short_tagline = "Autonomous Intelligence."
    if tagline and len(tagline) <= 32:
        short_tagline = tagline
    render_html(
        f'<div class="ap-brand">'
        f'<div class="ap-brand-icon">{LOGO_SVG}</div>'
        f'<div class="ap-brand-text">'
        f'<div class="ap-brand-name">AgentPilot AI</div>'
        f'<div class="ap-brand-tag">{html.escape(short_tagline)}</div>'
        f'</div>'
        f'</div>'
    )


def render_sidebar_footer(
    *,
    gemini_ready: bool,
    model_name: str,
    search_provider: str,
    has_tavily: bool,
    execution_mode: str,
) -> None:
    """Render compact system status block at the bottom of the sidebar."""
    conn_pill = (
        status_pill_html("ready", "ONLINE")
        if gemini_ready
        else status_pill_html("missing", "NO KEY")
    )
    search_label = f"{search_provider}" + (" (key)" if search_provider == "tavily" and has_tavily else "")
    mode_pill = (
        status_pill_html("live", "LIVE")
        if execution_mode.upper() == "LIVE"
        else status_pill_html("mock", "MOCK")
    )
    render_html(
        f'<div class="ap-sidebar-status">'
        f'<div class="ap-sidebar-status-title">System Status</div>'
        f'<div class="ap-status-row"><span>Gemini API</span>{conn_pill}</div>'
        f'<div class="ap-status-row"><span>Model</span><strong>{html.escape(model_name)}</strong></div>'
        f'<div class="ap-status-row"><span>Search</span><strong>{html.escape(search_label)}</strong></div>'
        f'<div class="ap-status-row"><span>Mode</span>{mode_pill}</div>'
        f'</div>'
    )


def render_top_header(
    *,
    title: str,
    breadcrumb: str,
    gemini_ready: bool,
    model_name: str,
    mode_label: str = "LIVE",
) -> None:
    """Render the compact SaaS header bar above each page."""
    sys_pill = (
        status_pill_html("success", f"GEMINI · {model_name}")
        if gemini_ready
        else status_pill_html("failed", "API KEY MISSING")
    )
    mode_pill = (
        status_pill_html("live", "LIVE MODE")
        if mode_label.upper() == "LIVE"
        else status_pill_html("mock", "MOCK MODE")
    )
    render_html(
        f'<div class="ap-topbar">'
        f'<div>'
        f'<div class="ap-breadcrumb">{html.escape(breadcrumb)}</div>'
        f'<div class="ap-page-title">{html.escape(title)}</div>'
        f'</div>'
        f'<div class="ap-topbar-right">{mode_pill}{sys_pill}</div>'
        f'</div>'
    )


def render_metric_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = "neutral",
) -> None:
    """Render a refined metric card with top accent rule."""
    accent_cls = {
        "violet": "ap-card-violet",
        "cyan": "ap-card-cyan",
        "green": "ap-card-green",
        "amber": "ap-card-amber",
    }.get(accent, "ap-card-neutral")
    render_html(
        f'<div class="ap-card ap-metric-card {accent_cls}">'
        f'<div class="ap-metric-label">{html.escape(label)}</div>'
        f'<div class="ap-metric-value">{html.escape(value)}</div>'
        f'<div class="ap-metric-sub">{html.escape(subtext)}</div>'
        f'</div>'
    )


def render_section_header(title: str, meta: str = "") -> None:
    """Render a crisp, understated section header."""
    meta_html = f'<span class="ap-section-meta">{html.escape(meta)}</span>' if meta else ""
    render_html(
        f'<div class="ap-section-head">'
        f'<span class="ap-section-title">{html.escape(title)}</span>'
        f'{meta_html}'
        f'</div>'
    )


def render_source_cards(sources: list[dict[str, str]]) -> None:
    """Render extracted web source URLs as clean clickable cards."""
    if not sources:
        st.caption("No external web sources were retrieved for this execution.")
        return
    for src in sources:
        title = html.escape(src.get("title") or src.get("url") or "Source")
        url = src.get("url") or ""
        safe_url = html.escape(url, quote=True)
        render_html(
            f'<div class="ap-source-card">'
            f'<div class="ap-source-body">'
            f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{title}</a>'
            f'<div class="ap-source-url">{safe_url}</div>'
            f'</div>'
            f'{status_pill_html("success", "SOURCE")}'
            f'</div>'
        )


def render_execution_timeline(
    tool_calls: list[ToolTraceEvent],
    *,
    iterations: int,
    max_iterations: int,
) -> None:
    """Render visual step-by-step execution timeline with observable tool events."""
    render_section_header(
        "Execution Timeline",
        f"{len(tool_calls)} tool call(s) · {iterations}/{max_iterations} iteration(s)",
    )
    if not tool_calls:
        st.info("No tools were invoked during this execution.")
        return

    for ev in tool_calls:
        status_label = "SUCCESS" if ev.status.value == "success" else "FAILED"
        duration_str = f"{ev.duration_ms:.0f} ms" if ev.duration_ms is not None else "—"
        header = f"Step {ev.step_number}  ·  {ev.tool_name}  ·  {status_label}  ·  {duration_str}"
        with st.expander(header, expanded=(ev.status.value == "error")):
            pill = status_pill_html(status_label.lower(), status_label)
            ts = html.escape(ev.timestamp)
            reason = html.escape(ev.selection_reason)
            render_html(
                f'<div class="ap-timeline-meta">'
                f'{pill}'
                f'<span class="ap-meta-text">Duration: <code>{duration_str}</code> · Timestamp: <code>{ts}</code></span>'
                f'</div>'
            )
            st.caption(f"Action summary: {reason}")
            c_in, c_out = st.columns([1, 1.35])
            with c_in:
                st.markdown("**Input**")
                formatted_in = (
                    json.dumps(ev.tool_input, indent=2)
                    if isinstance(ev.tool_input, dict)
                    else str(ev.tool_input)
                )
                st.code(formatted_in, language="json")
            with c_out:
                st.markdown("**Output Summary**")
                preview = ev.tool_output
                if len(preview) > 1200:
                    preview = preview[:1200] + "\n... (truncated for display)"
                st.code(preview, language="text")
            if ev.error_message:
                st.error(ev.error_message)


def style_plotly_figure(fig: go.Figure, height: int = 300) -> go.Figure:
    """Apply consistent dark charcoal/violet/cyan styling to Plotly figures."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(16,20,33,0.55)",
        font=dict(family="Inter, sans-serif", color="#F4F5FA", size=12),
        height=height,
        margin=dict(l=18, r=18, t=24, b=18),
        xaxis=dict(gridcolor="rgba(148,163,184,0.10)", zeroline=False, tickfont=dict(color="#CBD5E1", size=11)),
        yaxis=dict(gridcolor="rgba(148,163,184,0.10)", zeroline=False, tickfont=dict(color="#CBD5E1", size=11)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#CBD5E1", size=11)),
    )
    return fig

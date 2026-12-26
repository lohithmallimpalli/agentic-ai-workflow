"""Design system tokens and restrained SaaS CSS theme for AgentPilot AI 2.0."""

from __future__ import annotations

import streamlit as st

COLORS = {
    "bg": "#090B12",
    "surface": "#101421",
    "card": "#151B2B",
    "card_hover": "#1A2236",
    "border": "rgba(148, 163, 184, 0.14)",
    "border_strong": "rgba(139, 92, 246, 0.34)",
    "violet": "#8B5CF6",
    "violet_dark": "#6D28D9",
    "cyan": "#22D3EE",
    "text": "#F4F5FA",
    "muted": "#9299AB",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
}

THEME_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --ap-bg: #090B12;
        --ap-surface: #101421;
        --ap-card: #151B2B;
        --ap-border: rgba(148, 163, 184, 0.14);
        --ap-violet: #8B5CF6;
        --ap-cyan: #22D3EE;
        --ap-text: #F4F5FA;
        --ap-muted: #9299AB;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        color: var(--ap-text);
    }

    .stApp {
        background-color: var(--ap-bg);
        background-image:
            radial-gradient(640px circle at 12% 0%, rgba(139, 92, 246, 0.10), transparent 60%),
            radial-gradient(520px circle at 92% 4%, rgba(34, 211, 238, 0.06), transparent 55%);
    }

    /* Tighten main content padding & hide distracting Streamlit footer/decoration */
    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px !important;
    }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    div[data-testid="stDecoration"] { display: none; }
    header[data-testid="stHeader"] {
        background: rgba(9, 11, 18, 0.72);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.06);
    }

    /* Sidebar shell */
    section[data-testid="stSidebar"] {
        background-color: var(--ap-surface) !important;
        border-right: 1px solid var(--ap-border);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.25rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 0.25rem;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: transparent;
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        margin: 0 !important;
        transition: background 0.14s ease, border-color 0.14s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(139, 92, 246, 0.08);
        border-color: rgba(139, 92, 246, 0.20);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: rgba(139, 92, 246, 0.14);
        border-color: rgba(139, 92, 246, 0.36);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label p {
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        color: var(--ap-text) !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"] {
        display: none;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] div[data-testid="stWidgetLabel"] {
        display: none;
    }

    /* Hide native radio circle indicator for clean Linear-style nav */
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
        display: none;
    }

    /* Top app header bar */
    .ap-topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.85rem 1.2rem;
        margin-bottom: 1.2rem;
        background: rgba(21, 27, 43, 0.72);
        border: 1px solid var(--ap-border);
        border-radius: 12px;
        backdrop-filter: blur(8px);
    }
    .ap-breadcrumb {
        font-size: 0.75rem;
        color: var(--ap-muted);
        letter-spacing: 0.02em;
        margin-bottom: 0.15rem;
    }
    .ap-page-title {
        font-size: 1.28rem;
        font-weight: 600;
        color: var(--ap-text);
        letter-spacing: -0.02em;
        margin: 0;
        line-height: 1.2;
    }
    .ap-topbar-right {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        flex-wrap: wrap;
    }

    /* Sidebar brand & footer status card */
    .ap-brand {
        display: flex;
        align-items: center;
        gap: 0.72rem;
        padding: 0.35rem 0.25rem 1rem 0.25rem;
        border-bottom: 1px solid var(--ap-border);
        margin-bottom: 1rem;
    }
    .ap-brand-icon {
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .ap-logo-svg {
        display: block;
    }
    .ap-brand-text {
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-width: 0;
    }
    .ap-brand-name {
        font-size: 1.02rem;
        font-weight: 700;
        color: var(--ap-text);
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .ap-brand-tag {
        font-size: 0.7rem;
        color: var(--ap-muted);
        margin-top: 0.16rem;
        line-height: 1.2;
    }
    .ap-nav-section {
        font-size: 0.67rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: #717A8F;
        padding: 0.2rem 0.55rem 0.4rem 0.55rem;
    }
    .ap-sidebar-status {
        background: var(--ap-card);
        border: 1px solid var(--ap-border);
        border-radius: 11px;
        padding: 0.85rem 0.95rem;
        margin-top: 1.25rem;
        font-size: 0.77rem;
    }
    .ap-sidebar-status-title {
        font-size: 0.66rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #717A8F;
        margin-bottom: 0.45rem;
        padding-bottom: 0.35rem;
        border-bottom: 1px solid rgba(148, 163, 184, 0.10);
    }
    .ap-status-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.32rem 0;
        color: var(--ap-muted);
        gap: 0.5rem;
    }
    .ap-status-row strong {
        color: var(--ap-text);
        font-weight: 500;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.71rem;
        text-align: right;
    }

    /* Metric & panel cards */
    .ap-card {
        background: var(--ap-card);
        border: 1px solid var(--ap-border);
        border-radius: 12px;
        padding: 1.05rem 1.2rem;
        transition: border-color 0.15s ease;
    }
    .ap-metric-card {
        min-height: 112px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .ap-card:hover {
        border-color: rgba(139, 92, 246, 0.28);
    }
    .ap-card-violet { border-top: 2px solid #8B5CF6; }
    .ap-card-cyan { border-top: 2px solid #22D3EE; }
    .ap-card-green { border-top: 2px solid #10B981; }
    .ap-card-amber { border-top: 2px solid #F59E0B; }
    .ap-card-neutral { border-top: 2px solid rgba(148, 163, 184, 0.35); }
    .ap-timeline-meta {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        flex-wrap: wrap;
        margin-bottom: 0.45rem;
    }
    .ap-meta-text {
        color: var(--ap-muted);
        font-size: 0.77rem;
    }
    .ap-source-body {
        min-width: 0;
        flex: 1;
    }
    .ap-eval-line {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        flex-wrap: wrap;
        padding: 0.65rem 0.85rem;
        background: var(--ap-card);
        border: 1px solid var(--ap-border);
        border-radius: 10px;
        margin-bottom: 0.5rem;
        font-size: 0.82rem;
        color: var(--ap-text);
    }
    .ap-health-card {
        margin-bottom: 0.65rem;
    }

    .ap-metric-label {
        font-size: 0.73rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--ap-muted);
        margin-bottom: 0.35rem;
    }
    .ap-metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ap-text);
        line-height: 1.1;
    }
    .ap-metric-sub {
        font-size: 0.76rem;
        color: var(--ap-muted);
        margin-top: 0.38rem;
    }

    /* Section subheaders */
    .ap-section-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 0.9rem 0 0.55rem 0;
    }
    .ap-section-title {
        font-size: 0.96rem;
        font-weight: 600;
        color: var(--ap-text);
        letter-spacing: -0.01em;
    }
    .ap-section-meta {
        font-size: 0.75rem;
        color: var(--ap-muted);
    }

    /* Status pills */
    .ap-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        white-space: nowrap;
    }
    .ap-pill-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        display: inline-block;
    }
    .ap-pill-success {
        background: rgba(16, 185, 129, 0.14);
        color: #6EE7B7;
        border: 1px solid rgba(16, 185, 129, 0.32);
    }
    .ap-pill-success .ap-pill-dot { background: #10B981; }
    .ap-pill-failed {
        background: rgba(239, 68, 68, 0.14);
        color: #FCA5A5;
        border: 1px solid rgba(239, 68, 68, 0.32);
    }
    .ap-pill-failed .ap-pill-dot { background: #EF4444; }
    .ap-pill-running {
        background: rgba(34, 211, 238, 0.13);
        color: #67E8F9;
        border: 1px solid rgba(34, 211, 238, 0.34);
    }
    .ap-pill-running .ap-pill-dot { background: #22D3EE; }
    .ap-pill-warning {
        background: rgba(245, 158, 11, 0.14);
        color: #FCD34D;
        border: 1px solid rgba(245, 158, 11, 0.34);
    }
    .ap-pill-warning .ap-pill-dot { background: #F59E0B; }
    .ap-pill-mock {
        background: rgba(139, 92, 246, 0.15);
        color: #C4B5FD;
        border: 1px solid rgba(139, 92, 246, 0.36);
    }
    .ap-pill-mock .ap-pill-dot { background: #8B5CF6; }
    .ap-pill-skipped {
        background: rgba(148, 163, 184, 0.14);
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.25);
    }
    .ap-pill-skipped .ap-pill-dot { background: #94A3B8; }

    /* Source reference card */
    .ap-source-card {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 0.75rem;
        padding: 0.65rem 0.85rem;
        background: #101421;
        border: 1px solid var(--ap-border);
        border-radius: 9px;
        margin-bottom: 0.45rem;
    }
    .ap-source-card a {
        color: #67E8F9;
        text-decoration: none;
        font-size: 0.84rem;
        font-weight: 500;
    }
    .ap-source-card a:hover {
        text-decoration: underline;
    }
    .ap-source-url {
        font-size: 0.72rem;
        color: var(--ap-muted);
        font-family: 'JetBrains Mono', monospace;
        margin-top: 0.12rem;
        word-break: break-all;
    }

    /* Final answer panel */
    .ap-response-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 0.6rem;
        margin-bottom: 0.6rem;
        border-bottom: 1px solid var(--ap-border);
    }

    /* Pipeline step pill */
    .ap-pipe {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.4rem;
        margin: 0.6rem 0 1rem 0;
    }
    .ap-pipe-node {
        background: #151B2B;
        border: 1px solid var(--ap-border);
        border-radius: 8px;
        padding: 0.35rem 0.65rem;
        font-size: 0.75rem;
        color: var(--ap-text);
        font-weight: 500;
    }
    .ap-pipe-arrow {
        color: #8B5CF6;
        font-size: 0.8rem;
        font-weight: 700;
    }

    /* Editor-like text areas & inputs */
    div[data-testid="stTextArea"] textarea {
        background: #101421 !important;
        border: 1px solid rgba(148, 163, 184, 0.20) !important;
        border-radius: 10px !important;
        color: #F4F5FA !important;
        font-size: 0.92rem !important;
        line-height: 1.5 !important;
    }
    div[data-testid="stTextArea"] textarea:focus {
        border-color: #8B5CF6 !important;
        box-shadow: 0 0 0 1px rgba(139, 92, 246, 0.45) !important;
    }
    div[data-testid="stTextInput"] input {
        background: #101421 !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        border-radius: 8px !important;
        color: #F4F5FA !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        background: #151B2B !important;
        color: #F4F5FA !important;
        transition: all 0.14s ease !important;
    }
    .stButton > button:hover {
        border-color: rgba(139, 92, 246, 0.45) !important;
        background: #1A2236 !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #8B5CF6 0%, #6D28D9 100%) !important;
        border: 1px solid rgba(167, 139, 250, 0.45) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #9D74F8 0%, #7C3AED 100%) !important;
        border-color: #C4B5FD !important;
    }

    /* Expanders & code blocks */
    div[data-testid="stExpander"] {
        background: #101421;
        border: 1px solid var(--ap-border);
        border-radius: 10px;
    }
    code, pre {
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace !important;
    }

    /* Dataframes */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--ap-border);
        border-radius: 10px;
        overflow: hidden;
    }
</style>
"""


def inject_theme() -> None:
    """Inject the AgentPilot AI 2.0 dark SaaS CSS theme."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)

"""Page renderers for all 6 sections of AgentPilot AI 2.0."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from agent import run_agent
from config.settings import Settings
from core.llm import verify_gemini_connectivity
from core.prompts import get_customization_metadata
from core.schemas import EvalMode, ExecutionStatus
from evaluation.evaluator import load_evaluation_dataset, load_evaluation_history, run_evaluation
from tools.calculator import CalculatorInput, calculate_expression
from tools.web_search import WebSearchInput, run_web_search
from tracing.trace_reader import get_trace_metrics, group_executions, read_trace_events
from ui.components import (
    render_execution_timeline,
    render_html,
    render_metric_card,
    render_section_header,
    render_source_cards,
    status_pill_html,
    style_plotly_figure,
)


def _recompute_eval_counts(run: Any) -> tuple[int, int, int, float]:
    """Recompute total, passed, failed, and pass rate directly from individual test results."""
    results = getattr(run, "results", []) or []
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    rate = round((passed / total) * 100.0, 2) if total > 0 else 0.0
    return total, passed, failed, rate


# ---------------------------------------------------------------------------
# 1. Dashboard
# ---------------------------------------------------------------------------
def render_dashboard(settings: Settings, gemini_ready: bool, gemini_msg: str) -> None:
    metrics = get_trace_metrics(settings.trace_log_path)
    history = load_evaluation_history(settings.evaluation_results_dir)
    latest_real = next((h for h in history if h.mode == EvalMode.INTEGRATION), None)
    latest_mock = next((h for h in history if h.mode == EvalMode.MOCK), None)

    partial_n = metrics.get("partial_only_executions", metrics["partial_executions"])
    max_iter_n = metrics.get("max_iterations_executions", 0)
    mode_counts = metrics.get("mode_breakdown", {})
    mode_summary = " · ".join(f"{k.upper()} {v}" for k, v in sorted(mode_counts.items())) or "No records"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card(
            "Total Executions",
            str(metrics["total_executions"]),
            f"{partial_n} partial · {max_iter_n} max-iter · {metrics['failed_executions']} failed",
            accent="violet",
        )
    with c2:
        render_metric_card(
            "Successful Executions",
            str(metrics["successful_executions"]),
            mode_summary,
            accent="green",
        )
    with c3:
        render_metric_card(
            "Total Tool Calls",
            str(metrics["total_tool_calls"]),
            f"{metrics['successful_tool_calls']} succeeded · {metrics['failed_tool_calls']} failed",
            accent="cyan",
        )
    with c4:
        if latest_real is not None:
            rt, rp, rf, rrate = _recompute_eval_counts(latest_real)
            render_metric_card(
                "Latest Real Eval Pass Rate",
                f"{rrate:.2f}%",
                f"LIVE · {rp}/{rt} passed ({rf} failed)",
                accent="amber" if rf > 0 else "green",
            )
        else:
            render_metric_card(
                "Latest Real Eval Pass Rate",
                "N/A",
                "No live integration eval run yet",
                accent="neutral",
            )

    left, right = st.columns([1.4, 1.0])
    with left:
        render_section_header("Recent Executions", f"Showing latest from {metrics['total_executions']} total trace records")
        recent = metrics["recent_executions"]
        if not recent:
            st.info("No executions recorded yet. Run a task in **AI Workspace**.")
        else:
            df_recent = pd.DataFrame(
                [
                    {
                        "ID": ex["execution_id"],
                        "Mode": ex["mode"].upper(),
                        "Status": ex["final_status"].upper(),
                        "Tools": ", ".join(ex["tools_used"]) or "none",
                        "Calls": ex["total_tool_calls"],
                        "Duration (ms)": f"{ex['duration_ms']:.0f}" if ex.get("duration_ms") is not None else "—",
                        "Task": (ex["user_task"][:48] + "…") if len(ex["user_task"]) > 48 else ex["user_task"],
                    }
                    for ex in recent[:8]
                ]
            )
            st.dataframe(df_recent, hide_index=True, width="stretch", height=300)

    with right:
        render_section_header("Tool Usage Distribution", "Actual recorded invocations")
        breakdown = metrics["tools_breakdown"]
        if not breakdown:
            st.info("Tool metrics will appear after agent executions are logged.")
        else:
            df_tools = pd.DataFrame(
                [{"Tool": name, "Calls": count} for name, count in breakdown.items()]
            ).sort_values("Calls", ascending=False)
            max_calls = int(df_tools["Calls"].max()) if not df_tools.empty else 1
            fig = px.bar(
                df_tools,
                x="Tool",
                y="Calls",
                color="Tool",
                color_discrete_sequence=["#8B5CF6", "#22D3EE", "#10B981"],
                text="Calls",
            )
            fig.update_traces(textposition="outside", marker_line_width=0, cliponaxis=False)
            fig.update_layout(showlegend=False, yaxis_range=[0, max(5, max_calls * 1.24)])
            style_plotly_figure(fig, height=300)
            st.plotly_chart(fig, width="stretch")

    eval_col, health_col = st.columns([1.4, 1.0])
    with eval_col:
        render_section_header("Recent Evaluation Summary", "Strict mock vs live separation")
        if not latest_real and not latest_mock:
            st.info("No saved evaluation runs yet. Visit **Evaluation Lab** to execute the 12-case suite.")
        else:
            if latest_real:
                rt, rp, rf, rrate = _recompute_eval_counts(latest_real)
                render_html(
                    f'<div class="ap-eval-line">'
                    f'{status_pill_html("live", "LIVE INTEGRATION")}'
                    f'<span>Run <code>{latest_real.run_id}</code> · '
                    f'<strong>{rp}/{rt}</strong> passed ({rf} failed) · '
                    f'<strong>{rrate:.2f}%</strong> · <code>{latest_real.model_name}</code></span>'
                    f'</div>'
                )
            else:
                render_html(
                    f'<div class="ap-eval-line">'
                    f'{status_pill_html("skipped", "NO LIVE EVAL")}'
                    f'<span>Run Live Integration Evaluation in <strong>Evaluation Lab</strong> to measure real Gemini performance.</span>'
                    f'</div>'
                )
            if latest_mock:
                mt, mp, mf, mrate = _recompute_eval_counts(latest_mock)
                render_html(
                    f'<div class="ap-eval-line">'
                    f'{status_pill_html("mock", "MOCK ONLY")}'
                    f'<span>Run <code>{latest_mock.run_id}</code> · '
                    f'<strong>{mp}/{mt}</strong> passed ({mf} failed) · '
                    f'<strong>{mrate:.2f}%</strong> · offline deterministic fixtures</span>'
                    f'</div>'
                )

    with health_col:
        render_section_header("System Health", "Explicit connectivity check")
        g_pill = status_pill_html("ready", "CONFIGURED") if gemini_ready else status_pill_html("missing", "MISSING")
        s_pill = status_pill_html("available", settings.search_provider.upper())
        render_html(
            f'<div class="ap-card ap-health-card">'
            f'<div class="ap-status-row"><span>Gemini API Key</span>{g_pill}</div>'
            f'<div class="ap-status-row"><span>Active Model</span><strong>{settings.gemini_model}</strong></div>'
            f'<div class="ap-status-row"><span>Search Provider</span>{s_pill}</div>'
            f'<div class="ap-status-row"><span>Max Iterations</span><strong>{settings.agent_max_iterations}</strong></div>'
            f'</div>'
        )
        if st.button("Verify Live Gemini Connection", key="dash_ping_gemini", width="stretch"):
            with st.spinner(f"Pinging {settings.gemini_model}..."):
                ok, msg = verify_gemini_connectivity(settings)
            if ok:
                st.success(msg)
            else:
                st.error(msg)


# ---------------------------------------------------------------------------
# 2. AI Workspace
# ---------------------------------------------------------------------------
def render_ai_workspace(settings: Settings, gemini_ready: bool) -> None:
    render_html(
        '<div class="ap-pipe">'
        '<span class="ap-pipe-node">Task Analysis</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Tool Selection</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Tool Execution</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Result Analysis</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Final Report</span>'
        '</div>'
    )

    if not gemini_ready:
        st.warning(
            "**Gemini API key not configured.** Add `GEMINI_API_KEY` and "
            "`GEMINI_MODEL=gemini-3.5-flash-lite` to `.env` to run the live autonomous agent. "
            "AgentPilot AI never silently substitutes a mock LLM when live mode fails."
        )

    render_section_header("Research & Analysis Prompt", f"Mode: LIVE · Model: {settings.gemini_model}")
    suggestions = [
        "Research the populations of India and China, calculate the difference, and provide a structured comparison.",
        "Look up the heights of Mount Everest and K2 in meters, calculate how much taller Everest is and the percentage difference.",
        "Calculate the percentage increase from 240 million to 300 million and the average of 120, 145, 135, and 160.",
    ]
    chip_cols = st.columns(3)
    for idx, (col, text) in enumerate(zip(chip_cols, suggestions)):
        short_label = [
            "India vs China Population Diff",
            "Everest vs K2 Height Analysis",
            "Revenue % & Latency Average",
        ][idx]
        with col:
            if st.button(short_label, key=f"ws_chip_{idx}", width="stretch"):
                st.session_state["workspace_prompt"] = text

    task_input = st.text_area(
        "Task prompt",
        key="workspace_prompt",
        height=105,
        label_visibility="collapsed",
        placeholder="Describe your research and calculation task (e.g., Research the populations of India and China, calculate the difference, and summarize the comparison.)",
    )

    act_col, meta_col = st.columns([1.15, 3.2])
    with act_col:
        execute_clicked = st.button(
            "Execute Agent",
            type="primary",
            width="stretch",
            disabled=not gemini_ready,
        )
    with meta_col:
        st.markdown(
            f"<div style='padding-top:0.45rem;font-size:0.78rem;color:#9299AB;'>"
            f"{status_pill_html('live', 'LIVE')} &nbsp; Max {settings.agent_max_iterations} iterations · "
            f"Traces written to <code>{settings.trace_log_path.name}</code></div>",
            unsafe_allow_html=True,
        )

    if execute_clicked:
        if not task_input or not task_input.strip():
            st.error("Please enter a research or calculation task first.")
        else:
            progress_box = st.status("Executing AgentPilot AI pipeline…", expanded=True)

            def _on_progress(event: dict[str, Any]) -> None:
                label = str(event.get("label") or event.get("phase") or "Working…")
                phase = event.get("phase")
                if phase == "tool_end" and event.get("status") == "error":
                    progress_box.write(f"FAILED — {label}")
                elif phase == "tool_end":
                    progress_box.write(f"DONE — {label}")
                else:
                    progress_box.write(f"• {label}")

            result = run_agent(
                task_input.strip(),
                settings=settings,
                log_traces=True,
                on_event=_on_progress,
            )
            final_state = "complete" if result.status != ExecutionStatus.ERROR else "error"
            progress_box.update(
                label=f"Execution {result.status.value.upper()} in {result.duration_ms:.0f} ms ({len(result.tool_calls)} tool calls)",
                state=final_state,
                expanded=False,
            )
            st.session_state["workspace_result"] = result

    result = st.session_state.get("workspace_result")
    if result is not None:
        st.markdown("---")
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            accent = "green" if result.status == ExecutionStatus.SUCCESS else ("violet" if result.status == ExecutionStatus.PARTIAL else "neutral")
            render_metric_card("Status", result.status.value.upper(), result.execution_id, accent=accent)
        with m2:
            render_metric_card("Tool Calls", str(len(result.tool_calls)), ", ".join(result.tools_used) or "None", accent="cyan")
        with m3:
            render_metric_card("Iterations", f"{result.iterations}/{settings.agent_max_iterations}", "Loop guard active", accent="violet")
        with m4:
            render_metric_card("Duration", f"{result.duration_ms:.0f} ms", f"Mode: {result.mode.upper()}", accent="neutral")

        resp_col, src_col = st.columns([1.6, 1.0])
        with resp_col:
            render_section_header("Final Response", f"Model: {result.model_name or settings.gemini_model}")
            if result.status == ExecutionStatus.ERROR:
                st.error(result.final_answer)
            else:
                with st.container(border=True):
                    st.markdown(result.final_answer)
        with src_col:
            render_section_header("Sources", f"{len(result.sources)} unique URL(s)")
            render_source_cards(result.sources)

        render_execution_timeline(
            result.tool_calls,
            iterations=result.iterations,
            max_iterations=settings.agent_max_iterations,
        )


# ---------------------------------------------------------------------------
# 3. Tool Library
# ---------------------------------------------------------------------------
def render_tool_library(settings: Settings) -> None:
    metrics = get_trace_metrics(settings.trace_log_path)
    counts = metrics["tools_breakdown"]

    c1, c2 = st.columns(2)
    with c1:
        ws_calls = counts.get("web_search", 0)
        ws_status = "available"
        render_html(
            f'<div class="ap-card ap-card-cyan">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">'
            f'<span style="font-size:1.02rem;font-weight:600;color:#F4F5FA;">Web Search (<code>web_search</code>)</span>'
            f'{status_pill_html(ws_status, "AVAILABLE")}'
            f'</div>'
            f'<p style="font-size:0.85rem;color:#9299AB;margin-bottom:0.65rem;">'
            f'Searches the internet via <strong>{settings.search_provider.upper()}</strong> for current facts, statistics, '
            f'and source URLs. Handles empty queries, timeouts, rate limits, and network failures safely.</p>'
            f'<div class="ap-status-row"><span>Recorded Invocations</span><strong>{ws_calls}</strong></div>'
            f'<div class="ap-status-row"><span>Max Results Default</span><strong>{settings.search_max_results}</strong></div>'
            f'</div>'
        )
        with st.expander("Input Schema & Example"):
            st.code(json.dumps(WebSearchInput.model_json_schema(), indent=2), language="json")
            st.code('web_search(query="India population UN estimate", max_results=3)', language="python")

        render_section_header("Interactive Search Test", "Calls real configured provider")
        ws_q = st.text_input("Query", value="Python programming language founding year", key="tl_ws_q")
        ws_n = st.slider("Max results", 1, 10, 3, key="tl_ws_n")
        if st.button("Run Web Search", key="tl_ws_btn"):
            with st.spinner("Searching…"):
                resp = run_web_search(ws_q, max_results=ws_n, settings=settings)
            if resp.ok:
                st.code(resp.to_agent_text(), language="text")
            else:
                st.error(resp.error or "Search failed.")

    with c2:
        calc_calls = counts.get("calculator", 0)
        render_html(
            f'<div class="ap-card ap-card-violet">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">'
            f'<span style="font-size:1.02rem;font-weight:600;color:#F4F5FA;">Safe AST Calculator (<code>calculator</code>)</span>'
            f'{status_pill_html("available", "AVAILABLE")}'
            f'</div>'
            f'<p style="font-size:0.85rem;color:#9299AB;margin-bottom:0.65rem;">'
            f'Parses and evaluates mathematical expressions with Python&#39;s <code>ast</code> module (never unrestricted <code>eval()</code>). '
            f'Supports arithmetic, percentages, percentage change, averages, medians, roots, and logs.</p>'
            f'<div class="ap-status-row"><span>Recorded Invocations</span><strong>{calc_calls}</strong></div>'
            f'<div class="ap-status-row"><span>Division-by-Zero Guard</span><strong>ENABLED</strong></div>'
            f'</div>'
        )
        with st.expander("Input Schema & Example"):
            st.code(json.dumps(CalculatorInput.model_json_schema(), indent=2), language="json")
            st.code('calculator(expression="percentage_change(240, 300)")', language="python")

        render_section_header("Interactive Calculator Test", "Runs offline safely")
        calc_expr = st.text_input("Expression", value="1428627663 - 1425671352", key="tl_calc_expr")
        if st.button("Run Calculator", key="tl_calc_btn", type="primary"):
            calc_resp = calculate_expression(calc_expr)
            if calc_resp.ok:
                st.success(f"`{calc_resp.expression}` = **{calc_resp.formatted_result}**")
            else:
                st.error(calc_resp.error or "Invalid expression.")
        st.caption("Try: `percentage_change(240, 300)` · `average(120, 145, 135, 160)` · `450 / 0`")


# ---------------------------------------------------------------------------
# 4. Execution Traces
# ---------------------------------------------------------------------------
def render_execution_traces(settings: Settings) -> None:
    events = read_trace_events(settings.trace_log_path)
    all_execs = group_executions(events)

    f1, f2, f3 = st.columns([1, 1, 2])
    with f1:
        mode_filter = st.selectbox("Mode", ["All", "live", "mock", "integration"])
    with f2:
        status_filter = st.selectbox("Status", ["All", "success", "partial", "error", "max_iterations"])
    with f3:
        search_filter = st.text_input("Filter by task or ID", placeholder="e.g. India, exec-...")

    filtered = []
    for ex in all_execs:
        if mode_filter != "All" and ex["mode"] != mode_filter:
            continue
        if status_filter != "All" and ex["final_status"] != status_filter:
            continue
        if search_filter.strip():
            needle = search_filter.strip().lower()
            if needle not in ex["user_task"].lower() and needle not in ex["execution_id"].lower():
                continue
        filtered.append(ex)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Executions", str(len(filtered)), settings.trace_log_path.name, accent="violet")
    with m2:
        render_metric_card("Tool Calls", str(sum(x["total_tool_calls"] for x in filtered)), "Actual tool events", accent="cyan")
    with m3:
        render_metric_card("Successful Calls", str(sum(x["successful_tool_calls"] for x in filtered)), "Status: SUCCESS", accent="green")
    with m4:
        render_metric_card("Failed Calls", str(sum(x["failed_tool_calls"] for x in filtered)), "Status: FAILED", accent="neutral")

    render_section_header("Recorded Executions", "Read directly from logs/agent_traces.jsonl")
    if not filtered:
        st.info("No matching trace entries found.")
        return

    df_exec = pd.DataFrame(
        [
            {
                "Execution ID": ex["execution_id"],
                "Timestamp (UTC)": ex["timestamp"][:19].replace("T", " "),
                "Mode": ex["mode"].upper(),
                "Status": ex["final_status"].upper(),
                "Calls": ex["total_tool_calls"],
                "Duration (ms)": ex["duration_ms"] if ex["duration_ms"] is not None else "—",
                "Task": (ex["user_task"][:60] + "…") if len(ex["user_task"]) > 60 else ex["user_task"],
            }
            for ex in filtered
        ]
    )
    st.dataframe(df_exec, hide_index=True, width="stretch", height=240)

    selected_id = st.selectbox(
        "Inspect Execution Trace",
        options=[ex["execution_id"] for ex in filtered],
        format_func=lambda eid: next(
            f"{e['execution_id']} | {e['mode'].upper()} | {e['final_status'].upper()} | {e['user_task'][:56]}"
            for e in filtered
            if e["execution_id"] == eid
        ),
    )
    chosen = next(ex for ex in filtered if ex["execution_id"] == selected_id)
    st.markdown(
        f"{status_pill_html(chosen['final_status'], chosen['final_status'].upper())} &nbsp; "
        f"{status_pill_html(chosen['mode'], chosen['mode'].upper())} &nbsp; "
        f"<span style='color:#9299AB;font-size:0.8rem;'>ID: <code>{chosen['execution_id']}</code> · "
        f"Duration: <code>{chosen['duration_ms']} ms</code></span>",
        unsafe_allow_html=True,
    )
    st.markdown(f"**Task:** {chosen['user_task']}")
    if chosen.get("error_message"):
        st.error(chosen["error_message"])

    tool_evs = [ev for ev in chosen["events"] if ev["tool_name"] != "__execution__"]
    if not tool_evs:
        st.info("No tool invocations were recorded for this execution.")
    else:
        for ev in tool_evs:
            dur = f"{ev['duration_ms']:.0f} ms" if ev.get("duration_ms") is not None else "—"
            with st.expander(f"Step {ev['step_number']} · {ev['tool_name']} · {ev['status'].upper()} · {dur}", expanded=True):
                st.caption(ev["selection_reason"])
                c_in, c_out = st.columns([1, 1.35])
                with c_in:
                    st.code(
                        json.dumps(ev["tool_input"], indent=2)
                        if isinstance(ev["tool_input"], dict)
                        else str(ev["tool_input"]),
                        language="json",
                    )
                with c_out:
                    st.code(ev["tool_output"], language="text")


# ---------------------------------------------------------------------------
# 5. Evaluation Lab
# ---------------------------------------------------------------------------
def render_evaluation_lab(settings: Settings, gemini_ready: bool) -> None:
    dataset = load_evaluation_dataset(settings.evaluation_dataset_path)
    st.caption(f"Benchmark suite: **{len(dataset)} test cases** loaded from `{settings.evaluation_dataset_path.name}`.")

    tab_mock, tab_live = st.tabs(["MOCK EVALUATION (Offline Deterministic)", "LIVE INTEGRATION EVALUATION (Real Gemini)"])
    history = load_evaluation_history(settings.evaluation_results_dir)

    with tab_mock:
        st.info(
            "Uses deterministic scripted tool calls and search fixtures against the **real LangGraph loop**, "
            "**real AST calculator**, and **real JSONL tracer**. Results are **never** combined with live evaluations."
        )
        if st.button("Run Mock Evaluation (12 Cases)", type="primary", key="run_mock_eval"):
            with st.spinner("Running offline deterministic benchmark…"):
                summary = run_evaluation(mode=EvalMode.MOCK, settings=settings, save_results=True, log_traces=True)
            st.success(f"Mock evaluation complete: {summary.passed_tests}/{summary.total_tests} ({summary.pass_rate:.2f}%)")
            history = load_evaluation_history(settings.evaluation_results_dir)
        _render_eval_results_block([h for h in history if h.mode == EvalMode.MOCK], "mock")

    with tab_live:
        st.info(
            f"Executes all {len(dataset)} cases against the **live Gemini model (`{settings.gemini_model}`)** "
            "and **real web search + calculator tools**. (`EVAL-11` injects a simulated search outage to test resilience.)"
        )
        if not gemini_ready:
            st.warning("Configure `GEMINI_API_KEY` in `.env` before running Live Integration Evaluation.")
        if st.button(
            "Run Live Integration Evaluation",
            type="primary",
            disabled=not gemini_ready,
            key="run_live_eval",
        ):
            with st.spinner(f"Executing live benchmark with {settings.gemini_model} (this may take 1–2 minutes)…"):
                try:
                    summary = run_evaluation(
                        mode=EvalMode.INTEGRATION,
                        settings=settings,
                        save_results=True,
                        log_traces=True,
                    )
                    st.success(f"Live evaluation complete: {summary.passed_tests}/{summary.total_tests} ({summary.pass_rate:.2f}%)")
                    history = load_evaluation_history(settings.evaluation_results_dir)
                except Exception as exc:
                    st.error(str(exc))
        _render_eval_results_block([h for h in history if h.mode == EvalMode.INTEGRATION], "integration")


def _render_eval_results_block(runs: list[Any], key_prefix: str) -> None:
    if not runs:
        label = "live integration" if key_prefix == "integration" else "mock"
        st.caption(f"No {label} evaluation runs saved yet.")
        return

    selected_idx = st.selectbox(
        "Evaluation History",
        options=list(range(len(runs))),
        key=f"eval_hist_{key_prefix}",
        format_func=lambda i: (
            f"{runs[i].run_id}  |  {_recompute_eval_counts(runs[i])[1]}/{_recompute_eval_counts(runs[i])[0]} "
            f"({_recompute_eval_counts(runs[i])[3]:.2f}%)  |  {runs[i].model_name}"
        ),
    )
    current = runs[selected_idx]
    total_n, passed_n, failed_n, pass_rate = _recompute_eval_counts(current)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_metric_card("Total Tests", str(total_n), "Benchmark suite", accent="neutral")
    with k2:
        render_metric_card("Passed", str(passed_n), "Assertions satisfied", accent="green")
    with k3:
        render_metric_card("Failed", str(failed_n), "See analysis below", accent="amber" if failed_n > 0 else "neutral")
    with k4:
        accent = "cyan" if current.mode == EvalMode.INTEGRATION else "violet"
        render_metric_card("Pass Rate", f"{pass_rate:.2f}%", f"{current.mode.value.upper()} · {passed_n}/{total_n}", accent=accent)

    c_bar, c_pie = st.columns([1.45, 1.0])
    with c_bar:
        render_section_header("Pass Rate by Category", f"Run {current.run_id}")
        cat_rows = [
            {"Category": cat.replace("_", " ").title(), "Pass Rate (%)": stats["pass_rate"]}
            for cat, stats in current.category_breakdown.items()
        ]
        fig_bar = px.bar(
            pd.DataFrame(cat_rows),
            x="Pass Rate (%)",
            y="Category",
            orientation="h",
            range_x=[0, 114],
            color="Pass Rate (%)",
            color_continuous_scale=["#EF4444", "#F59E0B", "#8B5CF6", "#10B981"],
            text="Pass Rate (%)",
        )
        fig_bar.update_traces(texttemplate="%{text:.0f}%", textposition="outside", marker_line_width=0)
        fig_bar.update_layout(coloraxis_showscale=False)
        style_plotly_figure(fig_bar, height=360)
        st.plotly_chart(fig_bar, width="stretch")

    with c_pie:
        render_section_header("Overall Outcome", f"{passed_n} passed · {failed_n} failed")
        fig_donut = go.Figure(
            data=[
                go.Pie(
                    labels=["Passed", "Failed"],
                    values=[passed_n, failed_n],
                    hole=0.66,
                    marker=dict(colors=["#10B981", "#EF4444"]),
                    textinfo="label+value",
                    textfont=dict(color="#F4F5FA", size=12),
                )
            ]
        )
        style_plotly_figure(fig_donut, height=360)
        st.plotly_chart(fig_donut, width="stretch")

    render_section_header("Individual Test Cases", "Expected vs Actual")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Test ID": r.test_id,
                    "Title": r.title,
                    "Status": "PASS" if r.passed else "FAIL",
                    "Expected Tools": ", ".join(r.expected_tools) or "none",
                    "Actual Tools": ", ".join(r.actual_tools_used) or "none",
                    "Calls": r.tool_call_count,
                    "Duration (ms)": r.duration_ms,
                }
                for r in current.results
            ]
        ),
        hide_index=True,
        width="stretch",
    )

    with st.expander("Inspect Individual Test Outcomes"):
        for r in current.results:
            pill = status_pill_html("pass" if r.passed else "fail", "PASS" if r.passed else "FAIL")
            st.markdown(f"{pill} &nbsp; **{r.test_id} — {r.title}** (`{r.category}`)", unsafe_allow_html=True)
            st.caption(f"Input: {r.user_input}")
            st.markdown(f"- **Expected:** {r.expected_outcome}")
            st.markdown(f"- **Tools:** expected `{r.expected_tools}` · actual `{r.actual_tools_used}` ({r.tool_call_count} call(s))")
            if r.failure_reasons:
                st.error("; ".join(r.failure_reasons))
            st.markdown(r.actual_result)
            st.markdown("---")

    fc, lc = st.columns(2)
    with fc:
        render_section_header("Failure Analysis")
        for pat in current.failure_patterns:
            st.markdown(f"- {pat}")
    with lc:
        render_section_header("Known Limitations")
        for lim in current.known_limitations:
            st.markdown(f"- {lim}")


# ---------------------------------------------------------------------------
# 6. Project Information
# ---------------------------------------------------------------------------
def render_project_info(settings: Settings) -> None:
    meta = get_customization_metadata()
    render_section_header("Autonomous Execution Pipeline", "LangGraph StateGraph")
    render_html(
        '<div class="ap-pipe">'
        '<span class="ap-pipe-node">User Request</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Task Analysis</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Agent Decision</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Tool Selection</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Tool Execution</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Result Analysis</span><span class="ap-pipe-arrow">→</span>'
        '<span class="ap-pipe-node">Final Response</span>'
        '</div>'
    )

    c1, c2 = st.columns(2)
    with c1:
        render_section_header("AI-6 Customization")
        render_html(
            f'<div class="ap-card ap-card-violet">'
            f'<p><strong>Persona:</strong> {meta["persona_name"]}</p>'
            f'<p><strong>Method:</strong> {meta["customization_type"]}</p>'
            f'<p style="color:#9299AB;font-size:0.86rem;">{meta["strategy_summary"]}</p>'
            f'</div>'
        )
        for d in meta["core_directives"]:
            st.markdown(f"- {d}")

    with c2:
        render_section_header("AI-7 Evaluation Methodology")
        render_html(
            '<div class="ap-card ap-card-cyan">'
            '<p><strong>Suite Size:</strong> 12 structured benchmark cases</p>'
            '<p><strong>Formula:</strong> <code>Pass Rate = (Passed / Total) × 100</code></p>'
            '<p style="color:#9299AB;font-size:0.86rem;">'
            'MOCK and LIVE INTEGRATION evaluation runs are strictly separated, never combined, '
            'and persisted as JSON + Markdown reports inside <code>evaluation/results/</code>.'
            '</p>'
            '</div>'
        )

    render_section_header("Technology Stack")
    st.dataframe(
        pd.DataFrame(
            [
                {"Layer": "Runtime", "Technology": "Python 3.12"},
                {"Layer": "Agent Framework", "Technology": "LangChain + LangGraph"},
                {"Layer": "LLM Provider", "Technology": f"Google Gemini ({settings.gemini_model})"},
                {"Layer": "Tools", "Technology": "DuckDuckGo Search / Tavily, Safe AST Calculator"},
                {"Layer": "Validation", "Technology": "Pydantic v2"},
                {"Layer": "Observability", "Technology": "JSONL Tracing (logs/agent_traces.jsonl)"},
                {"Layer": "Frontend", "Technology": "Streamlit + Plotly"},
                {"Layer": "Testing", "Technology": "Pytest"},
            ]
        ),
        hide_index=True,
        width="stretch",
    )

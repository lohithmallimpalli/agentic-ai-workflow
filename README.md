# AgentPilot AI 2.0

> **Autonomous Intelligence. Measurable Results.**

AgentPilot AI is a production-quality autonomous AI research and analysis platform built with **Python 3.12**, **LangChain 1.x**, **LangGraph 1.x**, **Google Gemini (`gemini-3.5-flash-lite`)**, **DDGS / DuckDuckGo Search**, a **safe AST mathematical calculator**, **Pydantic v2**, **JSONL Execution Tracing**, **Pytest**, and a redesigned **dark SaaS Streamlit + Plotly interface**.

Instead of a single-turn chatbot, AgentPilot AI executes a real multi-step tool-calling loop that analyzes tasks, independently selects tools, performs web searches and safe calculations, handles errors gracefully, records observable JSONL execution traces, and evaluates itself via separate **MOCK** and **LIVE INTEGRATION** benchmark suites.

---

## 1. Main Features

- **Gemini 3.5 Integration (`gemini-3.5-flash-lite`)**: Upgraded to `langchain-google-genai>=4.0.0` for full Gemini 3.5 `thought_signature` round-tripping on multi-turn tool calls. Model is configurable via `GEMINI_MODEL`.
- **Autonomous Multi-Step Agent**: LangGraph `StateGraph` supporting parallel and sequential tool calls, unique `execution_id` per run, real-time progress callbacks, per-tool millisecond timing, and a strict 12-iteration loop guard.
- **Two Distinct Working Tools**:
  - `web_search` — Uses `ddgs` (maintained DuckDuckGo package, with legacy fallback) and optional Tavily API, returning source URLs and handling failures cleanly.
  - `calculator` — Safe Python `ast` mathematical evaluator (never unrestricted `eval()`). Supports arithmetic, percentages, percentage change, averages, medians, roots, logs, and rounding with division-by-zero protection.
- **AI-6 Customization (`AgentPilot Research Intelligence`)**: Decomposition-first system persona and prompt strategy (prompt engineering only — no fine-tuning).
- **AI-7 Evaluation Lab**: 12 structured test cases with strictly separated **MOCK** and **LIVE INTEGRATION** modes, dynamic charts, failure pattern analysis, and honest pass-rate reporting.
- **Observability & Tracing**: Redacted observable tool events persisted in `logs/agent_traces.jsonl` and browsable in the Execution Traces page.
- **Premium SaaS UI (`ui/` package)**: Deep charcoal (`#090B12`), electric violet (`#8B5CF6`), and cyan (`#22D3EE`) theme inspired by Linear and Vercel, with 6 focused sections: **Dashboard**, **AI Workspace**, **Tool Library**, **Execution Traces**, **Evaluation Lab**, and **Project Information**.

---

## 2. Agent Architecture

```text
USER REQUEST
     │
     ▼
TASK ANALYSIS (AI-6 Persona: AgentPilot Research Intelligence)
     │
     ▼
AGENT DECISION (Google Gemini · gemini-3.5-flash-lite)
     │
     ▼
TOOL SELECTION (web_search / calculator)
     │
     ▼
TOOL EXECUTION (with duration_ms + secret redaction)
     │
     ▼
RESULT ANALYSIS ──► Additional tool call if needed (max 12 iterations)
     │
     ▼
FINAL STRUCTURED REPORT + SOURCES + JSONL TRACE (logs/agent_traces.jsonl)
```

---

## 3. Gemini 3.5 Compatibility Fix (2.0)

In v1.0, two real API compatibility issues were identified and resolved:
1. **Unavailable model (404)**: `models/gemini-2.5-flash` returned a 404 for new accounts recommending `models/gemini-3.5-flash-lite`. Updated default `GEMINI_MODEL` in `.env`, `.env.example`, and `config/settings.py` to `gemini-3.5-flash-lite`.
2. **Missing `thought_signature` (400)**: `langchain-google-genai 2.1.12` failed on multi-turn Gemini 3.5 tool calls with `Function call is missing a thought_signature`. Upgraded to `langchain-google-genai>=4.0.0`, `langchain>=1.0.0`, and `langgraph>=1.0.0` (verified live with 8-iteration multi-step research + calculator execution).
3. **Improved search snippets**: Added `ddgs>=9.0.0` (the renamed official DuckDuckGo package) as primary backend with legacy `duckduckgo_search` fallback.

All Gemini errors (`404`, `429`, `401/403`, timeouts, network failures) are classified into actionable, secret-redacted messages. The app **never** silently falls back to a mock LLM when live API calls fail.

---

## 4. Tools

| Tool | Backend / Safety | Capabilities |
|---|---|---|
| `web_search` | `ddgs` (default) / optional `tavily-python` | Live internet search, title/snippet/URL extraction, empty-query & timeout handling, secret redaction. |
| `calculator` | Safe Python `ast` parser (zero `eval()`) | `+ - * / // % **`, `abs`, `round`, `min`, `max`, `sum`, `pow`, `sqrt`, `log`, `log10`, `exp`, `floor`, `ceil`, `average`/`avg`/`mean`, `median`, `percentage`, `percentage_change`, `difference`, division-by-zero protection, exponent cap (`±1000`), AST node limit (`120`). |

---

## 5. AI-6 Customization

Implemented in [core/prompts.py](core/prompts.py) under **`AgentPilot Research Intelligence`**.

- **Type:** Customized system persona and prompt strategy *(no fine-tuning)*.
- **Directives:** Decompose complex requests, independently select `web_search` and `calculator`, limit search retries to 2–3 focused queries per subject, never invent figures or URLs, verify sufficiency, handle tool errors transparently, and deliver structured Markdown analyst reports (Executive Summary, Key Findings, Calculations, Sources, Limitations).

---

## 6. AI-7 Evaluation Methodology

Defined in [evaluation/dataset.json](evaluation/dataset.json) (12 cases) and executed via [evaluation/test_runner.py](evaluation/test_runner.py).

$$\text{Pass Rate} = \frac{\text{Passed Tests}}{\text{Total Tests}} \times 100$$

- **MOCK Mode**: Deterministic scripted LLM + search fixtures running through the **real LangGraph executor**, **real AST calculator**, and **real JSONL tracer**. Saved as `eval_mock_*.{json,md}`.
- **LIVE INTEGRATION Mode**: Real **`gemini-3.5-flash-lite`** + live **`ddgs`** search + real **`calculator`**. (`EVAL-11` uses a controlled simulated outage to test resilience.) Saved as `eval_integration_*.{json,md}`.
- Results from mock and live runs are **never combined**.

---

## 7. Actual Verified Results

> Every result below comes from an actual executed command — zero fabricated numbers.

| Check / Mode | Command | Result |
|---|---|---|
| **Pytest Unit Suite** | `.venv/bin/pytest -v` | **20 passed, 1 warning** |
| **Live Gemini Connectivity** | `verify_gemini_connectivity()` | **Connected** to `gemini-3.5-flash-lite` (`OK`) |
| **Live Multi-Step Agent** | India vs China population + diff | **SUCCESS** (`exec-ea8c70de3944`, 7 tool calls: 4 `web_search` + 3 `calculator`, 8 iterations, 13 sources) |
| **Mock Evaluation (12 cases)** | `python -m evaluation.test_runner --mode mock` | **12 / 12 passed (100.00%)** — `eval_mock_20261226_163532_7b2b73` |
| **Live Integration Eval (12 cases)** | `python -m evaluation.test_runner --mode integration` | **10 / 12 passed (83.33%)** — `eval_integration_20261226_165317_105123` |
| **Streamlit 2.0 UI Check** | `AppTest` across all 6 pages | **6 / 6 pages rendered with zero exceptions** |

### Live Integration Breakdown (`eval_integration_20261226_165317_105123`)
- **Passed (10):** `EVAL-01`, `EVAL-02`, `EVAL-03`, `EVAL-04`, `EVAL-05`, `EVAL-06`, `EVAL-07`, `EVAL-08`, `EVAL-11` (resilience under simulated search outage), `EVAL-12` (complex multi-step research & summary).
- **Failed (2):**
  - `EVAL-09` (`invalid_calculation_handling`): Model answered that division by zero is undefined directly without invoking the `calculator` tool (`calls=0`).
  - `EVAL-10` (`missing_information_handling`): Model performed 2 `web_search` calls and reported the missing fictional data without using the exact required keyword `"unavailable"`.

---

## 8. Installation & Setup (macOS)

```bash
cd agentic-ai-workflow
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your real API key:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TEMPERATURE=0.1
AGENT_MAX_ITERATIONS=12
SEARCH_PROVIDER=duckduckgo
SEARCH_MAX_RESULTS=5
```

---

## 9. Running & Testing

```bash
source .venv/bin/activate

# Launch the redesigned Streamlit SaaS dashboard
streamlit run app.py

# Run a single CLI task
python agent.py "Research the populations of India and China, calculate the difference, and provide a structured comparison."

# Run unit tests
pytest -v

# Run offline mock evaluation (12 cases)
python -m evaluation.test_runner --mode mock

# Run live integration evaluation (real Gemini + real web search)
python -m evaluation.test_runner --mode integration
```

---

## 10. Project Structure

```text
agentic-ai-workflow/
├── app.py                      # Slim Streamlit application shell
├── agent.py                    # Public agent factory & CLI runner
├── requirements.txt            # Python 3.12 + Gemini 3.5 compatible deps
├── .env.example                # Safe env template (gemini-3.5-flash-lite)
├── .gitignore
├── README.md
├── .streamlit/config.toml      # Dark charcoal/violet theme
├── config/settings.py          # Env settings & secret redaction
├── core/
│   ├── llm.py                  # Gemini client, error classifier & ping
│   ├── prompts.py              # AI-6 "AgentPilot Research Intelligence"
│   ├── schemas.py              # Pydantic v2 models
│   └── agent_executor.py       # LangGraph loop + progress callbacks + timing
├── tools/
│   ├── __init__.py
│   ├── web_search.py           # ddgs / duckduckgo_search / Tavily tool
│   └── calculator.py           # Safe AST mathematical calculator
├── tracing/
│   ├── __init__.py
│   ├── logger.py               # Thread-safe redacted JSONL logger
│   └── trace_reader.py         # Trace grouping & aggregate metrics
├── evaluation/
│   ├── dataset.json            # 12 evaluation cases
│   ├── metrics.py              # Pass rate & assertions
│   ├── evaluator.py            # Separated mock & integration runners
│   ├── test_runner.py          # CLI evaluation runner
│   └── results/                # Generated JSON & Markdown reports
├── ui/
│   ├── __init__.py
│   ├── theme.py                # Cohesive SaaS CSS design system
│   ├── components.py           # Reusable header, cards, pills, timeline
│   └── pages.py                # 6 section renderers
└── tests/                      # 20 unit tests across 4 modules
```

---

## 11. Known Limitations

- Public `ddgs` / DuckDuckGo search latency varies (`~3–19 s` per query observed live) and snippets sometimes omit exact figures.
- `gemini-3.5-flash-lite` uses fixed sampling defaults, so `langchain-google-genai` logs a non-fatal warning that `temperature` is ignored.
- Strict literal keyword assertions (`EVAL-10`) and mandatory tool-call assertions on trivially undefined math (`EVAL-09`) can mark semantically correct live responses as failed.
- No persistent cross-session vector memory yet.

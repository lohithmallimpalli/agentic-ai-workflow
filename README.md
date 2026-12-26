# AgentPilot AI

> **Autonomous Intelligence. Measurable Results.**

AgentPilot AI is an autonomous research and analysis application built with **Python 3.12**, **LangChain 1.x**, **LangGraph 1.x**, **Google Gemini (`gemini-3.5-flash-lite`)**, **DDGS / DuckDuckGo Search**, a **safe Python AST calculator**, **Pydantic v2**, **JSONL execution tracing**, **Pytest**, and a **Streamlit + Plotly** dashboard.

Rather than behaving as a single-turn chatbot, AgentPilot AI executes a multi-step tool-calling loop that decomposes natural-language requests, independently chooses between web search and safe mathematical calculation, records observable execution traces, and evaluates itself across a 12-case benchmark suite with strictly separated **mock** and **live integration** modes.

- **Repository:** [github.com/lohithmallimpalli/agentic-ai-workflow](https://github.com/lohithmallimpalli/agentic-ai-workflow)
- **Permanent Evaluation Report:** [evaluation/EVALUATION_REPORT.md](evaluation/EVALUATION_REPORT.md)
- **CI Workflow:** [.github/workflows/tests.yml](.github/workflows/tests.yml)

---

## 1. Architecture Diagram

```mermaid
flowchart LR
    U[User Request] --> A["AgentPilotExecutor<br/>(LangGraph StateGraph)"]
    A --> P["AI-6 System Persona<br/>AgentPilot Research Intelligence"]
    P --> G["Google Gemini<br/>(gemini-3.5-flash-lite)"]
    G -->|tool_calls| T1["web_search<br/>(ddgs / Tavily)"]
    G -->|tool_calls| T2["calculator<br/>(Safe AST Parser)"]
    T1 --> G
    T2 --> G
    G -->|final answer| R["Structured Report<br/>+ Source URLs"]
    T1 --> L["logs/agent_traces.jsonl<br/>(Redacted Traces)"]
    T2 --> L
    R --> L
    L --> UI["Streamlit Dashboard<br/>(6 Sections)"]
```

Loop execution is bounded by `AGENT_MAX_ITERATIONS` (default `12`) to prevent infinite tool-calling cycles.

---

## 2. Main Features

- **Autonomous Multi-Step Tool-Calling Agent** using LangGraph `StateGraph` and `langchain-google-genai>=4.0.0` (supports Gemini 3.5 `thought_signature` round-tripping).
- **Two Distinct Working Tools**:
  - **`web_search`** — Uses `ddgs` (maintained DuckDuckGo package, with legacy `duckduckgo_search` fallback) or optional Tavily API, returning numbered titles, snippets, and source URLs.
  - **`calculator`** — Safe Python `ast` mathematical evaluator (never unrestricted `eval()`). Supports arithmetic, percentages, percentage change, averages, medians, roots, logs, and rounding with division-by-zero protection, exponent caps (`±1000`), and AST node limits (`120`).
- **AI-6 System Persona & Prompt Strategy** (`AgentPilot Research Intelligence`) — Prompt-based customization encouraging task decomposition, tool offloading (including edge-case validation like division by zero), search discipline, and structured analyst reporting.
- **Observable JSONL Execution Tracing** — Secret-redacted tool calls, inputs, outputs, selection reasons, per-tool `duration_ms`, and execution lifecycle statuses written to `logs/agent_traces.jsonl`.
- **AI-7 Evaluation Lab (12 Test Cases)** — Strictly separated **MOCK** (offline deterministic) and **LIVE INTEGRATION** (real Gemini + real web search) modes with semantic evidence-group checks, strict numeric & tool-usage assertions, and honest pass-rate reporting.
- **Streamlit SaaS Dashboard** — Dark charcoal (`#090B12`), electric violet (`#8B5CF6`), and cyan (`#22D3EE`) theme across 6 sections: **Dashboard**, **AI Workspace**, **Tool Library**, **Execution Traces**, **Evaluation Lab**, and **Project Information**.
- **GitHub Actions CI** — Automated Python 3.12 workflow running `py_compile`, `pytest`, and offline mock evaluation without exposing API keys.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Agent Orchestration | LangChain 1.x + LangGraph 1.x |
| LLM Integration | Google Gemini API (`langchain-google-genai>=4.0.0`, default `gemini-3.5-flash-lite`) |
| Search Provider | `ddgs>=9.0.0` (DuckDuckGo) / optional `tavily-python` |
| Math Tool | Custom safe Python `ast` parser (zero `eval()`) |
| Validation | Pydantic v2 |
| Observability | Thread-safe redacted JSONL tracing |
| UI & Charts | Streamlit + Plotly + Pandas |
| Testing & CI | Pytest + GitHub Actions |

---

## 4. Agent Execution Example

**Task:** *"Research the populations of India and China, calculate the difference, and provide a structured comparison."*

Verified live execution (`exec-ea8c70de3944`, `gemini-3.5-flash-lite`):
1. **Task Analysis & Tool Selection:** Decomposed into separate country lookups followed by exact calculation.
2. **`web_search` (4 calls):** Retrieved population figures from UN/Worldometer sources (`13` unique URLs extracted).
3. **`calculator` (3 calls):** Computed `1487726379 - 1403335670`, `percentage_change(1403335670, 1487726379)`, and `1463865525 - 1406585000` (each in `~1 ms`).
4. **Synthesis:** Delivered a structured Markdown report with Executive Summary, comparison table, verified calculations, and source URLs.
5. **Result:** `status=success`, `7` real tool calls, `8` iterations, `66.1 s`.

---

## 5. AI-6 Customization

Implemented in [core/prompts.py](core/prompts.py) under **`AgentPilot Research Intelligence`**.

> This project uses **system persona engineering and prompt strategy** — **not** model fine-tuning.

Key directives:
- Break complex requests into smaller, verifiable sub-tasks.
- Call `web_search` for external facts (limiting retries to 2–3 focused searches per subject).
- Call `calculator` for **all** mathematical operations **and mathematical validation** (including edge cases such as division by zero).
- Never invent search results, statistics, or URLs.
- Report uncertainty, missing information, and tool errors transparently.
- Format final responses into **Executive Summary**, **Key Findings**, **Calculations**, **Sources**, and **Limitations / Uncertainty**.

---

## 6. AI-7 Evaluation Results

Full per-case breakdown, failure analysis, and historical comparison are tracked permanently in [evaluation/EVALUATION_REPORT.md](evaluation/EVALUATION_REPORT.md).

$$\text{Pass Rate} = \frac{\text{Passed Tests}}{\text{Total Tests}} \times 100$$

| Suite / Run | Mode | Model | Passed / Total | Pass Rate |
|---|---|---|---:|---:|
| Unit Tests (`pytest -v`) | Offline | — | **21 / 21** | **100.00%** |
| Mock Evaluation (`20261226_181542_613b19`) | `MOCK` | Deterministic LLM + real LangGraph & AST calculator | **12 / 12** | **100.00%** |
| Live Eval Baseline (`20261226_165317_105123`) | `INTEGRATION` | `gemini-3.5-flash-lite` + live `ddgs` | **10 / 12** | **83.33%** |
| **Live Eval Latest (`20261226_181553_402053`)** | **`INTEGRATION`** | **`gemini-3.5-flash-lite` + live `ddgs`** | **11 / 12** | **91.67%** |

**Latest Live Integration Summary:**
- **`EVAL-09`** improved from `FAIL → PASS` after strengthening the calculator-validation prompt directive.
- **`EVAL-10`** improved from `FAIL → PASS` after adding semantic `required_evidence_groups` checks (without weakening numeric or tool-usage assertions).
- **`EVAL-12`** failed (`status=max_iterations`) after spending 12 live `web_search` retries without reaching `calculator` and synthesis (it passed in the earlier baseline run, highlighting live search variability).

---

## 7. Screenshots

See [screenshots/README.md](screenshots/README.md) for screenshot descriptions and filenames:

- `screenshots/dashboard.png` — Dashboard overview & metrics
- `screenshots/ai_workspace.png` — AI Workspace prompt editor & response panel
- `screenshots/multistep_execution.png` — Multi-step `web_search` + `calculator` timeline
- `screenshots/execution_traces.png` — JSONL Execution Traces inspector
- `screenshots/evaluation_lab.png` — Evaluation Lab charts & 12-case breakdown

---

## 8. Installation & Setup (macOS)

```bash
git clone https://github.com/lohithmallimpalli/agentic-ai-workflow.git
cd agentic-ai-workflow

python3.12 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
```

Edit `.env` with your Gemini API key (never commit `.env`):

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

# Launch Streamlit dashboard
streamlit run app.py

# Run a single CLI task
python agent.py "Research the populations of India and China, calculate the difference, and provide a structured comparison."

# Run unit tests
pytest -v

# Run offline deterministic mock evaluation (12 cases)
python -m evaluation.test_runner --mode mock

# Run live integration evaluation (requires GEMINI_API_KEY)
python -m evaluation.test_runner --mode integration
```

---

## 10. Known Limitations

- Public `ddgs` / DuckDuckGo search latency and snippet completeness vary, which can cause retries or hit `AGENT_MAX_ITERATIONS=12` (`EVAL-12` in latest live run).
- `gemini-3.5-flash-lite` uses fixed sampling defaults; `langchain-google-genai` logs a non-fatal warning that `temperature` is ignored.
- No persistent cross-session vector memory or authentication layer (this is a milestone portfolio application, not a multi-tenant hosted service).
- Live integration evaluations require a valid `GEMINI_API_KEY` and internet access (~5–8 minutes for all 12 cases).

---

## 11. Future Improvements

- Add Tavily or secondary search provider fallback with snippet quality scoring.
- Add per-subject search-call budgets enforced inside `AgentPilotExecutor` to prevent spending all 12 iterations on repeated queries (`EVAL-12`).
- Add LLM-as-a-judge semantic grading alongside deterministic numeric and tool-usage assertions.
- Stream final report tokens and support downloadable Markdown/PDF report exports.
- Add Docker packaging for reproducible one-command deployment.

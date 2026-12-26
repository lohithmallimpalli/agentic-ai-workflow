"""Application settings and environment configuration for AgentPilot AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _parse_int(env_key: str, default: int, min_value: int = 1) -> int:
    raw = os.getenv(env_key)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = int(raw.strip())
        return max(min_value, value)
    except ValueError:
        return default


def _parse_float(env_key: str, default: float, min_value: float = 0.0, max_value: float = 2.0) -> float:
    raw = os.getenv(env_key)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = float(raw.strip())
        return min(max_value, max(min_value, value))
    except ValueError:
        return default


def _resolve_path(raw_path: str | None, fallback: Path) -> Path:
    if not raw_path or not raw_path.strip():
        return fallback
    candidate = Path(raw_path.strip())
    return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate


DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings loaded from environment variables."""

    app_name: str = "AgentPilot AI"
    app_tagline: str = "Autonomous Intelligence. Measurable Results."
    persona_name: str = "AgentPilot Research Intelligence"

    gemini_api_key: str | None = None
    gemini_model: str = DEFAULT_GEMINI_MODEL
    gemini_temperature: float = 0.1

    agent_max_iterations: int = 12
    agent_request_timeout: int = 60

    search_provider: str = "duckduckgo"
    search_max_results: int = 5
    tavily_api_key: str | None = None

    trace_log_path: Path = PROJECT_ROOT / "logs" / "agent_traces.jsonl"
    evaluation_dataset_path: Path = PROJECT_ROOT / "evaluation" / "dataset.json"
    evaluation_results_dir: Path = PROJECT_ROOT / "evaluation" / "results"

    @property
    def has_gemini_api_key(self) -> bool:
        """Return True if a non-placeholder GEMINI_API_KEY is configured."""
        if not self.gemini_api_key:
            return False
        cleaned = self.gemini_api_key.strip()
        placeholders = {
            "",
            "your_gemini_api_key_here",
            "your_api_key_here",
            "REPLACE_ME",
        }
        return cleaned not in placeholders

    @property
    def has_tavily_api_key(self) -> bool:
        """Return True if a non-empty Tavily API key is configured."""
        return bool(self.tavily_api_key and self.tavily_api_key.strip())

    def safe_summary(self) -> dict[str, object]:
        """Return non-sensitive configuration metadata for display and diagnostics."""
        return {
            "app_name": self.app_name,
            "persona_name": self.persona_name,
            "gemini_api_key_configured": self.has_gemini_api_key,
            "gemini_model": self.gemini_model,
            "gemini_temperature": self.gemini_temperature,
            "agent_max_iterations": self.agent_max_iterations,
            "search_provider": self.search_provider,
            "search_max_results": self.search_max_results,
            "tavily_api_key_configured": self.has_tavily_api_key,
            "trace_log_path": str(self.trace_log_path),
            "evaluation_dataset_path": str(self.evaluation_dataset_path),
            "evaluation_results_dir": str(self.evaluation_results_dir),
        }


def get_settings(reload_env: bool = False) -> Settings:
    """Load and return current application settings from environment variables."""
    if reload_env:
        load_dotenv(PROJECT_ROOT / ".env", override=True)

    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        gemini_model=(
            os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
        ),
        gemini_temperature=_parse_float("GEMINI_TEMPERATURE", 0.1, 0.0, 2.0),
        agent_max_iterations=_parse_int("AGENT_MAX_ITERATIONS", 12, min_value=2),
        agent_request_timeout=_parse_int("AGENT_REQUEST_TIMEOUT", 60, min_value=5),
        search_provider=os.getenv("SEARCH_PROVIDER", "duckduckgo").strip().lower() or "duckduckgo",
        search_max_results=_parse_int("SEARCH_MAX_RESULTS", 5, min_value=1),
        tavily_api_key=os.getenv("TAVILY_API_KEY"),
        trace_log_path=_resolve_path(
            os.getenv("TRACE_LOG_PATH"),
            PROJECT_ROOT / "logs" / "agent_traces.jsonl",
        ),
        evaluation_dataset_path=_resolve_path(
            os.getenv("EVALUATION_DATASET_PATH"),
            PROJECT_ROOT / "evaluation" / "dataset.json",
        ),
        evaluation_results_dir=_resolve_path(
            os.getenv("EVALUATION_RESULTS_DIR"),
            PROJECT_ROOT / "evaluation" / "results",
        ),
    )


def redact_secrets(text: str, extra_secrets: list[str] | None = None) -> str:
    """Redact any configured API keys from strings before logging or display."""
    if not text:
        return text
    redacted = text
    candidates = [
        os.getenv("GEMINI_API_KEY") or "",
        os.getenv("TAVILY_API_KEY") or "",
    ]
    if extra_secrets:
        candidates.extend(extra_secrets)

    for secret in candidates:
        cleaned = secret.strip()
        if len(cleaned) >= 8 and cleaned in redacted:
            redacted = redacted.replace(cleaned, "[REDACTED]")
    return redacted

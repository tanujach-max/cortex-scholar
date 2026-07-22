"""Configuration and environment setup for Cortex Scholar.

Loads environment variables via python-dotenv and exposes the constants used
across the project: the Groq LLM configuration and the Tavily search API
configuration. Other modules should import from here rather than reading
os.environ directly, so there is one source of truth for configuration.
"""

import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# --- Groq configuration ---
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_TEMPERATURE: float = float(os.getenv("GROQ_TEMPERATURE", "0.3"))

# --- Tavily configuration ---
TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
TAVILY_MAX_RESULTS: int = int(os.getenv("TAVILY_MAX_RESULTS", "5"))

# --- General constants ---
APP_NAME: str = "Cortex Scholar"
MAX_REPORT_TOKENS: int = 2048

# --- Shared LLM client ---
# Every agent that needs an LLM (summarizer, analyzer, report, etc.) should
# import this single object rather than constructing its own ChatGroq
# instance. This guarantees every agent uses the same model, temperature,
# and API key with no risk of drift between files.
#
# Usage in an agent file:
#     from utils.config import llm
#     response = llm.invoke("your prompt here")
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=GROQ_TEMPERATURE,
)


def validate_config() -> None:
    """Fail fast at startup if required API keys are missing.

    Input : none
    Output: none. Raises RuntimeError listing any missing required
            environment variable, so the app fails at startup instead of
            partway through a run.
    """
    missing = [
        name
        for name, value in [
            ("GROQ_API_KEY", GROQ_API_KEY),
            ("TAVILY_API_KEY", TAVILY_API_KEY),
        ]
        if not value
    ]
    if missing:
        raise RuntimeError(
            f"Missing required environment variable(s): {', '.join(missing)}. "
            "Set them in your .env file."
        )
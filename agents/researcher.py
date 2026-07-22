"""Researcher agent for Cortex Scholar.
Defines the researcher LangGraph node, which gathers source material
for the user's topic via tools.web_search.search_web and populates
state["search_results"].
"""

from typing import Dict, List

from state import AgentState
from tools.web_search import search_web


def _to_research_data(search_results: List[Dict]) -> List[Dict]:
    """Convert raw search_web result dicts into research_data entries.

    Args:
        search_results: List of dicts shaped like
            {"title": str, "url": str, "snippet": str}.

    Returns:
        List of dicts shaped like {"source": str, "content": str, "url": str}.
    """
    return [
        {
            "source": result.get("title", ""),
            "content": result.get("snippet", ""),
            "url": result.get("url", ""),
        }
        for result in search_results
    ]


def researcher(state: AgentState) -> AgentState:
    """Gather source material for state["topic"] and populate search_results.

    Input : state["topic"] (str) — the user's research topic
    Action: Calls tools.web_search.search_web() to gather source material
    Output: Returns state with state["search_results"] (list[dict]) populated
            Each dict: {"source": str, "content": str, "url": str}

    Note: This function performs no LLM prompting — it only calls
    search_web (Tavily) and reshapes the results. The Groq LLM exposed
    via utils.config is used by other agents, not here.

    Args:
        state: The shared AgentState. Must contain a non-empty "topic".

    Returns:
        The updated AgentState with "search_results" populated on success.
        On failure, the exception is raised after logging is not silently
        swallowed — callers should be prepared for this to propagate if
        search_web itself reports an error status.
    """
    topic = state["topic"]
    if not topic or not topic.strip():
        raise ValueError("state['topic'] must be a non-empty string")

    search_result = search_web(topic)

    if search_result["status"] != "success":
        raise RuntimeError(search_result["message"])

    state["search_results"] = _to_research_data(search_result["data"])

    return state
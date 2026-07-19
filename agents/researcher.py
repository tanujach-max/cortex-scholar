"""Researcher agent for Cortex Scholar.
Defines the research_topic LangGraph node, which gathers source material
for the user's topic via tools.web_search.search_web and populates
state["research_data"].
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


def research_topic(state: AgentState) -> AgentState:
    """Gather source material for state["topic"] and populate research_data.

    Input : state["topic"] (str) — the user's research topic
    Action: Calls tools.web_search.search_web() to gather source material
    Output: Returns state with state["research_data"] (list[dict]) populated
            Each dict: {"source": str, "content": str, "url": str}

    Note: This function performs no LLM prompting — it only calls
    search_web (Tavily) and reshapes the results. The Groq LLM exposed
    via utils.config is used by other agents, not here.

    Args:
        state: The shared AgentState. Must contain a non-empty "topic".

    Returns:
        The updated AgentState. On success, "research_data" is populated
        and "status" is set to "in_progress". On failure, "status" is set
        to "error" and "error_message" describes the failure; the graph's
        error-handling edge is expected to route from there.
    """
    try:
        topic = state["topic"]
        if not topic or not topic.strip():
            raise ValueError("state['topic'] must be a non-empty string")

        search_result = search_web(topic)

        if search_result["status"] != "success":
            raise RuntimeError(search_result["message"])

        state["research_data"] = _to_research_data(search_result["data"])
        state["status"] = "in_progress"
    except Exception as e:
        state["status"] = "error"
        state["error_message"] = f"[research_topic] {str(e)}"

    return state
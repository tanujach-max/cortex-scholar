"""Web search tool wrapper for Cortex Scholar.

This module is a pure search wrapper: it contains no LLM prompting logic.
It calls the Tavily search API and normalizes the response into the
project's standard {"status", "message", "data"} return shape.
"""

from typing import Dict, List

from tavily import TavilyClient

from utils.config import TAVILY_API_KEY


def _run_tavily_search(query: str, max_results: int) -> List[Dict]:
    """Call the Tavily API and return raw result dicts.

    Args:
        query: The search query string.
        max_results: Maximum number of results to request from Tavily.

    Returns:
        A list of raw result dicts as returned by the Tavily SDK, each
        containing at least "title", "url", and "content" keys.

    Raises:
        Exception: Propagates any error raised by the Tavily client
            (network errors, auth errors, etc.) to the caller.
    """
    client = TavilyClient(api_key=TAVILY_API_KEY)
    response = client.search(query=query, max_results=max_results)
    return response.get("results", [])


def search_web(query: str, max_results: int = 5) -> dict:
    """Search the web for a given query using the Tavily search API.

    Args:
        query: The search query string.
        max_results: Maximum number of search results to return.

    Returns:
        A dict in the standard return format:
        {
            "status": "success" | "error",
            "message": str,
            "data": list[dict] | None
        }
        On success, "data" is a list of dicts shaped like:
        {"title": str, "url": str, "snippet": str}
    """
    if not query or not query.strip():
        return {
            "status": "error",
            "message": "search_web: query must be a non-empty string",
            "data": None,
        }

    try:
        raw_results = _run_tavily_search(query, max_results)
    except Exception as e:
        return {
            "status": "error",
            "message": f"search_web: Tavily request failed: {str(e)}",
            "data": None,
        }

    data = [
        {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "snippet": item.get("content", ""),
        }
        for item in raw_results
    ]

    return {
        "status": "success",
        "message": f"search_web: retrieved {len(data)} result(s) for query '{query}'",
        "data": data,
    }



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
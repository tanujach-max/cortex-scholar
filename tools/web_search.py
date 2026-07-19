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
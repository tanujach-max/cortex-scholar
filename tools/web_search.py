"""
tools/web_search.py

Member 4 — Web Search Tool

Wraps the Tavily Search API. Returns the top relevant results for a query
and handles API errors gracefully so calling agents never crash on a
failed search.
"""

from utils.config import *


def web_search(query: str, max_results: int = 5) -> list:
    """
    Search the web for a given query using the Tavily Search API.

    Input : query - the search query string (typically the research topic).
            max_results - maximum number of results to return (default 5).
    Output: A list of dicts, each with "title", "url", and "content" keys.
            Returns an empty list if the search fails, rather than raising,
            so callers can handle a no-results case uniformly.
    """
    try:
        response = tavily_client.search(
            query=query,
            max_results=max_results,
        )

        results = response.get("results", [])

        return [
            {
                "title": item.get("title", "Untitled"),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
            }
            for item in results
        ]

    except Exception as e:
        print(f"[web_search] Tavily search failed: {str(e)}")
        return []
"""Summarizer agent for Cortex Scholar.
Takes the raw search results gathered by the researcher agent, removes
duplicate or near-duplicate information, and produces a concise summary
using the Groq LLM. Writes the result to state["summary"] and routes to
the analyzer node.
"""
from typing import Dict, List

from groq import Groq

from state import AgentState
from utils.config import *

_client = Groq(api_key=GROQ_API_KEY)


def _dedupe_results(search_results: List[Dict]) -> List[Dict]:
    """Remove duplicate/near-duplicate search results.
    Input : search_results (List[Dict]) - raw results from the researcher,
            each expected to have "url" and "content"/"snippet" keys.
    Output: List[Dict] - deduplicated results, order preserved.
    Dedupe key is the source URL when present, else a normalized version
    of the content/snippet text (lowercased, whitespace-collapsed) so that
    reworded duplicates of the same passage still collapse to one entry.
    """
    seen = set()
    deduped: List[Dict] = []
    for result in search_results or []:
        url = (result.get("url") or "").strip().lower()
        text = (result.get("content") or result.get("snippet") or "").strip().lower()
        text_key = " ".join(text.split())
        key = url or text_key
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(result)
    return deduped


def _format_results(results: List[Dict]) -> str:
    """Format deduplicated results into a numbered block for the LLM prompt.
    Input : results (List[Dict])
    Output: str - numbered listing of title/url/content per source.
    """
    lines = []
    for i, result in enumerate(results, start=1):
        title = result.get("title", "Untitled")
        url = result.get("url", "N/A")
        content = result.get("content") or result.get("snippet") or ""
        lines.append(f"[{i}] {title}\nURL: {url}\nContent: {content}")
    return "\n\n".join(lines) if lines else "No search results available."


def summarizer(state: AgentState) -> AgentState:
    """Produce a concise, deduplicated summary of the research results.
    Input : state (AgentState) - reads state["topic"] and
            state["search_results"].
    Output: AgentState - state updated with state["summary"] and
            state["next"] set to "analyzer" so the coordinator routes
            control there next.
    """
    topic = state.get("topic", "")
    raw_results = state.get("search_results", [])
    deduped_results = _dedupe_results(raw_results)

    formatted_sources = _format_results(deduped_results)

    system_prompt = (
        "You are a research summarization assistant. You will be given a "
        "research topic and a set of deduplicated source excerpts. Produce "
        "a concise, well-organized summary that captures the key "
        "information across all sources without repeating overlapping "
        "points. Do not fabricate information that is not present in the "
        "sources."
    )
    user_prompt = (
        f"Research topic: {topic}\n\n"
        f"Sources:\n{formatted_sources}\n\n"
        "Write a concise summary (roughly 200-400 words) of the above "
        "sources as they relate to the research topic."
    )

    response = _client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=GROQ_TEMPERATURE,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    summary = response.choices[0].message.content.strip()

    state["search_results"] = deduped_results
    state["summary"] = summary
    state["next"] = "analyzer"
    return state
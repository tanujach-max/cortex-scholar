"""Analyzer agent for Cortex Scholar.
Takes the deduplicated search results and the summary produced by the
summarizer agent, then uses the Groq LLM to assess source credibility,
compare sources against one another, and extract key insights into a
structured analysis. Writes the result to state["analysis"] and routes
to the report node.
"""
from groq import Groq

from typing import List, Dict

from state import AgentState
from utils.config import *

_client = Groq(api_key=GROQ_API_KEY)


def _format_sources(search_results: List[Dict]) -> str:
    """Format search results into a numbered block for the LLM prompt.
    Input : search_results (List[Dict])
    Output: str - numbered listing of title/url/content per source, used
            so the model can cite sources by number in its analysis.
    """
    lines = []
    for i, result in enumerate(search_results or [], start=1):
        title = result.get("title", "Untitled")
        url = result.get("url", "N/A")
        content = result.get("content") or result.get("snippet") or ""
        lines.append(f"[{i}] {title}\nURL: {url}\nContent: {content}")
    return "\n\n".join(lines) if lines else "No search results available."


def analyzer(state: AgentState) -> AgentState:
    """Produce a structured credibility/comparison/insights analysis.
    Input : state (AgentState) - reads state["topic"],
            state["search_results"], and state["summary"].
    Output: AgentState - state updated with state["analysis"] and
            state["next"] set to "report" so the coordinator routes
            control there next.
    """
    topic = state.get("topic", "")
    summary = state.get("summary", "")
    search_results = state.get("search_results", [])
    formatted_sources = _format_sources(search_results)

    system_prompt = (
        "You are a research analysis assistant. You will be given a "
        "research topic, a summary of gathered sources, and the numbered "
        "list of source excerpts behind that summary. Produce a "
        "structured analysis with the following sections, using markdown "
        "headings:\n"
        "## Credibility Assessment - briefly assess how reliable each "
        "numbered source appears to be (e.g. based on domain type, "
        "specificity, consistency with other sources), noting any that "
        "seem weak or unverifiable.\n"
        "## Source Comparison - note where sources agree, where they "
        "disagree or contradict one another, and where coverage gaps "
        "exist.\n"
        "## Key Insights - list the most important, well-supported "
        "takeaways relevant to the research topic.\n"
        "Reference sources by their bracketed number, e.g. [1]. Do not "
        "fabricate information that is not present in the sources."
    )
    user_prompt = (
        f"Research topic: {topic}\n\n"
        f"Summary:\n{summary}\n\n"
        f"Numbered sources:\n{formatted_sources}\n\n"
        "Produce the structured analysis described above."
    )

    response = _client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=GROQ_TEMPERATURE,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    analysis = response.choices[0].message.content.strip()

    state["analysis"] = analysis
    state["next"] = "report"
    return state

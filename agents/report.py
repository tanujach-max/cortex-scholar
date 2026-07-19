"""Report generation agent for Cortex Scholar.

Assembles the final professional, Markdown-formatted research report from
the summary and analysis produced by earlier agents in the pipeline.
"""

from state import AgentState
from utils.config import llm


def report(state: AgentState) -> AgentState:
    """Generate a structured Markdown report and store it in state["report"].

    Input : state["topic"], state["summary"], state["analysis"],
            state["search_results"]
    Action: Prompts the shared LLM to assemble a professional report with
            Executive Summary, Research Findings, Analysis, and References
            sections.
    Output: Returns state with state["report"] (str, Markdown) populated.
    """
    topic = state.get("topic", "")
    summary = state.get("summary", "")
    analysis = state.get("analysis", "")
    search_results = state.get("search_results", [])

    references = _format_references(search_results)
    prompt = _build_report_prompt(topic, summary, analysis, references)

    response = llm.invoke(prompt)
    state["report"] = response.content

    return state


def _build_report_prompt(
    topic: str, summary: str, analysis: str, references: str
) -> str:
    """Build the LLM prompt for the final report.

    Input : topic, summary, analysis, references (all str)
    Output: A single prompt string requesting a 4-section Markdown report
    """
    return (
        "You are a professional research report writer. Using the material "
        "below, write a complete Markdown research report on the topic "
        f'"{topic}".\n\n'
        "The report must contain exactly these sections, as Markdown "
        "headings, in this order:\n"
        "## Executive Summary\n"
        "## Research Findings\n"
        "## Analysis\n"
        "## References\n\n"
        f"Summary of research:\n{summary}\n\n"
        f"Analysis of findings:\n{analysis}\n\n"
        f"Sources to cite in the References section:\n{references}\n\n"
        "Write in clear, professional prose. Do not include any text "
        "outside the four sections above."
    )


def _format_references(search_results: list) -> str:
    """Format raw search results into a simple reference list for the prompt.

    Input : search_results (list[dict]) — each item may contain "title" and
            "url" keys, depending on the researcher agent's output shape
    Output: A newline-separated string of "- title (url)" entries
    """
    if not search_results:
        return "No sources available."

    lines = []
    for item in search_results:
        title = item.get("title") or item.get("source") or "Untitled source"
        url = item.get("url", "")
        lines.append(f"- {title} ({url})" if url else f"- {title}")

    return "\n".join(lines)
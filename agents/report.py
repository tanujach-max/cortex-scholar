"""
agents/report.py

Member 4 — Report Agent

Generates a professional Markdown report from the accumulated research
pipeline state. Sections: Executive Summary, Research Findings, Analysis,
References.
"""

from state import AgentState
from utils.config import *


def _build_references(search_results: list) -> str:
    """
    Build a Markdown References section from search_results.

    Input : search_results - list of dicts, each optionally containing
            "title" and "url" keys (as returned by the web_search tool).
    Output: A Markdown-formatted bullet list of references.
    """
    if not search_results:
        return "- No sources were available for this research run."

    references = []
    for result in search_results:
        title = result.get("title", "Untitled source")
        url = result.get("url", "")
        if url:
            references.append(f"- [{title}]({url})")
        else:
            references.append(f"- {title}")
    return "\n".join(references)


def _build_prompt(state: AgentState) -> str:
    """
    Construct the LLM prompt used to generate the final report.

    Input : state - the current AgentState with topic, summary, analysis,
            and search_results populated.
    Output: A prompt string instructing the LLM to produce a Markdown
            report with the required sections.
    """
    references_section = _build_references(state["search_results"])

    prompt = (
        "You are a professional research report writer. Using the "
        "information below, write a well-structured Markdown research "
        "report.\n\n"
        f"Topic: {state['topic']}\n\n"
        f"Summary:\n{state['summary']}\n\n"
        f"Analysis:\n{state['analysis']}\n\n"
        "Write the report with EXACTLY these Markdown sections, in this "
        "order, using level-2 headings (##):\n"
        "## Executive Summary\n"
        "## Research Findings\n"
        "## Analysis\n"
        "## References\n\n"
        "For the References section, use exactly the following list "
        "(do not invent new sources):\n"
        f"{references_section}\n\n"
        "Return only the Markdown report, with no additional commentary."
    )
    return prompt


def report_agent(state: AgentState) -> AgentState:
    """
    Generate the final professional Markdown report.

    Input : state["topic"], state["summary"], state["analysis"],
            state["search_results"]
    Action: Builds a prompt from the above fields and calls the Groq LLM
            client configured in utils/config.py.
    Output: Returns state with state["report"] (str, Markdown) populated
            and state["next"] set to indicate the pipeline is complete.
    """
    prompt = _build_prompt(state)

    response = llm.invoke(prompt)
    report_text = getattr(response, "content", None) or str(response)

    state["report"] = report_text.strip()
    state["next"] = "end"

    return state
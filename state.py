"""Shared state definition for Cortex Scholar.

Defines the single AgentState schema passed through every node in the
LangGraph workflow. Every agent reads from and writes to this same state —
no agent should introduce parallel or renamed fields.
"""

from typing import Dict, List, TypedDict


class AgentState(TypedDict):
    """Shared state passed between all Cortex Scholar agents.

    Attributes:
        topic: The user's research topic.
        search_results: Raw results gathered by the researcher agent.
        summary: Condensed summary produced by the summarizer agent.
        analysis: Key findings and insights produced by the analyzer agent.
        report: Final markdown-formatted report produced by the report agent.
        next: Name of the next node to run, set by the coordinator agent.
    """

    topic: str
    search_results: List[Dict]
    summary: str
    analysis: str
    report: str
    next: str
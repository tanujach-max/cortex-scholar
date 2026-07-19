"""Coordinator agent for Cortex Scholar.

Decides which agent should run next based on the current AgentState. This is
the single routing authority in the LangGraph workflow — no agent calls
another agent directly; every agent hands control back to the coordinator.
"""

from state import AgentState
from utils.config import *


def coordinator(state: AgentState) -> AgentState:
    """Decide the next node to run based on which state fields are filled.

    Input : state (AgentState) — shared state so far
    Action: Checks search_results / summary / analysis / report in order and
            picks the first one that is still empty.
    Output: Returns state with state["next"] set to one of:
            "researcher" | "summarizer" | "analyzer" | "report" | "end"
    """
    if not state.get("search_results"):
        state["next"] = "researcher"
    elif not state.get("summary"):
        state["next"] = "summarizer"
    elif not state.get("analysis"):
        state["next"] = "analyzer"
    elif not state.get("report"):
        state["next"] = "report"
    else:
        state["next"] = "end"

    return state
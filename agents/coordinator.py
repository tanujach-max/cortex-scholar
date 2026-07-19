"""Coordinator agent for Cortex Scholar.

The coordinator inspects the shared AgentState and decides which step of the
research pipeline should run next. It is the ONLY node responsible for
routing decisions — no other agent calls another agent directly. All other
agents simply do their job and hand control back to the coordinator.
"""

from state import AgentState


def coordinator(state: AgentState) -> AgentState:
    """Decide the next step in the research pipeline based on current state.

    Input : state (AgentState) — the full shared state so far
    Action: Inspects which of research_data/summary/analysis/final_report are
            already populated, and whether a prior step failed, then sets
            state["next_step"] accordingly.
    Output: Returns state with state["next_step"] set to exactly one of:
            "research" | "summarize" | "analyze" | "report" | "done"
    """
    try:
        if state.get("status") == "error":
            state["next_step"] = "done"
            return state

        if not state.get("research_data"):
            state["next_step"] = "research"
        elif not state.get("summary"):
            state["next_step"] = "summarize"
        elif not state.get("analysis"):
            state["next_step"] = "analyze"
        elif not state.get("final_report"):
            state["next_step"] = "report"
        else:
            state["next_step"] = "done"
            state["status"] = "done"

        if state["next_step"] != "done":
            state["status"] = "in_progress"

    except Exception as e:
        state["status"] = "error"
        state["error_message"] = f"[coordinator] {str(e)}"
        state["next_step"] = "done"

    return state
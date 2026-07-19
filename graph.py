"""LangGraph graph definition for Cortex Scholar.

This is the ONLY file that constructs the StateGraph, adds nodes, or defines
edges. Routing decisions are made by the coordinator node (see
agents/coordinator.py) — this file simply reads state["next_step"] and wires
the conditional routing accordingly. No agent node ever calls another agent
node directly; every agent loops back to the coordinator when it finishes.
"""

from langgraph.graph import StateGraph, END

from state import AgentState
from agents.coordinator import coordinator
from agents.researcher import research_topic
from agents.summarizer import summarize_research
from agents.analyzer import analyze_research
from agents.report import generate_report


def _route_from_coordinator(state: AgentState) -> str:
    """Read state["next_step"] and return the matching node key for routing.

    Input : state (AgentState)
    Output: One of "research" | "summarize" | "analyze" | "report" | "done"
    """
    return state.get("next_step", "done")


def build_graph():
    """Build and compile the Cortex Scholar LangGraph pipeline.

    Nodes: coordinator, research, summarize, analyze, report.
    The coordinator is both the entry point and the routing hub — every
    agent node loops back to it after finishing, and it decides what runs
    next or ends the graph by setting state["next_step"].

    Output: A compiled LangGraph graph exposing .invoke(initial_state),
            to be imported and called from app.py.
    """
    graph = StateGraph(AgentState)

    graph.add_node("coordinator", coordinator)
    graph.add_node("research", research_topic)
    graph.add_node("summarize", summarize_research)
    graph.add_node("analyze", analyze_research)
    graph.add_node("report", generate_report)

    graph.set_entry_point("coordinator")

    graph.add_conditional_edges(
        "coordinator",
        _route_from_coordinator,
        {
            "research": "research",
            "summarize": "summarize",
            "analyze": "analyze",
            "report": "report",
            "done": END,
        },
    )

    graph.add_edge("research", "coordinator")
    graph.add_edge("summarize", "coordinator")
    graph.add_edge("analyze", "coordinator")
    graph.add_edge("report", "coordinator")

    return graph.compile()
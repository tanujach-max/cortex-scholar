"""LangGraph workflow definition for Cortex Scholar.

Builds and compiles the graph connecting Coordinator -> Researcher ->
Summarizer -> Analyzer -> Report. The coordinator is the entry point and
routing hub; every agent node loops back to it after finishing, and the
coordinator decides what runs next by setting state["next"].
"""

from langgraph.graph import END, StateGraph

from agents.analyzer import analyzer
from agents.coordinator import coordinator
from agents.report import report
from agents.researcher import researcher
from agents.summarizer import summarizer
from state import AgentState
from utils.config import *


def route_next(state: AgentState) -> str:
    """Read state["next"] and return the matching node key for routing.

    Input : state (AgentState)
    Output: one of "researcher" | "summarizer" | "analyzer" | "report" | "end"
    """
    return state.get("next", "end")


def build_graph():
    """Build and compile the Cortex Scholar LangGraph workflow.

    Nodes: coordinator, researcher, summarizer, analyzer, report.
    Output: A compiled LangGraph graph exposing .invoke(initial_state).
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("coordinator", coordinator)
    workflow.add_node("researcher", researcher)
    workflow.add_node("summarizer", summarizer)
    workflow.add_node("analyzer", analyzer)
    workflow.add_node("report", report)

    workflow.set_entry_point("coordinator")

    workflow.add_conditional_edges(
        "coordinator",
        route_next,
        {
            "researcher": "researcher",
            "summarizer": "summarizer",
            "analyzer": "analyzer",
            "report": "report",
            "end": END,
        },
    )

    workflow.add_edge("researcher", "coordinator")
    workflow.add_edge("summarizer", "coordinator")
    workflow.add_edge("analyzer", "coordinator")
    workflow.add_edge("report", "coordinator")

    return workflow.compile()


# Module-level compiled graph instance, so other files can simply do
# `from graph import graph` instead of calling build_graph() themselves.
graph = build_graph()
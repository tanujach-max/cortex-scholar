"""
app.py

Member 4 — Streamlit App

Clean, modern UI for Cortex Scholar. Collects a research topic, runs the
compiled LangGraph workflow, and displays the final Markdown report with
a download button.
"""

import streamlit as st

from graph import graph


def _make_initial_state(topic: str) -> dict:
    """
    Build the initial AgentState dict for a new research run.

    Input : topic - the research topic entered by the user.
    Output: A dict matching the AgentState shape with topic set and all
            other fields at their empty defaults.
    """
    return {
        "topic": topic,
        "search_results": [],
        "summary": "",
        "analysis": "",
        "report": "",
        "next": "",
    }


def _render_report(report: str) -> None:
    """
    Render the final report and provide a download button.

    Input : report - Markdown-formatted report string.
    Output: None. Writes directly to the Streamlit page.
    """
    st.markdown("---")
    st.markdown(report)
    st.download_button(
        label="📥 Download Report",
        data=report,
        file_name="cortex_scholar_report.md",
        mime="text/markdown",
    )


def main() -> None:
    """Render the Cortex Scholar Streamlit application."""
    st.set_page_config(page_title="Cortex Scholar", page_icon="🔎", layout="centered")

    st.title("🔎 Cortex Scholar")
    st.caption("Multi-Agent Research Assistant")

    with st.container():
        topic = st.text_input(
            "Enter a research topic",
            placeholder="e.g. The future of quantum computing",
        )
        research_clicked = st.button("🚀 Research", type="primary")

    if research_clicked:
        if not topic.strip():
            st.warning("Please enter a topic before starting research.")
            return

        initial_state = _make_initial_state(topic.strip())

        with st.spinner("Researching, summarizing, and analyzing..."):
            result_state = graph.invoke(initial_state)

        report = result_state.get("report", "")
        if report:
            st.success("Report generated successfully.")
            _render_report(report)
        else:
            st.error("No report was generated. Please try again.")


if __name__ == "__main__":
    main()
"""Streamlit UI for Cortex Scholar.

The only file allowed to import streamlit. Collects a research topic from
the user, runs it through the compiled LangGraph workflow, and displays the
resulting report with a download option. Contains no LLM calls, no prompt
text, and no agent logic of its own.
"""

import streamlit as st

from graph import graph

st.set_page_config(page_title="Cortex Scholar", page_icon="🔎", layout="centered")

st.title("🔎 Cortex Scholar")
st.caption("A Multi-Agent AI Research Assistant powered by LangGraph")

topic = st.text_input(
    "Enter a research topic",
    placeholder="e.g. Artificial Intelligence in Healthcare",
)

if st.button("Research", type="primary", disabled=not topic.strip()):
    with st.spinner("Researching your topic — this may take a minute..."):
        try:
            initial_state = {
                "topic": topic.strip(),
                "search_results": [],
                "summary": "",
                "analysis": "",
                "report": "",
                "next": "",
            }
            result = graph.invoke(initial_state)
            st.session_state["report"] = result.get("report", "")
            st.session_state["error"] = None
        except Exception as e:
            st.session_state["report"] = None
            st.session_state["error"] = str(e)

if st.session_state.get("error"):
    st.error(
        "Something went wrong while generating your report. "
        f"Details: {st.session_state['error']}"
    )

if st.session_state.get("report"):
    st.markdown("---")
    st.markdown(st.session_state["report"])
    st.download_button(
        label="Download report",
        data=st.session_state["report"],
        file_name="cortex_scholar_report.md",
        mime="text/markdown",
    )
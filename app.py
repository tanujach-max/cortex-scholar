"""Streamlit UI for Cortex Scholar.

The only file allowed to import streamlit. Collects a research topic from
the user, runs it through the compiled LangGraph workflow, and displays the
resulting report with a download option. Contains no LLM calls, no prompt
text, and no agent logic of its own — all agent/graph logic lives in
graph.py and agents/*, unchanged by this UI redesign.
"""

import base64
import os
from string import Template

import streamlit as st

from graph import graph

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STYLES_PATH = os.path.join(BASE_DIR, "styles", "style.css")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BG_LIGHT_PATH = os.path.join(ASSETS_DIR, "background_light.png")
BG_DARK_PATH = os.path.join(ASSETS_DIR, "background_dark.png")

st.set_page_config(page_title="Cortex Scholar", page_icon="📚", layout="wide")

if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False
if "show_learn_more" not in st.session_state:
    st.session_state["show_learn_more"] = False


# ----------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------
def get_theme(dark_mode: bool) -> dict:
    """Return the color/token dictionary for the current mode.

    Input : dark_mode (bool)
    Output: dict of CSS variable name -> value, used to template style.css
    """
    if dark_mode:
        return {
            "sky_bottom": "#0f1a15",
            "card_bg": "rgba(28, 42, 35, 0.55)",
            "card_border": "rgba(150, 190, 160, 0.18)",
            "text_main": "#eaf3ec",
            "text_soft": "#c3d6c6",
            "text_muted": "#93ac97",
            "input_bg": "rgba(28, 42, 35, 0.65)",
            "input_text": "#eaf3ec",
            "input_placeholder": "#93ac97",
            "report_bg": "rgba(28, 42, 35, 0.85)",
            "accent": "#ef6f5b",
            "hero_fallback_bg": (
                "linear-gradient(160deg, #0d1a14 0%, #12241c 55%, #0a1f1c 100%)"
            ),
            "hero_scrim": "linear-gradient(180deg, rgba(10,20,16,0.15), rgba(10,20,16,0.55))",
        }
    return {
        "sky_bottom": "#f6f1e3",
        "card_bg": "rgba(255, 255, 255, 0.5)",
        "card_border": "rgba(255, 255, 255, 0.7)",
        "text_main": "#1f3d2b",
        "text_soft": "#3d5847",
        "text_muted": "#5c7263",
        "input_bg": "rgba(255, 255, 255, 0.82)",
        "input_text": "#1f3d2b",
        "input_placeholder": "#7c9284",
        "report_bg": "rgba(255, 255, 255, 0.85)",
        "accent": "#ef6f5b",
        "hero_fallback_bg": (
            "linear-gradient(160deg, #dff0e6 0%, #eaf3e2 55%, #f6f1e3 100%)"
        ),
        "hero_scrim": "linear-gradient(180deg, rgba(255,255,255,0.05), rgba(246,241,227,0.35))",
    }


def load_css(theme: dict) -> None:
    """Load styles/style.css, fill in the theme's $variables, and inject it.

    Input : theme (dict) — from get_theme()
    Output: none. Injects a single <style> block via st.markdown.
    """
    with open(STYLES_PATH, "r", encoding="utf-8") as css_file:
        template = Template(css_file.read())
    filled_css = template.safe_substitute(theme)
    st.markdown(f"<style>{filled_css}</style>", unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Background image loading (no SVG — real photo/illustration only)
# ----------------------------------------------------------------------
def _encode_image(path: str) -> str:
    """Base64-encode an image file for embedding as an <img> data URI."""
    with open(path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def load_background_image(dark_mode: bool) -> str:
    """Return an <img> tag for the hero background, or "" if not present.

    Input : dark_mode (bool)
    Action: Looks for assets/background_light.png or background_dark.png.
            Does NOT fall back to any drawn illustration — per project
            requirements, only real images are used here. If the file is
            missing, the hero falls back to a plain CSS gradient (defined
            in style.css as $hero_fallback_bg) so the page still renders
            cleanly while images are being added.
    Output: HTML <img> string, or "" if the asset file doesn't exist.
    """
    asset_path = BG_DARK_PATH if dark_mode else BG_LIGHT_PATH
    if os.path.isfile(asset_path):
        encoded = _encode_image(asset_path)
        return f'<img class="hero-bg" src="data:image/png;base64,{encoded}" alt="" />'
    return ""


# ----------------------------------------------------------------------
# Render helpers
# ----------------------------------------------------------------------
def render_navbar() -> None:
    """Render the sticky floating glass navbar."""
    st.markdown(
        '<div class="nav-bar">'
        '<div class="nav-brand">🌿 Cortex Scholar</div>'
        '<div class="nav-links">'
        '<span class="nav-link">Research</span>'
        '<span class="nav-link">Reports</span>'
        '<span class="nav-link">About</span>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def render_hero_text() -> None:
    """Render the large heading and subtitle."""
    st.markdown(
        '<div class="hero-title">Where Curiosity<br>Meets Clarity.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">A calm AI-powered research assistant '
        "that searches, analyzes, compares sources, and generates "
        "structured reports.</div>",
        unsafe_allow_html=True,
    )


def render_features() -> None:
    """Render the three glass feature cards, below the hero section."""
    st.markdown('<div class="features-section">', unsafe_allow_html=True)
    st.markdown(
        '<div class="feature-row">'
        '<div class="feature-card"><div class="feature-emoji">🔍</div>'
        '<div class="feature-title">Deep Research</div>'
        '<div class="feature-desc">Gathers sources across the web on any topic.</div></div>'
        '<div class="feature-card"><div class="feature-emoji">🧠</div>'
        '<div class="feature-title">Smart Analysis</div>'
        '<div class="feature-desc">Compares sources and surfaces key insights.</div></div>'
        '<div class="feature-card"><div class="feature-emoji">📄</div>'
        '<div class="feature-title">Beautiful Reports</div>'
        '<div class="feature-desc">Delivers a structured, readable summary.</div></div>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render a small footer line under the report section."""
    st.markdown(
        '<div class="app-footer">Cortex Scholar — a multi-agent research '
        "assistant built with LangGraph.</div>",
        unsafe_allow_html=True,
    )


def render_report(report_text: str) -> None:
    """Render the generated report in a glass, fade-in container.

    Input : report_text (str, markdown)
    Output: none. Renders the report, a Download button, and a copy
            block using Streamlit's built-in code-block copy icon
            (real clipboard copy needs JavaScript, which this project
            intentionally avoids).
    """
    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    st.markdown(report_text)
    st.markdown("</div>", unsafe_allow_html=True)

    st.download_button(
        label="⬇ Download Report",
        data=report_text,
        file_name="cortex_scholar_report.md",
        mime="text/markdown",
    )

    with st.expander("📋 Copy Report"):
        st.caption("Click the copy icon in the top-right corner of the box below.")
        st.code(report_text, language="markdown")


def run_research(topic: str) -> None:
    """Invoke the compiled graph for a topic and store the result/error.

    Input : topic (str)
    Output: none. Writes st.session_state["report"] and ["error"].
    """
    with st.spinner("Gathering sources and thinking it through..."):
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


# ----------------------------------------------------------------------
# Page assembly
# ----------------------------------------------------------------------
theme = get_theme(st.session_state["dark_mode"])
load_css(theme)

background_img_html = load_background_image(st.session_state["dark_mode"])

st.markdown('<div class="hero-section">', unsafe_allow_html=True)
if background_img_html:
    st.markdown(background_img_html, unsafe_allow_html=True)
st.markdown('<div class="hero-scrim"></div>', unsafe_allow_html=True)
st.markdown('<div class="hero-inner">', unsafe_allow_html=True)

nav_left, nav_toggle = st.columns([6, 1])
with nav_toggle:
    dark_mode = st.toggle(
        "🌙" if not st.session_state["dark_mode"] else "☀️",
        value=st.session_state["dark_mode"],
        key="dark_mode_toggle",
    )
    if dark_mode != st.session_state["dark_mode"]:
        st.session_state["dark_mode"] = dark_mode
        st.rerun()

render_navbar()
render_hero_text()

st.markdown('<div class="cta-row">', unsafe_allow_html=True)
cta_col1, cta_col2 = st.columns(2)
with cta_col1:
    start_clicked = st.button("Start Researching  →", type="primary", use_container_width=True)
with cta_col2:
    learn_clicked = st.button("Learn More", type="secondary", use_container_width=True)
    if learn_clicked:
        st.session_state["show_learn_more"] = not st.session_state["show_learn_more"]
st.markdown("</div>", unsafe_allow_html=True)

if st.session_state["show_learn_more"]:
    st.markdown(
        '<div class="learn-more-box">Cortex Scholar runs a small team of AI '
        "agents behind the scenes: one researches your topic across the web, "
        "one summarizes what it finds, one analyzes and compares the sources, "
        "and one writes up the final structured report — all coordinated "
        "automatically by a LangGraph workflow.</div>",
        unsafe_allow_html=True,
    )

st.markdown('<div class="search-wrap">', unsafe_allow_html=True)
topic = st.text_input(
    "Search any research topic...",
    placeholder="Search any research topic...",
    label_visibility="collapsed",
)
st.markdown("</div>", unsafe_allow_html=True)

if start_clicked and topic.strip():
    run_research(topic)
elif start_clicked and not topic.strip():
    st.session_state["error"] = "Please enter a research topic first."

st.markdown("</div></div>", unsafe_allow_html=True)  # close hero-inner, hero-section

render_features()

if st.session_state.get("error"):
    st.error(f"Something went wrong: {st.session_state['error']}")

if st.session_state.get("report"):
    render_report(st.session_state["report"])
    render_footer()
"""Streamlit UI for Cortex Scholar.

The only file allowed to import streamlit. Collects a research topic from
the user, runs it through the compiled LangGraph workflow, and displays the
resulting report with a download option. Contains no LLM calls, no prompt
text, and no agent logic of its own — all agent/graph logic lives in
graph.py and the agent modules, unchanged by this UI update.

NAVIGATION NOTE (no JavaScript, as required):
"Research" / "Reports" / "About" and the "Learn More" button are real
HTML <a href="#id"> anchor links, not Streamlit buttons. Native browser
anchor scrolling needs no JS at all — combined with `scroll-behavior:
smooth` and `scroll-margin-top` in style.css, this gives working,
smooth, JS-free navigation. "Start Researching" stays a real
st.button(), since it has to trigger actual Python logic.

STICKY NAVBAR NOTE:
The navbar is rendered in its own top-level st.container(key="navbar"),
BEFORE and OUTSIDE the hero container, not nested inside it. This is
required for `position: sticky` to keep working for the entire page
scroll — CSS sticky stops working once any ancestor has
`overflow: hidden`, which the hero needs to contain its background
image. The visual trade-off: the navbar now sits as a glass bar just
above the hero image, rather than floating directly on top of the
illustration as before.

REPORT BOX NOTE:
render_report() uses st.container(key="report_box") rather than a
hand-written <div> spanning multiple st.markdown() calls — the latter
doesn't actually nest in Streamlit (each st.markdown() is its own
isolated HTML fragment), which was silently breaking the dark-mode
text color overrides here before (the report text was never really
"inside" .report-box, so the CSS color rules never matched it).

NAVBAR MARKUP NOTE:
render_navbar()'s HTML is built as ONE unindented string (not an
indented triple-quoted block). Streamlit's st.markdown() runs content
through a Markdown parser before HTML, and Markdown treats any line
indented 4+ spaces as a literal code block — that will silently print
raw tags instead of rendering the navbar. Keep this single-line,
zero-indent style for any future HTML edits here.
"""

import base64
from pathlib import Path
from string import Template

import streamlit as st

from graph import graph

try:
    from PIL import Image

    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

BASE_DIR = Path(__file__).parent
STYLES_PATH = BASE_DIR / "styles" / "style.css"
ASSETS_DIR = BASE_DIR / "assets"
BG_LIGHT_PATH = ASSETS_DIR / "background_light.png"
BG_DARK_PATH = ASSETS_DIR / "background_dark.png"

DEFAULT_HERO_RATIO = 2.4  # used only if Pillow or the image file is unavailable

st.set_page_config(page_title="Cortex Scholar", page_icon="📚", layout="wide")

if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False


# ----------------------------------------------------------------------
# Image helpers
# ----------------------------------------------------------------------
def get_base64(path: Path) -> str:
    """Read a file from disk and return its base64-encoded string."""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def image_to_data_uri(path: Path, mime: str = "image/png") -> str:
    """Convert a local image file into a data URI usable in CSS.

    Input : path (Path), mime (str)
    Output: "data:<mime>;base64,<data>" URI, or "" if the file is missing.
    """
    if not path.is_file():
        return ""
    return f"data:{mime};base64,{get_base64(path)}"


def get_image_aspect_ratio(path: Path) -> float:
    """Return an image's real width/height ratio so the hero container can
    be shaped to match it exactly, avoiding unwanted cropping.

    Input : path (Path)
    Output: float — width / height, or DEFAULT_HERO_RATIO as a fallback.
    """
    if not PIL_AVAILABLE or not path.is_file():
        return DEFAULT_HERO_RATIO
    try:
        with Image.open(path) as img:
            width, height = img.size
            return width / height
    except Exception:
        return DEFAULT_HERO_RATIO


# ----------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------
def get_theme(dark_mode: bool) -> dict:
    """Return the color/token dictionary for the current mode.

    Input : dark_mode (bool)
    Output: dict of CSS variable name -> value, used to template style.css.
    """
    bg_path = BG_DARK_PATH if dark_mode else BG_LIGHT_PATH
    data_uri = image_to_data_uri(bg_path)
    hero_ratio = get_image_aspect_ratio(bg_path)

    if data_uri:
        hero_background = f"url('{data_uri}')"
    else:
        st.warning(
            f"Background image not found at: {bg_path}. "
            "Showing a fallback gradient instead."
        )
        hero_background = (
            "linear-gradient(160deg, #0d1a14 0%, #12241c 55%, #0a1f1c 100%)"
            if dark_mode
            else "linear-gradient(160deg, #dff0e6 0%, #eaf3e2 55%, #f6f1e3 100%)"
        )

    if dark_mode:
        theme = {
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
            "hero_scrim": "linear-gradient(180deg, rgba(10,20,16,0.20), rgba(10,20,16,0.62))",
        }
    else:
        theme = {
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
            "hero_scrim": "linear-gradient(180deg, rgba(255,255,255,0.08), rgba(246,241,227,0.45))",
        }

    theme["hero_background"] = hero_background
    theme["hero_ratio"] = f"{hero_ratio:.4f}"
    return theme


def load_css(theme: dict) -> None:
    """Load styles/style.css, fill in the theme's $variables, and inject it."""
    css = Template(STYLES_PATH.read_text(encoding="utf-8")).safe_substitute(theme)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Render helpers
# ----------------------------------------------------------------------
def render_navbar(dark_mode: bool) -> bool:
    """Render responsive sticky navbar.

    IMPORTANT: this HTML must stay a single unindented string — see the
    NAVBAR MARKUP NOTE in the module docstring. An indented triple-quoted
    string here gets treated as a Markdown code block and prints raw
    tags instead of rendering.
    """

    nav_col, toggle_col = st.columns([8, 1], vertical_alignment="center")

    with nav_col:
        st.markdown(
            '<div class="nav-inner">'
            '<div class="nav-brand">🌿 Cortex Scholar</div>'
            '<div class="nav-links">'
            '<a class="nav-link" href="#search-section">Research</a>'
            '<a class="nav-link" href="#report-section">Reports</a>'
            '<a class="nav-link" href="#about-section">About</a>'
            "</div></div>",
            unsafe_allow_html=True,
        )

    with toggle_col:
        new_dark_mode = st.toggle(
            "🌙" if not dark_mode else "☀️",
            value=dark_mode,
            key="dark_mode_toggle",
            label_visibility="collapsed",
        )

    return new_dark_mode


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


def render_about() -> None:
    """Render the About section: description + AI workflow, inside a
    real glass card.

    Uses st.container(key="about") rather than a hand-written <div>
    spanning multiple st.markdown() calls — the latter doesn't actually
    nest in Streamlit (each st.markdown() is its own isolated HTML
    fragment), which was silently breaking the centering/card styling
    here before.

    NOTE: the workflow order below (Research -> Source Collection ->
    Analysis -> Summarization -> Final Report) is descriptive copy, not
    the literal backend call order — the actual graph runs
    Researcher -> Summarizer -> Analyzer -> Report. Worth double
    checking which order you want shown here, since this section is
    purely presentational and doesn't affect graph.py either way.
    """
    with st.container(key="about"):
        st.markdown('<div id="about-section"></div>', unsafe_allow_html=True)
        st.markdown('<div class="about-title">About Cortex Scholar</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="about-text">Cortex Scholar is an AI-powered research '
            "assistant that automates the process of gathering, comparing, "
            "analyzing, and summarizing information from multiple reliable "
            "sources. Instead of manually searching dozens of websites, users "
            "simply enter a research topic and Cortex Scholar produces a "
            "structured report using multiple AI agents.</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="about-bullets">'
            '<div class="about-bullet">🤖<span>Multi-Agent Research</span></div>'
            '<div class="about-bullet">✅<span>Reliable Sources</span></div>'
            '<div class="about-bullet">🧠<span>AI Analysis</span></div>'
            '<div class="about-bullet">📄<span>Structured Reports</span></div>'
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown('<div class="about-subheading">AI Workflow</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="workflow-row">'
            '<div class="workflow-step">🔎<span>Research Agent</span></div>'
            '<div class="workflow-arrow">→</div>'
            '<div class="workflow-step">🌐<span>Source Collection</span></div>'
            '<div class="workflow-arrow">→</div>'
            '<div class="workflow-step">🧠<span>Analysis Agent</span></div>'
            '<div class="workflow-arrow">→</div>'
            '<div class="workflow-step">📝<span>Summarization Agent</span></div>'
            '<div class="workflow-arrow">→</div>'
            '<div class="workflow-step">📄<span>Final Report</span></div>'
            "</div>",
            unsafe_allow_html=True,
        )


def render_footer() -> None:
    """Render a minimal, single-line footer — copyright only."""
    st.markdown(
        '<div class="app-footer">'
        '<div class="footer-line">© 2026 Cortex Scholar</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def render_report(report_text: str) -> None:
    """Render the generated report in a glass, fade-in container.

    Input : report_text (str, markdown)
    Output: none. Renders a heading, the report, a Download button, and
            a copy block using Streamlit's built-in code-block copy icon
            (real clipboard copy needs JavaScript, which this project
            intentionally avoids).

    Uses st.container(key="report_box") so the report markdown is a
    genuine DOM child of the styled box — a hand-written <div> spanning
    separate st.markdown() calls does NOT nest in Streamlit, which was
    the actual cause of the dark-mode text-contrast bug (the CSS color
    overrides were never matching real content).
    """
    st.markdown('<div class="report-heading">Generated Research Report</div>', unsafe_allow_html=True)

    with st.container(key="report_box"):
        st.markdown(report_text)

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
    """Invoke the compiled graph for a topic and store the result/error."""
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

# Navbar: its own top-level container, OUTSIDE the hero, so `position:
# sticky` keeps working for the whole page (see module docstring).
with st.container(key="navbar"):
    new_dark_mode = render_navbar(st.session_state["dark_mode"])
    if new_dark_mode != st.session_state["dark_mode"]:
        st.session_state["dark_mode"] = new_dark_mode
        st.rerun()

with st.container(key="hero"):
    render_hero_text()

    st.markdown('<div id="search-section"></div>', unsafe_allow_html=True)
    topic = st.text_input(
        "Search any research topic...",
        placeholder="Search any research topic...",
        label_visibility="collapsed",
    )

    with st.container(key="cta_row"):
        cta_col1, cta_col2 = st.columns(2)
        with cta_col1:
            start_clicked = st.button(
                "Start Researching  →", type="primary", use_container_width=True
            )
        with cta_col2:
            st.markdown(
                '<a class="learn-more-link" href="#about-section">Learn More</a>',
                unsafe_allow_html=True,
            )

    if start_clicked and topic.strip():
        run_research(topic)
        st.markdown(
            '<meta http-equiv="refresh" content="0; url=#report-section">',
            unsafe_allow_html=True,
        )
    elif start_clicked and not topic.strip():
        st.session_state["error"] = "Please enter a research topic first."

    st.markdown('<div class="scroll-hint">⌄</div>', unsafe_allow_html=True)

render_features()
render_about()

with st.container(key="page_content"):
    st.markdown('<div id="report-section"></div>', unsafe_allow_html=True)

    if st.session_state.get("error"):
        st.error(f"Something went wrong: {st.session_state['error']}")

    if st.session_state.get("report"):
        render_report(st.session_state["report"])

render_footer()
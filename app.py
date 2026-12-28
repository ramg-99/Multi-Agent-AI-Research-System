"""Streamlit UI for the multi agent research system.

Run with:  streamlit run app.py
"""
import html
import re
import time
from datetime import datetime
from urllib.parse import urlparse

import streamlit as st

from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

st.set_page_config(
    page_title="Research Desk",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- styling
# Transparent tints and explicit color pairs work in light and dark themes.
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&display=swap');

.block-container {
    max-width: 1080px;
    padding-top: 3rem;
    padding-bottom: 4rem;
}
h1, h2, h3, .display {
    font-family: 'Bricolage Grotesque', sans-serif !important;
}

/* Hero banner */
.hero {
    position: relative;
    overflow: hidden;
    border-radius: 28px;
    padding: 3rem 2.6rem;
    margin-bottom: 1.6rem;
    color: #ffffff;
    background: linear-gradient(120deg, #1B1F5E, #0F5E78, #0F766E, #312E81);
    background-size: 300% 300%;
    animation: drift 14s ease infinite;
}
.hero .display {
    font-size: clamp(2.3rem, 6vw, 4.2rem);
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.02em;
}
.hero p {
    max-width: 34rem;
    margin: 1rem 0 0;
    font-size: 1.1rem;
    color: #DCEFF2;
}
.orb {
    position: absolute;
    border-radius: 50%;
    border: 2px solid rgba(255, 255, 255, 0.18);
}
.orb.one { width: 260px; height: 260px; right: -60px; top: -80px; }
.orb.two { width: 160px; height: 160px; right: 110px; bottom: -90px; }

/* Agent tracker */
.track {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.9rem;
    margin: 1.4rem 0;
}
.stage {
    border-radius: 18px;
    padding: 1.1rem;
    border: 1px solid rgba(128, 128, 128, 0.28);
    background: rgba(128, 128, 128, 0.07);
}
.stage .icon { font-size: 1.7rem; }
.stage b {
    display: block;
    margin-top: 0.35rem;
    font-size: 1.08rem;
}
.stage small { opacity: 0.75; }
.bar {
    height: 5px;
    margin-top: 0.8rem;
    border-radius: 5px;
    background: rgba(128, 128, 128, 0.22);
    overflow: hidden;
}
.bar i { display: block; height: 100%; width: 0; }
.stage.running {
    border-color: #E8A317;
    background: rgba(232, 163, 23, 0.12);
}
.stage.running .bar i {
    width: 40%;
    background: #E8A317;
    animation: slide 1.3s ease-in-out infinite;
}
.stage.done {
    border-color: #14B8A6;
    background: rgba(20, 184, 166, 0.11);
}
.stage.done .bar i { width: 100%; background: #14B8A6; }
.stage.failed {
    border-color: #E0531F;
    background: rgba(224, 83, 31, 0.12);
}
.stage.failed .bar i { width: 100%; background: #E0531F; }

/* Summary numbers */
.stats {
    display: flex;
    flex-wrap: wrap;
    gap: 0.9rem;
    margin: 0.4rem 0 1.2rem;
}
.stat {
    flex: 1 1 150px;
    padding: 0.9rem 1.1rem;
    border-radius: 16px;
    background: rgba(99, 102, 241, 0.11);
}
.stat strong {
    display: block;
    font-size: 1.8rem;
    font-family: 'Bricolage Grotesque', sans-serif;
}
.stat span { opacity: 0.75; font-size: 0.9rem; }

/* Source cards */
.source {
    display: block;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
    border-radius: 14px;
    border: 1px solid rgba(128, 128, 128, 0.28);
    text-decoration: none !important;
    color: inherit !important;
    overflow-wrap: anywhere;
}
.source:hover, .source:focus-visible {
    border-color: #14B8A6;
    background: rgba(20, 184, 166, 0.09);
}
.source small { display: block; opacity: 0.65; }

/* Streamlit widgets */
[data-testid="stForm"] {
    border-radius: 20px;
    padding: 1.4rem;
}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    border-radius: 999px;
    font-weight: 600;
}
.stFormSubmitButton button, .stDownloadButton button {
    background: #0F766E;
    border-color: #0F766E;
    color: #ffffff;
}
.stFormSubmitButton button:hover, .stDownloadButton button:hover {
    background: #115E59;
    border-color: #115E59;
    color: #ffffff;
}

@keyframes drift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}
@keyframes slide {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(260%); }
}
@media (prefers-reduced-motion: reduce) {
    .hero, .stage.running .bar i { animation: none; }
}
@media (max-width: 760px) {
    .track { grid-template-columns: repeat(2, 1fr); }
    .hero { padding: 2rem 1.4rem; }
}
</style>
"""

EXAMPLES = [
    "AI in healthcare",
    "Green hydrogen in India",
    "Quantum computing",
    "Future of remote work",
]


# ---------------------------------------------------------------- agent steps
def to_text(output) -> str:
    """Turn a string, message object or list of content blocks into text."""
    content = getattr(output, "content", output)
    if isinstance(content, list):
        return "\n".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    return str(content)


def search(topic, results):
    prompt = f"Find recent, reliable and detailed information about: {topic}"
    result = build_search_agent().invoke({"messages": [("user", prompt)]})
    return to_text(result["messages"][-1])


def read(topic, results):
    prompt = (
        f"Based on the following search results about '{topic}', "
        f"pick the most relevant URL and scrape it for deeper content.\n\n"
        f"Search Results:\n{results['search_results'][:800]}"
    )
    result = build_reader_agent().invoke({"messages": [("user", prompt)]})
    return to_text(result["messages"][-1])


def write(topic, results):
    research = (
        f"SEARCH RESULTS : \n {results['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {results['scraped_content']}"
    )
    return to_text(writer_chain.invoke({"topic": topic, "research": research}))


def critique(topic, results):
    return to_text(critic_chain.invoke({"report": results["report"]}))


# key, icon, name, what it does, function
STEPS = [
    ("search_results", "🌐", "Search", "Finds sources", search),
    ("scraped_content", "📖", "Read", "Scrapes a page", read),
    ("report", "✍️", "Write", "Drafts the report", write),
    ("feedback", "🧐", "Review", "Critiques the draft", critique),
]


# ---------------------------------------------------------------- state
def init_state():
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("current", None)


def new_run(topic):
    run = {
        "topic": topic,
        "created": datetime.now().strftime("%d %b, %H:%M"),
        "results": {},
        "times": {},
        "failed": None,
        "error": None,
    }
    st.session_state.history.append(run)
    st.session_state.current = run
    return run


def use_example(text):
    st.session_state.topic_input = text


def open_run(index):
    st.session_state.current = st.session_state.history[index]


def clear_history():
    st.session_state.history = []
    st.session_state.current = None


# ---------------------------------------------------------------- pipeline
def draw_tracker(slot, run, running=None):
    cards = []
    for key, icon, name, detail, _ in STEPS:
        state, note = "", detail
        if run and key in run["results"]:
            state, note = "done", f"Done in {run['times'][key]:.0f}s"
        elif key == running:
            state, note = "running", "Working now"
        elif run and key == run["failed"]:
            state, note = "failed", "Stopped here"
        cards.append(
            f'<div class="stage {state}"><div class="icon">{icon}</div>'
            f"<b>{name}</b><small>{note}</small>"
            '<div class="bar"><i></i></div></div>'
        )
    slot.markdown(f'<div class="track">{"".join(cards)}</div>', unsafe_allow_html=True)


def execute(run, slot):
    """Run every step that has no result yet, so a failed run can resume."""
    run["failed"], run["error"] = None, None
    for key, _, name, _, step in STEPS:
        if key in run["results"]:
            continue
        draw_tracker(slot, run, running=key)
        start = time.time()
        try:
            with st.spinner(f"{name} agent is working. This can take a minute."):
                output = step(run["topic"], run["results"])
        except Exception as error:
            run["failed"] = key
            run["error"] = f"{type(error).__name__}: {error}"
            break
        run["results"][key] = output
        run["times"][key] = time.time() - start
        st.toast(f"{name} step finished", icon="✅")
    draw_tracker(slot, run)


# ---------------------------------------------------------------- result helpers
def find_links(run):
    text = " ".join(
        run["results"].get(key, "") for key in ("search_results", "scraped_content")
    )
    links = re.findall(r"https?://[^\s<>\"'\)\]]+", text)
    return list(dict.fromkeys(link.rstrip(".,;:*") for link in links))


def find_score(feedback):
    match = re.search(r"(\d+(?:\.\d+)?)\s*/\s*10\b", feedback)
    return match.group(0).replace(" ", "") if match else "n/a"


def full_document(run):
    parts = [f"# {run['topic']}", run["results"].get("report", "")]
    if "feedback" in run["results"]:
        parts += ["## Critic review", run["results"]["feedback"]]
    return "\n\n".join(parts)


def show_stats(run):
    results = run["results"]
    stats = [
        (len(results.get("report", "").split()), "words in report"),
        (len(find_links(run)), "links found"),
        (find_score(results.get("feedback", "")), "critic score"),
        (f"{sum(run['times'].values()):.0f}s", "total time"),
    ]
    boxes = "".join(
        f'<div class="stat"><strong>{value}</strong><span>{label}</span></div>'
        for value, label in stats
    )
    st.markdown(f'<div class="stats">{boxes}</div>', unsafe_allow_html=True)


def show_sources(run):
    links = find_links(run)
    if not links:
        st.info("The agents did not include any links in their answers.")
        return
    for link in links:
        domain = html.escape(urlparse(link).netloc)
        safe = html.escape(link)
        st.markdown(
            f'<a class="source" href="{safe}" target="_blank">'
            f"<b>{domain}</b><small>{safe}</small></a>",
            unsafe_allow_html=True,
        )


def show_results(run):
    if not run["results"]:
        return
    st.subheader(run["topic"])
    show_stats(run)
    tabs = st.tabs(["📄 Report", "🧐 Critic review", "🔗 Sources", "🗂️ Raw research"])
    missing = "This step has not finished."

    with tabs[0]:
        with st.container(border=True):
            st.markdown(run["results"].get("report", missing))
    with tabs[1]:
        with st.container(border=True):
            st.markdown(run["results"].get("feedback", missing))
    with tabs[2]:
        show_sources(run)
    with tabs[3]:
        with st.expander("Search results", expanded=True):
            st.markdown(run["results"].get("search_results", missing))
        with st.expander("Scraped content"):
            st.markdown(run["results"].get("scraped_content", missing))

    if "report" in run["results"]:
        left, right = st.columns(2)
        left.download_button(
            "Download as Markdown",
            data=full_document(run),
            file_name="research_report.md",
            mime="text/markdown",
        )
        right.download_button(
            "Download as text",
            data=full_document(run),
            file_name="research_report.txt",
            mime="text/plain",
        )


def show_sidebar():
    with st.sidebar:
        st.header("Your research")
        history = st.session_state.history
        if not history:
            st.caption("Topics you research in this session appear here.")
        for index in range(len(history) - 1, -1, -1):
            run = history[index]
            st.button(
                run["topic"][:40],
                key=f"history_{index}",
                help=f"Started {run['created']}",
                on_click=open_run,
                args=(index,),
            )
        if history:
            st.button("Clear history", on_click=clear_history)
        st.divider()
        st.subheader("How it works")
        for _, icon, name, detail, _ in STEPS:
            st.markdown(f"{icon} **{name}**: {detail.lower()}")


# ---------------------------------------------------------------- page
def main():
    init_state()
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="hero"><div class="orb one"></div><div class="orb two"></div>'
        '<div class="display">Research Desk</div>'
        "<p>Type a topic and watch four agents search, read, write and review "
        "a report for you.</p></div>",
        unsafe_allow_html=True,
    )

    with st.form("research_form"):
        topic = st.text_input(
            "What do you want to research?",
            key="topic_input",
            placeholder="e.g. Solid-state batteries in electric vehicles",
        )
        submitted = st.form_submit_button("🚀 Start research")

    for column, example in zip(st.columns(len(EXAMPLES)), EXAMPLES):
        column.button(example, on_click=use_example, args=(example,))

    slot = st.empty()

    if submitted and topic.strip():
        execute(new_run(topic.strip()), slot)
    elif submitted:
        st.warning("Type a topic first.")

    run = st.session_state.current
    draw_tracker(slot, run)

    if run and run["error"]:
        st.error("The run stopped early. Check your API keys and connection.")
        st.code(run["error"])
        if st.button("Resume from the failed step"):
            execute(run, slot)
            st.rerun()

    if run:
        show_results(run)

    show_sidebar()


main()

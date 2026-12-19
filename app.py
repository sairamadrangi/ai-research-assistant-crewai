"""
app.py
Streamlit front-end. Run with:  streamlit run app.py
The CrewAI workflow runs in a background thread; this script only polls
a shared status dict, so the status shown always reflects real progress.
"""
import threading
import time

import streamlit as st

from agents import ConfigError  # noqa: F401  (kept for clarity)
from crew import AGENT_KEYS, run_research
from pdf_generator import generate_pdf

st.set_page_config(page_title="AI Research Assistant", page_icon="🔎", layout="wide")

AGENT_LABELS = {
    "research": "S.S.Rajamouli(Senior Research Specialist)",
    "analysis": "Sukumar(Lead Research Analyst)",
    "factcheck": "Koratala Siva(Verification Specialist)",
    "writer": "Trivikram Srinivas(Chief Report Writer)",
}
STATUS_ICON = {"waiting": "⏳ Waiting", "working": "🔄 Working...",
               "completed": "✅ Completed", "failed": "❌ Failed"}

# ---------- Header ----------
st.title("🔎 AI Research Assistant")
st.caption("A team of four AI agents researches your topic, analyses it, "
           "fact-checks it and writes a professional report.")

# ---------- Session state ----------
st.session_state.setdefault("result", None)
st.session_state.setdefault("running", False)

# ---------- Input ----------
topic = st.text_input("Research topic", placeholder="e.g. Impact of AI on healthcare diagnostics")
go = st.button("Generate Research Report", type="primary",
               disabled=st.session_state.running or not topic.strip())

status_box = st.container()
progress_bar = st.empty()


def render_status(placeholders, statuses):
    """Redraw the four agent status lines and the progress bar."""
    for key in AGENT_KEYS:
        placeholders[key].markdown(f"**{AGENT_LABELS[key]}** — {STATUS_ICON[statuses[key]]}")
    done = sum(1 for k in AGENT_KEYS if statuses[k] == "completed")
    progress_bar.progress(done / len(AGENT_KEYS), text=f"{done}/4 agents completed")


# ---------- Run workflow ----------
if go:
    st.session_state.running = True
    st.session_state.result = None

    statuses = {k: "waiting" for k in AGENT_KEYS}
    lock = threading.Lock()
    holder = {"result": None, "error": None, "done": False}

    def on_status(key, status):
        """Called from the worker thread (does NOT touch Streamlit)."""
        with lock:
            statuses[key] = status

    def worker():
        try:
            holder["result"] = run_research(topic, on_status)
        except Exception as exc:  # noqa: BLE001
            holder["error"] = str(exc)
        finally:
            holder["done"] = True

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()

    with status_box:
        st.subheader("Agent Execution Team ")
        placeholders = {k: st.empty() for k in AGENT_KEYS}

    # Poll the shared dict until the worker finishes
    while not holder["done"]:
        with lock:
            snapshot = dict(statuses)
        render_status(placeholders, snapshot)
        time.sleep(1)

    with lock:
        snapshot = dict(statuses)
    render_status(placeholders, snapshot)

    st.session_state.running = False
    if holder["error"]:
        st.error(holder["error"])
    else:
        st.session_state.result = holder["result"]
        st.rerun()  # re-enable the button and show results below

# ---------- Show results ----------
res = st.session_state.result
if res:
    st.success("Research report generated.")
    tab_report, tab_sources, tab_details = st.tabs(["📄 Report", "🔗 Sources", "🧩 Agent outputs"])

    with tab_report:
        st.markdown(res["report"])
        # PDF is built from the report text
        pdf_bytes = generate_pdf(res["topic"], res["report"])
        st.download_button("⬇️ Download PDF", data=pdf_bytes,
                           file_name="research_report.pdf", mime="application/pdf")

    with tab_sources:
        if res["sources"]:
            for i, s in enumerate(res["sources"], 1):
                st.markdown(f"{i}. [{s['title']}]({s['url']})")
        else:
            st.warning("No source links were found in the report.")

    with tab_details:
        with st.expander("Research Agent output"):
            st.markdown(res["research"])
        with st.expander("Analysis Agent output"):
            st.markdown(res["analysis"])
        with st.expander("Fact-Checker Agent output"):
            st.markdown(res["factcheck"])
"""
Streamlit UI.   Run:  streamlit run app.py

Tab 1: ask, draft or compare over the SEC filings, then redo the result from sources you pick.
Tab 2: upload one PDF (kept in memory for this session only) and ask or draft from it.
"""

import streamlit as st

import agent
import rag

ROUTES = {
    "lookup": "Manager → Search Agent",
    "draft_new": "Manager → Drafter (from scratch, no search)",
    "draft_adapt": "Manager → Drafter (from the named company's filings)",
    "compare": "Manager → Peer Selector → 3 parallel comparisons → Comparator",
}
EXAMPLES = ("What did Hoth Therapeutics disclose in their 8-K?",
            "What does Catalyst Crew disclose that Hoth is missing?",
            "Write a new AI risk disclosure section for a fintech company")


def safe(text: str) -> str:
    """Streamlit reads $...$ as maths, which garbles dollar amounts."""
    return text.replace("$", "\\$")


def attempt(label: str, function, *args):
    """Run a slow step with a spinner. Expected problems are shown as a message, not a crash."""
    try:
        with st.spinner(label):
            return function(*args)
    except (RuntimeError, FileNotFoundError, ValueError) as error:
        st.error(str(error))
        return None


def show_output(text: str, kind: str, key: str) -> None:
    st.markdown(safe(text))
    if kind != "lookup":
        st.download_button("Download as Markdown", text, f"{kind}.md", key=f"download_{key}")


def write_from(chunks: list[dict], request: str, kind: str) -> str:
    """Answer or draft from exactly these chunks."""
    if kind == "lookup":
        return agent.answer_from(chunks, request)
    draft = agent.draft_from(chunks, request)
    warnings = agent.check_draft(draft, chunks)
    return draft + ("\n\nCheck before use:\n" + "\n".join(f"- {w}" for w in warnings) if warnings else "")


def filings_tab() -> None:
    query = st.text_area("Ask a question, request a draft, or compare two companies", height=90,
                         placeholder=f"e.g. {EXAMPLES[1]}")
    if st.button("Run", type="primary"):
        if not query.strip():
            st.warning("Enter a request first.")
        elif result := attempt("Working. A local model can take a minute or more.", agent.run_query, query):
            st.session_state.result = result
            st.session_state.run = st.session_state.get("run", 0) + 1  # fresh checkboxes for each run
            st.session_state.pop("redo", None)

    result = st.session_state.get("result")
    if not result:
        st.caption("Try: " + " · ".join(EXAMPLES))
        return

    run = st.session_state.run
    st.caption(f"Route: {ROUTES[result['intent']]}")
    show_output(result["final_answer"], result["intent"], f"result_{run}")

    sources = result.get("search_results")
    if not sources:
        return
    st.divider()
    st.subheader("Sources")
    chosen = []
    for i, chunk in enumerate(sources):
        if st.checkbox(safe(f"{rag.label(chunk)} (score {chunk['score']:.2f})"), value=True, key=f"source_{run}_{i}"):
            chosen.append(chunk)
        with st.expander("Show text"):
            st.text(chunk["text"])

    kind = "lookup" if result["intent"] == "lookup" else "draft"
    change = st.text_input("New instruction (optional)", key=f"instruction_{run}")
    if st.button("Answer again from selected sources" if kind == "lookup" else "Draft from selected sources"):
        if not chosen:
            st.warning("Select at least one source.")
        elif text := attempt("Writing from your sources...", write_from, chosen, change.strip() or result["query"], kind):
            st.session_state.redo = (text, kind)
    if "redo" in st.session_state:
        show_output(*st.session_state.redo, f"redo_{run}")


def upload_tab() -> None:
    st.caption("The PDF is kept in memory for this session and is not added to the filings.")
    file = st.file_uploader("Upload a PDF", type=["pdf"])
    if not file:
        return
    if st.session_state.get("upload_id") != file.file_id:
        try:
            with st.spinner("Reading and indexing the PDF..."):
                st.session_state.upload = rag.index_upload(file.getvalue(), file.name)
        except Exception as error:  # a damaged or password-protected PDF can fail in many ways
            st.session_state.upload = None
            rag.log(f"[upload] {file.name}: {error!r}")
        st.session_state.upload_id = file.file_id
        st.session_state.pop("upload_output", None)
    index = st.session_state.upload
    if index is None:
        st.error("No text could be read from this PDF. It may be scanned, damaged or password-protected.")
        return

    st.success(f"Ready: {len(index.chunks)} passages")
    request = st.text_input("Your question, or what to draft from this document")
    left, right = st.columns(2)
    ask, draft = left.button("Ask"), right.button("Draft")
    kind = "lookup" if ask else "draft" if draft else None
    if kind and not request.strip():
        st.warning("Enter a question or instruction first.")
    elif kind:
        def work():
            return write_from(rag.retrieve(request, index=index), request, kind)
        if text := attempt("Working...", work):
            st.session_state.upload_output = (text, kind)
    if "upload_output" in st.session_state:
        show_output(*st.session_state.upload_output, "upload")


st.set_page_config(page_title="SEC Disclosure Assistant", layout="wide")
st.title("SEC AI Disclosure Assistant")
st.caption(f"Drafts and compares AI disclosures. Runs locally on {agent.OLLAMA_MODEL}. "
           "Have a lawyer review every draft before use.")

try:
    profiles = agent.company_profiles()
except (FileNotFoundError, ValueError) as problem:
    st.error(str(problem))
    st.stop()

with st.sidebar:
    st.subheader("Indexed companies")
    st.dataframe([{"Company": name, "Forms": ", ".join(sorted(p["forms"])), "AI passages": p["ai_chunks"]}
                  for name, p in sorted(profiles.items())], hide_index=True)
    st.caption("A company with 0 AI passages cannot be used for an AI comparison.")

filings, upload = st.tabs(["SEC filings", "Your own PDF"])
with filings:
    filings_tab()
with upload:
    upload_tab()

"""
The agent: Manager -> Search Agent | Drafter | Peer Selector -> Comparator.

    manager --lookup--> search_agent --------------------------------> END
            --draft---> drafter -------------------------------------> END
            --compare-> peer_selector --Send x3--> compare_dimension -> comparator -> END

Nodes return only the keys they change. That matters for `gaps_found`, where LangGraph ADDS
what each parallel branch returns: returning the whole state would add the findings twice.

Try it:  python agent.py "What did Hoth Therapeutics disclose in its 8-K?"
"""

import operator
import os
import re
import sys
from typing import Annotated, TypedDict

from langchain_ollama import ChatOllama
from langgraph.graph import END, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, ValidationError

import prompts
import rag
from rag import log

OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

DIMENSIONS = {
    "risk_factors": ("AI-related risk factors",
                     "risks and uncertainties from using or developing artificial intelligence"),
    "forward_looking_statements": ("Forward-looking statements about AI",
                                   "plans, expectations and forward-looking statements about artificial intelligence"),
    "financial_metrics": ("Financial figures related to AI",
                          "amount invested, revenue or cost related to artificial intelligence"),
}


class AgentState(TypedDict, total=False):
    query: str
    intent: str                     # lookup | draft_new | draft_adapt | compare
    companies: list[str]            # indexed companies in the query; for compare: target first
    unknown_companies: list[str]    # companies the user named that are not in the index
    target_company: str
    peer_company: str
    peer_reason: str                # why the peer was picked, when the user named none
    dimension: str                  # set for each parallel comparison branch
    gaps_found: Annotated[list[dict], operator.add]
    search_results: list[dict]
    draft_output: str
    warnings: list[str]             # points for a human to check
    final_answer: str


# ----------------------------------------------------------------------
# Local LLM
# ----------------------------------------------------------------------
class BadModelOutput(RuntimeError):
    """The model did not return JSON that fits the expected output model."""


def ask(prompt: prompts.Prompt, temperature: float = 0.0, **inputs) -> BaseModel:
    """Send JSON inputs to the model and return its answer as the prompt's output model.
    Ollama is given the JSON schema, the answer is validated, and one invalid answer is retried."""
    messages, problem = prompt.messages(**inputs), None
    for attempt in range(2):
        llm = ChatOllama(
            model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL,
            temperature=temperature + 0.2 * attempt,  # the same temperature could repeat the same mistake
            num_ctx=8192,  # Ollama's default can be too small, and it drops the overflow silently
            num_predict=2000, format=prompt.output.model_json_schema(),
        )
        try:
            text = llm.invoke(messages).content
        except Exception as error:
            raise RuntimeError(f"Could not get an answer from Ollama at {OLLAMA_BASE_URL}. Check that it is "
                               f"running and that '{OLLAMA_MODEL}' is pulled. Details: {error}") from error
        try:
            return prompt.output.model_validate_json(text)
        except ValidationError as error:
            problem = error
            log(f"[LLM] invalid {prompt.output.__name__} JSON, attempt {attempt + 1}")
    raise BadModelOutput("The model did not return a usable answer. Please try again.") from problem


# ----------------------------------------------------------------------
# Company names
# ----------------------------------------------------------------------
SUFFIXES = {"inc", "corp", "corporation", "co", "ltd", "llc", "plc", "de", "can", "the"}
# Words too general to identify a company, even together ("bank of", "artificial intelligence").
GENERIC = {"bank", "of", "the", "and", "artificial", "intelligence", "technology", "technologies",
           "solutions", "exchange", "traded", "global", "trust", "fund", "funds", "holdings", "group",
           "first", "national", "american", "capital", "financial"}
# Ordinary words that open a company name: fine in a phrase ("Eva Live"), not alone.
NOT_ALONE = GENERIC | {"royal", "catalyst", "tidal", "eva", "general", "united", "new"}
NICKNAMES = {"aitx": "artificial intelligence technology solutions", "bofa": "bank of america",
             "rbc": "royal bank of canada", "bmo": "bank of montreal"}


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", re.sub(r"['’]s\b", "", text.lower()))


def list_companies() -> list[str]:
    return sorted({c["company"] for c in rag.load_index().chunks if c["company"]})


def _aliases() -> dict[str, str]:
    """Every phrase that identifies exactly one company: its name without the legal suffix,
    shorter openings of that name, and common nicknames."""
    owners: dict[str, set[str]] = {}
    for company in list_companies():
        words = _words(company)
        owners.setdefault(" ".join(words), set()).add(company)
        while len(words) > 1 and words[-1] in SUFFIXES:
            words.pop()
        core = " ".join(words)
        owners.setdefault(core, set()).add(company)
        for n in range(1, len(words)):
            too_general = words[0] in NOT_ALONE if n == 1 else set(words[:n]) <= GENERIC
            if not too_general:
                owners.setdefault(" ".join(words[:n]), set()).add(company)
        for nickname, full_name in NICKNAMES.items():
            if core == full_name:
                owners.setdefault(nickname, set()).add(company)
    return {alias: next(iter(names)) for alias, names in owners.items() if len(names) == 1}


def find_companies(text: str) -> list[str]:
    """Indexed companies named in the text, in order. The longest name wins, whole words only."""
    remaining = f" {' '.join(_words(text))} "
    found = {}
    for alias, company in sorted(_aliases().items(), key=lambda item: -len(item[0])):
        position = remaining.find(f" {alias} ")
        if position >= 0:
            found[company] = min(position, found.get(company, position))
            remaining = remaining.replace(f" {alias} ", f" {'#' * len(alias)} ")
    return sorted(found, key=found.get)


def resolve_company(name: str) -> str:
    """The indexed company for a name typed by a user or another program, or a helpful error."""
    exact = [c for c in list_companies() if c.lower() == name.strip().lower()]
    found = exact or find_companies(name)
    if len(found) != 1:
        raise ValueError(f"'{name}' does not match one indexed company. Choose from: {', '.join(list_companies())}.")
    return found[0]


def _unknown_company(name: str, query: str) -> bool:
    """True if the model extracted a real-looking name that the user wrote but we do not have."""
    name = name.strip()
    return (bool(name) and name in query and name[0].isupper() and not find_companies(name)
            and not re.match(r"(?i)(my|our|your|a|an|the|this)\b", name)
            and not rag.AI_TERMS.fullmatch(name) and not set(_words(name)) <= GENERIC | {"ai", "sec"})


def _not_indexed(names: list[str]) -> str:
    return (f"{', '.join(names)}: no filings in this index. "
            f"Indexed companies: {', '.join(list_companies())}.")


# ----------------------------------------------------------------------
# Peer Selector: the non-retrieval tool (metadata only, no embeddings)
# ----------------------------------------------------------------------
def company_profiles() -> dict[str, dict]:
    profiles: dict[str, dict] = {}
    for chunk in rag.load_index().chunks:
        if chunk["company"]:
            p = profiles.setdefault(chunk["company"], {"forms": set(), "files": set(), "chunks": 0, "ai_chunks": 0})
            p["forms"].add(chunk["form_type"])
            p["files"].add(chunk["source_file"])
            p["chunks"] += 1
            p["ai_chunks"] += chunk["mentions_ai"]
    return profiles


def select_peers(company: str, max_peers: int = 3) -> list[dict]:
    """Rank other companies as benchmarks. Only those with AI text qualify, since the others
    cannot reveal a gap. Same form type comes first, then the amount of AI text."""
    profiles = company_profiles()
    if company not in profiles:
        return []
    peers = []
    for name, p in profiles.items():
        if name == company or not p["ai_chunks"]:
            continue
        shared = sorted(p["forms"] & profiles[company]["forms"])
        reason = f"{p['ai_chunks']} passages about AI"
        if shared:
            reason = f"also files Form {', '.join(shared)}, with {reason}"
        peers.append({"company": name, "same_form": bool(shared), "ai_passages": p["ai_chunks"],
                      "form_types": sorted(p["forms"]), "reason": reason})
    peers.sort(key=lambda p: (-p["same_form"], -p["ai_passages"], p["company"]))
    return peers[:max_peers]


# ----------------------------------------------------------------------
# Answering and drafting from sources (also used directly by the UI and MCP)
# ----------------------------------------------------------------------
def as_sources(chunks: list[dict]) -> list[dict]:
    """Chunks as JSON input for a prompt. Line breaks are removed so quotes are easy to copy."""
    return [{"id": i, "source": rag.label(c), "text": " ".join(c["text"].split())} for i, c in enumerate(chunks, 1)]


def answer_from(chunks: list[dict], question: str) -> str:
    """Grounded answer as text. Citations and the source list are written by code from the claims,
    and a claim without a real source is left out."""
    if not chunks:
        return prompts.NOT_FOUND
    reply = ask(prompts.ANSWER, 0.1, question=question, sources=as_sources(chunks))
    claims = []
    for claim in reply.claims:
        ids = sorted({n for n in claim.source_ids if 1 <= n <= len(chunks)})
        text = re.sub(r"\s*\[\d+\]", "", claim.text).strip()
        if ids and text:
            claims.append((text, ids))
        else:
            log(f"[Search Agent] left out a claim with no valid source: {claim.text}")
    if reply.status == "not_found" or not claims:
        return prompts.NOT_FOUND

    lines = [f"{text} {''.join(f'[{n}]' for n in ids)}" for text, ids in claims]
    answer = " ".join(lines) if len(lines) < 3 else "\n".join(f"- {line}" for line in lines)
    if reply.status == "partly_answered" and reply.missing_information.strip():
        answer += f"\n\nNot covered by the sources: {reply.missing_information.strip()}"
    cited = sorted({n for _, ids in claims for n in ids})
    sources = [f"- [{n}] {rag.label(chunks[n - 1])} ({chunks[n - 1]['source_file']})" for n in cited]
    return "\n".join([answer, "", "Sources:", "", *sources])


def draft_text(draft: prompts.Draft) -> str:
    """The JSON draft as Markdown."""
    def plain(text: str) -> str:
        return text.replace("**", "").strip().lstrip("#").strip()
    parts = [f"### {plain(draft.title)}"]
    parts += [f"**{plain(s.heading)}**\n\n{plain(s.body)}" for s in draft.sections]
    return "\n\n".join(parts)


def draft_from(chunks: list[dict], request: str) -> str:
    """Draft a disclosure modelled only on the given chunks."""
    return draft_text(ask(prompts.DRAFT_FROM_SOURCES, 0.4, request=request, sources=as_sources(chunks)))


# "[Your Company] relies on ...", "We invest ...": statements of fact about the company
COMPANY_FACT = re.compile(
    r"^(?:\[Your Company\]|We|The Company)\s+(?:also |currently |has |have )?"
    r"(?:use|utilize|leverage|rel(?:y|ie)|invest|employ|operate|maintain|implement|conduct|provide|"
    r"deploy|develop|depend|obtain|purchase|collect|process|integrate)(?:s|es|ed)?\b", re.I)


# "[Your Company] may use AI ...": hypothetical wording can mislead when it already happens
SOFT_FACT = re.compile(r"^(?:\[Your Company\]|We|The Company)\s+(?:may|might|could)\s+"
                       r"(?:use|utilize|leverage|rely on|purchase|obtain|deploy|employ)\b", re.I)


def _sentences(draft: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+|\n+", draft.replace("**", ""))


def assumed_facts(draft: str) -> list[str]:
    """Sentences that state a company fact with no placeholder to fill in, so it may be invented."""
    return [s for s in _sentences(draft) if COMPANY_FACT.search(s)
            and "[" not in s.replace(prompts.PLACEHOLDER, "")]


def check_draft(draft: str, chunks: list[dict] = ()) -> list[str]:
    """Automatic checks for the usual drafting mistakes. A warning is a prompt for human review."""
    warnings = []
    if prompts.PLACEHOLDER not in draft:
        warnings.append(f"The draft does not use {prompts.PLACEHOLDER}.")
    warnings += [f'Assumed fact, confirm or replace: "{s}"' for s in assumed_facts(draft)]
    if soft := [s for s in _sentences(draft) if SOFT_FACT.search(s)]:
        warnings.append(f'{len(soft)} sentence(s) say the company "may" use AI. If it already does, say so as fact. '
                        f'First one: "{soft[0]}"')
    if leaked := [c for c in find_companies(draft) if c in {s["company"] for s in chunks}]:
        warnings.append(f"The draft still names the source company: {', '.join(leaked)}.")
    pattern = r"\$\s?\d[\d,.]*\d|\b[A-Z][a-z]+ \d{1,2}, \d{4}\b"
    source_text = re.sub(r"\s+", " ", " ".join(c["text"] for c in chunks))
    if copied := sorted({v for v in re.findall(pattern, draft) if v in source_text}):
        warnings.append(f"Amounts or dates copied from the source: {', '.join(copied)}.")
    return warnings


# ----------------------------------------------------------------------
# Graph nodes
# ----------------------------------------------------------------------
def manager(state: AgentState) -> dict:
    """Decide the route. The model picks the intent; code confirms the companies.
    A caller that already knows the route (an MCP tool) sets it, and the model is not asked."""
    if state.get("intent"):
        return {}
    query = state["query"]
    try:
        route = ask(prompts.ROUTE, request=query)
    except BadModelOutput:
        log("[Manager] unreadable routing answer, using lookup")
        route = prompts.Route(intent="lookup", target_company="", reference_company="")

    companies = find_companies(query)
    named = [route.target_company, route.reference_company]
    # The text decides which companies are present; the model only decides which is the target.
    target = next(iter(find_companies(route.target_company)), None)
    if route.intent == "compare" and target in companies:
        companies = [target] + [c for c in companies if c != target]
    unknown = list(dict.fromkeys(n.strip() for n in named if _unknown_company(n, query)))

    log(f"[Manager] intent={route.intent} companies={companies} not indexed={unknown}")
    return {"intent": route.intent, "companies": companies, "unknown_companies": unknown}


def route_from_manager(state: AgentState) -> str:
    return {"lookup": "search_agent", "compare": "peer_selector"}.get(state["intent"], "drafter")


def _company_sources(query: str, company: str, top_n: int) -> list[dict]:
    """For an AI question, take the company's passages about AI first, then fill up with the rest.
    Otherwise a name like 'Artificial Intelligence Technology Solutions' wins on every page."""
    first = rag.retrieve(query, company, ai_only=True, top_n=top_n) if rag.mentions_ai(query, company) else []
    seen = {(c["source_file"], c["chunk_index"]) for c in first}
    rest = [c for c in rag.retrieve(query, company, top_n=top_n) if (c["source_file"], c["chunk_index"]) not in seen]
    return (first + rest)[:top_n]


def search_agent(state: AgentState) -> dict:
    query, companies = state["query"], state["companies"]
    if state["unknown_companies"] and not companies:
        return {"search_results": [], "final_answer": _not_indexed(state["unknown_companies"])}
    if companies:
        share = rag.TOP_N if len(companies) == 1 else max(2, rag.TOP_N // len(companies))
        results = [r for c in companies for r in _company_sources(query, c, share)]
    else:
        results = rag.retrieve(query)
    log(f"[Search Agent] {len(results)} sources")
    answer = answer_from(results, query)
    if state["unknown_companies"]:
        answer += "\n\n" + _not_indexed(state["unknown_companies"])
    return {"search_results": results, "final_answer": answer}


def drafter(state: AgentState) -> dict:
    """draft_new writes without searching. draft_adapt uses the named company's own text,
    and says so plainly when there is nothing suitable to adapt."""
    query, note, results = state["query"], "", []
    if state["intent"] == "draft_adapt":
        if not state["companies"]:
            missing = state["unknown_companies"]
            note = _not_indexed(missing) if missing else "No indexed company was named in the request."
        else:
            source = state["companies"][0]
            about_ai = rag.mentions_ai(query, source)
            results = rag.retrieve(query, company=source, ai_only=about_ai, top_n=3)
            if not results:
                note = f"The indexed filings of {source} contain no text about AI, so there is nothing to adapt."
        if note:
            note += " This draft was written from scratch instead."
            log(f"[Drafter] {note}")

    if results:
        draft = draft_from(results, query)
    else:
        request = query
        if state["intent"] == "draft_adapt":
            request += ("\n(No text from the named company is available. It is not the user's company, "
                        "so do not assume they share an industry.)")
        draft = draft_text(ask(prompts.DRAFT_NEW, 0.4, request=request))
    warnings = check_draft(draft, results)
    review = "Check before use:\n" + "\n".join(f"- {w}" for w in warnings) if warnings else ""
    return {"search_results": results, "draft_output": draft, "warnings": [note] * bool(note) + warnings,
            "final_answer": "\n\n".join(part for part in (note, draft, review) if part)}


def peer_selector(state: AgentState) -> dict:
    """Settle which two companies to compare. Never swap in another company for one we lack."""
    companies, unknown = state["companies"], state["unknown_companies"]
    if len(companies) < 2 and unknown:
        return {"final_answer": "Cannot run this comparison. " + _not_indexed(unknown)}
    if not companies:
        return {"final_answer": "Name at least one indexed company to compare. "
                                f"Indexed companies: {', '.join(list_companies())}."}
    if len(companies) >= 2:
        chosen = {"target_company": companies[0], "peer_company": companies[1]}
        if len(companies) > 2:
            chosen["warnings"] = [f"Only two companies are compared at a time. Left out: {', '.join(companies[2:])}."]
    else:
        peers = select_peers(companies[0], 1)
        if not peers:
            return {"final_answer": f"No other company in the index has AI disclosure to compare with {companies[0]}."}
        chosen = {"target_company": companies[0], "peer_company": peers[0]["company"],
                  "peer_reason": peers[0]["reason"]}
    log(f"[Peer Selector] {chosen['target_company']} vs {chosen['peer_company']}")
    return chosen


def fan_out(state: AgentState):
    """One independent parallel branch per dimension, or stop if there is nothing to compare."""
    if not state.get("peer_company"):
        return END
    return [Send("compare_dimension", {"dimension": key, "target_company": state["target_company"],
                                       "peer_company": state["peer_company"]}) for key in DIMENSIONS]


def _quote_is_real(quote: str, chunks: list[dict]) -> bool:
    words = " ".join(_words(quote))
    return len(words) >= 15 and any(words in " ".join(_words(c["text"])) for c in chunks)


def compare_dimension(state: AgentState) -> dict:
    title, search_text = DIMENSIONS[state["dimension"]]
    target, peer = state["target_company"], state["peer_company"]
    result = {"dimension": state["dimension"], "dimension_label": title, "gap": "", "peer_quote": "",
              "recommendation": "", "target_summary": "", "peer_summary": "", "sources": []}

    peer_chunks = rag.retrieve(search_text, company=peer, ai_only=True, top_n=3)
    if not peer_chunks:
        # Decided in code: without peer text about AI the model could only guess.
        return {"gaps_found": [{**result, "status": "insufficient_evidence",
                                "peer_summary": f"The indexed filings of {peer} contain no text about AI."}]}
    target_chunks = rag.retrieve(search_text, company=target, ai_only=True, top_n=3)
    result["sources"] = target_chunks + peer_chunks
    try:
        finding = ask(prompts.COMPARE, dimension=title,
                      target_company=target, target_sources=as_sources(target_chunks),
                      peer_company=peer, peer_sources=as_sources(peer_chunks)).model_dump()
    except BadModelOutput:
        log(f"[Comparator/{state['dimension']}] unreadable answer")
        return {"gaps_found": [{**result, "status": "insufficient_evidence",
                                "peer_summary": "The model gave no usable answer for this dimension."}]}

    if finding["status"] == "gap" and not _quote_is_real(finding["peer_quote"], peer_chunks):
        finding["status"], finding["peer_quote"] = "unverified_gap", ""
    log(f"[Comparator/{state['dimension']}] {finding['status']}")
    return {"gaps_found": [{**result, **finding}]}


STATUS_TEXT = {"gap": "Gap found", "no_gap": "No gap found", "insufficient_evidence": "Not enough evidence",
               "unverified_gap": "Possible gap, not verified (the quoted evidence was not in the filing)"}


def comparator(state: AgentState) -> dict:
    """Merge the three findings into one report."""
    target, peer = state["target_company"], state["peer_company"]
    findings = sorted(state["gaps_found"], key=lambda g: list(DIMENSIONS).index(g["dimension"]))
    lines = [f"## Gap analysis: {target} vs {peer}"]
    if state.get("peer_reason"):
        lines.append(f"Peer chosen automatically: {state['peer_reason']}.")
    lines += state.get("warnings", [])
    for g in findings:
        lines.append(f"### {g['dimension_label']}: {STATUS_TEXT[g['status']]}")
        fields = [(target, g["target_summary"]), (peer, g["peer_summary"])]
        if g["status"] in ("gap", "unverified_gap"):
            fields += [("Missing", g["gap"]), ("Evidence", f'"{g["peer_quote"]}"' if g["peer_quote"] else ""),
                       ("Suggestion", g["recommendation"])]
        lines += [f"- **{name}:** {value}" for name, value in fields if value]
    lines.append("This covers only the filings in this index, not everything either company has filed.")

    unique = {(c["source_file"], c["chunk_index"]): c for g in findings for c in g["sources"]}
    return {"search_results": list(unique.values()), "final_answer": "\n\n".join(lines)}


# ----------------------------------------------------------------------
# Graph
# ----------------------------------------------------------------------
def build_graph():
    graph = StateGraph(AgentState)
    for node in (manager, search_agent, drafter, peer_selector, compare_dimension, comparator):
        graph.add_node(node.__name__, node)
    graph.set_entry_point("manager")
    graph.add_conditional_edges("manager", route_from_manager, ["search_agent", "drafter", "peer_selector"])
    graph.add_conditional_edges("peer_selector", fan_out, ["compare_dimension", END])
    graph.add_edge("compare_dimension", "comparator")
    for last in ("search_agent", "drafter", "comparator"):
        graph.add_edge(last, END)
    return graph.compile()


GRAPH = build_graph()


def run_query(query: str, intent: str | None = None, companies: list[str] = ()) -> dict:
    """Run one request through the agent and return the final state.
    Pass an intent, and companies from resolve_company(), to skip the Manager's classification."""
    if not query.strip():
        raise ValueError("The request is empty.")
    state: AgentState = {"query": query.strip()}
    if intent:
        state |= {"intent": intent, "companies": list(companies), "unknown_companies": []}
    return GRAPH.invoke(state)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Usage: python agent.py "your question"')
    try:
        print(run_query(" ".join(sys.argv[1:]))["final_answer"])
    except (RuntimeError, FileNotFoundError, ValueError) as problem:
        sys.exit(f"Error: {problem}")
"""
RAG layer: settings, ingestion, vector index, retrieval subgraph, uploaded PDFs.

Build the index once, and again whenever the PDFs in Data/ change:
    python rag.py

Used by the rest of the project:
    retrieve(query, company=None, ai_only=False, index=None) -> list[dict]
    load_index()                 the saved SEC corpus
    index_upload(data, name)     a temporary in-memory index for one uploaded PDF

Every chunk and every search result has these keys:
    text, company, form_type, cik, filing_date, report_date, source_file,
    chunk_index, mentions_ai      (search results also have: score)
"""

import hashlib
import io
import json
import os
import re
import sys
import threading
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, TypedDict

import faiss
import numpy as np
from langgraph.graph import END, StateGraph

# ----------------------------------------------------------------------
# Settings (each can be overridden with an environment variable)
# ----------------------------------------------------------------------
DATA_DIR = Path(os.environ.get("SEC_DATA_DIR", Path(__file__).parent / "Data"))
STORE_DIR = Path(os.environ.get("SEC_STORE_DIR", DATA_DIR / "vector_store"))

EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
RERANKER_MODEL = os.environ.get("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")

CHUNK_SIZE = 1000        # characters
CHUNK_OVERLAP = 150
CANDIDATES = 20          # chunks fetched by vector search
TOP_N = 4                # chunks kept after reranking
MIN_RERANK_SCORE = 0.0   # relevance floor, used only when no company is given


def log(message: str) -> None:
    """Log to stderr. stdout must stay clean: a stdio MCP server uses it for its protocol."""
    print(f"  {message}", file=sys.stderr, flush=True)


# ----------------------------------------------------------------------
# Models: loaded on first use, once, even when graph branches run in parallel
# ----------------------------------------------------------------------
_lock = threading.RLock()
_cache: dict[str, Any] = {}


def _once(key: str, load):
    with _lock:
        if key not in _cache:
            _cache[key] = load()
        return _cache[key]


def _embedder():
    from sentence_transformers import SentenceTransformer
    return _once("embedder", lambda: SentenceTransformer(EMBEDDING_MODEL))


def _reranker():
    from sentence_transformers import CrossEncoder
    return _once("reranker", lambda: CrossEncoder(RERANKER_MODEL))


def warm_up() -> None:
    """Load the index and both models now instead of on the first request."""
    load_index()
    _embedder()
    _reranker()


def _embed(texts: list[str]) -> np.ndarray:
    vectors = _embedder().encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    return np.asarray(vectors, dtype=np.float32)


# ----------------------------------------------------------------------
# Text and metadata
# ----------------------------------------------------------------------
# e.g. 001_Global_X_Funds_Form_497_ck0001432353-20260305
FILENAME = re.compile(r"^\d{3}_(?P<company>.+?)_Form_(?P<form>[A-Za-z0-9\-]+)_(?P<rest>.+)$", re.I)
CIK_DATE = re.compile(r"ck(\d+)-(\d{4})(\d{2})(\d{2})", re.I)
REPORT_DATE = re.compile(r"earliest\s+event\s+reported\)?[\s:)]*([A-Z][a-z]+\s+\d{1,2}\s*,\s*\d{4})", re.I)

# Standard Form 8-K check-box text: identical in every filing, so it only adds noise.
BOILERPLATE = [
    re.compile(r"Check the appropriate box below.{0,1500}?13e-4\s*\(c\)\)", re.S),
    re.compile(r"Indicate by check mark whether the registrant is an emerging.{0,1200}?"
               r"Section\s+13\(a\)\s+of\s+the\s+Exchange\s+Act\.\s*[☐☒]?", re.S),
]
AI_TERMS = re.compile(r"\bAI\b|\b(?i:artificial[\s-]+intelligence|machine[\s-]+learning|"
                      r"generative\s+AI|large\s+language\s+models?)\b")


def mentions_ai(text: str, company: str = "") -> bool:
    """True if the text is about AI. The company's own name does not count, otherwise every
    page from 'Artificial Intelligence Technology Solutions Inc' would look like AI disclosure."""
    if company:
        name = r"\W+".join(re.escape(w) for w in re.findall(r"\w+", company))
        text = re.sub(name, " ", text, flags=re.I)
    return bool(AI_TERMS.search(text))


def filename_metadata(stem: str) -> dict:
    """Company, form type, and (when present) CIK and filing date, from the file name."""
    meta = {"company": "", "form_type": "", "cik": "", "filing_date": ""}
    match = FILENAME.match(stem)
    if not match:
        log(f"[warn] unexpected file name, metadata left blank: {stem}")
        return meta
    meta["company"] = match["company"].replace("_", " ").replace(".", "").strip()
    meta["form_type"] = match["form"]
    if found := CIK_DATE.search(match["rest"]):
        meta["cik"] = found[1]
        meta["filing_date"] = f"{found[2]}-{found[3]}-{found[4]}"
    return meta


def report_date(text: str) -> str:
    """The 8-K 'date of earliest event reported' as YYYY-MM-DD. This is not the filing date."""
    if found := REPORT_DATE.search(text):
        value = re.sub(r"\s+", " ", found[1]).replace(" ,", ",")
        try:
            return datetime.strptime(value, "%B %d, %Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def clean(text: str) -> str:
    text = text.replace("\xa0", " ")
    for pattern in BOILERPLATE:
        text = pattern.sub("\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\s*\n\s*", "\n", text).strip()


def split(text: str) -> list[str]:
    """Overlapping chunks that end at a line or sentence break where one is close enough."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            window = text[start:end]
            cut = max(window.rfind(". "), window.rfind("\n"))
            if cut > CHUNK_SIZE * 0.6:
                end = start + cut + 1
        if piece := text[start:end].strip():
            chunks.append(piece)
        if end == len(text):
            break
        start = end - CHUNK_OVERLAP
        # Begin the overlap on a whole word
        while start < end and not text[start - 1].isspace():
            start += 1
    return chunks


def label(chunk: dict) -> str:
    """One-line description of a source, e.g. 'Hoth Therapeutics Inc | 8-K | event 2026-05-15'."""
    if chunk["filing_date"]:
        date = f"filed {chunk['filing_date']}"
    elif chunk["report_date"]:
        date = f"event {chunk['report_date']}"
    else:
        date = "date unknown"
    return f"{chunk['company']} | {chunk['form_type']} | {date}"


# ----------------------------------------------------------------------
# Index: the same class serves the SEC corpus and an uploaded PDF
# ----------------------------------------------------------------------
@dataclass
class Index:
    chunks: list[dict]
    vectors: np.ndarray
    faiss_index: Any

    @classmethod
    def build(cls, chunks: list[dict]) -> "Index":
        # The source label is embedded with the text, so a chunk that never
        # names its company can still be found by company, form or date.
        vectors = _embed([f"{label(c)}\n{c['text']}" for c in chunks])
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        return cls(chunks, vectors, index)

    def search(self, vector: np.ndarray, k: int, company: str | None = None,
               ai_only: bool = False) -> list[dict]:
        """FAISS over everything; exact NumPy search over the small subset when filtered."""
        if company or ai_only:
            keep = [i for i, c in enumerate(self.chunks)
                    if (not company or c["company"].lower() == company.lower())
                    and (not ai_only or c["mentions_ai"])]
            if not keep:
                return []
            scores = self.vectors[keep] @ vector
            return [self.chunks[keep[i]] for i in np.argsort(-scores)[:k]]
        _, ids = self.faiss_index.search(vector.reshape(1, -1), min(k, len(self.chunks)))
        return [self.chunks[i] for i in ids[0] if i != -1]


def _make_chunks(text: str, meta: dict) -> list[dict]:
    return [{"text": piece, **meta, "chunk_index": i, "mentions_ai": mentions_ai(piece, meta["company"])}
            for i, piece in enumerate(split(clean(text)))]


def read_corpus() -> list[dict]:
    """Read every PDF in Data/. Unreadable files and exact duplicates are skipped and logged."""
    from pypdf import PdfReader

    files = sorted(DATA_DIR.glob("*.pdf"))
    if not files:
        raise FileNotFoundError(f"No PDFs found in {DATA_DIR}")
    chunks, seen = [], {}
    for path in files:
        try:
            text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
        except Exception as error:
            log(f"[skip] cannot read {path.name}: {error}")
            continue
        digest = hashlib.sha256(text.encode("utf-8", "ignore")).hexdigest()
        if digest in seen:
            log(f"[skip] {path.name} has the same text as {seen[digest]}")
            continue
        seen[digest] = path.name
        meta = filename_metadata(path.stem) | {"report_date": report_date(text), "source_file": path.name}
        chunks += _make_chunks(text, meta)
    log(f"{len(chunks)} chunks from {len(seen)} filings")
    return chunks


def ingest() -> Index:
    index = Index.build(read_corpus())
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index.faiss_index, str(STORE_DIR / "index.faiss"))
    (STORE_DIR / "chunks.json").write_text(json.dumps(index.chunks, ensure_ascii=False), encoding="utf-8")
    with _lock:
        _cache["index"] = index
    return index


def load_index() -> Index:
    def load():
        vectors_file, chunks_file = STORE_DIR / "index.faiss", STORE_DIR / "chunks.json"
        if not (vectors_file.exists() and chunks_file.exists()):
            raise FileNotFoundError("No index found. Build it first with: python rag.py")
        index = faiss.read_index(str(vectors_file))
        chunks = json.loads(chunks_file.read_text(encoding="utf-8"))
        if index.ntotal != len(chunks):
            raise ValueError("index.faiss and chunks.json do not match. Rebuild with: python rag.py")
        return Index(chunks, index.reconstruct_n(0, index.ntotal), index)
    return _once("index", load)


def index_upload(data: bytes, filename: str) -> Index | None:
    """Index one uploaded PDF in memory only. Returns None if it has no selectable text.
    pdfplumber is used here because it keeps multi-column pages in reading order."""
    import pdfplumber

    with pdfplumber.open(io.BytesIO(data)) as pdf:
        text = "\n".join(page.extract_text(layout=True) or "" for page in pdf.pages)
    meta = {"company": "Uploaded document", "form_type": filename, "cik": "", "filing_date": "",
            "report_date": report_date(text), "source_file": filename}
    chunks = _make_chunks(text, meta)
    return Index.build(chunks) if chunks else None


# ----------------------------------------------------------------------
# RAG subgraph: search -> rerank -> contextualize
# ----------------------------------------------------------------------
class RAGState(TypedDict, total=False):
    query: str
    company: str | None
    ai_only: bool
    top_n: int
    index: Any
    candidates: list[dict]
    ranked: list[tuple[dict, float]]
    results: list[dict]


def _search_node(state: RAGState) -> dict:
    vector = _embed([state["query"]])[0]
    return {"candidates": state["index"].search(vector, CANDIDATES, state["company"], state["ai_only"])}


def _rerank_node(state: RAGState) -> dict:
    found = state["candidates"]
    if not found:
        return {"ranked": []}
    scores = _reranker().predict([(state["query"], c["text"]) for c in found])
    ranked = sorted(zip(found, map(float, scores)), key=lambda pair: -pair[1])
    return {"ranked": ranked[: state["top_n"]]}


def _contextualize_node(state: RAGState) -> dict:
    """Attach scores. The relevance floor only applies to a search over all companies: with a
    company filter or a single uploaded PDF, the source is already known to be the right one."""
    whole_corpus = not state["company"] and state["index"] is _cache.get("index")
    return {"results": [{**chunk, "score": score} for chunk, score in state["ranked"]
                        if not whole_corpus or score >= MIN_RERANK_SCORE]}


def _build_subgraph():
    graph = StateGraph(RAGState)
    graph.add_node("search", _search_node)
    graph.add_node("rerank", _rerank_node)
    graph.add_node("contextualize", _contextualize_node)
    graph.set_entry_point("search")
    graph.add_edge("search", "rerank")
    graph.add_edge("rerank", "contextualize")
    graph.add_edge("contextualize", END)
    return graph.compile()


def retrieve(query: str, company: str | None = None, ai_only: bool = False,
             top_n: int = TOP_N, index: Index | None = None) -> list[dict]:
    """Best chunks for a query. company limits it to one company, ai_only to text about AI."""
    subgraph = _once("subgraph", _build_subgraph)
    return subgraph.invoke({"query": query, "company": company, "ai_only": ai_only, "top_n": top_n,
                            "index": index or load_index()})["results"]


if __name__ == "__main__":
    built = ingest()
    names = sorted({c["company"] for c in built.chunks if c["company"]})
    log(f"Saved to {STORE_DIR}")
    log(f"{len(names)} companies: {', '.join(names)}")

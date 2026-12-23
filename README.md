# SEC AI Disclosure Assistant

An agentic RAG assistant that answers questions about SEC filings, drafts AI disclosure sections, and
compares one company's AI disclosure with a peer's. It runs locally on Qwen2.5 7B through Ollama and is
available as a Streamlit app, a command line tool and an MCP server.

Drafts are a starting point. Have a lawyer review them before use.

## Files

| File | Purpose |
|---|---|
| `rag.py` | Settings, ingestion, FAISS index, RAG subgraph, uploaded PDFs |
| `prompts.py` | All five prompts and the Pydantic models for their JSON output |
| `agent.py` | State, LLM client, company matching, all agent nodes, main graph |
| `mcp_server.py` | MCP server with six tools |
| `app.py` | Streamlit UI |
| `evaluate.py` | Code checks, full evaluation, load test |

## Setup (Windows PowerShell)

Needs Python 3.11 or newer and [Ollama](https://ollama.com/download).

```powershell
ollama pull qwen2.5:7b
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python rag.py                 # build the index, once
streamlit run app.py          # http://localhost:8501
```

From the command line: `python agent.py "What did Hoth Therapeutics disclose in their 8-K?"`

**Docker:** start Ollama on the host with `OLLAMA_HOST=0.0.0.0`, then run `docker compose up --build`.

## How it works

### Request flow

```mermaid
flowchart TD
    Q([Your request]) --> M["<b>Manager</b><br/>chooses the route"]

    M -->|question| S["<b>Search Agent</b><br/>finds the company"]
    M -->|draft| D["<b>Drafter</b><br/>new or adapted text"]
    M -->|compare| P["<b>Peer Selector</b><br/>settles the two companies"]

    S --> R[("<b>Filing search</b><br/>RAG subgraph")]
    D -->|adapt a filing| R
    D -->|write from scratch| W
    R --> W["<b>Write and check</b><br/>Qwen writes, code checks"]

    P --> C1["<b>Check 1</b><br/>risk factors"]
    P --> C2["<b>Check 2</b><br/>forward-looking statements"]
    P --> C3["<b>Check 3</b><br/>financial figures"]
    C1 --> C["<b>Comparator</b><br/>merges the findings"]
    C2 --> C
    C3 --> C

    W --> A([Final answer])
    C --> A

    classDef llm fill:#EEEDFE,stroke:#534AB7,color:#26215C
    classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef io fill:#EFEFEF,stroke:#5E5E5E,color:#2C2C2C
    class M,W,C1,C2,C3 llm
    class S,D,P,R,C code
    class Q,A io
```

Purple steps use Qwen. Green steps are plain code. The three checks run in parallel (LangGraph `Send`),
and each one also uses the filing search to get passages for both companies.

| Step | What it does |
|---|---|
| **Manager** | Qwen picks the route. Code confirms which companies are meant. |
| **Search Agent** | Gets passages for a question. The answer may use only those and must cite them. |
| **Drafter** | Writes from scratch, or adapts a named company's filing. |
| **Peer Selector** | Uses the companies you name, or ranks peers by form type and amount of AI text. This is the non-retrieval tool. |
| **Comparator** | Merges the three findings into one report. |

### Filing search

```mermaid
flowchart TD
    F["<b>79 PDFs</b>"] -->|once: python rag.py| T["<b>Clean, split, embed</b>"]
    T --> X[("<b>FAISS index</b>")]
    Q["<b>Query</b>"] -->|every request| V["<b>Vector search</b><br/>20 candidates"]
    X --> V
    V --> K["<b>Rerank</b><br/>cross-encoder"]
    K --> L["<b>Best passages</b><br/>with source labels"]

    classDef code fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef io fill:#EFEFEF,stroke:#5E5E5E,color:#2C2C2C
    class T,X,V,K code
    class F,Q,L io
```

A search within one company uses exact NumPy search over that company's passages. A search over
everything uses FAISS. An uploaded PDF goes through the same steps, but is kept in memory only.

### Three ways to use it

```mermaid
flowchart TD
    U1[Streamlit app] --> AG["<b>Agent and filings</b><br/>same code, same data"]
    U2[Terminal] --> AG
    U3[Claude Desktop, VS Code] --> MCP["<b>MCP server</b><br/>6 tools"] --> AG

    classDef mcp fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
    class MCP mcp
```

MCP is optional. The app, terminal and evaluation work without it.

### Prompts

All five prompts take a JSON object and return a JSON object. They share one structure, based on
[How to write professional prompts for production AI systems](https://medium.com/@ahmedaffan72/how-to-write-professional-prompts-for-production-ai-systems-f81dd1244956):

`ROLE → CONTEXT → OBJECTIVE → INPUTS → PROCESSING RULES → QUALITY REQUIREMENTS → OUTPUT FORMAT → EXAMPLE`,
then the input data and a `FINAL CHECK`.

| Prompt | JSON input | JSON output |
|---|---|---|
| `ROUTE` | `request` | `intent`, `target_company`, `reference_company` |
| `ANSWER` | `question`, `sources` | `status`, `claims` (each with `source_ids`), `missing_information` |
| `DRAFT_NEW` | `request` | `title`, `sections` |
| `DRAFT_FROM_SOURCES` | `request`, `sources` | `title`, `sections` |
| `COMPARE` | `dimension`, both companies and their sources | summaries, `status`, `gap`, `peer_quote`, `recommendation` |

The output section of each prompt is generated from the Pydantic model that validates the answer. Ollama
gets the same JSON schema. An invalid answer is retried once, then reported as an error. Users never see
the JSON: the code turns it into readable text.

### Safeguards in code

A 7B model does not always follow its instructions, so the important rules are also checked in code:

- A gap must quote the peer's filing. If the quote is not there, it is marked "not verified".
- If the peer has no text about AI, the result is "Not enough evidence" and the model is not asked.
- Every claim in an answer needs a real source id. Claims without one are left out.
- Drafts are checked for assumed company facts, copied amounts or dates, and the source company's name.
  These checks match common wording and can miss some cases.

## MCP

| Tool | Uses Ollama |
|---|---|
| `list_companies`, `search_filings`, `select_peers` | No |
| `ask_filings`, `draft_disclosure`, `compare_disclosures` | Yes |

Test the connection with `python mcp_server.py --test`.

**Privacy:** the app and terminal keep requests and filings on your computer. If you connect a cloud AI
such as Claude, the text these tools return is sent to that service.

**VS Code:** open `.vscode/mcp.json` and click Start. **Claude Desktop:** Settings > Developer > Edit Config:

```json
{
  "mcpServers": {
    "sec-disclosure": {
      "command": "C:\\path\\to\\project\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\project\\mcp_server.py"]
    }
  }
}
```

## Evaluation

```powershell
python evaluate.py quick      # code checks, no Ollama
python evaluate.py full       # 22 cases, writes eval_results.md
python evaluate.py load 60    # writes load_test_results.md
```

A case passes only if the route, the companies and the content checks are all right. The checks cover
sources, placeholders, quotes and expected key words. They do not judge writing quality, so read the full
answers in `eval_results.md` too.

## Data and limits

- 79 PDFs from SEC EDGAR, 14 companies. One exact duplicate is skipped.
- Most are short 8-K filings, and 64 come from one company. There are no 10-K filings, so there is little
  detailed risk-factor text. Adding 10-Ks is the most useful improvement.
- Bank of America, Bank of Montreal, Royal Bank of Canada, Eva Live and Nocera have no passages that
  mention AI, so they cannot serve as an AI benchmark.
- For 8-Ks the date shown is the event date from the cover page, not the filing date.
- Requests are independent: there is no conversation memory.

To add filings, put PDFs in `Data/` named `<3 digits>_<Company_Name>_Form_<type>_<anything>.pdf` and run
`python rag.py` again.
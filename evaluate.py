"""
Evaluation. Each command prints a summary and writes a report.

    python evaluate.py quick                    code checks only, no Ollama, seconds
    python evaluate.py full                     every case through the agent -> eval_results.md
    python evaluate.py load 60 [--workers 2]    latency test                 -> load_test_results.md

A case passes only if the route, the companies AND the content are right. Checking the route
alone would miss, for example, a comparison against the wrong bank.
"""

import argparse
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import agent
import prompts

AITX = "Artificial Intelligence Technology Solutions Inc"
BOFA, RBC = "BANK OF AMERICA CORP DE", "ROYAL BANK OF CANADA"
HOTH, NOCERA, EIGHTCO = "Hoth Therapeutics Inc", "NOCERA INC", "Eightco Holdings Inc"
CATALYST, CUENTAS, EVA = "Catalyst Crew Technologies Corp", "Cuentas Inc", "Eva Live Inc"

# (query, intent, companies in order with a comparison's target first, extra expectations)
#   says: the answer must contain one of these     not_found: the answer must decline
#   status: every comparison dimension must have this status
#   scratch: must say there was nothing to adapt
CASES = [
    ("What did Catalyst Crew Technologies Corp announce in their 8-K filing?", "lookup", [CATALYST], {"says": ["acqui", "asset"]}),
    (f"What AI risks does {AITX} disclose in their filings?", "lookup", [AITX], {}),
    ("What did Hoth Therapeutics disclose in their 8-K?", "lookup", [HOTH], {"says": ["license", "Virginia"]}),
    ("What investment strategy does Global X Funds describe?", "lookup", ["Global X Funds"], {"says": ["index", "robotics"]}),
    ("What did Eightco Holdings Inc report in their filing?", "lookup", [EIGHTCO], {"says": ["OpenAI"]}),
    ("wut did hoth therapeutics say in their 8-K filing", "lookup", [HOTH], {}),
    ("What blockchain risks does Bank of America disclose?", "lookup", [BOFA], {"not_found": True}),
    ("What did Microsoft report about AI?", "lookup", [], {"says": ["no filings in this index"]}),

    ("Write a new AI risk disclosure section for a fintech company", "draft_new", [], {}),
    ("Draft a new AI governance risk disclosure for a healthcare technology company", "draft_new", [], {}),
    ("Create a fresh disclosure section about AI-related cybersecurity risks", "draft_new", [], {}),
    ("Write a forward-looking statements section about our company's AI plans", "draft_new", [], {}),
    ("I want to create fresh AI disclosure text for a healthcare startup", "draft_new", [], {}),

    ("Rewrite Bank of America's AI risk section for my company", "draft_adapt", [BOFA], {"scratch": True}),
    ("Adapt Royal Bank of Canada's AI disclosure language for my own company", "draft_adapt", [RBC], {"scratch": True}),
    ("Base a new disclosure on NOCERA INC's filing language", "draft_adapt", [NOCERA], {}),
    ("Adapt Catalyst Crew's AI disclosure for us", "draft_adapt", [CATALYST], {}),

    (f"Compare {AITX}'s AI disclosure against Bank of America and tell me what's missing", "compare", [AITX, BOFA], {"status": "insufficient_evidence"}),
    ("Compare Bank of America's AI disclosure against Royal Bank of Canada and identify gaps", "compare", [BOFA, RBC], {"status": "insufficient_evidence"}),
    ("Compare Cuentas Inc's disclosure to Eva Live Inc and tell me what's missing", "compare", [CUENTAS, EVA], {"status": "insufficient_evidence"}),
    ("How does Eightco Holdings Inc's AI disclosure differ from Cuentas Inc's?", "compare", [EIGHTCO, CUENTAS], {}),
    ("What does Catalyst Crew disclose that Hoth is missing?", "compare", [HOTH, CATALYST], {}),
]

# Company matching: (text, expected companies in order)
NAME_CASES = [
    ("Compare Bank of America's artificial intelligence disclosure against Royal Bank of Canada", [BOFA, RBC]),
    ("What artificial intelligence risks does Hoth Therapeutics disclose?", [HOTH]),
    ("Compare Nocera and Eightco", [NOCERA, EIGHTCO]),
    ("AITX against BMO", [AITX, "BANK OF MONTREAL CAN"]),
    ("Write a disclosure for a bank of the future", []),
]

LOAD_QUERIES = [
    "What did Catalyst Crew Technologies Corp announce in their 8-K filing?",
    f"What AI risks does {AITX} disclose?",
    "What did Hoth Therapeutics disclose in their 8-K?",
    "What investment strategy does Global X Funds describe?",
    "Write a new AI risk disclosure section for a fintech company",
    "Adapt Catalyst Crew's AI disclosure for my own company",
    "What does Catalyst Crew disclose that Hoth is missing?",
]


def problems(result: dict, intent: str, companies: list[str], expect: dict) -> list[str]:
    """Everything wrong with a result. An empty list means the case passes."""
    if result["intent"] != intent:
        return [f"route was {result['intent']}, expected {intent}"]
    found, answer = [], result["final_answer"]

    used = result["companies"]
    if intent == "compare":
        used = [result.get("target_company", ""), result.get("peer_company", "")]
    if used != companies:
        found.append(f"companies were {used}, expected {companies}")
    if expect.get("says") and not any(word.lower() in answer.lower() for word in expect["says"]):
        found.append(f"answer mentions none of {expect['says']}")

    if intent == "lookup":
        declined = answer.startswith(prompts.NOT_FOUND)
        if expect.get("not_found") and not declined:
            found.append("should have said the information was not found")
        if result["search_results"] and not declined and "Sources:" not in answer:
            found.append("no source cited")
    elif intent == "compare":
        gaps = result["gaps_found"]
        if sorted(g["dimension"] for g in gaps) != sorted(agent.DIMENSIONS):
            found.append(f"expected one finding per dimension, got {len(gaps)}")
        if any(g["status"] == "unverified_gap" for g in gaps):
            found.append("a gap quotes text that is not in the filing")
        if expect.get("status") and any(g["status"] != expect["status"] for g in gaps):
            found.append(f"every dimension should be {expect['status']}")
    else:
        warnings = result["warnings"]
        scratch = any("nothing to adapt" in w for w in warnings)
        if scratch != expect.get("scratch", False):
            found.append("nothing to adapt, but it did not say so" if expect.get("scratch") else "ignored the source filing")
        found += [w for w in warnings if "nothing to adapt" not in w]
        if not re.match(r"#|\*\*", result["draft_output"]):
            found.append("no section title")
    return found


def run_quick() -> int:
    """Checks on the code around the model. Also covers every company named in CASES."""
    checks = [(f"names: {text}", agent.find_companies(text), names) for text, names in NAME_CASES]
    checks += [(f"names: {query}", sorted(agent.find_companies(query)), sorted(names)) for query, _, names, _ in CASES]
    profiles = agent.company_profiles()
    checks += [(f"peers of {c} have AI text", all(profiles[p["company"]]["ai_chunks"] for p in agent.select_peers(c)), True)
               for c in profiles]
    checks += [("invented fact is caught", len(agent.assumed_facts(f"{prompts.PLACEHOLDER} relies on AI vendors.")), 1),
               ("placeholder is accepted", agent.assumed_facts(f"{prompts.PLACEHOLDER} uses AI for [use]."), [])]
    failed = [c for c in checks if c[1] != c[2]]
    for name, got, expected in failed:
        print(f"FAIL {name}\n     got {got}, expected {expected}")
    print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")
    return len(failed)


def run_full() -> int:
    rows, answers, passed, routed = [], [], 0, 0
    for i, (query, intent, companies, expect) in enumerate(CASES, 1):
        start = time.perf_counter()
        try:
            result = agent.run_query(query)
            issues = problems(result, intent, companies, expect)
            routed += result["intent"] == intent
            answer = result["final_answer"]
        except Exception as error:
            issues, answer = [f"error: {error}"], ""
        seconds = time.perf_counter() - start
        passed += not issues
        verdict = "PASS" if not issues else "FAIL"
        print(f"[{i}/{len(CASES)}] {verdict} {seconds:5.1f}s  {query}")
        for issue in issues:
            print(f"        - {issue}")
        cell = "<br>".join(issues).replace("|", "/").replace("\n", " ") or "-"
        rows.append(f"| {i} | {query} | {intent} | {verdict} | {cell} | {seconds:.1f} |")
        answers.append(f"### {i}. {query}\n*{verdict}*\n\n{answer}\n")
    total = len(CASES)
    summary = f"**Passed:** {passed}/{total} ({passed / total:.0%})  \n**Correct route:** {routed}/{total} ({routed / total:.0%})"
    _write("eval_results.md", ["# Evaluation results", f"Model: {agent.OLLAMA_MODEL}\n", summary,
                               "\n| # | Query | Expected route | Result | Issues | Seconds |", "|---|---|---|---|---|---|",
                               *rows, "\n## Full answers\n", *answers])
    print("\n" + summary.replace("*", "").replace("  \n", "\n"))
    return total - passed


def run_load(count: int, workers: int) -> int:
    def one(i: int):
        start, intent, error = time.perf_counter(), "error", ""
        try:
            intent = agent.run_query(LOAD_QUERIES[i % len(LOAD_QUERIES)])["intent"]
        except Exception as problem:
            error = str(problem)
        seconds = time.perf_counter() - start
        print(f"[{i + 1}/{count}] {intent} {seconds:.1f}s {error}")
        return intent, seconds, bool(error)

    agent.rag.warm_up()  # model loading is not part of request latency
    start = time.perf_counter()
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(one, range(count)))
    total, errors = time.perf_counter() - start, sum(r[2] for r in results)

    def row(name: str, values: list[float]) -> str:
        p95 = statistics.quantiles(values, n=20, method="inclusive")[18] if len(values) > 1 else values[0]
        return (f"| {name} | {len(values)} | {statistics.mean(values):.1f} | {statistics.median(values):.1f} | "
                f"{p95:.1f} | {max(values):.1f} |")

    good = [r for r in results if not r[2]]
    rows = [row("all", [r[1] for r in good])] if good else []
    rows += [row(name, [r[1] for r in good if r[0] == name]) for name in sorted({r[0] for r in good})]
    lines = ["# Load test results", f"Model: {agent.OLLAMA_MODEL}\n",
             f"**Requests:** {count} with {workers} at a time  ", f"**Errors:** {errors}  ",
             f"**Total time:** {total:.0f}s ({count / total * 60:.1f} requests per minute)\n",
             "Seconds per successful request:\n", "| Route | Requests | Mean | Median | P95 | Max |",
             "|---|---|---|---|---|---|", *rows]
    _write("load_test_results.md", lines)
    print("\n" + "\n".join(lines[3:]))
    return errors


def _write(name: str, lines: list[str]) -> None:
    path = Path(__file__).parent / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nReport: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("quick")
    commands.add_parser("full")
    load = commands.add_parser("load")
    load.add_argument("count", type=int, nargs="?", default=60)
    load.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.command == "load":
        failures = run_load(max(1, args.count), max(1, args.workers))
    else:
        failures = run_quick() if args.command == "quick" else run_full()
    sys.exit(1 if failures else 0)

"""Groundedness and citation hit-rate evaluation harness for Hybrid RAG."""

from __future__ import annotations

import json
import pathlib

from src.hybrid_rag import HybridRetriever, chunk_markdown

DOCS_DIR = pathlib.Path(__file__).resolve().parent.parent / "data" / "sample_docs"
REPORT_FILE = pathlib.Path(__file__).resolve().parent / "latest_rag_report.json"

BENCHMARK = [
    {"id": "R01", "query": "What is the target onboarding time reduction?", "expected_keyword": "10 days"},
    {"id": "R02", "query": "How long are audit logs retained?", "expected_keyword": "7 years"},
    {"id": "R03", "query": "What encryption standards are required for KYC documents?", "expected_keyword": "AES-256"},
    {"id": "R04", "query": "What is the target MVP launch date?", "expected_keyword": "April 15, 2027"},
    {"id": "R05", "query": "When must SAML SSO be delivered?", "expected_keyword": "March 1, 2027"},
    {"id": "R06", "query": "What is the standard SLA for KYC document review?", "expected_keyword": "24 business hours"},
    {"id": "R07", "query": "When is Change Advisory Board approval required?", "expected_keyword": "2 engineering sprints"},
    {"id": "R08", "query": "What happens if an external vendor outage exceeds 30 minutes?", "expected_keyword": "fallback manual review"},
    {"id": "R09", "query": "Is the mobile app redesign in scope for Phase 1?", "expected_keyword": "out of scope"},
    {"id": "R10", "query": "How much notice is needed before legacy API deprecation?", "expected_keyword": "90 days"},
]


def run_eval(docs_dir: pathlib.Path = DOCS_DIR, top_k: int = 3) -> dict:
    chunks = []
    for path in sorted(docs_dir.glob("*.md")):
        chunks.extend(chunk_markdown(path.name, path.read_text(encoding="utf-8")))

    retriever = HybridRetriever(chunks)
    hits_at_k = 0
    mrr_sum = 0.0
    details = []

    for case in BENCHMARK:
        hits = retriever.search(case["query"], top_k=top_k)
        found_rank = None
        for rank, hit in enumerate(hits, start=1):
            if case["expected_keyword"].lower() in hit.chunk.text.lower():
                found_rank = rank
                break
        if found_rank is not None:
            hits_at_k += 1
            mrr_sum += 1.0 / found_rank
        details.append(
            {
                "id": case["id"],
                "query": case["query"],
                "found_rank": found_rank,
                "hit": found_rank is not None,
                "top_citation": hits[0].chunk.chunk_id if hits else None,
            }
        )

    total = len(BENCHMARK)
    summary = {
        "total_queries": total,
        f"hit_rate_at_{top_k}_pct": round(100.0 * hits_at_k / total, 2),
        "mrr": round(mrr_sum / total, 4),
        "details": details,
    }
    REPORT_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = run_eval()
    print(f"RAG Eval: {res['total_queries']} queries | Hit@3: {res['hit_rate_at_3_pct']}% | MRR: {res['mrr']}")
    if res["hit_rate_at_3_pct"] < 90.0:
        raise SystemExit(1)

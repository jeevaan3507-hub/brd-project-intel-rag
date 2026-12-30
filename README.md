# BRD & Project Governance RAG Workbench

An end-to-end **Business Analyst & Project Manager Gen AI Workbench** that turns unstructured stakeholder kickoff notes and policy documents into **cited, audit-ready project deliverables** — including a BRD/FRD, User Stories with Gherkin acceptance criteria, a RAID log, a RACI matrix, **stakeholder conflict detection**, and a **Jira-ready CSV backlog**.

Built for **Business Analyst**, **Project Manager**, and **AI Product/Analytics** workflows (1–2 years experience scope).

> **Data Disclosure:** Sample stakeholder notes and compliance policies in `data/sample_docs/` are **synthetic/fictional** examples created solely for portfolio demonstration.

## Architecture

```mermaid
flowchart LR
    D["Stakeholder Notes & Policies (.md/.txt)"] --> C["Section-Aware Chunker"]
    C --> R["Hybrid Retriever (BM25 + TF-IDF + RRF)"]
    C --> B["BRD / Story / RAID / RACI Extractor"]
    B --> X["Stakeholder Conflict Detector"]
    B --> E["Exports: Markdown, JSON, Jira CSV"]
    Q["RAG Eval Harness (Hit@3 & MRR)"] --> R
```

## Key Features

- **Zero-API Hybrid Retrieval (`src/hybrid_rag.py`):** Combines BM25 lexical scoring with TF-IDF cosine similarity via Reciprocal Rank Fusion (RRF) and returns inline `[source#chunk]` citations.
- **Automated BA & PM Artifacts (`src/brd_generator.py`):**
  - Business Objectives, Functional Requirements, Non-Functional Requirements, and Out-of-Scope items
  - User Stories with Given/When/Then Gherkin acceptance criteria
  - RAID Log (Risks, Assumptions, Issues, Dependencies) and RACI Matrix
  - Heuristic **Stakeholder Conflict Detector** flagging contradictory requirements across participants
- **One-Click Exports:** Markdown BRD, structured JSON, and Jira-importable CSV backlog.
- **Groundedness Evaluation (`evals/run_rag_eval.py`):** Verified 10-query benchmark achieving **100.0% Hit@3** and **0.95 MRR**.
- **CI & Container Ready:** Includes unit tests, GitHub Actions CI, and `Dockerfile`.

## Quickstart

```bash
# Run unit tests & RAG groundedness benchmark
python -m unittest discover -s tests -v
python -m evals.run_rag_eval

# Launch the Streamlit workbench
pip install -r requirements.txt
streamlit run app.py
```

## Project Structure

```text
brd-project-intel-rag/
├── .github/workflows/ci.yml
├── data/sample_docs/
│   ├── compliance_policy.md
│   └── fintech_onboarding_notes.md
├── evals/run_rag_eval.py
├── src/
│   ├── brd_generator.py
│   └── hybrid_rag.py
├── tests/test_brd_rag.py
├── app.py
├── Dockerfile
└── requirements.txt
```

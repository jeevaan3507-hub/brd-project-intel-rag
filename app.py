"""Streamlit UI for the BRD & Project Governance RAG Workbench."""

from __future__ import annotations

import json
import pathlib

import pandas as pd
import streamlit as st

from src.brd_generator import generate_brd_package
from src.hybrid_rag import HybridRetriever, chunk_markdown

DOCS_DIR = pathlib.Path(__file__).resolve().parent / "data" / "sample_docs"

st.set_page_config(page_title="BRD & Project Intel RAG", page_icon="📋", layout="wide")
st.title("📋 BRD & Project Governance RAG Workbench")
st.caption(
    "Transform raw stakeholder notes and policies into cited BRDs, User Stories (Gherkin), "
    "RAID logs, RACI matrices, stakeholder conflict alerts, and Jira-ready CSV backlogs."
)

documents: dict[str, str] = {
    p.name: p.read_text(encoding="utf-8") for p in sorted(DOCS_DIR.glob("*.md"))
}

uploaded = st.sidebar.file_uploader(
    "Upload additional Markdown / TXT notes",
    type=["md", "txt"],
    accept_multiple_files=True,
)
for f in uploaded or []:
    documents[f.name] = f.read().decode("utf-8", errors="replace")

project_title = st.sidebar.text_input("Project Title", value="Enterprise Onboarding Portal Redesign")

st.sidebar.subheader("Loaded Corpus")
for name in documents:
    st.sidebar.write(f"- `{name}`")

tab_brd, tab_rag, tab_raid = st.tabs(["BRD & User Stories", "Cited Q&A (Hybrid RAG)", "RAID, Conflicts & RACI"])

pkg = generate_brd_package(documents, project_title=project_title)

with tab_brd:
    st.markdown(pkg.to_markdown())
    col1, col2, col3 = st.columns(3)
    col1.download_button("Download BRD (.md)", pkg.to_markdown(), file_name="BRD.md", mime="text/markdown")
    col2.download_button("Download Jira Backlog (.csv)", pkg.backlog_csv(), file_name="jira_backlog.csv", mime="text/csv")
    col3.download_button("Download JSON Package", json.dumps(pkg.to_dict(), indent=2), file_name="brd_package.json", mime="application/json")

with tab_rag:
    chunks = []
    for name, text in documents.items():
        chunks.extend(chunk_markdown(name, text))
    retriever = HybridRetriever(chunks)
    question = st.text_input("Ask a question across stakeholder docs:", value="What encryption standards are required for KYC documents?")
    top_k = st.slider("Top citations", min_value=1, max_value=8, value=3)
    if question:
        hits = retriever.search(question, top_k=top_k)
        for rank, hit in enumerate(hits, start=1):
            st.markdown(f"**#{rank} `[{hit.chunk.chunk_id}]`** *(Section: {hit.chunk.section} · RRF: {hit.score})*")
            st.info(hit.chunk.text)

with tab_raid:
    st.subheader("Detected Stakeholder Conflicts")
    if pkg.conflicts:
        for c in pkg.conflicts:
            st.warning(f"**{c.conflict_id} — {c.topic}**\n\n- A: {c.position_a}\n- B: {c.position_b}\n- *Resolution:* {c.recommendation}")
    else:
        st.success("No direct policy conflicts detected.")

    st.subheader("RAID Log")
    st.dataframe(pd.DataFrame([r.__dict__ for r in pkg.raid_log]), use_container_width=True)

    st.subheader("RACI Matrix")
    st.dataframe(pd.DataFrame(pkg.raci), use_container_width=True)

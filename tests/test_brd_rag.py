"""Unit tests for Hybrid RAG retrieval and BRD/PM artifact extraction."""

from __future__ import annotations

import pathlib
import unittest

from src.brd_generator import generate_brd_package
from src.hybrid_rag import HybridRetriever, chunk_markdown

DOCS_DIR = pathlib.Path(__file__).resolve().parent.parent / "data" / "sample_docs"


class TestHybridRAGAndBRD(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = {
            p.name: p.read_text(encoding="utf-8")
            for p in sorted(DOCS_DIR.glob("*.md"))
        }
        chunks = []
        for name, text in cls.docs.items():
            chunks.extend(chunk_markdown(name, text))
        cls.retriever = HybridRetriever(chunks)

    def test_hybrid_retrieval_finds_encryption(self) -> None:
        hits = self.retriever.search("KYC encryption AES", top_k=3)
        self.assertGreaterEqual(len(hits), 1)
        self.assertTrue(any("AES-256" in h.chunk.text for h in hits))

    def test_brd_package_extracts_core_artifacts(self) -> None:
        pkg = generate_brd_package(self.docs, project_title="Onboarding Portal Redesign")
        self.assertGreaterEqual(len(pkg.objectives), 2)
        self.assertGreaterEqual(len(pkg.functional_requirements), 4)
        self.assertGreaterEqual(len(pkg.non_functional_requirements), 3)
        self.assertGreaterEqual(len(pkg.raid_log), 4)
        self.assertEqual(len(pkg.out_of_scope), 1)

    def test_detects_stakeholder_conflict(self) -> None:
        pkg = generate_brd_package(self.docs)
        self.assertEqual(len(pkg.conflicts), 1)
        self.assertIn("Compliance Sign-Off", pkg.conflicts[0].topic)

    def test_markdown_and_jira_csv_exports(self) -> None:
        pkg = generate_brd_package(self.docs)
        md = pkg.to_markdown()
        csv_text = pkg.backlog_csv()
        self.assertIn("## 6. RAID Log", md)
        self.assertIn("Issue Type,Key,Summary", csv_text)


if __name__ == "__main__":
    unittest.main()

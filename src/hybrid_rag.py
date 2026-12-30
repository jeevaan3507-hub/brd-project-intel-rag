"""Hybrid Retrieval Engine: BM25 + TF-IDF Cosine + Reciprocal Rank Fusion (pure Python)."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "of", "on", "or", "that", "the", "to", "was", "were", "will",
    "with", "this", "these", "those", "via", "into", "than",
}


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source: str
    section: str
    text: str


@dataclass(frozen=True)
class SearchHit:
    chunk: Chunk
    score: float
    bm25_rank: int
    tfidf_rank: int


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def chunk_markdown(source_name: str, content: str) -> list[Chunk]:
    """Split markdown documents into section-aware chunks for grounded citations."""
    chunks: list[Chunk] = []
    current_section = "Overview"
    idx = 0

    for line in content.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            current_section = stripped.lstrip("#").strip() or current_section
            continue
        clean_line = re.sub(r"^[-*]\s+", "", stripped)
        if len(clean_line) < 12:
            continue
        idx += 1
        chunks.append(
            Chunk(
                chunk_id=f"{source_name}#C{idx:02d}",
                source=source_name,
                section=current_section,
                text=clean_line,
            )
        )
    return chunks


class HybridRetriever:
    """Zero-dependency BM25 + TF-IDF cosine hybrid retriever with RRF fusion."""

    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(c.text) for c in chunks]
        self.doc_lens = [len(t) for t in self.doc_tokens]
        self.avg_len = (sum(self.doc_lens) / len(self.doc_lens)) if self.doc_lens else 1.0
        self.n_docs = len(chunks)

        df: Counter[str] = Counter()
        self.tf_maps: list[Counter[str]] = []
        for tokens in self.doc_tokens:
            counts = Counter(tokens)
            self.tf_maps.append(counts)
            for term in counts:
                df[term] += 1

        self.idf_bm25 = {
            t: math.log(1.0 + (self.n_docs - freq + 0.5) / (freq + 0.5))
            for t, freq in df.items()
        }
        self.idf_tfidf = {
            t: math.log((1.0 + self.n_docs) / (1.0 + freq)) + 1.0
            for t, freq in df.items()
        }

        self.tfidf_vecs: list[dict[str, float]] = []
        self.tfidf_norms: list[float] = []
        for counts in self.tf_maps:
            vec = {t: (1.0 + math.log(f)) * self.idf_tfidf[t] for t, f in counts.items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.tfidf_vecs.append(vec)
            self.tfidf_norms.append(norm)

    def _bm25_scores(self, q_tokens: list[str]) -> list[float]:
        scores: list[float] = []
        for idx, counts in enumerate(self.tf_maps):
            dl = self.doc_lens[idx]
            score = 0.0
            for t in q_tokens:
                if t not in counts:
                    continue
                tf = counts[t]
                denom = tf + self.k1 * (1.0 - self.b + self.b * dl / self.avg_len)
                score += self.idf_bm25.get(t, 0.0) * (tf * (self.k1 + 1.0)) / denom
            scores.append(score)
        return scores

    def _tfidf_scores(self, q_tokens: list[str]) -> list[float]:
        q_counts = Counter(q_tokens)
        q_vec = {t: (1.0 + math.log(f)) * self.idf_tfidf.get(t, 0.0) for t, f in q_counts.items()}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0
        scores: list[float] = []
        for vec, norm in zip(self.tfidf_vecs, self.tfidf_norms):
            dot = sum(w * vec.get(t, 0.0) for t, w in q_vec.items())
            scores.append(dot / (q_norm * norm))
        return scores

    def search(self, query: str, top_k: int = 5, rrf_k: int = 60) -> list[SearchHit]:
        if not self.chunks:
            return []
        q_tokens = tokenize(query)
        if not q_tokens:
            return []

        bm25 = self._bm25_scores(q_tokens)
        tfidf = self._tfidf_scores(q_tokens)

        bm25_order = sorted(range(self.n_docs), key=lambda i: bm25[i], reverse=True)
        tfidf_order = sorted(range(self.n_docs), key=lambda i: tfidf[i], reverse=True)

        bm25_rank = {idx: rank for rank, idx in enumerate(bm25_order, start=1)}
        tfidf_rank = {idx: rank for rank, idx in enumerate(tfidf_order, start=1)}

        fused = []
        for i in range(self.n_docs):
            if bm25[i] == 0.0 and tfidf[i] == 0.0:
                continue
            rrf_score = 1.0 / (rrf_k + bm25_rank[i]) + 1.0 / (rrf_k + tfidf_rank[i])
            fused.append((i, rrf_score))

        fused.sort(key=lambda pair: pair[1], reverse=True)
        return [
            SearchHit(
                chunk=self.chunks[i],
                score=round(score, 5),
                bm25_rank=bm25_rank[i],
                tfidf_rank=tfidf_rank[i],
            )
            for i, score in fused[:top_k]
        ]

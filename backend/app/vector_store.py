from collections import Counter
import json
import math
from pathlib import Path
import re
from typing import Any

from .models import SearchResult, TextChunk

_TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_+#.-]{1,}")
_STOP_WORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "will", "shall", "can", "could", "should", "would", "have", "has", "had",
    "not", "but", "all", "any", "into", "using", "use", "used", "such", "also",
    "than", "then", "their", "there", "these", "those", "when", "where", "which",
    "while", "about", "been", "being", "between", "both", "each", "more", "most",
    "other", "some", "through", "under", "over", "only", "very", "just",
}

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "indexes"


def tokenize(text: str) -> list[str]:
    raw_tokens = [t.lower().strip(".,;:") for t in _TOKEN_RE.findall(text)]
    unigrams = [t for t in raw_tokens if len(t) >= 2 and t not in _STOP_WORDS]
    bigrams = [f"{unigrams[i]}_{unigrams[i + 1]}" for i in range(len(unigrams) - 1)]
    return unigrams + bigrams


class LocalVectorIndex:
    def __init__(self) -> None:
        self.idf: dict[str, float] = {}
        self.vocab_size: int = 0
        self.entries: list[dict[str, Any]] = []

    def index_chunks(self, chunks: list[TextChunk]) -> list[TextChunk]:
        if not chunks:
            return []

        doc_tokens: list[list[str]] = [
            tokenize(f"{chunk.doc_title} {chunk.section} {chunk.content}")
            for chunk in chunks
        ]
        doc_freq: Counter[str] = Counter()
        for tokens in doc_tokens:
            doc_freq.update(set(tokens))

        num_docs = len(chunks)
        self.idf = {
            term: math.log((1.0 + num_docs) / (1.0 + df)) + 1.0
            for term, df in doc_freq.items()
        }
        self.vocab_size = len(self.idf)

        self.entries = []
        enriched_chunks: list[TextChunk] = []

        for chunk, tokens in zip(chunks, doc_tokens):
            vec = self._vectorize_tokens(tokens)
            top_terms = [
                term.replace("_", " ")
                for term, _ in sorted(vec.items(), key=lambda item: item[1], reverse=True)[:5]
            ]
            enriched = chunk.model_copy(
                update={
                    "vector_dim": self.vocab_size,
                    "top_terms": top_terms,
                }
            )
            enriched_chunks.append(enriched)
            self.entries.append(
                {
                    "chunk": enriched.model_dump(),
                    "vector": vec,
                }
            )

        return enriched_chunks

    def _vectorize_tokens(self, tokens: list[str]) -> dict[str, float]:
        if not tokens:
            return {}
        counts = Counter(tokens)
        total = len(tokens)
        weights: dict[str, float] = {}
        for term, count in counts.items():
            idf = self.idf.get(term)
            if idf is not None:
                weights[term] = (count / total) * idf

        norm = math.sqrt(sum(v * v for v in weights.values()))
        if norm == 0.0:
            return {}
        return {term: val / norm for term, val in weights.items()}

    def search(self, query: str, top_k: int = 3) -> list[SearchResult]:
        if not self.entries or not query.strip():
            return []

        q_vec = self._vectorize_tokens(tokenize(query))
        scored: list[tuple[float, list[str], dict[str, Any]]] = []

        for entry in self.entries:
            c_vec: dict[str, float] = entry["vector"]
            overlap = [t for t in q_vec if t in c_vec]
            score = sum(q_vec[t] * c_vec[t] for t in overlap)
            matched = [
                t.replace("_", " ")
                for t in sorted(overlap, key=lambda term: q_vec[term] * c_vec[term], reverse=True)[:5]
            ]
            scored.append((score, matched, entry["chunk"]))

        scored.sort(key=lambda item: item[0], reverse=True)
        results: list[SearchResult] = []
        for score, matched_terms, chunk_data in scored[:top_k]:
            results.append(
                SearchResult(
                    chunk_id=chunk_data["chunk_id"],
                    doc_title=chunk_data["doc_title"],
                    doc_type=chunk_data["doc_type"],
                    section=chunk_data["section"],
                    content=chunk_data["content"],
                    score=round(float(score), 4),
                    matched_terms=matched_terms,
                )
            )
        return results

    def to_dict(self) -> dict[str, Any]:
        return {
            "idf": self.idf,
            "vocab_size": self.vocab_size,
            "entries": self.entries,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "LocalVectorIndex":
        index = cls()
        index.idf = payload.get("idf", {})
        index.vocab_size = payload.get("vocab_size", 0)
        index.entries = payload.get("entries", [])
        return index


def save_vector_index(index_id: str, metadata: dict[str, Any], index: LocalVectorIndex) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = DATA_DIR / f"{index_id}.json"
    payload = {
        "index_id": index_id,
        "metadata": metadata,
        "vector_index": index.to_dict(),
    }
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_vector_index(index_id: str) -> tuple[dict[str, Any], LocalVectorIndex] | None:
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "", index_id)
    target = DATA_DIR / f"{safe_id}.json"
    if not target.exists():
        return None
    payload = json.loads(target.read_text(encoding="utf-8"))
    return payload.get("metadata", {}), LocalVectorIndex.from_dict(payload.get("vector_index", {}))

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import httpx
import numpy as np
from sentence_transformers import SentenceTransformer

HELP_DIR = Path("data_sample/help_docs")
EMBED_MODEL = "all-MiniLM-L6-v2"
OLLAMA_URL = "http://localhost:11434/api/generate"
LLM_NAME = "llama3.2:3b"
MIN_SCORE = 0.35  # below this, the articles are treated as not answering the question
SOURCE_MARGIN = 0.10  # cite only articles within this distance of the best score
NOT_FOUND = "I could not find this in the help articles."


@dataclass(frozen=True)
class Chunk:
    source: str
    text: str


@dataclass
class Index:
    chunks: list[Chunk]
    vectors: np.ndarray  # one normalised row per chunk


@lru_cache(maxsize=1)
def load_model() -> SentenceTransformer:
    return SentenceTransformer(EMBED_MODEL)


def load_documents(folder: Path = HELP_DIR) -> list[tuple[str, str]]:
    return [
        (path.stem, path.read_text(encoding="utf-8"))
        for path in sorted(folder.glob("*.md"))
        if path.name != "README.md"
    ]


def _units(text: str, max_words: int):
    """Yield paragraphs, or sentences for paragraphs that are too long."""
    for block in text.split("\n\n"):
        lines = [line for line in block.splitlines() if not line.startswith("#")]
        paragraph = " ".join(lines).strip()
        if not paragraph:
            continue
        if len(paragraph.split()) <= max_words:
            yield paragraph
        else:
            yield from re.split(r"(?<=[.!?])\s+", paragraph)


def chunk_text(text: str, max_words: int = 80) -> list[str]:
    chunks: list[str] = []
    current: list[str] = []
    count = 0
    for unit in _units(text, max_words):
        words = len(unit.split())
        if current and count + words > max_words:
            chunks.append(" ".join(current))
            current, count = [], 0
        current.append(unit)
        count += words
    if current:
        chunks.append(" ".join(current))
    return chunks


def _embed(texts: list[str]) -> np.ndarray:
    return load_model().encode(texts, normalize_embeddings=True)


def build_index(documents: list[tuple[str, str]]) -> Index:
    chunks = [
        Chunk(source=name, text=piece)
        for name, text in documents
        for piece in chunk_text(text)
    ]
    return Index(chunks=chunks, vectors=_embed([c.text for c in chunks]))


def retrieve(question: str, index: Index, top_k: int = 3) -> list[tuple[Chunk, float]]:
    # Normalised vectors make the dot product equal to cosine similarity
    query = _embed([question])[0]
    scores = index.vectors @ query
    best = np.argsort(scores)[::-1][:top_k]
    return [(index.chunks[i], float(scores[i])) for i in best]


def call_text(prompt: str) -> str:
    response = httpx.post(
        OLLAMA_URL,
        json={
            "model": LLM_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=60.0,
    )
    response.raise_for_status()
    return response.json()["response"].strip()


def build_rag_prompt(question: str, chunks: list[Chunk]) -> str:
    passages = "\n\n".join(f"[{c.source}] {c.text}" for c in chunks)
    return (
        "Answer the customer's question using only the passages below. "
        "If the passages do not contain the answer, reply exactly: "
        f"{NOT_FOUND}\n\n"
        f"Passages:\n{passages}\n\n"
        f"Question: {question}\nAnswer:"
    )

def select_sources(hits: list[tuple[Chunk, float]], margin: float = SOURCE_MARGIN) -> list[str]:
    """Cite only articles scoring close to the best match."""
    if not hits:
        return []
    best = max(score for _, score in hits)
    return sorted({chunk.source for chunk, score in hits if score >= best - margin})


def answer(question: str, index: Index, llm=call_text) -> dict:
    hits = retrieve(question, index)
    evidence = [(chunk, score) for chunk, score in hits if score >= MIN_SCORE]
    if not evidence:
        # Out of scope: skip the LLM entirely
        return {"answer": NOT_FOUND, "sources": [], "found": False}

    text = llm(build_rag_prompt(question, [chunk for chunk, _ in evidence]))
    if text == NOT_FOUND:
        return {"answer": NOT_FOUND, "sources": [], "found": False}

    sources = select_sources(evidence)
    return {"answer": text, "sources": sources, "found": True}
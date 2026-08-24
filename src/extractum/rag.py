"""Morpheme RAG: query → morphemes → pageindex hits (hash-embed, offline)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from extractum.embed import score_text, unique_terms
from extractum.morpheme import Morpheme, extract_morphemes, persist_morphemes
from extractum.pageindex import load_pageindex, search_pages


def build_rag(
    root: Path,
    *,
    pages: list[dict[str, Any]] | None = None,
    symbols: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if pages is None:
        pages = list((load_pageindex(root).get("pages") or []))
    morphs = extract_morphemes(pages, symbols=symbols)
    persist_morphemes(root, morphs)
    return {
        "morpheme_count": len(morphs),
        "morphemes": [m.to_dict() for m in morphs],
    }


def retrieve(
    root: Path,
    query: str,
    *,
    extra_terms: list[str] | None = None,
    top_k: int = 12,
    pages: list[dict[str, Any]] | None = None,
    morphemes: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if pages is None:
        idx = load_pageindex(root)
        pages = list(idx.get("pages") or [])
    if morphemes is None:
        rag = build_rag(root, pages=pages)
        morphemes = list(rag.get("morphemes") or [])
    q = " ".join([query] + list(extra_terms or []))
    morph_hits: list[dict[str, Any]] = []
    for m in morphemes:
        blob = f"{m.get('stem')} {m.get('kind')} {' '.join(m.get('sources') or [])}"
        s = score_text(q, blob)
        if s <= 0:
            continue
        row = dict(m)
        row["score"] = round(s, 4)
        morph_hits.append(row)
    morph_hits.sort(key=lambda x: -x["score"])
    morph_hits = morph_hits[:top_k]
    page_hits = search_pages({"pages": pages}, query, extra_terms=extra_terms, top_k=top_k)
    return {
        "query": query,
        "extra_terms": list(extra_terms or [])[:24],
        "morphemes": morph_hits,
        "pages": page_hits,
        "expanded_terms": unique_terms(
            [query] + list(extra_terms or []) + [str(m.get("stem") or "") for m in morph_hits[:8]]
        ),
    }

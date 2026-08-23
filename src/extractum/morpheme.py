"""Semantic morphemes from code, prose, headings, and image captions."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.embed import tokenize
from extractum.paths import store_dir

_PHRASE = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b")
_STOP = {
    "the",
    "and",
    "for",
    "with",
    "this",
    "that",
    "from",
    "are",
    "was",
    "were",
    "have",
    "has",
    "not",
    "but",
    "you",
    "your",
    "into",
    "onto",
    "over",
    "under",
}


@dataclass
class Morpheme:
    id: str
    surface: str
    stem: str
    kind: str  # ident | heading | caption | clip | phrase | label | filename | visual.*
    weight: float = 1.0
    sources: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "surface": self.surface,
            "stem": self.stem,
            "kind": self.kind,
            "weight": round(self.weight, 4),
            "sources": list(self.sources)[:8],
        }


def extract_morphemes(
    pages: list[dict[str, Any]],
    *,
    top_k: int = 80,
) -> list[Morpheme]:
    counts: Counter[tuple[str, str]] = Counter()
    sources: dict[tuple[str, str], list[str]] = {}

    def add(kind: str, raw: str, src: str, w: float = 1.0) -> None:
        for tok in tokenize(raw):
            if tok in _STOP or len(tok) < 3:
                continue
            key = (kind, tok)
            counts[key] += w
            bucket = sources.setdefault(key, [])
            if src not in bucket and len(bucket) < 6:
                bucket.append(src)

    for page in pages:
        src = str(page.get("id") or page.get("path") or "")
        path = str(page.get("path") or "")
        heading = str(page.get("heading") or "")
        text = str(page.get("text") or "")
        mod = str(page.get("modality") or "")
        add("filename", Path(path).stem.replace("-", " "), src, 1.2)
        if heading:
            add("heading", heading, src, 1.6)
        if mod == "image":
            add("caption", text, src, 1.8)
        if mod == "video":
            add("clip", text, src, 1.8)
        if mod == "code":
            add("ident", heading or Path(path).stem, src, 1.4)
            for ln in text.splitlines()[:80]:
                if re.match(r"^\s*(def|class|function|export|pub|fn)\s+", ln):
                    add("ident", ln, src, 1.5)
        else:
            add("label", heading, src, 1.1)
            for m in _PHRASE.findall(text[:4000]):
                add("phrase", m, src, 1.3)
            add("label", text[:800], src, 0.6)

    ranked = counts.most_common(top_k * 2)
    out: list[Morpheme] = []
    for (kind, stem), n in ranked:
        mid = f"morpheme:{kind}:{stem}"
        out.append(
            Morpheme(
                id=mid,
                surface=stem,
                stem=stem,
                kind=kind,
                weight=float(n),
                sources=sources.get((kind, stem), []),
            )
        )
        if len(out) >= top_k:
            break
    return out


def persist_morphemes(root: Path, morphemes: list[Morpheme]) -> Path:
    dest = store_dir(root) / "rag"
    dest.mkdir(parents=True, exist_ok=True)
    payload = {"morphemes": [m.to_dict() for m in morphemes]}
    path = dest / "morphemes.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path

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

# Language surface, not project vocabulary. Ranking these tells you the
# language, not the system.
_LANG_STOP = _STOP | {
    "def",
    "class",
    "function",
    "async",
    "return",
    "import",
    "from",
    "export",
    "const",
    "let",
    "var",
    "pub",
    "fn",
    "self",
    "this",
    "none",
    "true",
    "false",
    "null",
    "undefined",
    "str",
    "int",
    "float",
    "bool",
    "list",
    "dict",
    "tuple",
    "set",
}

_DECL = re.compile(
    r"^\s*(?:async\s+)?(def|class|function|export|pub|fn|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)"
)


@dataclass
class Morpheme:
    id: str
    surface: str
    stem: str
    kind: str  # ident | heading | caption | clip | phrase | label | filename | visual.*
    weight: float = 1.0
    sources: list[str] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "surface": self.surface,
            "stem": self.stem,
            "kind": self.kind,
            "weight": round(self.weight, 4),
            "sources": list(self.sources)[:8],
            "rules": list(self.rules),
        }


def extract_morphemes(
    pages: list[dict[str, Any]],
    *,
    top_k: int = 80,
    symbols: list[dict[str, Any]] | None = None,
) -> list[Morpheme]:
    counts: Counter[tuple[str, str]] = Counter()
    sources: dict[tuple[str, str], list[str]] = {}
    rules: dict[tuple[str, str], list[str]] = {}

    def add(kind: str, raw: str, src: str, w: float = 1.0, *, rule: str = "unknown") -> None:
        for tok in tokenize(raw):
            if tok in _LANG_STOP or len(tok) < 3:
                continue
            key = (kind, tok)
            counts[key] += w
            bucket = sources.setdefault(key, [])
            if src not in bucket and len(bucket) < 6:
                bucket.append(src)
            applied = rules.setdefault(key, [])
            if rule not in applied:
                applied.append(rule)

    for s in symbols or []:
        if s.get("private"):
            continue
        name = str(s.get("name") or "")
        path = str(s.get("path") or "")
        start = int(s.get("lineno") or 1)
        end = int(s.get("end_lineno") or start)
        add("ident", name, f"{path}#L{start}-{end}", 2.0, rule="ident.definition")

    for page in pages:
        src = str(page.get("id") or page.get("path") or "")
        path = str(page.get("path") or "")
        heading = str(page.get("heading") or "")
        text = str(page.get("text") or "")
        mod = str(page.get("modality") or "")
        add("filename", Path(path).stem.replace("-", " "), src, 1.2, rule="filename.stem")
        if heading:
            add("heading", heading, src, 1.6, rule="heading.text")
        if mod == "image":
            add("caption", text, src, 1.8, rule=_caption_rule(page))
        if mod == "video":
            add("clip", text, src, 1.8, rule=_caption_rule(page))
        if mod == "code":
            if not symbols:
                decl = _DECL.match(heading) if heading else None
                if decl:
                    add("ident", decl.group(2), src, 1.4, rule="ident.declaration")
                elif heading:
                    add("ident", Path(path).stem, src, 1.4, rule="ident.module")
                for ln in text.splitlines()[:80]:
                    m = _DECL.match(ln)
                    if m:
                        add("ident", m.group(2), src, 1.5, rule="ident.declaration")
        else:
            add("label", heading, src, 1.1, rule="heading.text")
            for m in _PHRASE.findall(text[:4000]):
                add("phrase", m, src, 1.3, rule="phrase.capitalized")
            add("label", text[:800], src, 0.6, rule="label.text")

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
                rules=rules.get((kind, stem), []),
            )
        )
        if len(out) >= top_k:
            break
    return out


def _caption_rule(page: dict[str, Any]) -> str:
    """Which construction produced this asset's text.

    An asset carries no words of its own, so what stands in for them — a
    model's reading, an author's sidecar, a link elsewhere — decides how far
    the resulting morphemes sit from the pixels.
    """
    source = str(page.get("source") or "")
    if source.startswith("reference:"):
        return "caption.reference"
    if source.startswith("visual:"):
        return "clip.visual"
    if source.startswith("sidecar") or source == "sidecar":
        return "caption.sidecar"
    if source in {"", "pageindex"}:
        return "caption.sidecar"
    return "caption.vision"


def persist_morphemes(root: Path, morphemes: list[Morpheme]) -> Path:
    dest = store_dir(root) / "rag"
    dest.mkdir(parents=True, exist_ok=True)
    payload = {"morphemes": [m.to_dict() for m in morphemes]}
    path = dest / "morphemes.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path

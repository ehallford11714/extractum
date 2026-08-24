"""Classify project domain from indexed evidence (offline heuristic)."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.embed import tokenize
from extractum.paths import store_dir

# Nested ontology: domain → family → kind. Open set: unmatched tokens stay off-path.
PROJECT_ONTOLOGY: dict[str, Any] = {
    "software": {
        "_kw": (
            "src",
            "lib",
            "pkg",
            "pyproject",
            "package.json",
            "cargo",
            "go.mod",
            "class",
            "def",
            "function",
            "module",
            "import",
            "test",
            "pytest",
        ),
        "ml": {
            "_kw": ("model", "train", "dataset", "neural", "llm", "embedding", "pytorch", "tensorflow", "inference"),
            "nlp": {"_kw": ("nlp", "tokenizer", "bert", "transformer", "language", "text")},
        },
        "web": {"_kw": ("api", "http", "frontend", "react", "flask", "django", "express", "route")},
        "cli": {"_kw": ("cli", "argparse", "click", "command", "terminal")},
        "auth": {"_kw": ("auth", "oauth", "jwt", "login", "session")},
    },
    "docs": {
        "_kw": ("readme", "docs", "documentation", "wiki", "handbook", "guide", "changelog", "adr"),
        "knowledge-base": {"_kw": ("knowledge", "kb", "faq", "howto", "runbook")},
        "papers": {"_kw": ("abstract", "citation", "bibliography", "references")},
    },
    "design": {
        "_kw": ("figma", "sketch", "assets", "images", "png", "svg", "mockup", "wireframe", "brand"),
        "images": {"_kw": ("photo", "illustration", "icon", "logo", "caption")},
    },
    "research": {
        "_kw": ("paper", "arxiv", "hypothesis", "experiment", "survey", "preprint", "dataset", "ablation"),
        "ml": {"_kw": ("learning", "neural", "benchmark", "eval", "model")},
        "nlp": {"_kw": ("nlp", "language", "corpus", "token")},
        "papers": {"_kw": ("pdf", "abstract", "doi", "cite")},
        "biology": {
            "_kw": (
                "fasta",
                "gene",
                "genome",
                "protein",
                "nucleotide",
                "exon",
                "refseq",
                "accession",
                "mutation",
                "transcript",
                "cds",
            ),
            "cancer": {
                "_kw": (
                    "cancer",
                    "tumor",
                    "tumour",
                    "oncogene",
                    "brca1",
                    "brca2",
                    "tp53",
                    "carcinoma",
                    "breast",
                )
            },
            "sequence": {"_kw": ("fasta", "fastq", "alignment", "accession", "cds")},
        },
    },
    "data": {
        "_kw": ("csv", "parquet", "dataset", "table", "schema", "dataframe", "etl", "warehouse"),
        "tabular": {"_kw": ("column", "row", "spreadsheet", "xlsx")},
    },
}

_WEAK = 2.5


@dataclass
class DomainGuess:
    type_path: list[str]
    label: str
    stance: str
    confidence: float
    matched: list[str] = field(default_factory=list)
    candidates: list[dict[str, Any]] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type_path": list(self.type_path),
            "label": self.label,
            "stance": self.stance,
            "confidence": round(self.confidence, 4),
            "matched": list(self.matched)[:24],
            "candidates": list(self.candidates)[:8],
            "evidence": list(self.evidence)[:16],
        }


def _walk(node: dict[str, Any], tokens: set[str], path: list[str], hits: list[tuple[list[str], float, list[str]]]) -> None:
    kws = tuple(node.get("_kw") or ())
    matched = [k for k in kws if k in tokens or any(k.replace(".", "") in t or t in k for t in tokens)]
    if matched:
        hits.append((path[:], float(len(matched)) * (1.0 + 0.2 * len(path)), matched))
    for key, child in node.items():
        if key.startswith("_") or not isinstance(child, dict):
            continue
        _walk(child, tokens, path + [key], hits)


def _blob_from_evidence(
    *,
    structure: dict[str, Any] | None,
    pages: list[dict[str, Any]] | None,
    morphemes: list[dict[str, Any]] | None,
    readme: str,
) -> tuple[str, list[str]]:
    parts: list[str] = [readme]
    evidence: list[str] = []
    if readme.strip():
        evidence.append("readme")
    mods = (structure or {}).get("modalities") or {}
    for m, n in mods.items():
        parts.append(f"{m} " * min(int(n), 12))
        evidence.append(f"modality:{m}:{n}")
    for p in (pages or [])[:80]:
        parts.append(str(p.get("path") or ""))
        parts.append(str(p.get("heading") or ""))
        parts.append(str(p.get("text") or "")[:400])
        if p.get("id"):
            evidence.append(str(p["id"]))
    for m in (morphemes or [])[:40]:
        parts.append(str(m.get("stem") or ""))
        if m.get("id"):
            evidence.append(str(m["id"]))
    return "\n".join(parts), evidence[:24]


def classify_domain(
    *,
    structure: dict[str, Any] | None = None,
    pages: list[dict[str, Any]] | None = None,
    morphemes: list[dict[str, Any]] | None = None,
    readme: str = "",
    root: Path | None = None,
    persist: bool = True,
) -> DomainGuess:
    blob, evidence = _blob_from_evidence(
        structure=structure, pages=pages, morphemes=morphemes, readme=readme
    )
    tokens = set(tokenize(blob))
    hits: list[tuple[list[str], float, list[str]]] = []
    for domain, child in PROJECT_ONTOLOGY.items():
        if isinstance(child, dict):
            _walk(child, tokens, [domain], hits)
    hits.sort(key=lambda x: -x[1])
    scored: list[tuple[list[str], float, list[str]]] = []
    seen: set[str] = set()
    for path, score, matched in hits:
        key = "/".join(path)
        if key in seen:
            continue
        seen.add(key)
        scored.append((path, score, matched))

    mods = (structure or {}).get("modalities") or {}
    total = sum(int(v) for v in mods.values()) or 1
    image_frac = int(mods.get("image") or 0) / total
    text_frac = int(mods.get("text") or 0) / total
    code_frac = int(mods.get("code") or 0) / total
    seq_n = int(mods.get("sequence") or 0)
    if seq_n:
        scored.append(
            (["research", "biology", "sequence"], 4.5 + 0.4 * seq_n, ["sequence-present"])
        )
        scored.sort(key=lambda x: -x[1])
    elif image_frac >= 0.5:
        scored.insert(0, (["design", "images"], 3.0 + image_frac, ["image-majority"]))
    elif text_frac >= 0.6 and code_frac < 0.15:
        scored.insert(0, (["docs"], 3.0 + text_frac, ["text-majority"]))
    elif code_frac >= 0.4:
        scored.insert(0, (["software"], 3.0 + code_frac, ["code-majority"]))

    if not scored:
        guess = DomainGuess(type_path=[], label="unknown", stance="insufficient", confidence=0.0, evidence=evidence)
    else:
        top_path, top_score, matched = scored[0]
        second = scored[1][1] if len(scored) > 1 else 0.0
        mixed = second > 0 and top_score < second * 1.25 and top_score - second < 1.5
        if mixed and scored[0][0][0] != scored[1][0][0]:
            type_path = ["mixed", scored[0][0][0], scored[1][0][0]]
            stance = "ok" if top_score >= _WEAK else "insufficient"
            label = "/".join(type_path)
        else:
            type_path = list(top_path)
            label = "/".join(type_path)
            stance = "ok" if top_score >= _WEAK else "insufficient"
        conf = min(1.0, top_score / 12.0)
        if stance == "insufficient":
            conf = min(conf, 0.35)
        guess = DomainGuess(
            type_path=type_path,
            label=label or "unknown",
            stance=stance,
            confidence=conf,
            matched=matched,
            candidates=[{"type_path": p, "score": round(s, 3), "matched": m[:8]} for p, s, m in scored[:6]],
            evidence=evidence,
        )

    if persist and root is not None:
        dest = store_dir(root)
        (dest / "domain.json").write_text(json.dumps(guess.to_dict(), indent=2), encoding="utf-8")
    return guess


def load_domain(root: Path) -> dict[str, Any] | None:
    p = store_dir(root) / "domain.json"
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return None

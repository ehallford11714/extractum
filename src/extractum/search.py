"""Native tree search (grep-like + structure)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from extractum.embed import tokenize
from extractum.paths import modality_of, read_text, scan_tree, walk_files


@dataclass
class SearchHit:
    path: str
    line: int
    snippet: str
    modality: str
    score: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "line": self.line,
            "snippet": self.snippet[:240],
            "modality": self.modality,
            "score": round(self.score, 4),
        }


def structure_index(root: Path, *, max_files: int = 20000) -> dict[str, Any]:
    scan = scan_tree(root, max_files=max_files)
    mods: dict[str, int] = {}
    exts: dict[str, int] = {}
    total_bytes = 0
    for p in scan.files:
        m = modality_of(p)
        mods[m] = mods.get(m, 0) + 1
        ext = p.suffix.lower() or "(none)"
        exts[ext] = exts.get(ext, 0) + 1
        try:
            total_bytes += p.stat().st_size
        except OSError:
            pass
    return {
        "file_count": len(scan.files),
        "total_bytes": total_bytes,
        "truncated": scan.truncated,
        "total_seen": scan.total_seen,
        "skipped_dirs": scan.skipped_dirs,
        "modalities": dict(sorted(mods.items(), key=lambda x: -x[1])),
        "extensions": dict(sorted(exts.items(), key=lambda x: -x[1])[:24]),
        "top_paths": [p.relative_to(root).as_posix() for p in scan.files[:40]],
    }


def search_tree(
    root: Path,
    query: str,
    *,
    max_hits: int = 80,
    extra_terms: list[str] | None = None,
) -> list[SearchHit]:
    q = (query or "").strip()
    terms = [t.lower() for t in tokenize(q)]
    for t in extra_terms or []:
        tl = t.lower().strip()
        if tl and tl not in terms:
            terms.append(tl)
    if not terms:
        return []
    hits: list[SearchHit] = []
    for path in walk_files(root):
        rel = path.relative_to(root).as_posix()
        mod = modality_of(path)
        path_l = rel.lower()
        path_score = sum(1 for t in terms if t in path_l)
        if path_score:
            hits.append(
                SearchHit(path=rel, line=0, snippet=rel, modality=mod, score=float(path_score) + 0.2)
            )
        body = read_text(path, limit=80_000)
        if body is None:
            continue
        for i, line in enumerate(body.splitlines(), 1):
            low = line.lower()
            n = sum(1 for t in terms if t in low)
            if n:
                hits.append(
                    SearchHit(path=rel, line=i, snippet=line.strip(), modality=mod, score=float(n))
                )
                if len(hits) >= max_hits * 4:
                    break
        if len(hits) >= max_hits * 4:
            break
    hits.sort(key=lambda h: (-h.score, h.path, h.line))
    return hits[:max_hits]


def search_project(
    root: Path,
    query: str,
    *,
    extra_terms: list[str] | None = None,
    max_hits: int = 80,
) -> dict[str, Any]:
    hits = search_tree(root, query, max_hits=max_hits, extra_terms=extra_terms)
    return {
        "query": query,
        "extra_terms": list(extra_terms or [])[:24],
        "hit_count": len(hits),
        "hits": [h.to_dict() for h in hits],
        "structure": structure_index(root),
    }

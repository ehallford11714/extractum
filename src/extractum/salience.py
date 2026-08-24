"""Salience and predicted blast radius.

PageRank runs on resolved structure (imports, calls, tests, defines), not on
token strings. Prediction is the reverse walk: if this file changes, these
files import it or call it. That is a graph fact, not a guess about intent.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any


def rank_model(
    *,
    imports: list[dict[str, Any]],
    symbols: list[dict[str, Any]],
    calls: list[dict[str, Any]],
    tests: list[dict[str, Any]],
    iterations: int = 20,
    damping: float = 0.85,
) -> dict[str, Any]:
    nodes: set[str] = set()
    edges: list[tuple[str, str, float]] = []

    def add(src: str, tgt: str, w: float) -> None:
        if not src or not tgt:
            return
        nodes.add(src)
        nodes.add(tgt)
        edges.append((src, tgt, w))

    for row in imports:
        if row.get("kind") == "internal" and row.get("target"):
            add(f"file:{row['source']}", f"file:{row['target']}", 1.0)
    for row in calls:
        if row.get("caller") and row.get("callee"):
            add(str(row["caller"]), str(row["callee"]), 0.7)
    for row in tests:
        add(f"file:{row['source']}", f"file:{row['target']}", 0.5)
    for s in symbols:
        add(f"file:{s.get('path')}", str(s.get("id") or ""), 0.3)

    ranks = _pagerank(nodes, edges, iterations=iterations, damping=damping)
    files = {k: v for k, v in ranks.items() if k.startswith("file:")}
    inbound: dict[str, int] = defaultdict(int)
    outbound: dict[str, int] = defaultdict(int)
    for row in imports:
        if row.get("kind") != "internal" or not row.get("target"):
            continue
        inbound[str(row["target"])] += 1
        outbound[str(row["source"])] += 1
        inbound.setdefault(str(row["source"]), inbound.get(str(row["source"]), 0))
        outbound.setdefault(str(row["target"]), outbound.get(str(row["target"]), 0))

    internals = sorted({str(r.get("source") or "") for r in imports if r.get("kind") == "internal"} |
                       {str(r.get("target") or "") for r in imports if r.get("kind") == "internal" and r.get("target")})
    hubs = sorted(internals, key=lambda p: (-inbound.get(p, 0), -files.get(f"file:{p}", 0), p))[:12]
    leaves = [p for p in internals if inbound.get(p, 0) == 0]
    packages = _packages(internals)
    tested = {str(t.get("target") or "") for t in tests}
    untested = [p for p in internals if p not in tested and not _is_test(p)]
    impact = {p: _downstream(p, imports) for p in hubs[:8]}

    return {
        "ranks": {k: round(v, 6) for k, v in sorted(ranks.items(), key=lambda kv: -kv[1])[:80]},
        "file_ranks": {k[5:]: round(v, 6) for k, v in sorted(files.items(), key=lambda kv: -kv[1])},
        "hubs": [{"path": p, "importers": inbound.get(p, 0), "imports": outbound.get(p, 0)} for p in hubs],
        "leaves": leaves[:16],
        "packages": packages,
        "untested": untested[:16],
        "predict": [
            {
                "path": p,
                "if_changed": impact.get(p) or [],
                "importers": inbound.get(p, 0),
            }
            for p in hubs[:8]
        ],
    }


def _pagerank(
    nodes: set[str],
    edges: list[tuple[str, str, float]],
    *,
    iterations: int,
    damping: float,
) -> dict[str, float]:
    if not nodes:
        return {}
    n = len(nodes)
    rank = {k: 1.0 / n for k in nodes}
    outbound: dict[str, float] = defaultdict(float)
    inbound: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for src, tgt, w in edges:
        outbound[src] += w
        inbound[tgt].append((src, w))
    dangling = [k for k in nodes if outbound.get(k, 0) <= 0]
    for _ in range(iterations):
        nxt = {k: (1.0 - damping) / n for k in nodes}
        leak = damping * sum(rank[k] for k in dangling) / n
        for node in nodes:
            nxt[node] += leak
            for src, w in inbound.get(node) or []:
                total = outbound.get(src) or 0.0
                if total > 0:
                    nxt[node] += damping * rank[src] * (w / total)
        rank = nxt
    return rank


def _packages(paths: list[str]) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for p in paths:
        parts = Path(p).parts
        if len(parts) >= 2 and parts[0] in {"src", "lib"}:
            key = parts[1]
        elif len(parts) >= 2:
            key = parts[0]
        else:
            key = Path(p).stem
        groups[key].append(p)
    return [{"name": k, "files": sorted(v), "size": len(v)} for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))]


def _is_test(path: str) -> bool:
    name = Path(path).name
    posix = path.replace("\\", "/")
    return name.startswith("test_") or name.endswith("_test.py") or "/tests/" in f"/{posix}/"


def _downstream(path: str, imports: list[dict[str, Any]], *, limit: int = 12) -> list[str]:
    """Files that import `path`, transitively — the predicted blast radius."""
    rev: dict[str, list[str]] = defaultdict(list)
    for row in imports:
        if row.get("kind") == "internal" and row.get("target"):
            rev[str(row["target"])].append(str(row["source"]))
    seen = {path}
    q = [path]
    out: list[str] = []
    while q and len(out) < limit:
        cur = q.pop(0)
        for src in rev.get(cur) or []:
            if src in seen:
                continue
            seen.add(src)
            out.append(src)
            q.append(src)
    return out


def score_page(page: dict[str, Any], file_ranks: dict[str, float]) -> float:
    """Salience of a page for the scaffold. Module docs and public defs beat mid-function slices."""
    path = str(page.get("path") or "")
    heading = str(page.get("heading") or "")
    text = str(page.get("text") or "")
    start = int(page.get("start") or 0)
    base = float(file_ranks.get(path) or 0.01)
    bonus = 0.4
    name = Path(path).name.lower()
    if name.startswith("readme"):
        bonus = 1.8
    elif start and start <= 3:
        bonus = 1.6
    elif text.lstrip().startswith(('"""', "'''")):
        bonus = 1.7
    elif heading.startswith(("def ", "class ", "async def ", "function ", "export ", "fn ", "pub ")):
        name_bit = heading.split()[1] if len(heading.split()) > 1 else ""
        bonus = 0.5 if name_bit.startswith("_") else 1.4
    elif str(page.get("modality") or "") == "sequence":
        bonus = 1.5
    elif str(page.get("modality") or "") == "text":
        bonus = 1.1
    return base * bonus

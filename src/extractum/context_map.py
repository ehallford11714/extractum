"""Compressed context map (budgeted summary). Complete net lives in context.md."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from extractum.paths import store_dir


def _trim(text: str, n: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def build_context_map(
    *,
    root: Path,
    structure: dict[str, Any] | None = None,
    domain: dict[str, Any] | None = None,
    lit: dict[str, Any] | None = None,
    pages: list[dict[str, Any]] | None = None,
    morphemes: list[dict[str, Any]] | None = None,
    graph: dict[str, Any] | None = None,
    rag: dict[str, Any] | None = None,
    budget: int = 8000,
    persist: bool = True,
) -> dict[str, Any]:
    budget = max(1500, min(int(budget), 32000))
    evidence: list[str] = []
    claims: list[dict[str, Any]] = []
    spine = {
        "root": str(root),
        "modalities": (structure or {}).get("modalities") or {},
        "file_count": (structure or {}).get("file_count"),
        "top_paths": ((structure or {}).get("top_paths") or [])[:12],
    }
    d = domain or {}
    domain_block = {
        "label": d.get("label") or "unknown",
        "type_path": d.get("type_path") or [],
        "stance": d.get("stance") or "insufficient",
        "confidence": d.get("confidence"),
        "matched": (d.get("matched") or [])[:8],
    }
    if d.get("label"):
        evidence.append(f"domain:{d.get('label')}")
        claims.append(
            {
                "claim": f"Project domain typed as {d.get('label')}",
                "evidence": [f"domain:{d.get('label')}"] + list(d.get("evidence") or [])[:4],
                "falsifier": "not in index / insufficient",
            }
        )
    lit_recs = list((lit or {}).get("records") or [])[:6]
    lit_spine = []
    for rec in lit_recs:
        rid = str(rec.get("id") or "")
        if rid:
            evidence.append(rid)
        lit_spine.append(
            {
                "id": rid,
                "title": _trim(str(rec.get("title") or ""), 80),
                "year": rec.get("year"),
                "source": rec.get("source"),
                "url": rec.get("url"),
                "stance": rec.get("stance") or "insufficient",
            }
        )
    if lit_spine:
        claims.append(
            {
                "claim": "Literature bolsters search vocabulary for this domain",
                "evidence": [r["id"] for r in lit_spine if r.get("id")],
                "falsifier": "not in index / insufficient — papers are not project files",
            }
        )
    page_hi = []
    for p in (rag or {}).get("pages") or (pages or [])[:8]:
        pid = str(p.get("id") or "")
        if pid:
            evidence.append(pid)
        page_hi.append(
            {
                "id": pid,
                "path": p.get("path"),
                "heading": _trim(str(p.get("heading") or ""), 60),
                "excerpt": _trim(str(p.get("text") or ""), 180),
                "source": p.get("source"),
                "stance": p.get("stance"),
            }
        )
    captions = []
    for p in pages or []:
        if p.get("modality") != "image":
            continue
        pid = str(p.get("id") or "")
        if pid:
            evidence.append(pid)
        captions.append(
            {
                "id": pid,
                "path": p.get("path"),
                "caption": _trim(str(p.get("text") or ""), 160),
                "source": p.get("source") or "fs",
                "confidence": p.get("confidence"),
                "stance": p.get("stance") or "insufficient",
            }
        )
        if len(captions) >= 8:
            break
    morph_hi = []
    for m in (rag or {}).get("morphemes") or (morphemes or [])[:10]:
        mid = str(m.get("id") or "")
        if mid:
            evidence.append(mid)
        morph_hi.append({"id": mid, "stem": m.get("stem"), "kind": m.get("kind")})
    g_nodes = []
    for n in (graph or {}).get("nodes") or []:
        if n.get("kind") in {"domain", "type", "lit", "page", "morpheme", "image", "policy"}:
            nid = str(n.get("id") or "")
            if nid:
                evidence.append(nid)
            g_nodes.append({"id": nid, "kind": n.get("kind"), "label": _trim(str(n.get("label") or ""), 50)})
            if len(g_nodes) >= 18:
                break
    pack_lines = [
        f"# extractum compressed map (not the complete net — load context.md)",
        f"root: {root}",
        f"domain: {domain_block.get('label')} ({'/'.join(domain_block.get('type_path') or [])}) stance={domain_block.get('stance')}",
        f"modalities: {spine.get('modalities')}",
        "",
        "## claims",
    ]
    for c in claims:
        pack_lines.append(f"- {c['claim']}  evidence={','.join(c['evidence'][:4])}  falsifier={c['falsifier']}")
    pack_lines += ["", "## pages"]
    for p in page_hi[:8]:
        pack_lines.append(f"- `{p.get('id')}` {p.get('heading')} — {_trim(str(p.get('excerpt') or ''), 120)}")
    pack_lines += ["", "## image captions"]
    if not captions:
        pack_lines.append("- insufficient: no image model ran")
    for c in captions:
        pack_lines.append(f"- `{c.get('id')}` source=`{c.get('source')}` conf={c.get('confidence')} stance=`{c.get('stance')}` — {c.get('caption')}")
    pack_lines += ["", "## morphemes", ", ".join(f"{m.get('stem')}({m.get('kind')})" for m in morph_hi[:12]) or "(none)", ""]
    pack_lines.append("## lit spine (search context only)")
    if not lit_spine:
        pack_lines.append("- insufficient: no literature fetched")
    for r in lit_spine:
        pack_lines.append(f"- `{r.get('id')}` {r.get('title')} ({r.get('year') or '?'})")
    pack_lines += ["", "Falsifier: not in index / insufficient.", "Complete net: `.extractum/context.md`. Viz: `.extractum/graph.html`."]
    pack_md = "\n".join(pack_lines)
    if len(pack_md) > budget:
        pack_md = pack_md[: budget - 40] + "\n…[truncated to budget]\n"
    payload = {
        "project": str(root),
        "budget": budget,
        "chars": len(pack_md),
        "spine": spine,
        "domain": domain_block,
        "lit": lit_spine,
        "pages": page_hi,
        "images": captions,
        "morphemes": morph_hi,
        "graph": g_nodes,
        "claims": claims,
        "evidence": list(dict.fromkeys(evidence))[:80],
        "falsifier": "not in index / insufficient",
        "complete_net": ".extractum/context.md",
        "viz": ".extractum/graph.html",
        "pack_md": pack_md,
    }
    if persist:
        dest = store_dir(root)
        (dest / "context_map.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        (dest / "context_map.md").write_text(pack_md, encoding="utf-8")
    return payload

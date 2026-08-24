"""Compressed context map (budgeted summary). Complete net lives in context.md."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from extractum.paths import store_dir


def _trim(text: str, n: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _visual_summary(
    worlds: list[dict[str, Any]],
    evidence: list[str],
    claims: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Per-asset visual spine: shots, camera, objects, and predicted movement."""
    rows: list[dict[str, Any]] = []
    for world in worlds[:8]:
        rel = str(world.get("path") or "")
        cmap = world.get("context_map") or {}
        obs = world.get("observation") or {}
        cam = obs.get("camera") or (cmap.get("world") or {}).get("camera") or {}
        objects = obs.get("objects") or cmap.get("objects") or []
        anchor = next(
            (
                str(w.get("anchor") or "")
                for w in [world]
                if w.get("anchor")
            ),
            "",
        )
        spine = cmap.get("spine") or {}
        row = {
            "path": rel,
            "modality": world.get("modality"),
            "backend": world.get("backend"),
            "frames": world.get("frames") or spine.get("frames"),
            "duration_s": world.get("duration_s") or spine.get("duration_s"),
            "shots": len(obs.get("shots") or cmap.get("shots") or []),
            "windows": len(obs.get("windows") or cmap.get("windows") or []),
            "camera": cam.get("meaning"),
            "camera_stance": cam.get("stance"),
            "objects": len(objects),
            "movers": len(obs.get("movers") or []),
            "interactions": len(obs.get("interactions") or []),
            "predictions": [
                {
                    "object": p.get("object"),
                    "mode": p.get("mode"),
                    "events": [e.get("kind") for e in p.get("events") or []],
                    "stance": p.get("stance"),
                }
                for p in (obs.get("predictions") or [])[:4]
            ],
            "map": f".extractum/visual/{re.sub(r'[^a-zA-Z0-9._-]+', '_', rel)[:80]}/context_map.md",
            "stance": world.get("stance") or "insufficient",
        }
        rows.append(row)
        for eid in (cmap.get("evidence") or [])[:6]:
            evidence.append(str(eid))
        if anchor:
            evidence.append(anchor)
        if rel:
            claims.append(
                {
                    "claim": f"{rel} observed as {row['modality']}: {row['objects']} object(s), camera {row['camera']}",
                    "evidence": (cmap.get("evidence") or [])[:4] or [f"file:{rel}"],
                    "falsifier": "not observed / insufficient",
                }
            )
    return rows


def _coverage(
    structure: dict[str, Any],
    pages: list[dict[str, Any]],
) -> dict[str, Any]:
    """What the scan reached, per modality, and how much of it could be read.

    A map that lists only the files it understood looks complete while hiding
    the rest, so opaque formats are counted here rather than dropped.
    """
    by_path: dict[str, dict[str, Any]] = {}
    for page in pages:
        path = str(page.get("path") or "")
        if path and path not in by_path:
            by_path[path] = page
    per_modality: dict[str, dict[str, int]] = {}
    for page in by_path.values():
        mod = str(page.get("modality") or "other")
        row = per_modality.setdefault(mod, {"files": 0, "read": 0, "opaque": 0})
        row["files"] += 1
        if str(page.get("stance") or "") == "insufficient":
            row["opaque"] += 1
        else:
            row["read"] += 1
    ordered = dict(sorted(per_modality.items(), key=lambda kv: -kv[1]["files"]))
    files = len(by_path)
    opaque = sum(r["opaque"] for r in per_modality.values())
    return {
        "files_indexed": files,
        "files_seen": structure.get("total_seen") or files,
        "truncated": bool(structure.get("truncated")),
        "readable": files - opaque,
        "opaque": opaque,
        "modalities": ordered,
        "extensions": dict(list((structure.get("extensions") or {}).items())[:16]),
        "total_bytes": structure.get("total_bytes"),
    }


def _provenance_summary(
    morphemes: list[dict[str, Any]],
    enrichment: dict[str, Any],
) -> dict[str, Any]:
    """What the vocabulary rests on, and what the second pass could not save."""
    from extractum.provenance import DEGREE_MEANING, degree_histogram

    hist = degree_histogram(morphemes)
    return {
        "degrees": hist,
        "meaning": {k: v for k, v in DEGREE_MEANING.items() if k in hist},
        "resolved": list(enrichment.get("resolved") or [])[:8],
        "unresolved": list(enrichment.get("unresolved") or [])[:8],
        "resolved_count": enrichment.get("resolved_count") or 0,
        "unresolved_count": enrichment.get("unresolved_count") or 0,
    }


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
    visual_worlds: list[dict[str, Any]] | None = None,
    enrichment: dict[str, Any] | None = None,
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
        prov = m.get("provenance") or {}
        morph_hi.append(
            {
                "id": mid,
                "stem": m.get("stem"),
                "kind": m.get("kind"),
                "degree": prov.get("degree"),
                "label": prov.get("label"),
                "corroboration": prov.get("corroboration"),
                "explanation": prov.get("explanation"),
            }
        )
    prov_block = _provenance_summary(morphemes or [], enrichment or {})
    coverage = _coverage(structure or {}, pages or [])
    visual_hi = _visual_summary(visual_worlds or [], evidence, claims)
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
    pack_lines += ["", "## visual (physics + objects)"]
    if not visual_hi:
        pack_lines.append("- insufficient: no images or clips observed")
    for v in visual_hi:
        pack_lines.append(
            f"- `{v.get('path')}` {v.get('modality')} backend=`{v.get('backend')}` "
            f"frames={v.get('frames')} shots={v.get('shots')} camera={v.get('camera')} "
            f"objects={v.get('objects')} movers={v.get('movers')} interactions={v.get('interactions')}"
        )
        for pr in v.get("predictions") or []:
            pack_lines.append(
                f"  - predict `{pr.get('object')}` mode={pr.get('mode')} events={pr.get('events')} stance={pr.get('stance')}"
            )
    pack_lines += [
        "",
        "## morphemes (degree = steps from the asset; 0 observed → 3 external)",
        ", ".join(
            f"{m.get('stem')}({m.get('kind')}/d{m.get('degree') if m.get('degree') is not None else '-'})"
            for m in morph_hi[:12]
        )
        or "(none)",
        "",
    ]
    for m in morph_hi[:6]:
        if m.get("explanation"):
            pack_lines.append(f"- {m['explanation']}")
    pack_lines += ["", "## coverage (every file, including the unreadable ones)"]
    pack_lines.append(
        f"- files: {coverage['files_indexed']} indexed / {coverage['files_seen']} seen"
        + ("  [TRUNCATED — raise --max-files]" if coverage["truncated"] else "")
    )
    pack_lines.append(f"- readable: {coverage['readable']}  opaque: {coverage['opaque']}")
    for mod, row in list(coverage["modalities"].items())[:12]:
        pack_lines.append(
            f"  - {mod}: {row['files']} file(s), {row['read']} read, {row['opaque']} opaque"
        )
    pack_lines += ["", "## provenance"]
    pack_lines.append(
        "- degrees: "
        + (", ".join(f"{k}={v}" for k, v in (prov_block.get("degrees") or {}).items()) or "(none)")
    )
    pack_lines.append(
        f"- second pass: resolved={prov_block.get('resolved_count')} "
        f"unresolved={prov_block.get('unresolved_count')}"
    )
    for row in (prov_block.get("resolved") or [])[:4]:
        pack_lines.append(f"  - resolved `{row.get('path')}` via {row.get('form')} in `{row.get('via')}`")
    for row in (prov_block.get("unresolved") or [])[:4]:
        pack_lines.append(f"  - insufficient `{row.get('path')}` — {row.get('reason')}")
    pack_lines.append("")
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
        "visual": visual_hi,
        "morphemes": morph_hi,
        "provenance": prov_block,
        "coverage": coverage,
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

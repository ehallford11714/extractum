"""Compressed context map: the briefing for one project.

Every explanation here is taken from that tree. The complete net lives in
context.md. Literature and RAG are not a substitute for these files.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from extractum.meaning import build_meaning, is_meta
from extractum.paths import safe_visual_key, store_dir
from extractum.salience import score_page


def _trim(text: str, n: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _first_sentences(text: str, n: int = 2, limit: int = 220) -> str:
    """The project's own opening, not a paraphrase."""
    raw = (text or "").strip()
    heading = ""
    lines = raw.splitlines()
    if lines and lines[0].lstrip().startswith("#"):
        heading = lines[0].lstrip("#").strip()
        raw = "\n".join(lines[1:]).strip()
    t = " ".join(raw.split()).strip()
    if t.startswith(('"""', "'''")):
        quote = t[:3]
        t = t[3:]
        end = t.find(quote)
        if 0 < end < 400:
            t = t[:end]
        t = " ".join(t.split())
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", t) if p.strip()]
    if parts:
        return _trim(" ".join(parts[:n]), limit)
    return _trim(heading, limit)


def _is_explanation(text: str) -> bool:
    """Skip import tables and bare definitions — they are not an explanation."""
    t = (text or "").strip()
    if not t or len(t) < 12:
        return False
    if t.startswith(("from ", "import ", "__all__", "def ", "class ", "async def ")):
        return False
    return True


def _pages_for(pages: list[dict[str, Any]], rel: str) -> list[dict[str, Any]]:
    rel = rel.replace("\\", "/")
    return [p for p in pages if str(p.get("path") or "").replace("\\", "/") == rel]


def _briefing(
    pages: list[dict[str, Any]],
    model: dict[str, Any],
    enrichment: dict[str, Any],
    evidence: list[str],
) -> list[dict[str, Any]]:
    """What this project says about itself, cited to its own pages.

    The briefing is the reason the map exists. Architecture and predict come
    after, once an agent knows what the tree is for and what it already explained.
    """
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(kind: str, text: str, ev: list[str]) -> None:
        text = _trim(text, 220)
        if not text or text in seen:
            return
        seen.add(text)
        ids = [str(x) for x in ev if x][:3]
        for eid in ids:
            evidence.append(eid)
        rows.append({"kind": kind, "text": text, "evidence": ids})

    readme = [
        p
        for p in pages
        if Path(str(p.get("path") or "")).name.lower().startswith("readme")
    ]
    if readme:
        excerpt = _first_sentences(str(readme[0].get("text") or ""))
        if excerpt and not is_meta(excerpt):
            add("readme", excerpt, [str(readme[0].get("id") or "")])

    docs_added = 0
    for p in pages:
        path = str(p.get("path") or "").replace("\\", "/").lower()
        if path.endswith("schema.md") or Path(path).name in {"notes.md", "changelog.md"}:
            excerpt = _first_sentences(str(p.get("text") or ""))
            if excerpt and not is_meta(excerpt):
                add("doc", excerpt, [str(p.get("id") or "")])
            docs_added += 1
            if docs_added >= 2:
                break

    surface = model.get("surface") or {}
    symbols = model.get("symbols") or []
    for entry in (surface.get("entries") or [])[:4]:
        target = str(entry.get("target") or "")
        name = str(entry.get("name") or "")
        mod = target.split(":", 1)[0].replace(".", "/")
        match_pages: list[dict[str, Any]] = []
        for p in pages:
            rel = str(p.get("path") or "").replace("\\", "/")
            if mod and rel.endswith(mod + ".py"):
                match_pages.append(p)
        if not match_pages:
            for s in symbols:
                if s.get("qualname") == target.rsplit(":", 1)[-1] or s.get("name") == target.rsplit(":", 1)[-1]:
                    match_pages = _pages_for(pages, str(s.get("path") or ""))
                    break
        excerpt = _first_sentences(str((match_pages[0].get("text") if match_pages else "") or ""))
        ev = [str(match_pages[0].get("id") or "")] if match_pages else []
        if excerpt and _is_explanation(excerpt):
            add("entry", f"enter `{name}` → `{target}` — {excerpt}", ev)
        else:
            add("entry", f"enter `{name}` → `{target}`", ev)

    for hub in ((model.get("salience") or {}).get("hubs") or [])[:4]:
        rel = str(hub.get("path") or "")
        found = _pages_for(pages, rel)
        if not found:
            continue
        excerpt = _first_sentences(str(found[0].get("text") or ""))
        if excerpt and _is_explanation(excerpt):
            add("hub", f"`{rel}` — {excerpt}", [str(found[0].get("id") or "")])

    if not rows:
        add("gap", "insufficient: this project has no prose that explains itself", [])
    return rows[:12]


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
                    "events": [e.get("kind") if isinstance(e, dict) else e for e in p.get("events") or []],
                    "stance": p.get("stance"),
                }
                for p in (obs.get("predictions") or cmap.get("predictions") or [])[:4]
            ],
            "regions": [
                {"label": r.get("label"), "brightness": r.get("brightness")}
                for r in ((world.get("surroundings") or cmap.get("surroundings") or {}).get("regions") or [])[:9]
            ],
            "map": f".extractum/visual/{safe_visual_key(rel)}/context_map.md",
            "net": f".extractum/visual/{safe_visual_key(rel)}/context.md",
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


def _sequence_rows(pages: list[dict[str, Any]], evidence: list[str]) -> list[dict[str, Any]]:
    """FASTA records as first-class map rows."""
    rows: list[dict[str, Any]] = []
    meta = re.compile(r"length=(\d+)\s+alphabet=(\S+)(?:\s+gc=([\d.]+))?")
    for p in pages:
        if str(p.get("modality") or "") != "sequence":
            continue
        pid = str(p.get("id") or "")
        if pid:
            evidence.append(pid)
        text = str(p.get("text") or "")
        m = meta.search(text)
        rows.append(
            {
                "id": pid,
                "path": p.get("path"),
                "heading": _trim(str(p.get("heading") or ""), 80),
                "length": int(m.group(1)) if m else None,
                "alphabet": m.group(2) if m else "",
                "gc": m.group(3) if m else None,
                "excerpt": _trim(text, 160),
                "stance": p.get("stance") or "ok",
            }
        )
        if len(rows) >= 8:
            break
    return rows


def _peripheral_block(peripheral: dict[str, Any] | None, evidence: list[str]) -> dict[str, Any]:
    peri = peripheral or {}
    validations = []
    for row in (peri.get("validations") or [])[:8]:
        rid = str(row.get("id") or "")
        if rid:
            evidence.append(rid)
        validations.append(
            {
                "id": rid,
                "term": row.get("term"),
                "page": row.get("page"),
                "title": _trim(str(row.get("title") or ""), 80),
                "url": row.get("url"),
                "source": row.get("source"),
                "year": row.get("year"),
                "degree": row.get("degree") or 3,
                "stance": row.get("stance") or "external",
                "snippet": _trim(str(row.get("snippet") or ""), 220),
            }
        )
    related = []
    for row in (peri.get("peripheral") or [])[:6]:
        rid = str(row.get("id") or "")
        if rid:
            evidence.append(rid)
        related.append(
            {
                "id": rid,
                "term": row.get("term"),
                "title": _trim(str(row.get("title") or ""), 80),
                "url": row.get("url"),
                "source": row.get("source"),
                "year": row.get("year"),
                "degree": row.get("degree") or 3,
                "stance": row.get("stance") or "external",
                "snippet": _trim(str(row.get("snippet") or ""), 220),
            }
        )
    return {
        "anchors": list(peri.get("anchors") or [])[:8],
        "validations": validations,
        "related": related,
        "stance": peri.get("stance") or "insufficient",
        "reason": peri.get("reason") or "",
        "note": peri.get("note")
        or "web hits are peripheral context; they do not prove sequence identity",
    }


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


def _ranked_pages(
    pages: list[dict[str, Any]],
    rag: dict[str, Any],
    model: dict[str, Any],
    evidence: list[str],
) -> list[dict[str, Any]]:
    file_ranks = ((model.get("salience") or {}).get("file_ranks") or {})
    rag_ids = {str(p.get("id") or "") for p in (rag.get("pages") or [])}
    scored: list[tuple[float, dict[str, Any]]] = []
    for p in pages:
        s = score_page(p, file_ranks)
        if str(p.get("id") or "") in rag_ids:
            s *= 1.3
        scored.append((s, p))
    scored.sort(key=lambda kv: -kv[0])
    out: list[dict[str, Any]] = []
    for _, p in scored[:8]:
        pid = str(p.get("id") or "")
        if pid:
            evidence.append(pid)
        out.append(
            {
                "id": pid,
                "path": p.get("path"),
                "heading": _trim(str(p.get("heading") or ""), 60),
                "excerpt": _trim(str(p.get("text") or ""), 180),
                "source": p.get("source"),
                "stance": p.get("stance"),
            }
        )
    return out


def _scaffold(model: dict[str, Any]) -> dict[str, Any]:
    sal = model.get("salience") or {}
    surface = model.get("surface") or {}
    symbols = [s for s in (model.get("symbols") or []) if not s.get("private")]
    file_ranks = sal.get("file_ranks") or {}
    symbols.sort(key=lambda s: -float(file_ranks.get(s.get("path") or "") or 0))
    return {
        "hubs": list(sal.get("hubs") or [])[:8],
        "leaves": list(sal.get("leaves") or [])[:8],
        "packages": list(sal.get("packages") or [])[:8],
        "cycles": list(model.get("cycles") or [])[:6],
        "predict": list(sal.get("predict") or [])[:8],
        "untested": list(sal.get("untested") or [])[:8],
        "symbols": [
            {
                "id": s.get("id"),
                "name": s.get("qualname") or s.get("name"),
                "path": s.get("path"),
                "line": s.get("lineno"),
                "kind": s.get("kind"),
            }
            for s in symbols[:10]
        ],
        "entries": list(surface.get("entries") or [])[:8],
        "env": [e.get("key") for e in (surface.get("env") or [])[:8]],
        "tests": list(model.get("tests") or [])[:8],
        "churn": list(model.get("churn") or [])[:8],
        "undeclared": list(surface.get("undeclared_imports") or [])[:8],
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
    peripheral: dict[str, Any] | None = None,
    pages: list[dict[str, Any]] | None = None,
    morphemes: list[dict[str, Any]] | None = None,
    graph: dict[str, Any] | None = None,
    rag: dict[str, Any] | None = None,
    visual_worlds: list[dict[str, Any]] | None = None,
    enrichment: dict[str, Any] | None = None,
    model: dict[str, Any] | None = None,
    meaning: dict[str, Any] | None = None,
    budget: int = 12000,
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
    page_hi = _ranked_pages(pages or [], rag or {}, model or {}, evidence)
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
    sequences = _sequence_rows(pages or [], evidence)
    peri_block = _peripheral_block(peripheral, evidence) if peripheral is not None else None
    scaffold = _scaffold(model or {})
    meaning = meaning or build_meaning(
        pages or [], model=model or {}, peripheral=peripheral, enrichment=enrichment
    )
    overview = list(meaning.get("overview") or [])
    briefing = list(overview)
    seen_brief = {str(row.get("text") or "") for row in briefing}
    for row in _briefing(pages or [], model or {}, enrichment or {}, evidence):
        text = str(row.get("text") or "")
        if row.get("kind") in {"readme", "doc", "gap"} and overview:
            continue
        if not text or text in seen_brief:
            continue
        briefing.append(row)
        seen_brief.add(text)
    if not briefing:
        briefing = [{"kind": "gap", "text": "insufficient: this project has no prose that explains itself", "evidence": []}]
    for row in briefing:
        for eid in row.get("evidence") or []:
            evidence.append(str(eid))
    if scaffold.get("hubs"):
        claims.append(
            {
                "claim": "Hubs (most imported internals): " + ", ".join(h.get("path") or "" for h in scaffold["hubs"][:4]),
                "evidence": [f"file:{h.get('path')}" for h in scaffold["hubs"][:4]],
                "falsifier": "not in index / insufficient",
            }
        )
    if scaffold.get("cycles"):
        claims.append(
            {
                "claim": f"{len(scaffold['cycles'])} import cycle(s) observed",
                "evidence": [f"cycle:{i}" for i in range(len(scaffold["cycles"]))],
                "falsifier": "not in index / insufficient",
            }
        )
    g_nodes = []
    for n in (graph or {}).get("nodes") or []:
        if n.get("kind") in {"domain", "type", "lit", "web", "page", "morpheme", "image", "policy", "sequence"}:
            nid = str(n.get("id") or "")
            if nid:
                evidence.append(nid)
            g_nodes.append({"id": nid, "kind": n.get("kind"), "label": _trim(str(n.get("label") or ""), 50)})
            if len(g_nodes) >= 18:
                break
    def _emit(section: str, items: list[dict[str, Any]], *, empty: str = "") -> None:
        if not items and not empty:
            return
        pack_lines.extend(["", f"## {section}"])
        if not items:
            pack_lines.append(f"- {empty}")
            return
        for row in items:
            ev = ",".join(str(x) for x in (row.get("evidence") or [])[:2])
            stance = row.get("stance") or ""
            degree = row.get("degree")
            extra = ""
            if stance in {"external", "derived"}:
                extra = f" stance={stance}" + (f" degree={degree}" if degree is not None else "")
            suffix = f"  `{ev}`" if ev else ""
            pack_lines.append(f"- {row.get('text')}{extra}{suffix}")

    pack_lines = [
        f"# context map — {Path(str(root)).name}",
        f"root: {root}",
        f"domain: {domain_block.get('label')} ({'/'.join(domain_block.get('type_path') or [])}) stance={domain_block.get('stance')}",
        f"modalities: {spine.get('modalities')}",
        "purpose: enrich this project; every explanation is from these files",
        "",
        "## this project",
    ]
    if not briefing:
        pack_lines.append("- insufficient: this project has no prose that explains itself")
    for row in briefing:
        ev = ",".join(row.get("evidence") or [])
        suffix = f"  `{ev}`" if ev else ""
        pack_lines.append(f"- {row.get('text')}{suffix}")
    _emit("entities", list(meaning.get("entities") or []))
    _emit("semantics", list(meaning.get("semantics") or []))
    _emit("roles", list(meaning.get("roles") or []))
    _emit("grain", list(meaning.get("grain") or []))
    _emit("schema", list(meaning.get("schema") or []))
    _emit("elements", list(meaning.get("elements") or []))
    _emit("composition", list(meaning.get("composition") or []))
    _emit("associations", list(meaning.get("associations") or []))
    _emit("mechanism", list(meaning.get("mechanism") or []))
    _emit("causal", list(meaning.get("causal") or []))
    _emit("limits", list(meaning.get("limits") or []))
    _emit("questions", list(meaning.get("questions") or []))
    if sequences:
        pack_lines += ["", "## sequences"]
        for s in sequences:
            bits = [f"`{s.get('id')}` {s.get('heading')}"]
            if s.get("length") is not None:
                bits.append(f"length={s.get('length')} alphabet={s.get('alphabet')}")
            if s.get("gc") is not None:
                bits.append(f"gc={s.get('gc')}")
            pack_lines.append("- " + " ".join(str(b) for b in bits if b))
    if peri_block is not None:
        pack_lines += ["", "## peripheral (external, grounded)"]
        vals = peri_block.get("validations") or []
        related = peri_block.get("related") or []
        seen_peri: set[str] = set()
        if not vals and not related:
            pack_lines.append(
                f"- insufficient: {peri_block.get('reason') or 'no grounded web hit'}"
            )
        for v in vals:
            key = str(v.get("id") or "")
            if key in seen_peri:
                continue
            seen_peri.add(key)
            extract = v.get("snippet") or v.get("title") or ""
            url = v.get("url") or ""
            pack_lines.append(
                f"- `{v.get('term')}` on `{v.get('page')}`: {_trim(str(extract), 200)} "
                f"{url} stance={v.get('stance')} degree={v.get('degree')}  `{v.get('id')}`"
            )
        for r in related:
            if str(r.get("id") or "") in seen_peri:
                continue
            seen_peri.add(str(r.get("id") or ""))
            extract = r.get("snippet") or r.get("title") or ""
            pack_lines.append(
                f"- {r.get('title')}: {_trim(str(extract), 160)} {r.get('url') or ''} "
                f"degree={r.get('degree')}"
            )
        if vals or related:
            pack_lines.append(f"- {peri_block.get('note')}")
    if lit_spine:
        pack_lines += ["", "## lit spine (search context only)"]
        for r in lit_spine:
            pack_lines.append(f"- `{r.get('id')}` {r.get('title')} ({r.get('year') or '?'})")
    has_code = bool(
        scaffold.get("hubs")
        or scaffold.get("packages")
        or scaffold.get("predict")
        or scaffold.get("symbols")
        or scaffold.get("entries")
        or scaffold.get("tests")
        or int((spine.get("modalities") or {}).get("code") or 0)
    )
    if has_code:
        pack_lines += ["", "## architecture"]
        if not scaffold.get("hubs") and not scaffold.get("packages"):
            pack_lines.append("- insufficient: no internal imports resolved")
        for h in scaffold.get("hubs") or []:
            pack_lines.append(f"- hub `{h.get('path')}` importers={h.get('importers')} imports={h.get('imports')}")
        for pkg in (scaffold.get("packages") or [])[:6]:
            pack_lines.append(f"- package `{pkg.get('name')}` files={pkg.get('size')}")
        for cyc in scaffold.get("cycles") or []:
            pack_lines.append("- cycle " + " ↔ ".join(f"`{m}`" for m in (cyc.get("members") or [])[:6]))
        pack_lines += ["", "## predict (if this file changes, these files move)"]
        if not scaffold.get("predict"):
            pack_lines.append("- insufficient: no reverse-import walk")
        for row in scaffold.get("predict") or []:
            touched = ", ".join(f"`{p}`" for p in (row.get("if_changed") or [])[:6]) or "(none inbound)"
            pack_lines.append(f"- `{row.get('path')}` → {touched}")
        if scaffold.get("untested"):
            pack_lines.append("- untested subjects: " + ", ".join(f"`{p}`" for p in scaffold["untested"][:6]))
        pack_lines += ["", "## symbols"]
        if not scaffold.get("symbols"):
            pack_lines.append("- insufficient: no definitions observed")
        for s in scaffold.get("symbols") or []:
            pack_lines.append(f"- `{s.get('name')}` {s.get('kind')} `{s.get('path')}:{s.get('line')}`")
        pack_lines += ["", "## entry"]
        if not scaffold.get("entries"):
            pack_lines.append("- insufficient: no console scripts or __main__")
        for e in scaffold.get("entries") or []:
            pack_lines.append(f"- `{e.get('name')}` → `{e.get('target')}` stance={e.get('stance')}")
        if scaffold.get("env"):
            pack_lines.append("- env: " + ", ".join(f"`{k}`" for k in scaffold["env"]))
        pack_lines += ["", "## tests"]
        if not scaffold.get("tests"):
            pack_lines.append("- insufficient: no test-to-subject imports")
        for t in scaffold.get("tests") or []:
            pack_lines.append(f"- `{t.get('source')}` tests `{t.get('target')}`")
        if scaffold.get("churn"):
            pack_lines += ["", "## recent (commit counts, not reasons)"]
            for row in scaffold.get("churn") or []:
                pack_lines.append(f"- `{row.get('path')}` commits={row.get('commits')}")
    if page_hi and not (meaning.get("elements") or meaning.get("semantics")):
        pack_lines += ["", "## pages"]
        for p in page_hi[:8]:
            pack_lines.append(f"- `{p.get('id')}` {p.get('heading')} — {_trim(str(p.get('excerpt') or ''), 120)}")
    if captions:
        pack_lines += ["", "## image captions"]
        for c in captions:
            pack_lines.append(
                f"- `{c.get('id')}` source=`{c.get('source')}` stance=`{c.get('stance')}` — {c.get('caption')}"
            )
    pack_lines += ["", "## visual (physics + objects)"]
    if not visual_hi:
        pack_lines.append("- insufficient: no images or clips observed")
    for v in visual_hi:
        pack_lines.append(
            f"- `{v.get('path')}` {v.get('modality')} backend=`{v.get('backend')}` "
            f"frames={v.get('frames')} shots={v.get('shots')} camera={v.get('camera')} "
            f"objects={v.get('objects')} movers={v.get('movers')} interactions={v.get('interactions')} "
            f"map=`{v.get('map')}`"
        )
        regs = v.get("regions") or []
        if regs:
            pack_lines.append(
                "  - surroundings: "
                + ", ".join(f"{r.get('label')}={r.get('brightness')}" for r in regs[:6])
            )
        for pr in v.get("predictions") or []:
            pack_lines.append(
                f"  - predict `{pr.get('object')}` mode={pr.get('mode')} events={pr.get('events')} stance={pr.get('stance')}"
            )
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
    if (prov_block.get("resolved") or []) or (prov_block.get("unresolved") or []) or (prov_block.get("degrees") or {}):
        pack_lines += ["", "## provenance"]
        pack_lines.append("- degree = steps from the asset; 0 observed → 3 external")
        degrees = prov_block.get("degrees") or {}
        if degrees:
            pack_lines.append("- degrees: " + ", ".join(f"{k}={v}" for k, v in degrees.items()))
        pack_lines.append(
            f"- second pass: resolved={prov_block.get('resolved_count')} "
            f"unresolved={prov_block.get('unresolved_count')}"
        )
        for row in (prov_block.get("resolved") or [])[:4]:
            pack_lines.append(f"  - resolved `{row.get('path')}` via {row.get('form')} in `{row.get('via')}`")
        for row in (prov_block.get("unresolved") or [])[:4]:
            pack_lines.append(f"  - insufficient `{row.get('path')}` — {row.get('reason')}")
    pack_lines += [
        "",
        "Do not start from RAG or PageIndex.",
        "Falsifier: not in index / insufficient.",
        "Complete net: `.extractum/context.md`.",
    ]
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
        "sequences": sequences,
        "peripheral": peri_block,
        "meaning": meaning,
        "pages": page_hi,
        "images": captions,
        "visual": visual_hi,
        "briefing": briefing,
        "scaffold": scaffold,
        "model": scaffold,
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

"""Multimodal context graph. CodeEvolve-backed when installed; always extractum-native."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from extractum.ingest import git_log
from extractum.paths import modality_of, store_dir, walk_files
from extractum.research import expand_search_terms

POLICIES = (
    ("policy:insufficient-if-silent", "Do not invent why a line exists when the record is silent."),
    ("policy:no-chaos", "Do not claim chaos or Lyapunov exponents from git history."),
    ("policy:lit-not-project-history", "Literature bolsters search context; it is not evidence a project file exists."),
    ("policy:web-not-observed", "Web hits are peripheral context; they are not observed project files and do not prove sequence identity."),
    ("policy:falsifier-required", "Claims need evidence ids; else falsifier: not in index / insufficient."),
)

_KIND_FAMILY = {
    "commit": "taxon",
    "path": "taxon",
    "file": "taxon",
    "type": "taxon",
    "domain": "taxon",
    "page": "context",
    "image": "context",
    "video": "context",
    "audio": "context",
    "text": "context",
    "notebook": "context",
    "document": "context",
    "archive": "taxon",
    "dataset": "taxon",
    "model": "taxon",
    "asset": "taxon",
    "binary": "taxon",
    "morpheme": "flow",
    "world": "taxon",
    "shot": "taxon",
    "camera": "taxon",
    "support": "taxon",
    "subject": "taxon",
    "object": "taxon",
    "structure": "taxon",
    "lighting": "context",
    "space": "context",
    "window": "context",
    "cut": "context",
    "contact": "context",
    "physics": "knowledge",
    "vector": "flow",
    "velocity": "flow",
    "motion": "flow",
    "feature": "flow",
    "interaction": "flow",
    "body": "taxon",
    "joint": "flow",
    "prediction": "flow",
    "premotor": "flow",
    "hippocampus": "context",
    "surface": "flow",
    "permanence": "context",
    "lit": "knowledge",
    "web": "knowledge",
    "sequence": "taxon",
    "policy": "knowledge",
    "authority": "knowledge",
    "claim": "knowledge",
    "query": "context",
    "symbol": "taxon",
    "module": "taxon",
    "package": "taxon",
    "entry": "taxon",
    "cycle": "context",
}


def _nid(*parts: object) -> str:
    return ":".join(str(p) for p in parts if p is not None and p != "")[:180]


class Graph:
    def __init__(self, *, source: str = "extractum") -> None:
        self.source = source
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: list[dict[str, Any]] = []
        self._ekeys: set[tuple[str, str, str]] = set()

    def add_node(
        self,
        nid: str,
        kind: str,
        *,
        family: str = "",
        label: str = "",
        text: str = "",
        source: str = "",
        confidence: float | None = None,
        stance: str = "",
        meta: dict[str, Any] | None = None,
    ) -> None:
        if nid in self.nodes:
            n = self.nodes[nid]
            if text and len(text) > len(str(n.get("text") or "")):
                n["text"] = text
            if meta:
                n.setdefault("meta", {}).update(meta)
            if source and not n.get("source"):
                n["source"] = source
            if confidence is not None and n.get("confidence") is None:
                n["confidence"] = confidence
            if stance and not n.get("stance"):
                n["stance"] = stance
            return
        self.nodes[nid] = {
            "id": nid,
            "kind": kind,
            "family": family or _KIND_FAMILY.get(kind, "context"),
            "label": label or nid,
            "text": (text or "")[:800],
            "source": source,
            "confidence": confidence,
            "stance": stance,
            "meta": dict(meta or {}),
        }

    def add_edge(self, src: str, tgt: str, rel: str, *, weight: float = 1.0) -> None:
        key = (src, tgt, rel)
        if key in self._ekeys or src not in self.nodes or tgt not in self.nodes:
            return
        self._ekeys.add(key)
        self.edges.append({"source": src, "target": tgt, "rel": rel, "weight": weight})

    def to_dict(self, *, max_nodes: int | None = None, max_edges: int | None = None) -> dict[str, Any]:
        nodes = list(self.nodes.values())
        if max_nodes is not None:
            nodes = nodes[: max(1, max_nodes)]
        keep = {n["id"] for n in nodes}
        edges = [e for e in self.edges if e["source"] in keep and e["target"] in keep]
        if max_edges is not None:
            edges = edges[: max(1, max_edges)]
        kinds: dict[str, int] = {}
        fams: dict[str, int] = {}
        for n in self.nodes.values():
            kinds[n["kind"]] = kinds.get(n["kind"], 0) + 1
            fams[n["family"]] = fams.get(n["family"], 0) + 1
        return {
            "source": self.source,
            "node_count": len(self.nodes),
            "edge_count": len(self.edges),
            "kinds": kinds,
            "families": fams,
            "truncated": max_nodes is not None and len(self.nodes) > len(nodes),
            "nodes": nodes,
            "edges": edges,
        }


def _add_policies(g: Graph) -> None:
    g.add_node("authority:extractum", "authority", family="knowledge", label="extractum", source="extractum")
    for pid, text in POLICIES:
        g.add_node(pid, "policy", family="knowledge", label=pid.split(":", 1)[-1], text=text, source="extractum")
        g.add_edge(pid, "authority:extractum", "constrained_by")


def _try_codeevolve(root: Path, *, max_commits: int) -> dict[str, Any] | None:
    try:
        os.environ.setdefault("CODEEVOLVE_SKIP_HF", "1")
        os.environ.setdefault("CODEEVOLVE_TAXONOMY_HEURISTIC", "1")
        os.environ.setdefault("CODEEVOLVE_SKIP_EMBED", "1")
        os.environ.setdefault("CODEEVOLVE_SKIP_GHSA", "1")
        from codeevolve import CodeEvolve  # type: ignore
        from codeevolve.graph import parse_context  # type: ignore
    except Exception:
        return None
    try:
        ce = CodeEvolve(root, clone_depth=max_commits)
        report = ce.analyze(
            max_commits=max_commits,
            ensure_slm=False,
            use_llm="heuristic",
            include_semantic=False,
            include_rag=False,
            write_report=False,
            include_hardware=False,
            include_selection=False,
            include_cst=False,
            include_clones=False,
            include_reticulation=False,
            include_fork_lineage=False,
            include_repo_report=False,
            include_refactor=False,
            guide_taxonomy=True,
        )
        cg = parse_context(report=report.to_dict(), source="codeevolve")
        return {"backend": "codeevolve", "graph": cg.to_dict()}
    except Exception as exc:
        return {"backend": "codeevolve-failed", "error": str(exc)[:400]}


_FILE_KIND = {
    "image": "image",
    "video": "video",
    "audio": "audio",
    "text": "text",
    "pdf": "text",
    "code": "file",
    "notebook": "notebook",
    "office": "document",
    "archive": "archive",
    "data": "dataset",
    "sequence": "sequence",
    "model": "model",
    "font": "asset",
    "binary": "binary",
    "other": "file",
}


def construct_graph(
    root: Path,
    *,
    pages: list[dict[str, Any]] | None = None,
    morphemes: list[dict[str, Any]] | None = None,
    visual_worlds: list[dict[str, Any]] | None = None,
    model: dict[str, Any] | None = None,
    domain: Any = None,
    lit: dict[str, Any] | None = None,
    peripheral: dict[str, Any] | None = None,
    meaning: dict[str, Any] | None = None,
    rag: dict[str, Any] | None = None,
    query: str = "",
    max_commits: int = 80,
    max_nodes: int | None = None,
    use_codeevolve: bool = True,
    persist: bool = True,
) -> dict[str, Any]:
    g = Graph(source="extractum")
    _add_policies(g)
    root = Path(root)
    g.add_node("project:root", "path", family="taxon", label=root.name, text=str(root), source="extractum")

    for path in walk_files(root, max_files=20000):
        rel = path.relative_to(root).as_posix()
        mod = modality_of(path)
        nid = _nid("file", rel)
        kind = _FILE_KIND.get(mod, "file")
        stance = ""
        src = "fs"
        conf = None
        caption_meta: dict[str, Any] = {"modality": mod, "path": rel}
        if mod in {"image", "video"}:
            page_hit = next((p for p in (pages or []) if p.get("path") == rel), None)
            if page_hit and page_hit.get("source"):
                src = str(page_hit.get("source"))
                stance = str(page_hit.get("stance") or "ok")
                conf = page_hit.get("confidence")
                caption_meta["caption"] = str(page_hit.get("text") or "")[:400]
            else:
                stem = path.with_suffix("")
                has_cap = any(Path(str(stem) + ext).is_file() for ext in (".txt", ".md", ".caption", ".alt"))
                stance = "ok" if has_cap else "insufficient"
        g.add_node(
            nid,
            kind,
            family="taxon" if kind == "file" else "context",
            label=rel,
            text=str(caption_meta.get("caption") or rel),
            source=src,
            confidence=conf,
            stance=stance,
            meta=caption_meta,
        )
        g.add_edge("project:root", nid, "contains")
        pnid = _nid("path", rel)
        g.add_node(pnid, "path", family="taxon", label=rel, text=rel, source="fs")
        g.add_edge(pnid, nid, "contains")

    for page in pages or []:
        pid = str(page.get("id") or "")
        if not pid:
            continue
        g.add_node(
            _nid("page", pid),
            "page",
            family="context",
            label=str(page.get("heading") or pid),
            text=str(page.get("text") or "")[:400],
            source=str(page.get("source") or "pageindex"),
            confidence=page.get("confidence"),
            stance=str(page.get("stance") or ""),
            meta={
                "path": page.get("path"),
                "modality": page.get("modality"),
                "enrichment": page.get("enrichment"),
                "provenance": page.get("provenance"),
            },
        )
        fnode = _nid("file", page.get("path"))
        if fnode in g.nodes:
            g.add_edge(fnode, _nid("page", pid), "contains")
            if page.get("modality") in {"image", "video"}:
                g.add_edge(fnode, _nid("page", pid), "depicts")
                if page.get("source"):
                    g.add_edge(fnode, _nid("page", pid), "captioned_by")
            if page.get("modality") == "sequence":
                g.add_edge(fnode, _nid("page", pid), "encodes")

    pages_sorted = sorted(pages or [], key=lambda p: (str(p.get("path")), int(p.get("page") or 0)))
    prev: str | None = None
    prev_path = None
    for page in pages_sorted:
        pid = _nid("page", page.get("id"))
        pth = page.get("path")
        if prev and prev_path == pth and pid in g.nodes:
            g.add_edge(prev, pid, "next_page")
        prev, prev_path = pid, pth

    for m in morphemes or []:
        mid = str(m.get("id") or "")
        if not mid:
            continue
        prov = m.get("provenance") or {}
        g.add_node(
            mid,
            "morpheme",
            family="flow",
            label=str(m.get("stem") or mid),
            text=str(prov.get("explanation") or m.get("kind") or ""),
            source=str(prov.get("label") or "rag"),
            stance=str(prov.get("stance") or ""),
            meta={
                "weight": m.get("weight"),
                "kind": m.get("kind"),
                "degree": prov.get("degree"),
                "rules": prov.get("rules"),
                "corroboration": prov.get("corroboration"),
                "explanation": prov.get("explanation"),
            },
        )
        for src in m.get("sources") or []:
            pn = _nid("page", src)
            if pn in g.nodes:
                g.add_edge(pn, mid, "retrieved")
                g.add_edge(mid, pn, "same_morpheme")

    if domain:
        d = domain.to_dict() if hasattr(domain, "to_dict") else dict(domain)
        did = _nid("domain", d.get("label") or "unknown")
        g.add_node(
            did,
            "domain",
            family="taxon",
            label=str(d.get("label") or "unknown"),
            text="/".join(d.get("type_path") or []),
            source="domain",
            confidence=d.get("confidence"),
            stance=str(d.get("stance") or "insufficient"),
            meta={"type_path": d.get("type_path"), "matched": d.get("matched")},
        )
        g.add_edge("project:root", did, "typed_as")
        tpath = d.get("type_path") or []
        if tpath:
            tid = _nid("type", *tpath)
            g.add_node(
                tid,
                "type",
                family="taxon",
                label="/".join(tpath),
                text="/".join(tpath),
                source="domain",
                stance=str(d.get("stance") or "insufficient"),
                meta={"type_path": tpath},
            )
            g.add_edge(did, tid, "typed_as")

    for rec in (lit or {}).get("records") or []:
        lid = str(rec.get("id") or "")
        if not lid:
            continue
        g.add_node(
            lid,
            "lit",
            family="knowledge",
            label=str(rec.get("title") or lid),
            text=str(rec.get("snippet") or rec.get("title") or ""),
            source=str(rec.get("source") or "lit"),
            confidence=rec.get("confidence"),
            stance=str(rec.get("stance") or "insufficient"),
            meta={"url": rec.get("url"), "year": rec.get("year"), "venue": rec.get("venue")},
        )
        if domain:
            d = domain.to_dict() if hasattr(domain, "to_dict") else dict(domain)
            dlabel = _nid("domain", d.get("label") or "unknown")
            if dlabel in g.nodes:
                g.add_edge(dlabel, lid, "informed_by")
                g.add_edge(dlabel, lid, "cites")

    for rec in (peripheral or {}).get("records") or []:
        wid = str(rec.get("id") or "")
        if not wid:
            continue
        g.add_node(
            wid,
            "web",
            family="knowledge",
            label=str(rec.get("title") or wid),
            text=str(rec.get("snippet") or rec.get("title") or ""),
            source=str(rec.get("source") or "web"),
            confidence=rec.get("confidence"),
            stance=str(rec.get("stance") or "external"),
            meta={
                "url": rec.get("url"),
                "year": rec.get("year"),
                "venue": rec.get("venue"),
                "term": rec.get("term"),
                "role": rec.get("role"),
                "degree": rec.get("degree") or 3,
            },
        )
        if domain:
            d = domain.to_dict() if hasattr(domain, "to_dict") else dict(domain)
            dlabel = _nid("domain", d.get("label") or "unknown")
            if dlabel in g.nodes:
                g.add_edge(dlabel, wid, "informed_by")
        page_id = str(rec.get("page") or "")
        if page_id:
            pn = _nid("page", page_id)
            if pn in g.nodes:
                g.add_edge(wid, pn, "validates_term")

    if query:
        extra = expand_search_terms(
            query,
            domain=domain.to_dict() if hasattr(domain, "to_dict") else domain,
            lit=lit,
            peripheral=peripheral,
        )
        qid = _nid("query", query[:40])
        g.add_node(qid, "query", family="context", label=query, text=" ".join(extra[:12]), source="search")
        for hit in (rag or {}).get("pages") or []:
            pn = _nid("page", hit.get("id"))
            if pn in g.nodes:
                g.add_edge(qid, pn, "retrieved")
        for hit in (rag or {}).get("morphemes") or []:
            mid = str(hit.get("id") or "")
            if mid in g.nodes:
                g.add_edge(qid, mid, "retrieved")

    for row in git_log(root, max_commits=max_commits):
        cid = _nid("commit", row["id"][:12])
        g.add_node(
            cid,
            "commit",
            family="taxon",
            label=row["id"][:12],
            text=row.get("subject") or "",
            source="git",
            stance="insufficient",
            meta={"when": row.get("when"), "author": row.get("author")},
        )
        g.add_edge("project:root", cid, "contains")
        for parent in row.get("parents") or []:
            pid = _nid("commit", parent[:12])
            if pid in g.nodes:
                g.add_edge(pid, cid, "parent_of")

    if model:
        _merge_model(g, model)
    _merge_meaning(g, meaning)

    def _finalize(backend: str) -> dict[str, Any]:
        out = g.to_dict(max_nodes=None)
        if visual_worlds:
            from extractum.visual_intel import link_visual_worlds, merge_visual_into_graph

            for world in visual_worlds:
                rel = str(world.get("path") or "")
                if not rel:
                    continue
                merge_visual_into_graph(out, rel=rel, world=world, file_node_id=_nid("file", rel))
            link_visual_worlds(out, visual_worlds)
        if max_nodes is not None and len(out.get("nodes") or []) > max_nodes:
            nodes = out["nodes"][: max(1, max_nodes)]
            keep = {n["id"] for n in nodes}
            out["nodes"] = nodes
            out["edges"] = [e for e in out["edges"] if e["source"] in keep and e["target"] in keep]
            out["node_count"] = len(nodes)
            out["edge_count"] = len(out["edges"])
            out["truncated"] = True
        out["backend"] = backend
        out["honesty"] = {
            "silent_commits": "insufficient",
            "lit_vs_files": "lit does not evidence project files",
            "visual_identity": "insufficient without a vision model",
            "visual_scale": "image-normalized units only",
            "imports_not_runtime": "resolution is a rule, not a runtime guarantee",
            "no_chaos": True,
        }
        return out

    payload = _finalize("extractum")

    if use_codeevolve:
        ce = _try_codeevolve(root, max_commits=max_commits)
        if ce and ce.get("backend") == "codeevolve":
            for n in (ce["graph"].get("nodes") or [])[:120]:
                nid = str(n.get("id") or "")
                if nid and nid not in g.nodes:
                    g.add_node(
                        nid,
                        str(n.get("kind") or "record"),
                        family=str(n.get("family") or ""),
                        label=str(n.get("label") or nid),
                        text=str(n.get("text") or ""),
                        source="codeevolve",
                    )
            payload = _finalize("codeevolve+extractum")
        elif ce and ce.get("error"):
            payload["codeevolve_error"] = ce["error"]

    if persist:
        (store_dir(root) / "graph.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def _merge_model(g: Graph, model: dict[str, Any]) -> None:
    """Hang the salient project model off the file spine.

    graph.json is not the dump of every private helper. The full model lives
    in model.json; the net only carries hubs, entries, cycles, and top symbols.
    """
    sal = model.get("salience") or {}
    file_ranks = sal.get("file_ranks") or {}
    keep_files = {h.get("path") for h in (sal.get("hubs") or [])[:10]}
    keep_files.update(sal.get("untested") or [])
    keep_symbols = set()
    ranked_syms = sorted(
        [s for s in (model.get("symbols") or []) if not s.get("private")],
        key=lambda s: -float(file_ranks.get(s.get("path") or "") or 0),
    )
    for s in ranked_syms[:40]:
        keep_symbols.add(str(s.get("id") or ""))
    for e in (model.get("surface") or {}).get("entries") or []:
        if e.get("symbol"):
            keep_symbols.add(str(e["symbol"]))
        if e.get("path"):
            keep_files.add(str(e["path"]))

    for row in model.get("imports") or []:
        src = _nid("file", row.get("source"))
        if row.get("kind") == "internal" and row.get("target"):
            tgt = _nid("file", row.get("target"))
            if src in g.nodes and tgt in g.nodes:
                g.add_edge(src, tgt, "imports")
        elif row.get("kind") == "third_party" and row.get("name"):
            pkg = _nid("package", str(row["name"]).split(".", 1)[0])
            g.add_node(
                pkg,
                "package",
                family="taxon",
                label=str(row["name"]).split(".", 1)[0],
                source="import",
                stance=str(row.get("stance") or "ok"),
                meta={"kind": "third_party", "optional": row.get("optional")},
            )
            if src in g.nodes:
                g.add_edge(src, pkg, "depends_on")

    for i, cyc in enumerate((model.get("cycles") or [])[:8]):
        members = list(cyc.get("members") or [])
        cid = _nid("cycle", i)
        g.add_node(
            cid,
            "cycle",
            family="context",
            label=" ↔ ".join(Path(m).name for m in members[:4]),
            text=", ".join(members),
            source="import.resolved",
            stance="ok",
        )
        for m in members:
            fn = _nid("file", m)
            if fn in g.nodes:
                g.add_edge(cid, fn, "in_cycle")

    for s in model.get("symbols") or []:
        sid = str(s.get("id") or "")
        if sid not in keep_symbols:
            continue
        g.add_node(
            sid,
            "symbol",
            family="taxon",
            label=str(s.get("qualname") or s.get("name") or sid),
            text=f"{s.get('kind')} {s.get('path')}:{s.get('lineno')}",
            source="symbol.definition",
            stance="ok",
            meta={"path": s.get("path"), "lineno": s.get("lineno"), "kind": s.get("kind")},
        )
        fn = _nid("file", s.get("path"))
        if fn in g.nodes:
            g.add_edge(fn, sid, "defines")

    for c in model.get("calls") or []:
        caller, callee = str(c.get("caller") or ""), str(c.get("callee") or "")
        if caller in g.nodes and callee in g.nodes:
            g.add_edge(caller, callee, "calls")

    for t in model.get("tests") or []:
        src, tgt = _nid("file", t.get("source")), _nid("file", t.get("target"))
        if src in g.nodes and tgt in g.nodes:
            g.add_edge(src, tgt, "tests")

    for e in (model.get("surface") or {}).get("entries") or []:
        eid = str(e.get("id") or "")
        if not eid:
            continue
        g.add_node(
            eid,
            "entry",
            family="taxon",
            label=str(e.get("name") or eid),
            text=str(e.get("target") or ""),
            source=str(e.get("rule") or "entry.console_scripts"),
            stance=str(e.get("stance") or "ok"),
            meta={"path": e.get("path"), "symbol": e.get("symbol")},
        )
        g.add_edge("project:root", eid, "contains")
        if e.get("symbol") and e["symbol"] in g.nodes:
            g.add_edge(eid, str(e["symbol"]), "enters_at")
        elif e.get("path"):
            fn = _nid("file", e["path"])
            if fn in g.nodes:
                g.add_edge(eid, fn, "enters_at")

    for pkg in (sal.get("packages") or [])[:8]:
        pid = _nid("package", pkg.get("name"))
        g.add_node(
            pid,
            "package",
            family="taxon",
            label=str(pkg.get("name") or ""),
            text=f"{pkg.get('size')} file(s)",
            source="fs",
            stance="ok",
        )
        for rel in (pkg.get("files") or [])[:20]:
            fn = _nid("file", rel)
            if fn in g.nodes:
                g.add_edge(pid, fn, "contains")


_MEANING_RELS = {
    "associated_with",
    "may_cause",
    "describes",
    "prevents",
    "part_of",
    "has_role",
    "alias_of",
    "grain_of",
    "schema_of",
    "mechanism",
}


def _resolve_meaning_nid(g: Graph, raw: str) -> str:
    raw = str(raw or "")
    if not raw:
        return ""
    if raw in g.nodes:
        return raw
    page = _nid("page", raw)
    if page in g.nodes:
        return page
    file_n = _nid("file", raw)
    if file_n in g.nodes:
        return file_n
    return ""


def _merge_meaning(g: Graph, meaning: dict[str, Any] | None) -> None:
    """Attach attributed associations and causes. Never `contains` a web node to a file."""
    if not meaning:
        return
    for bucket in ("associations", "causal", "semantics"):
        for row in meaning.get(bucket) or []:
            rel = str(row.get("rel") or "")
            if rel not in _MEANING_RELS:
                continue
            src = _resolve_meaning_nid(g, str(row.get("source") or ""))
            tgt = _resolve_meaning_nid(g, str(row.get("target") or ""))
            if src and tgt:
                g.add_edge(src, tgt, rel)

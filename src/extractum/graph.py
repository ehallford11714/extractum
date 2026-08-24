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
    "audio": "flow",
    "lit": "knowledge",
    "policy": "knowledge",
    "authority": "knowledge",
    "claim": "knowledge",
    "query": "context",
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
    domain: Any = None,
    lit: dict[str, Any] | None = None,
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

    if query:
        extra = expand_search_terms(
            query,
            domain=domain.to_dict() if hasattr(domain, "to_dict") else domain,
            lit=lit,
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

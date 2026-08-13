"""End-to-end: ingest → pageindex → rag → domain → lit → graph → markdown → viz."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from extractum.context_map import build_context_map
from extractum.domain import classify_domain
from extractum.graph import construct_graph
from extractum.ingest import resolve_project
from extractum.markdown import write_context_md
from extractum.pageindex import build_pageindex
from extractum.paths import IMAGE_EXT, read_text, walk_files
from extractum.rag import build_rag, retrieve
from extractum.research import expand_search_terms, research_domain
from extractum.search import search_project, structure_index
from extractum.vision import caption_image
from extractum.viz import write_graph_html


def _readme(root: Path) -> str:
    for name in ("README.md", "readme.md", "README.txt"):
        p = root / name
        if p.is_file():
            return read_text(p, limit=20000) or ""
    return ""


def _apply_captions(root: Path, pages: list[dict[str, Any]], captioner: Callable | None) -> None:
    by_path = {p.get("path"): p for p in pages if p.get("modality") == "image"}
    for path in walk_files(root):
        if path.suffix.lower() not in IMAGE_EXT:
            continue
        rel = path.relative_to(root).as_posix()
        cap = caption_image(path, rel=rel, root=root, captioner=captioner)
        page = by_path.get(rel)
        if page is None:
            continue
        page["source"] = cap.source
        page["confidence"] = cap.confidence
        page["stance"] = cap.stance
        if cap.caption:
            page["text"] = cap.caption
            page["heading"] = cap.caption[:80]
        elif cap.stance == "insufficient":
            page["text"] = f"{path.name}\n[insufficient: no vision model ran]"
            page["heading"] = path.stem


def analyze_project(
    spec: str | Path,
    *,
    query: str = "",
    research: bool = True,
    use_codeevolve: bool = True,
    write_md: bool = True,
    write_viz: bool = False,
    budget: int = 8000,
    md_budget: int | None = None,
    captioner: Callable | None = None,
    fetch: Callable | None = None,
    max_commits: int = 80,
    max_nodes: int | None = None,
    out_md: Path | None = None,
    out_html: Path | None = None,
) -> dict[str, Any]:
    ref = resolve_project(spec)
    root = ref.root
    structure = structure_index(root)
    index = build_pageindex(root)
    pages = list(index.get("pages") or [])
    _apply_captions(root, pages, captioner)
    rag_store = build_rag(root, pages=pages)
    morphemes = list(rag_store.get("morphemes") or [])
    domain = classify_domain(
        structure=structure,
        pages=pages,
        morphemes=morphemes,
        readme=_readme(root),
        root=root,
    )
    lit: dict[str, Any] = {"records": [], "stance": "insufficient"}
    if research:
        q = query or " ".join(domain.type_path or domain.matched[:6] or [root.name])
        lit = research_domain(q, root=root, domain_path=domain.type_path, fetch=fetch)
    extra = expand_search_terms(query or domain.label, domain=domain.to_dict(), lit=lit)
    rag_hits = retrieve(root, query or domain.label, extra_terms=extra, pages=pages, morphemes=morphemes)
    search = search_project(root, query or domain.label, extra_terms=extra) if query else {"hits": []}
    graph = construct_graph(
        root,
        pages=pages,
        morphemes=morphemes,
        domain=domain,
        lit=lit,
        rag=rag_hits,
        query=query,
        max_commits=max_commits,
        max_nodes=max_nodes,
        use_codeevolve=use_codeevolve,
    )
    md_paths: dict[str, str] = {}
    if write_md:
        md_paths = write_context_md(graph, root, domain=domain.to_dict(), out=out_md, budget=md_budget)
    html_path = None
    if write_viz:
        html_path = str(write_graph_html(graph, root, out=out_html, title=root.name))
    cmap = build_context_map(
        root=root,
        structure=structure,
        domain=domain.to_dict(),
        lit=lit,
        pages=pages,
        morphemes=morphemes,
        graph=graph,
        rag=rag_hits,
        budget=budget,
    )
    return {
        "project": ref.to_dict(),
        "structure": structure,
        "pageindex": {"page_count": len(pages)},
        "domain": domain.to_dict(),
        "lit": {"record_count": len(lit.get("records") or []), "stance": lit.get("stance")},
        "search": search,
        "rag": rag_hits,
        "graph": graph,
        "context_md": md_paths,
        "viz": html_path,
        "map": cmap,
    }

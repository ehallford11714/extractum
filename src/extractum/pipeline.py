"""End-to-end: ingest → pageindex → rag → domain → lit → graph → markdown → viz."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from extractum.context_map import build_context_map
from extractum.domain import classify_domain
from extractum.meaning import build_meaning
from extractum.model import build_model, model_summary
from extractum.enrich import second_pass
from extractum.graph import construct_graph
from extractum.ingest import resolve_project
from extractum.markdown import write_context_md
from extractum.pageindex import build_pageindex
from extractum.paths import IMAGE_EXT, read_text, store_dir, walk_files
from extractum.provenance import annotate_morphemes, degree_histogram
from extractum.rag import build_rag, retrieve
from extractum.peripheral import enrich_peripheral
from extractum.research import expand_search_terms, research_domain
from extractum.search import search_project, structure_index
from extractum.vision import caption_image
from extractum.visual_intel import (
    analyze_visual_assets,
    apply_page_caption,
    persist_visual_world,
    visual_morphemes_from_world,
)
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


def _visual_page_text(world: dict[str, Any]) -> str:
    """Searchable summary of what the pixels showed, with stances intact."""
    obs = world.get("observation") or {}
    cam = obs.get("camera") or {}
    objects = obs.get("objects") or []
    bits = [
        f"{world.get('modality')} {world.get('frames') or ''} frames",
        f"camera {cam.get('meaning') or 'insufficient'}",
        f"{len(obs.get('shots') or [])} shot(s)",
        f"{len(objects)} object(s)",
    ]
    for obj in objects[:6]:
        bits.append(f"{obj.get('model')} {obj.get('meaning')}")
    for pred in (obs.get("predictions") or [])[:4]:
        events = ",".join(str(e.get("kind")) for e in pred.get("events") or [])
        bits.append(f"predict {pred.get('mode')}{(' ' + events) if events else ''}")
    for inter in (obs.get("interactions") or [])[:4]:
        bits.append(str(inter.get("rel")))
    for reg in ((world.get("surroundings") or {}).get("regions") or [])[:9]:
        bits.append(str(reg.get("label")))
    if not objects:
        bits.append("[insufficient: no coherent motion observed]")
    return " · ".join(b for b in bits if b)


def _no_second_pass() -> dict[str, Any]:
    return {
        "resolved": [],
        "unresolved": [],
        "resolved_count": 0,
        "unresolved_count": 0,
        "references_seen": 0,
        "skipped": True,
    }


def _apply_visual_pages(pages: list[dict[str, Any]], worlds: list[dict[str, Any]]) -> None:
    by_path = {p.get("path"): p for p in pages if p.get("modality") in {"image", "video"}}
    for world in worlds:
        page = by_path.get(world.get("path"))
        if page is None:
            continue
        summary = _visual_page_text(world)
        page["visual"] = {
            "backend": world.get("backend"),
            "objects": len(world.get("objects") or []),
            "stance": world.get("stance") or "insufficient",
        }
        if page.get("modality") == "video" or str(page.get("stance") or "") == "insufficient":
            page["text"] = summary
            page["heading"] = page.get("heading") or Path(str(world.get("path"))).stem
            page["source"] = f"visual:{world.get('backend')}"
            page["stance"] = world.get("stance") or "insufficient"
        else:
            page["text"] = f"{page.get('text') or ''}\n{summary}".strip()


def analyze_project(
    spec: str | Path,
    *,
    query: str = "",
    research: bool = True,
    use_codeevolve: bool = True,
    write_md: bool = True,
    write_viz: bool = False,
    budget: int = 12000,
    md_budget: int | None = None,
    captioner: Callable | None = None,
    fetch: Callable | None = None,
    max_commits: int = 80,
    max_nodes: int | None = None,
    max_files: int = 20000,
    enrich: bool = True,
    visual: bool = True,
    visual_video: bool = True,
    visual_max_assets: int = 24,
    visual_max_frames: int = 64,
    out_md: Path | None = None,
    out_html: Path | None = None,
) -> dict[str, Any]:
    ref = resolve_project(spec)
    root = ref.root
    structure = structure_index(root, max_files=max_files)
    index = build_pageindex(root, max_files=max_files)
    pages = list(index.get("pages") or [])
    _apply_captions(root, pages, captioner)
    visual_worlds: list[dict[str, Any]] = []
    if visual:
        visual_worlds = analyze_visual_assets(
            root,
            max_assets=visual_max_assets,
            max_frames=visual_max_frames,
            include_video=visual_video,
            persist=True,
        )
        _apply_visual_pages(pages, visual_worlds)
    # Run before RAG: a page the second pass resolves should contribute its
    # morphemes like any other, rather than being indexed as a dead end.
    enrichment = second_pass(pages, visual_worlds=visual_worlds) if enrich else _no_second_pass()
    if visual_worlds:
        by_path = {p.get("path"): p for p in pages if p.get("modality") in {"image", "video"}}
        for world in visual_worlds:
            apply_page_caption(world, by_path.get(world.get("path")))
            persist_visual_world(root, world)
    model = build_model(root, persist=True, max_files=max_files)
    rag_store = build_rag(root, pages=pages, symbols=model.get("symbols") or [])
    morphemes = list(rag_store.get("morphemes") or [])
    for world in visual_worlds:
        morphemes.extend(visual_morphemes_from_world(world))
    morphemes = annotate_morphemes(morphemes, pages)
    domain = classify_domain(
        structure=structure,
        pages=pages,
        morphemes=morphemes,
        readme=_readme(root),
        root=root,
    )
    lit: dict[str, Any] = {"records": [], "stance": "insufficient"}
    peripheral: dict[str, Any] | None = None
    if research:
        q = query or " ".join(domain.type_path or domain.matched[:6] or [root.name])
        lit = research_domain(q, root=root, domain_path=domain.type_path, fetch=fetch)
        peripheral = enrich_peripheral(
            pages,
            root=root,
            domain=domain.to_dict(),
            lit=lit,
            fetch=fetch,
        )
    extra = expand_search_terms(
        query or domain.label,
        domain=domain.to_dict(),
        lit=lit,
        peripheral=peripheral,
    )
    rag_hits = retrieve(root, query or domain.label, extra_terms=extra, pages=pages, morphemes=morphemes)
    search = search_project(root, query or domain.label, extra_terms=extra) if query else {"hits": []}
    meaning = build_meaning(pages, model=model, peripheral=peripheral, enrichment=enrichment)
    graph = construct_graph(
        root,
        pages=pages,
        morphemes=morphemes,
        visual_worlds=visual_worlds,
        model=model,
        domain=domain,
        lit=lit,
        peripheral=peripheral,
        meaning=meaning,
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
        peripheral=peripheral,
        pages=pages,
        morphemes=morphemes,
        graph=graph,
        rag=rag_hits,
        visual_worlds=visual_worlds,
        enrichment=enrichment,
        model=model,
        meaning=meaning,
        budget=budget,
    )
    return {
        "project": ref.to_dict(),
        "structure": structure,
        "pageindex": {
            "page_count": len(pages),
            "file_count": index.get("file_count"),
            "truncated": index.get("truncated"),
            "total_seen": index.get("total_seen"),
            "modalities": index.get("modalities"),
            "extensions": index.get("extensions"),
            "unreadable": index.get("unreadable"),
        },
        "coverage": (cmap or {}).get("coverage"),
        "model": model_summary(model),
        "enrichment": enrichment,
        "provenance": {
            "degrees": degree_histogram(morphemes),
            "morpheme_count": len(morphemes),
        },
        "domain": domain.to_dict(),
        "lit": {"record_count": len(lit.get("records") or []), "stance": lit.get("stance")},
        "peripheral": {
            "validation_count": len((peripheral or {}).get("validations") or []),
            "record_count": len((peripheral or {}).get("records") or []),
            "stance": (peripheral or {}).get("stance"),
            "reason": (peripheral or {}).get("reason"),
        }
        if peripheral is not None
        else None,
        "search": search,
        "rag": rag_hits,
        "graph": graph,
        "visual": {
            "world_count": len(visual_worlds),
            "assets": [
                {
                    "path": w.get("path"),
                    "modality": w.get("modality"),
                    "backend": w.get("backend"),
                    "frames": w.get("frames"),
                    "duration_s": w.get("duration_s"),
                    "objects": len(w.get("objects") or []),
                    "shots": len(w.get("shots") or []),
                    "stance": w.get("stance"),
                }
                for w in visual_worlds
            ],
            "worlds": visual_worlds,
        },
        "context_md": md_paths,
        "context_map": str(store_dir(root) / "context_map.md"),
        "viz": html_path,
        "map": cmap,
    }

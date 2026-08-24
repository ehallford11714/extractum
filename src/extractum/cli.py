"""Extractum CLI."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from extractum.ingest import resolve_project
from extractum.pipeline import analyze_project
from extractum.route import list_providers
from extractum.visual_intel import extract_visual_context


def _print(obj: Any) -> None:
    sys.stdout.write(json.dumps(obj, indent=2, default=str) + "\n")


def _emit_context_map(result: dict[str, Any], *, json_mode: bool) -> None:
    """The briefing is the product. Print it, do not hide it behind graph stats."""
    cmap = result.get("map") or {}
    pack = str(cmap.get("pack_md") or "")
    path = str(result.get("context_map") or ".extractum/context_map.md")
    if json_mode:
        _print(
            {
                "context_map": path,
                "chars": cmap.get("chars"),
                "domain": result.get("domain"),
                "coverage": result.get("coverage"),
                "peripheral": result.get("peripheral"),
                "context_md": result.get("context_md"),
                "viz": result.get("viz"),
                "pack_md": pack,
            }
        )
        return
    if pack and not pack.endswith("\n"):
        pack += "\n"
    sys.stdout.write(pack or "insufficient: no context map was written\n")
    sys.stderr.write(f"wrote {path}\n")


def _spec(args: argparse.Namespace) -> str:
    return getattr(args, "spec", None) or args.repo or "."


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="extractum",
        description="Run once on a project. Prints the context map — the briefing.",
    )
    p.add_argument("--repo", default=None, help="Project path, owner/name, or GitHub URL")
    p.add_argument("--provider", default="auto")
    p.add_argument("--model", default=None)
    p.add_argument("--api-key", default=None)
    p.add_argument("--base-url", default=None)
    p.add_argument("--out", default=None)
    sub = p.add_subparsers(dest="cmd", required=True)

    ing = sub.add_parser("ingest", help="Open or clone a project")
    ing.add_argument("spec", nargs="?", default=None)

    idx = sub.add_parser("index", help="Build PageIndex")
    idx.add_argument("spec", nargs="?", default=None)

    se = sub.add_parser("search", help="Native search")
    se.add_argument("spec", nargs="?", default=None)
    se.add_argument("query", nargs="?", default=None)
    se.add_argument("--query", dest="query_flag", default=None)
    se.add_argument("--pageindex", action="store_true")

    rg = sub.add_parser("rag", help="Morpheme RAG retrieve")
    rg.add_argument("query")
    rg.add_argument("spec", nargs="?", default=None)

    dom = sub.add_parser("domain", help="Classify domain from evidence")
    dom.add_argument("spec", nargs="?", default=None)

    res = sub.add_parser("research", help="Literature pass for the domain")
    res.add_argument("spec", nargs="?", default=None)
    res.add_argument("--domain", dest="domain_q", default=None)

    gr = sub.add_parser("graph", help="Print the context map; write the briefing and the net")
    gr.add_argument("spec", nargs="?", default=None)
    gr.add_argument("--viz", action="store_true", help="Also write graph.html")
    gr.add_argument("--no-research", action="store_true")
    gr.add_argument("--max-nodes", type=int, default=None)
    gr.add_argument("--md-budget", type=int, default=None)
    gr.add_argument("--json", action="store_true", help="Print a machine summary instead of the map")

    mp = sub.add_parser("map", help="Print the context map (same briefing as graph)")
    mp.add_argument("spec", nargs="?", default=None)
    mp.add_argument("--budget", type=int, default=8000)
    mp.add_argument("--md-budget", type=int, default=None)
    mp.add_argument("--no-research", action="store_true")
    mp.add_argument("--json", action="store_true", help="Print a machine summary instead of the map")

    vz = sub.add_parser("viz", help="Interactive zoomable graph HTML")
    vz.add_argument("spec", nargs="?", default=None)
    vz.add_argument("--max-nodes", type=int, default=None)

    vis = sub.add_parser("visual", help="Visual context net for one image or clip")
    vis.add_argument("asset", help="Path to an image or video file")
    vis.add_argument("--max-frames", type=int, default=64)
    vis.add_argument("--fps", type=float, default=8.0, help="Target sampling fps for clips")
    vis.add_argument("--horizon", type=int, default=8, help="Predicted frames per object")
    vis.add_argument("--budget", type=int, default=4000)
    vis.add_argument("--full", action="store_true", help="Print the whole net, not the map")

    for parser in (gr, mp, vz):
        parser.add_argument(
            "--max-files",
            type=int,
            default=20000,
            help="Cap the scan; truncation is always reported, never silent",
        )
        parser.add_argument("--no-visual", action="store_true", help="Skip image/clip physics")
        parser.add_argument("--no-video", action="store_true", help="Skip clips, keep stills")
        parser.add_argument("--visual-max-frames", type=int, default=64)
        parser.add_argument(
            "--no-enrich",
            action="store_true",
            help="Skip the second pass over insufficient records",
        )

    sub.add_parser("providers", help="List local SLM + cloud providers")

    args = p.parse_args(argv)
    if args.provider:
        os.environ.setdefault("EXTRACTUM_AGENT_PROVIDER", args.provider)
    if args.model:
        os.environ.setdefault("EXTRACTUM_LLM_MODEL", args.model)
    if args.api_key:
        os.environ.setdefault("EXTRACTUM_LLM_API_KEY", args.api_key)
    if args.base_url:
        os.environ.setdefault("EXTRACTUM_LLM_BASE_URL", args.base_url)

    if args.cmd == "providers":
        _print(list_providers(args.repo))
        return 0

    spec = _spec(args)
    if args.cmd == "ingest":
        _print(resolve_project(spec).to_dict())
        return 0

    if args.cmd == "visual":
        asset = Path(args.asset)
        if not asset.is_file():
            sys.stderr.write(f"not a file: {asset}\n")
            return 2
        from extractum.visual_intel import persist_visual_world

        world = extract_visual_context(
            asset,
            rel=asset.name,
            max_frames=int(args.max_frames),
            target_fps=float(args.fps),
            horizon=int(args.horizon),
            budget=int(args.budget),
        )
        written = persist_visual_world(Path.cwd(), world)
        if args.full:
            _print(world)
        else:
            cmap = world.get("context_map") or {}
            _print(
                {
                    "path": world.get("path"),
                    "modality": world.get("modality"),
                    "backend": world.get("backend"),
                    "frames": world.get("frames"),
                    "duration_s": world.get("duration_s"),
                    "nodes": (world.get("graph") or {}).get("node_count"),
                    "edges": (world.get("graph") or {}).get("edge_count"),
                    "spine": cmap.get("spine"),
                    "objects": cmap.get("objects"),
                    "predictions": [
                        {"object": p.get("object"), "mode": p.get("mode"), "events": p.get("events")}
                        for p in (cmap.get("predictions") or [])
                    ],
                    "interactions": cmap.get("interactions"),
                    "pack_md": cmap.get("pack_md"),
                    "written": written,
                }
            )
        return 0

    query = getattr(args, "query_flag", None) or getattr(args, "query", None) or ""
    if args.cmd == "search" and not query and getattr(args, "spec", None):
        maybe = str(args.spec)
        if not Path(maybe).exists() and "/" not in maybe.replace("\\", "/"):
            query = maybe
            spec = args.repo or "."

    write_viz = args.cmd == "viz" or bool(getattr(args, "viz", False))
    out = Path(args.out) if args.out else None
    q = query
    if args.cmd == "research":
        q = getattr(args, "domain_q", None) or ""
    result = analyze_project(
        spec,
        query=q if args.cmd in {"search", "rag", "graph", "map", "research"} else "",
        research=not bool(getattr(args, "no_research", False)),
        write_md=True,
        write_viz=write_viz,
        budget=int(getattr(args, "budget", 8000) or 8000),
        md_budget=getattr(args, "md_budget", None),
        max_nodes=getattr(args, "max_nodes", None),
        max_files=int(getattr(args, "max_files", 20000) or 20000),
        enrich=not bool(getattr(args, "no_enrich", False)),
        visual=not bool(getattr(args, "no_visual", False)),
        visual_video=not bool(getattr(args, "no_video", False)),
        visual_max_frames=int(getattr(args, "visual_max_frames", 64) or 64),
        out_md=out if (out and str(out).lower().endswith(".md")) else None,
        out_html=out if (args.cmd == "viz" or (out and str(out).lower().endswith(".html"))) else None,
    )
    if args.cmd == "search" and getattr(args, "pageindex", False):
        _print({"query": query, "pages": (result.get("rag") or {}).get("pages")})
        return 0
    if args.cmd == "search":
        _print(result.get("search"))
        return 0
    if args.cmd == "rag":
        _print(result.get("rag"))
        return 0
    if args.cmd == "domain":
        _print(result.get("domain"))
        return 0
    if args.cmd == "research":
        _print({"lit": result.get("lit"), "peripheral": result.get("peripheral")})
        return 0
    if args.cmd == "index":
        _print(result.get("pageindex"))
        return 0
    if args.cmd == "viz":
        _print({"viz": result.get("viz"), "context_md": result.get("context_md")})
        return 0
    if args.cmd in {"map", "graph"}:
        _emit_context_map(result, json_mode=bool(getattr(args, "json", False)))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

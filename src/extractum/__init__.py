"""Extractum — one-shot project briefing, then an RLM REPL/MCP over that tree."""

from extractum.__version__ import __version__
from extractum.context_map import build_context_map
from extractum.domain import classify_domain
from extractum.enrich import collect_references, second_pass
from extractum.filetypes import archive_listing, notebook_text, office_text, sniff
from extractum.graph import construct_graph
from extractum.ingest import resolve_project
from extractum.meaning import build_meaning
from extractum.model import build_model, model_summary
from extractum.markdown import render_context_md, write_context_md
from extractum.pageindex import build_pageindex, search_pages
from extractum.pipeline import analyze_project
from extractum.provenance import annotate_morphemes, degree_histogram, describe
from extractum.rag import retrieve as rag_retrieve
from extractum.repl import Session, Store, open_session, tradeoffs
from extractum.mcp.server import MCP_TOOLS, dispatch
from extractum.peripheral import enrich_peripheral
from extractum.research import research_domain
from extractum.sequence import parse_fasta
from extractum.route import list_providers, resolve_endpoint
from extractum.video_physics import analyze_clip, predict_object
from extractum.visual_intel import (
    analyze_visual_assets,
    extract_visual_context,
    probe_video,
    surroundings_map,
    visual_morphemes_from_world,
)
from extractum.viz import render_graph_html, write_graph_html

__all__ = [
    "__version__",
    "analyze_clip",
    "analyze_project",
    "analyze_visual_assets",
    "annotate_morphemes",
    "archive_listing",
    "build_context_map",
    "build_meaning",
    "build_model",
    "build_pageindex",
    "model_summary",
    "MCP_TOOLS",
    "dispatch",
    "classify_domain",
    "collect_references",
    "construct_graph",
    "degree_histogram",
    "describe",
    "enrich_peripheral",
    "extract_visual_context",
    "list_providers",
    "notebook_text",
    "parse_fasta",
    "office_text",
    "open_session",
    "predict_object",
    "Session",
    "Store",
    "tradeoffs",
    "probe_video",
    "rag_retrieve",
    "render_context_md",
    "render_graph_html",
    "research_domain",
    "resolve_endpoint",
    "resolve_project",
    "search_pages",
    "second_pass",
    "sniff",
    "surroundings_map",
    "visual_morphemes_from_world",
    "write_context_md",
    "write_graph_html",
]

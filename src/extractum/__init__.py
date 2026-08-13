"""Extractum — ingest any project into a searchable, honest context graph."""

from extractum.__version__ import __version__
from extractum.context_map import build_context_map
from extractum.domain import classify_domain
from extractum.graph import construct_graph
from extractum.ingest import resolve_project
from extractum.markdown import render_context_md, write_context_md
from extractum.pageindex import build_pageindex, search_pages
from extractum.pipeline import analyze_project
from extractum.rag import retrieve as rag_retrieve
from extractum.research import research_domain
from extractum.route import list_providers, resolve_endpoint
from extractum.viz import render_graph_html, write_graph_html

__all__ = [
    "__version__",
    "analyze_project",
    "build_context_map",
    "build_pageindex",
    "classify_domain",
    "construct_graph",
    "list_providers",
    "rag_retrieve",
    "render_context_md",
    "render_graph_html",
    "research_domain",
    "resolve_endpoint",
    "resolve_project",
    "search_pages",
    "write_context_md",
    "write_graph_html",
]

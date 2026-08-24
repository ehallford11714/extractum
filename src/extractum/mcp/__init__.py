"""Extractum MCP: Recursive Language Model tools over one project.

The briefing is `rlm_window`. The payload is a REPL variable. MCP fetches
enter through `rlm_ingest` — they are never injected into the prompt.
"""

from extractum.mcp.server import MCP_TOOLS, dispatch, main

__all__ = ["MCP_TOOLS", "dispatch", "main"]

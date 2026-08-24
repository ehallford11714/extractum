# Extractum MCP

Connect Cursor (or any MCP host) so the agent runs Extractum as a
**Recursive Language Model**: the briefing is a small window, the project
payload is a REPL variable, and MCP fetches never enter the prompt.

**Agents start here:** [AGENTS.md](../AGENTS.md).

## Install

```powershell
pip install -e .
python -m extractum.mcp --help
```

The host must use the **same Python** where `extractum` is installed.

## Cursor

This repo ships [`.cursor/mcp.json`](../.cursor/mcp.json):

```json
{
  "mcpServers": {
    "extractum": {
      "command": "python",
      "args": ["-m", "extractum.mcp"],
      "env": {
        "EXTRACTUM_SKIP_HF": "1",
        "EXTRACTUM_DISABLE_WEB": "1",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

1. Open the repo (or merge `mcpServers.extractum` into your user MCP config).
2. Confirm `python -m extractum.mcp --help` works in that environment.
3. Reload MCP / restart Cursor.
4. Confirm tools: `graph`, `rlm_window`, `rlm_grep`, `rlm_get`, `rlm_exec`,
   `rlm_ingest`, `rlm_query`, `rlm_dashboard`, `rlm_archive`, `rlm_recover`.

Optional env:

| Variable | Meaning |
| --- | --- |
| `EXTRACTUM_ROOT` | Default `repo` for every tool (otherwise cwd) |
| `EXTRACTUM_SKIP_HF` | Do not load local transformers |
| `EXTRACTUM_DISABLE_WEB` | Offline graph / peripheral |
| `EXTRACTUM_RLM_SUBLM` | `1` to let the depth-1 child use a local SLM |
| `EXTRACTUM_RLM_CHILD_MODEL` | HF id for that child (default: hardware ladder) |
| `EXTRACTUM_RLM_ROOT` | `1` if the root may call a cloud model for synthesis of **quotes only** |

## Native RLM loop

The payload **P** is never a tool result. MCP resources expose the map and
the VISTA dashboard, not P.

| Step | Tool | What the agent receives |
| --- | --- | --- |
| 1 | `graph` | Path to `.extractum/context_map.md` (cached if present) |
| 2 | `rlm_window` | Map + peek metadata + VISTA dashboard |
| 3 | `rlm_grep` | Ids + 80-char snippets |
| 4 | `rlm_get` | One capped page |
| 5 | `rlm_exec` | Stateful Python against P (stdout capped) |
| 6 | `rlm_query` | Depth-1 quoted slice (or `batched` over many prompts) |
| 7 | `rlm_ingest` | Handle for an external/MCP fetch — **not** the body |
| 8 | `rlm_dashboard` / `rlm_archive` / `rlm_recover` | Proprioception; lossless off-window storage |
| 9 | `rlm_provenance` | Graph stance; `codeevolve=true` may add git-derived degree-1 nodes |

Do **not** start from `search` / `rag`. Do **not** paste `context.md`.

### Ingest (payload flip)

When another MCP server or a fetch returns a large document:

```text
rlm_ingest  name=MCP  text=<body>
```

The body becomes the REPL variable `MCP`, archived off the window. The tool
returns `block`, `handle`, `chars`, `checksum`. Slice it in `rlm_exec`:

```python
re.findall(r"BRCA1", MCP)
rlm_query("Extract accessions. Here is the chunk: " + MCP[:4000])
```

### Resources and prompts

| URI / name | Role |
| --- | --- |
| `extractum://instructions` | Root RLM contract |
| `extractum://map` | The briefing markdown |
| `extractum://dashboard` | VISTA ledger (JSON) |
| prompt `rlm_loop` | Algorithm 1: metadata, code, FINAL |
| prompt `briefing` | Map-first discipline |

`P` is **not** a resource.

## Manual / other hosts

```powershell
python -m extractum.mcp
python -m extractum.mcp --jsonl
extractum mcp
```

Stdio uses MCP JSON-RPC with `Content-Length` framing (no MCP SDK). `--jsonl`
is for tests and simple scripts.

## CLI without MCP

```powershell
extractum graph . --viz
extractum repl .                          # root window
extractum repl . --exec "grep('BRCA1')"
extractum repl . --ingest bulky.json --dashboard
```

## Discipline

- The map is the briefing; the REPL is the context manager
- `insufficient` stays `insufficient`
- `rlm_query` quotes; it does not paraphrase
- Archived blocks restore **exact bytes**, not a summary
- CodeEvolve provenance is degree 1 derived history — not why a line exists
- Child models see slices; they do not see P and they have no tools

See [rlm.md](rlm.md), [AGENTS.md](../AGENTS.md).

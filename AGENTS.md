# Agents — Extractum

**Load `.extractum/context.md` as the context graph net** (complete adjacency: node ids, kinds, `rel → target_id`). Open `.extractum/graph.html` to pan/zoom the same net. Do not dump `graph.json` unless you need a machine sidecar.

## Install

```powershell
pip install -e .
python -m extractum --help
```

Same Python as the MCP/IDE host. Optional: `pip install -e ".[hf]"` for local vision/SLM; `EXTRACTUM_SKIP_HF=1` to skip.

## Loop

1. `python -m extractum graph <project> --viz`
2. Read `.extractum/context.md` — cite `` `id` `` values
3. Optional: `.extractum/context_map.md` (budgeted summary, not the complete net)
4. Optional: `.extractum/graph.html` — wheel zoom, +/−, Fit, Reset, click nodes
5. Search: `extractum search "query"` / `extractum rag "query"` / `--pageindex`

If `context.md` says `truncated=true`, also load `.extractum/context_net.md`.

## Rules

- Silent git / no vision caption → stance `insufficient` (do not invent)
- Lit nodes are search context, not project history
- No chaos/Lyapunov or line-level archaeology
- Prefer frames/ids over guessing

## Providers

`extractum providers` — auto = device SLM if possible else OpenAI → Anthropic → Grok → Kimi → OpenRouter. Cloud is optional for building the graph.

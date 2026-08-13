![Extractum](docs/extractum-hero.png)

# Extractum

Native **search + context graph** for any project (code, docs, images, text). Agents load one absorbable net:

**`.extractum/context.md`** — complete graph (nodes, edges, families, domain, pages, morphemes, image captions, lit).

Open **`.extractum/graph.html`** to pan/zoom the same net. Compressed summary: `.extractum/context_map.md`.

The graph does **not** invent git history. Silent records and unlabeled images stay `insufficient`. Literature bolsters *search context*, not fake project files.

Optional provenance engine: [CodeEvolve](https://github.com/ehallford11714/codeevolve) (`pip install extractum[graph]`).

## Install

```powershell
pip install -e .
pip install -e ".[dev]"      # pytest
pip install -e ".[hf]"       # local SLM / vision (transformers, torch, huggingface_hub)
pip install -e ".[graph]"    # codeevolve>=0.25.0
```

```powershell
python -m extractum providers
python -m extractum graph .
python -m extractum viz .
```

Then open `.extractum/context.md` (agent net) and `.extractum/graph.html` (zoomable viz).

## CLI

```text
extractum ingest <path|owner/repo|url>
extractum index
extractum search "auth"
extractum search --pageindex "auth"
extractum rag "auth"
extractum domain
extractum research
extractum graph --viz --out .extractum/context.md
extractum map --budget 8000
extractum viz --out .extractum/graph.html
extractum providers
```

`--provider auto|openai|anthropic|grok|kimi|openrouter|custom` plus `--model`, `--api-key`, `--base-url`.

**auto:** local SLM/vision if device RAM/GPU allow; else first configured cloud key. `EXTRACTUM_SKIP_HF=1` forces skip. Index/graph/map work **offline** (heuristic).

## Providers

Env keys (never commit `.env`): `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `XAI_API_KEY` / `GROK_API_KEY`, `MOONSHOT_API_KEY` / `KIMI_API_KEY`, `OPENROUTER_API_KEY`. Copy `examples/models.json` to `.extractum/models.json` (`slm`, `embed`, `vision` ids). Gated HF models: `HF_TOKEN` / `HUGGING_FACE_HUB_TOKEN` (fail closed if missing).

Azure/Google are not in CodeEvolve’s catalog, so Extractum does not invent them.

## Viz (zoom)

`graph.html` is self-contained (inline SVG + JS, **no CDN, no npm**).

- Wheel zoom, drag pan
- Buttons: **+** / **−** / **Fit** / **Reset**
- Click a node: id, kind, label, source, neighbors
- Kind checkboxes filter the net

## Honesty

- No chaos/Lyapunov claims
- No invented “why this line exists”
- Image filename is not a caption (`insufficient` until a vision model or sidecar runs)
- Lit `informed_by` / `cites` domain nodes only — never proof a file exists

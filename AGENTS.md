# Agents — Extractum

**Load `.extractum/context.md` as the context graph net** (complete adjacency: node ids, kinds, `rel → target_id`). Open `.extractum/graph.html` to pan/zoom the same net. Do not dump `graph.json` unless you need a machine sidecar.

## Install

```powershell
pip install -e .
python -m extractum --help
```

Same Python as the MCP/IDE host. Optional: `pip install -e ".[hf]"` for local vision/SLM; `EXTRACTUM_SKIP_HF=1` to skip. `pip install -e ".[video]"` for visual physics on images and clips.

## Loop

1. `python -m extractum graph <project> --viz`
2. Read `.extractum/context.md` — cite `` `id` `` values
3. Optional: `.extractum/context_map.md` (budgeted summary, not the complete net)
4. Optional: `.extractum/graph.html` — wheel zoom, +/−, Fit, Reset, click nodes
5. Search: `extractum search "query"` / `extractum rag "query"` / `--pageindex`

If `context.md` says `truncated=true`, also load `.extractum/context_net.md`.

## Visual assets

Images and clips carry a physics subgraph hung off the file node by `depicts`:

```text
world → shot → window → { camera, object → { velocity, prediction, contact }, structure, interaction }
```

- One asset in detail: `extractum visual <asset> --full`, or read `.extractum/visual/<asset>/physics.json`
- Cite the visual node ids (`visual:<asset>:object:0`), not your reading of the thumbnail
- Speeds are **frame fractions per second**; motion labels are **camera-relative**, predictions **image-space**

## Coverage

The scan reaches every file type. `map.coverage` reports, per modality, how many files were `read` versus `opaque`.

- Check `truncated` before claiming anything about the whole tree
- An `opaque` file has a real type and size but no text; do not describe its contents
- `extension_mismatch` means the bytes disagree with the name — trust the bytes

## Provenance

Every morpheme carries `degree` (steps from the asset), `rules` (what built it), `corroboration` (distinct files), and a semantic `explanation`.

```text
0 observed · 1 derived · 2 attributed · 3 external · insufficient
```

- Weigh a claim by its degree, and say the degree when the answer depends on it
- `corroboration: 1` means nothing independent backs it — do not present it as settled
- Read the caveat: a declaration proves a name exists, not what it is for
- The second pass reports `resolved` (with the reference used) and `unresolved` (with a reason); quote the reason rather than guessing around the gap

## Rules

- Silent git / no vision caption → stance `insufficient` (do not invent)
- Frequency is not evidence — do not promote a morpheme because it recurs
- A caption resolved from project prose is `attributed`; do not report it as seen
- Lit nodes are search context, not project history
- No chaos/Lyapunov or line-level archaeology
- Prefer frames/ids over guessing
- Never convert visual speed to m/s or km/h — pixels carry no scale
- `object:0` is a tracked blob, not a named thing; do not call it a person unless `human=true`
- If `stance` is `insufficient`, say the clip was not resolvable rather than describing it anyway

## Providers

`extractum providers` — auto = device SLM if possible else OpenAI → Anthropic → Grok → Kimi → OpenRouter. Cloud is optional for building the graph.

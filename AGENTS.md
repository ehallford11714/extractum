# Agents — Extractum

**Run once on a specific project.** The job is to enrich that tree and provide
the context and explanations those files already contain. `extractum graph .`
writes `.extractum/context_map.md` — start at `## this project`, then
entities, semantics, roles, grain, schema, composition, associations,
mechanism, causal, limits, and questions the files (or grounded peripheral
pages) already state. Code trees then add architecture, predicted blast
radius, symbols, entries, tests. That map is cleaner than starting from
RAG or PageIndex. Load `.extractum/context.md` only
to cite an id the map already pointed at. Open `.extractum/graph.html` to
pan/zoom. `.extractum/model.json` is the machine sidecar.

## Install

```powershell
pip install -e .
python -m extractum --help
```

Same Python as the MCP/IDE host. Optional: `pip install -e ".[hf]"` for local vision/SLM; `EXTRACTUM_SKIP_HF=1` to skip. `pip install -e ".[video]"` for visual physics on images and clips.

## Loop

1. `python -m extractum graph <project> --viz` — once per project (or after a large edit). The command **prints the context map**.
2. Start at `## this project`. The same text is in `.extractum/context_map.md`.
3. Follow `## predict` before you edit a hub
4. Cite ids from `.extractum/context.md` when the map names them
5. For an image or clip: `.extractum/visual/<asset>/context_map.md`, then that folder's `context.md`
6. Optional: `.extractum/graph.html` — wheel zoom, +/−, Fit, Reset, click nodes

Do not begin by calling `search` / `rag` / `--pageindex`. Those exist as internals and as fallbacks, not as the briefing.

If `context.md` says `truncated=true`, also load `.extractum/context_net.md`.

Structure walkthrough: [`docs/model.md`](docs/model.md). Worked examples
(code, CSV, images, mixed tree, cancer FASTA): [`docs/examples.md`](docs/examples.md).

## Reading the net

Full walkthrough: [`docs/reading-the-graph.md`](docs/reading-the-graph.md). The essentials:

Every node is one section — id, kind/family/label, source/stance, text, then outgoing edges:

```text
### `morpheme:ident:path`
- kind: `morpheme` · family: `flow` · label: path
- source=`derived` stance=`ok`
- text: `path` (ident): derived (degree 1) — tokenized a declaration line …
- neighbors:
  - `same_morpheme` → `page:src/extractum/domain.py#L87-97`
```

Ids are addresses, not handles — read them before you traverse:

```text
page:<path>#L<a>-<b>   path and line range — open the file directly
page:<path>#p<n>       page n of an image or PDF
web:<source>:<id>      peripheral / validation (degree 3, not a project file)
morpheme:<rule>:<stem> the word, and the rule that found it
visual:<slug>:…        asset path with non-alphanumerics as `_`
file:<path> · path:<path> · policy:<name> · domain:<label>
symbol:<path>:<qualname>  a definition
entry:<name> · package:<name> · cycle:<n>
```

Traversals that answer real questions:

- If this file changes, what moves → map `## predict`, or reverse `imports`
- Where a name is defined → `file:*` `defines` → `symbol:*`
- What a file imports → `file:*` `imports` → `file:*`
- What a function calls → `symbol:*` `calls` → `symbol:*`
- Where a term is used → `morpheme:*` `same_morpheme` → page ids (path + lines)
- What a file says, in order → `file:*` `contains` → page, then `next_page`
- Whether to trust it → read the morpheme `text`; it is a full provenance sentence
- What a picture showed → `file:*` `depicts` → page; `visual:<slug>:world` for the scene
- What was missed → `map.coverage`, and `truncated` before any whole-tree claim

`neighbors: _(none)_` means no edges **out**; something may still point in.

## Visual assets

Images and clips each get their own scaffold, same role as the project map:

1. `.extractum/visual/<asset>/context_map.md` — scene, surroundings, objects, predicted landing
2. `.extractum/visual/<asset>/context.md` — complete citeable visual net
3. `.extractum/visual/<asset>/physics.json` — machine sidecar

The project map only points at these. A still is still a map; motion is `insufficient` because one frame is not a track.

```text
world → shot → window → { camera, object → { velocity, prediction, contact }, structure, interaction }
```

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
- Sources cap at 6, so corroboration is a **floor**: read `4` as "at least 4", `6` as "6 or more"
- Read the caveat: a declaration proves a name exists, not what it is for
- The second pass reports `resolved` (with the reference used) and `unresolved` (with a reason); quote the reason rather than guessing around the gap

## Rules

- Silent git / no vision caption → stance `insufficient` (do not invent)
- Frequency is not evidence — do not promote a morpheme because it recurs
- A morpheme is a **word, not a topic** — `ident:str`, `ident:dict`, `ident:def` are language, not subject matter; use the domain node and README pages for what the project is about
- `retrieved` and `same_morpheme` are the same fact in two directions, not two witnesses
- The same stem under two rules (`ident:path`, `heading:path`) is one word found twice
- A caption resolved from project prose is `attributed`; do not report it as seen
- Lit nodes are search context, not project history
- Web / peripheral nodes are degree 3 `external`; they validate a shared term, they do not prove a project file exists or that a FASTA is that locus
- A FASTA header is a label; cite `page:<fa>#L<a>-<b>` for measured bases (length, alphabet, GC, prefix), not for gene function
- No chaos/Lyapunov or line-level archaeology
- Prefer frames/ids over guessing
- Never convert visual speed to m/s or km/h — pixels carry no scale
- `object:0` is a tracked blob, not a named thing; do not call it a person unless `human=true`
- If `stance` is `insufficient`, say the clip was not resolvable rather than describing it anyway

## Providers

`extractum providers` — auto = device SLM if possible else OpenAI → Anthropic → Grok → Kimi → OpenRouter. Cloud is optional for building the graph.

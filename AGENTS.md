# Agents — Extractum

**Run once on a specific project.** The job is to enrich that tree and provide
the context and explanations those files already contain. `extractum graph .`
(or MCP tool `graph`) writes `.extractum/context_map.md` — start at
`## this project`, then entities, semantics, roles, grain, schema, composition,
associations, mechanism, causal, limits, and questions the files (or grounded
peripheral pages) already state. Code trees then add architecture, predicted
blast radius, symbols, entries, tests. That map is cleaner than starting from
RAG or PageIndex.

Load `.extractum/context.md` only to cite an id the map already pointed at.
Do **not** paste the net into the prompt. Open `.extractum/graph.html` to
pan/zoom. `.extractum/model.json` is the machine sidecar.

## Install

```powershell
pip install -e .
python -m extractum --help
python -m extractum.mcp --help
```

Same Python as the MCP/IDE host. This repo ships [`.cursor/mcp.json`](.cursor/mcp.json).
Optional: `pip install -e ".[hf]"` for local vision/SLM; `EXTRACTUM_SKIP_HF=1`
to skip. `pip install -e ".[video]"` for visual physics on images and clips.
`pip install -e ".[graph]"` for optional CodeEvolve provenance.

## MCP-first loop (IDE hosts)

The payload **P is never a tool result**. Resources expose the map and the
VISTA dashboard, not P.

1. `graph` — once per project (cached unless `force=true`). Prints/writes the briefing.
2. `rlm_window` — map + peek metadata + VISTA dashboard. Start at `## this project`.
3. Follow `## predict` before you edit a hub.
4. Deeper lookups: `rlm_grep` (ids + snippets) then `rlm_get` (one capped page).
5. Stateful Python against P: `rlm_exec` (`grep`, `get`, `chunks`, `FINAL_VAR`).
6. Quotes only: `rlm_query` (depth 1). Pass `ids` or a prompt with `Here is the chunk:`.
7. External/MCP fetches: `rlm_ingest` — returns a handle, **not** the body. Slice `MCP` in `rlm_exec`.
8. Overflow: `rlm_dashboard` → `rlm_archive` → `rlm_recover` (exact bytes).
9. Stance: `rlm_provenance`. `codeevolve=true` is git-derived degree 1, not why a line exists.

Do not begin by calling `search` / `rag` / `--pageindex`. Those exist as
internals and as fallbacks, not as the briefing. Do not inject fetch bodies
into the prompt.

CLI equivalent when MCP is off:

```powershell
extractum graph <project> --viz
extractum repl <project> --exec "grep('TERM')"
```

If `context.md` says `truncated=true`, also load `.extractum/context_net.md`
via `rlm_get` / `get(id)` — still not as a paste.

Catalog: [`docs/MCP.md`](docs/MCP.md). Algorithm 1: [`docs/rlm.md`](docs/rlm.md).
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
- MCP fetch bodies stay REPL variables (`rlm_ingest`); never paste them into the prompt
- VISTA `recover` is exact bytes; do not treat an archive handle as a summary
- `rlm_query` quotes; it does not invent. Nested RLM depth is 1
- CodeEvolve nodes (when requested) are degree 1 derived from git, not observed bytes

## Providers

`extractum providers` — auto = device SLM if possible else OpenAI → Anthropic → Grok → Kimi → OpenRouter. Cloud is optional for building the graph.

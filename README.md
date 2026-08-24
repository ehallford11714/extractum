![Extractum](docs/extractum-hero.png)

# Extractum

Extractum runs **once on a specific project** and writes a briefing an agent
can build from. It enriches that tree and returns the context and explanations
**those files already contain**. It is not a chatbot over the repo, not a
retriever you query again, and not a summary invented from the web.

If the project does not say it, Extractum does not say it. Gaps stay
`insufficient`, with a reason.

```powershell
pip install -e .
extractum graph . --viz
```

Then load **`.extractum/context_map.md`** and start at `## this project`.

Worked runs (code, CSV, images, mixed tree, cancer FASTA): **[docs/examples.md](docs/examples.md)**.
How agents should query the payload: **[docs/MCP.md](docs/MCP.md)**, **[docs/rlm.md](docs/rlm.md)**, **[AGENTS.md](AGENTS.md)**.

---

## What it does

An agent dropped on a strange tree needs a briefing, not a search box.

Extractum walks **one root once**. It reads what can be read, types what
cannot, and writes a cited map of **what those files already contain**:
what the project is, what each name *is*, how the pieces fit, what causes
what, and what the tree refuses to claim. PageIndex and RAG still run
underneath. They feed the briefing. They are not the product.

What it will **not** do:

- Invent why a line exists, or what a commit “meant”
- Treat a filename as a caption or as file contents
- Convert pixels into metres, identities, or real-world gravity
- Infer gene function or a clinical call from FASTA bases
- Treat a paper from the web as proof a project file exists
- Fill a gap silently — `insufficient` always carries a reason

---

## What one run writes

| File | Role |
| --- | --- |
| **`.extractum/context_map.md`** | The briefing. Load this first. |
| **`.extractum/context.md`** | The complete citeable net (every node, every edge) |
| **`.extractum/model.json`** | Every import, symbol, call, entry, cycle |
| **`.extractum/graph.html`** | Pan/zoom view of the same net |
| **`.extractum/visual/<asset>/context_map.md`** | Per-image / per-clip scaffold |
| **`.extractum/peripheral/latest.json`** | Grounded web hits (degree 3, not project files) |

`context_map.md` is the briefing. Start at **`## this project`**. Every
explanation line cites a page id from this root. Empty sections are omitted.
Web sentences are marked `stance=external degree=3`.

From the `brca-panel` example, after one run:

```text
## this project
- This folder is a two-gene hereditary cancer panel …
- BRCA1 is a caretaker gene that repairs DNA.

## entities
- `BRCA1` gene (symbol)
- `NM_007294.4` transcript (accession)
- `data/panel.fa#L1-3` sequence record length=80

## grain
- observed length=80 ≠ NCBI NM_007294.4 length=7088
  — same name, not proven same molecule

## causal
- Germline BRCA1 mutations → hereditary breast and ovarian cancer
- If BRCA1 is damaged by a mutation → DNA is not repaired …
  stance=external degree=3

## limits
- FASTA header and bases were measured; function and identity were not

## questions
- answered: `BRCA1`, `NM_007294.4`, `TP53`, …
- insufficient: pathogenicity or identity of these exact bases
```

A code tree adds the same layers (entries, hubs, packages) and then
**`## predict`**: if `tokens.py` changes, these files move. That is a
structural fact. It is not commit-intent.

---

## How Extractum works

`extractum graph <project>` is one pipeline. Each stage only uses what the
previous stage observed in that root. The product of the run is the
**context map** — a semantic briefing of this tree, not a retrieval index.

```text
walk the tree
    → type every file (bytes first)
    → read what can be read into pages
    → caption images / read clips as scenes
    → second pass: let the project explain what a file alone could not
    → parse structure (imports, symbols, calls, tests, entries)
    → rank, classify domain from this tree
    → optional web search: validate project terms (degree 3, not proof)
    → extract meaning (overview, entities, roles, grain, schema,
        composition, associations, mechanism, causal, limits, questions)
    → write the briefing, the net, the model
```

An agent should:

1. Load `.extractum/context_map.md`
2. Start at `## this project`
3. Read entities → grain → limits → questions before acting
4. On a code tree, follow `## predict` before editing a hub
5. Cite ids from `.extractum/context.md` only when the map already named them
6. For an image or clip, load that asset's visual map first
7. To go deeper, use MCP (`graph` → `rlm_window` → `rlm_grep` / `rlm_get` / `rlm_exec`) or `extractum repl` — do not paste `context.md` into the prompt
8. MCP fetches land as REPL variables via `rlm_ingest`. Do not inject fetch bodies into the prompt

Do not start from `search` / `rag` / PageIndex.

### The briefing (every tree)

The same semantic layers run on code, tables, images, and sequences.
A layer with nothing observed is omitted — not filled with `insufficient`
noise, except where the gap itself is the finding (`## limits`, `## questions`).

| Section | What it is |
| --- | --- |
| `## this project` | The tree's own opening sentences, cited |
| `## entities` | Typed names: gene, accession, entry, function, asset |
| `## semantics` | Definitions and observed FASTA deflines |
| `## roles` | Function type: caretaker, hub, entry — not more sentences |
| `## grain` | Observed vs named (80 nt ≠ NCBI 7088; entry → file; parquet typed not parsed) |
| `## schema` | What columns and env keys *mean* |
| `## elements` | The inventory: records, rows, sources, entries |
| `## composition` | Part–whole: panel ⊃ records, package ⊃ files |
| `## associations` | Imports, tests, “this name on this page is discussed by …” |
| `## mechanism` | How (HR repair, call path) — not if→then |
| `## causal` | Causes / prevents, only from prose that already states them |
| `## limits` | What this tree does not claim |
| `## questions` | What it answers, and what stays `insufficient` |

Code trees then add architecture, **`## predict`**, symbols, entry, tests.
Sequence trees add **`## sequences`**. When research ran, **`## peripheral`**
prints the extract and URL, not “validates TERM”. Visual trees point at
`.extractum/visual/<asset>/context_map.md`.

Every row has a citation. External rows say `degree=3`. Causes are never
inferred from bases or from pixels.

### 1. Walk every file

The scan reaches **every file under the root**, including the ones that cannot
be read. Directories such as `.git`, `node_modules`, `.venv`, `dist`, `build`,
`out`, and `.extractum` are skipped and counted. A cap (`--max-files`, default
20,000) is never silent: a partial scan says `[TRUNCATED]`.

A map that listed only the files it understood would look complete while hiding
the rest. Coverage reports, per modality, how many files were `read` vs
`opaque`.

Walkthrough: **[docs/scanning.md](docs/scanning.md)**.

### 2. Type by bytes, not by name

An extension is a claim. Content is not. Files are sniffed by **magic number
first**. A PNG named `notes.txt` is recorded as a PNG with
`extension_mismatch`. The filename is never indexed as if it were the contents.

| Modality | What Extractum does |
| --- | --- |
| `code`, `text`, `pdf` | Split into pages at declarations or headings |
| `notebook` | Markdown + code cells |
| `office` | Text runs from the zipped XML — no extra dependency |
| `image`, `video` | Sidecar / vision caption + visual physics |
| `archive` | Member listing |
| `csv` / `.tsv` | Read as text (the rows become pages) |
| `sequence` (`.fa` `.fasta` `.fna` `.faa`) | One page per FASTA record: header, length, alphabet, GC, prefix |
| `parquet`, `npy`, `sqlite`, weights, fonts, binaries | Typed and measured only |

Opaque pages state format, size, and structure, then
`[insufficient: … carries no text to read]`.

### 3. Read pages

Code splits on `def` / `class` (and the equivalent in JS, Go, Rust, Java).
Markdown splits on headings. CSV stays a table. Each page gets an **address**:

```text
page:src/authpkg/tokens.py#L1-12
page:data/orders.csv#L1-13
page:data/panel.fa#L1-3
page:assets/lab-bench.png#p1
```

Ids are paths you can open, not handles to search for.

### 4. Look at images and clips

A filename is not a caption. Extractum will use, in order: a sidecar
(`.caption` / `.txt` / `.alt`), a vision model if one is configured, then —
in the second pass — alt text or a link in the project's own prose.

Separately, each image or clip becomes a **visual world**: surroundings (a
9-cell brightness map), camera motion, tracked objects, and a predicted
landing in **image-normalized** units. A still is still a map; motion stays
`insufficient` because one frame is not a track. A clip can predict
`ground_contact`. `object:0` is a blob, not a named thing.

Each asset writes its own scaffold:

```text
.extractum/visual/<asset>/context_map.md   ← load this first for that file
.extractum/visual/<asset>/context.md
.extractum/visual/<asset>/physics.json
```

The project map only points at these. Walkthrough: **[docs/visual.md](docs/visual.md)**.

### 5. Second pass — the project explains itself

The first pass reads each file **alone**. An unlabeled image or a parquet
snapshot has nothing to go on and is honestly `insufficient`.

Once every page is indexed, the **same project** may already describe that
asset: `![warehouse packing station](assets/warehouse-floor.png)`, or
`[columnar orders snapshot](data/orders.parquet)`. The second pass attaches
that prose. The result is **`attributed`**, never `observed` — an author
described the file; the bytes still were not parsed as a table or as pixels.

Whatever still cannot be resolved keeps a **reason**:

```text
- resolved `data/orders.parquet` via link in `README.md#L1-15`
- insufficient `orphan.png` — no vision model ran and nothing in the project describes it
```

That is the enrichment step. It does not fetch an explanation from outside
the tree.

Walkthrough: **[docs/provenance.md](docs/provenance.md)**.

### 6. Build the structural model

From the same files, Extractum parses what the language actually wrote:

| Edge | Meaning | Stance |
| --- | --- | --- |
| `file → imports → file` | An import statement, resolved when the target exists | derived (not a runtime guarantee) |
| `file → defines → symbol` | `def` / `class` / equivalent | observed: the name exists |
| `symbol → calls → symbol` | A call whose name resolved | unresolved names stay `insufficient` |
| `test → tests → file` | A test file imports a subject | coverage of subjects, not lines |
| `entry → enters_at → symbol` | Console script or `__main__` | from packaging metadata |

`## predict` is the **reverse import graph**: if `tokens.py` changes, these
files move. That is a structural fact. It is not commit-intent, points-to, or
CHA.

Salience (PageRank on that graph) ranks hubs, leaves, packages, and which
pages belong in the map.

Walkthrough: **[docs/model.md](docs/model.md)**.

### 7. Vocabulary, domain, optional literature

Morphemes are **words**, not topics. `ident:def` is language, not subject
matter. Each one carries a **degree** (how far it sits from the asset), the
rule that built it, and a sentence that says what it does not establish.

| Degree | Label | Meaning |
| --- | --- | --- |
| 0 | `observed` | read directly off the asset |
| 1 | `derived` | computed from an observation by a fixed rule |
| 2 | `attributed` | stated about the asset by another source in this tree |
| 3 | `external` | carried in from outside the project |
| — | `insufficient` | nothing observed supports this |

Domain is classified from **this** README, these pages, these modalities.
Optional literature (OpenAlex / Crossref / arXiv) only bolsters *search
vocabulary*. A paper never proves a project file exists.

When research is on, Extractum also runs a **peripheral** pass: it takes
specific terms this tree already used (a FASTA accession, `BRCA1`, `OAuth`)
and asks Wikipedia, Europe PMC, and NCBI whether those names exist on the
public web. A hit is kept only if it shares that term. Stance is `external`
(degree 3). No URL, or a page about something else, is dropped. A Wikipedia
page about BRCA1 does not prove this FASTA is that locus. Offline
(`EXTRACTUM_DISABLE_WEB=1`) stays `insufficient`.

### 8. Extract meaning, then write the briefing

From the pages, the structural model, and any grounded peripheral extracts,
Extractum keeps only statements **about the subject** — not about Extractum.
It types entities, records grain mismatches, harvests schema and composition,
and copies causal language only when the prose already uses it.

The map (`context_map.md`) is that briefing, budgeted. The net (`context.md`)
is the same facts without the budget — one section per node, ids, edges.
`graph.html` is that net to pan and zoom. `model.json` is the machine sidecar.

PageIndex, RAG, and `search` remain available as **fallbacks**. Do not start
there.

How to read ids and edges: **[docs/reading-the-graph.md](docs/reading-the-graph.md)**.
Worked maps: **[docs/examples.md](docs/examples.md)**.

| Doc | What it covers |
| --- | --- |
| [AGENTS.md](AGENTS.md) | MCP-first agent loop |
| [docs/MCP.md](docs/MCP.md) | Cursor config, tools, ingest, resources |
| [docs/rlm.md](docs/rlm.md) | Algorithm 1, VISTA, child routing |
| [docs/scanning.md](docs/scanning.md) | Whole-tree scan, opaque files |
| [docs/model.md](docs/model.md) | Imports, symbols, `## predict` |
| [docs/provenance.md](docs/provenance.md) | Degrees, second pass, CodeEvolve caveat |
| [docs/visual.md](docs/visual.md) | Images and clips as scenes |

---

## How to use it

```powershell
pip install -e .
pip install -e ".[dev]"      # pytest
pip install -e ".[hf]"       # local SLM / vision
pip install -e ".[graph]"    # codeevolve>=0.25.0
pip install -e ".[video]"    # opencv-python, numpy
```

```powershell
python -m extractum providers
python -m extractum graph . --viz
```

`graph` and `map` **print the context map**. That markdown is the briefing.
It is also written to `.extractum/context_map.md`. `--json` prints a machine
summary instead.

1. Read the printed map — start at `## this project`
2. Use entities, grain, limits, and questions before you invent a next step
3. Follow `## predict` before you edit a hub
4. Cite ids from `.extractum/context.md` when the map names them
5. For an image or clip, load `.extractum/visual/<asset>/context_map.md` first
6. Optional: `.extractum/graph.html`
7. Query the payload with MCP or `extractum repl . --exec "grep('TERM')"` — the net stays a variable

Same Python as the MCP/IDE host. `EXTRACTUM_SKIP_HF=1` skips local models.
Index, graph, and map work **offline**.

### MCP (Cursor and other hosts)

The host talks to Extractum as a **Recursive Language Model**: the briefing is a
small window, the project payload is a REPL variable, and fetched documents
never enter the prompt.

This repo ships [`.cursor/mcp.json`](.cursor/mcp.json). Confirm
`python -m extractum.mcp --help` in the same environment, then reload MCP.

```powershell
python -m extractum.mcp
extractum mcp
extractum mcp --jsonl    # tests / scripts
```

Native loop: `graph` → `rlm_window` → `rlm_grep` / `rlm_get` / `rlm_exec` /
`rlm_query`. Ingest another server's body with `rlm_ingest` (handle + size,
not the text). Archive bulky stdout with `rlm_dashboard` / `rlm_archive` /
`rlm_recover` — recovery is **exact bytes**, not a summary.

Install and tool catalog: **[docs/MCP.md](docs/MCP.md)**. Algorithm 1, VISTA,
child routing: **[docs/rlm.md](docs/rlm.md)**.

### CLI

```text
extractum ingest <path|owner/repo|url>
extractum graph --viz          # prints the context map
extractum map --budget 8000    # same briefing
extractum graph --json         # machine summary, not the map
extractum repl .               # root window: map + peek (payload stays on disk)
extractum repl . --exec "grep('BRCA1')"
extractum repl . --ingest bulky.json --dashboard
extractum repl . --latency     # measured local costs vs stuffing the net
extractum mcp                  # stdio MCP server (Cursor / other hosts)
extractum viz --out .extractum/graph.html
extractum visual assets/clip.mp4 --horizon 12
extractum visual photo.jpg --full
extractum search "auth"
extractum rag "auth"
extractum domain
extractum research
extractum providers
```

`graph` / `map` / `viz` take `--max-files N`, `--no-visual`, `--no-video`,
`--visual-max-frames N`, `--no-enrich`.

`search` / `rag` / `--pageindex` are internals and fallbacks, not the briefing.

### REPL: the payload is a variable

Stuffing `context.md` into a larger window hits a physical limit. After
`extractum graph`, the briefing is the **root window**. The pages, graph, and
model load into a restricted Python REPL as `P` — not as prompt tokens.

The root model writes code. It does not reread the net. Nested RLM depth is
**1** (a depth-2 child overthinks). Bind the answer with `FINAL` / `FINAL_VAR`.

```text
hits = grep('BRCA1')          # ids + 80-char snippets
row  = get(hits[0]['id'])     # one page, capped
section('entities')           # meaning layer already in the map
neighbors(row['id'])
predict('src/auth.py')
chunks = chunks(8000)         # partition P; farm slices, do not paste them
rlm_query('…', ids=[...])     # quotes those ids; does not invent
ingest('MCP', bulky)          # MCP/fetch body → variable, archived off-window
dashboard()                   # VISTA: tokens / recency / access (no bodies)
archive('B3')                 # lossless off-window store
recover('B3', n=400)          # exact bytes, optionally sliced
FINAL_VAR('hits')
```

Stdout is capped so a dump cannot refill the window. `rlm_query` / `llm_query`
is **honest by default**: cited excerpts, not a paraphrase. There is no extra
model unless you set `EXTRACTUM_RLM_SUBLM=1` (local child) or wire a cloud root
that sees **quotes only**.

**VISTA** (visible internal state) is proprioception: the agent sees per-block
size and recency, then **archives** bulky stdout as exact files under
`.extractum/repl/archive/`. Archiving is not summarization. `recover` restores
the same checksum.

**Context Window Lifecycle (CWL)** is LLM-free eviction of the REPL overlay
(not of the map) when the agent does not archive in time:

1. Strip reasoning traces (comment-only thoughts)
2. Strip bulk outputs (`grep` / listings)
3. Strip intermediate artifacts (`get`, syntax errors)
4. Drop the oldest closed episode with no downstream dependents

**Decocted experience** turns a miss or a truncated dump into a ~50-token
lesson (`grep empty…`, `stdout truncated…`) instead of re-feeding the log.

Run `extractum repl . --latency` for this tree's numbers. Typical shape:

| Path | Cost | What you pay for |
| --- | --- | --- |
| Load `.extractum` | milliseconds | Disk, not a model |
| `peek` / `grep` / `get` | milliseconds | Local Python |
| VISTA archive / recover | milliseconds | Exact files |
| CWL eviction | microseconds | Deterministic, no LLM |
| Distill a failure | microseconds | Heuristic lesson, ~50 tokens |
| Root time-to-first-token | scales with the **map** | ~2–12k tokens, not the net |
| `rlm_query` (default) | milliseconds | Quoted slices already fetched |
| Local child SLM | seconds | Opt-in (`EXTRACTUM_RLM_SUBLM=1`) |
| Re-run `extractum graph` | seconds | Only when the tree changed |
| Stuff `context.md` | TTFT scales with the net | Avoided |

The map remains the briefing. The REPL is how you go deeper without looping
or collapsing the window. Walkthrough: **[docs/rlm.md](docs/rlm.md)**.

---

## Whole-directory scan

Every file under the root is indexed, **including the ones that cannot be
read**.

```text
mislabeled.txt
png image · 108B · extension says .txt, bytes say png
[insufficient: png carries no text to read]
```

```text
release.zip
zip archive · 208B · 2 member(s): bin/tool, LICENSE
[insufficient: zip carries no text to read]
```

```text
## coverage (every file, including the unreadable ones)
- files: 42 indexed / 42 seen
- readable: 34  opaque: 8
```

---

## Visual intelligence

Images and clips are **scenes**, not filenames.

```text
world → shot → window → { camera, object → { velocity, prediction, contact }, structure, interaction }
```

Speeds are **frame fractions per second**, never m/s. With `altervision`
installed, clips route to it; otherwise the native OpenCV path runs. Without
OpenCV, Extractum falls back to a coarse grid and marks the reading
`insufficient`.

![Extractum at work](docs/extractum-at-work.png)

---

## Providers

`--provider auto|openai|anthropic|grok|kimi|openrouter|custom` plus `--model`,
`--api-key`, `--base-url`.

**auto:** local SLM/vision if device RAM/GPU allow; else the first configured
cloud key. Env keys (never commit `.env`): `OPENAI_API_KEY`,
`ANTHROPIC_API_KEY`, `XAI_API_KEY` / `GROK_API_KEY`, `MOONSHOT_API_KEY` /
`KIMI_API_KEY`, `OPENROUTER_API_KEY`. Copy `examples/models.json` to
`.extractum/models.json`. Gated HF models need `HF_TOKEN`. Azure/Google are
not in CodeEvolve’s catalog, so Extractum does not invent them.

Optional provenance engine: [CodeEvolve](https://github.com/ehallford11714/codeevolve)
(`pip install extractum[graph]`). MCP `rlm_provenance` with `codeevolve=true`
may attach git-derived degree-1 nodes. That is **not** observed file content
and does not establish why a line exists.

---

## Viz

`graph.html` is self-contained (inline SVG + JS, **no CDN, no npm**).

- Wheel zoom, drag pan
- **+** / **−** / **Fit** / **Reset**
- Click a node: id, kind, label, source, neighbors
- Kind checkboxes filter the net

---

## Honesty

- No invented “why this line exists”
- Image filename is not a caption
- Frequency is not evidence
- A resolved caption is `attributed`, never `observed`
- Unresolved records carry a stated reason
- An unreadable file records format and size, never its name as content
- A truncated scan says so
- Literature cites domain nodes only — never proof a file exists
- Pixels give no metric scale; `g` is never asserted
- A tracked blob is not an identity
- When no background majority agrees, camera and objects go `insufficient`
- MCP fetch bodies stay REPL variables (`rlm_ingest`); they do not enter the prompt
- VISTA `recover` restores exact bytes, not a paraphrase
- `rlm_query` quotes a slice or ids; it does not invent a summary
- CodeEvolve provenance is degree 1 derived history, not why a line exists

Agent loop: **[AGENTS.md](AGENTS.md)**. MCP: **[docs/MCP.md](docs/MCP.md)**.

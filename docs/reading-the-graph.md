# Tutorial — reading the semantic graph

The graph is written for you to read, not to parse. Every node is a markdown
section with an id you can cite, and every edge is a line you can follow. This
walks through the shape of a node, the grammar of an id, the traversals that
answer real questions, and the misreadings the format invites.

## 1. Which file to load

| File | What it is | Load it when |
| --- | --- | --- |
| `.extractum/context_map.md` | The briefing for this project — `## this project`, then architecture | **Default. Load this first.** |
| `.extractum/context.md` | The complete net — every node, every neighbor | You need to cite an id the map pointed at |
| `.extractum/visual/<asset>/context_map.md` | Visual scaffold — scene, surroundings, predicted landing | You are reading one image or clip |
| `.extractum/visual/<asset>/context.md` | Complete citeable visual net | The visual map pointed at an id |
| `.extractum/model.json` | Full imports, symbols, calls | You are writing code against the model |
| `.extractum/context_net.md` | The uncapped net | `context.md` says `truncated: true` |
| `.extractum/graph.json` | Machine sidecar | You are writing code against it, not reading it |
| `.extractum/graph.html` | Pan/zoom view | A human is looking |
| REPL / MCP | Payload as a variable (`P`, never the prompt) | Deeper than the map: `rlm_grep` / `extractum repl` |

The map is a summary and says so in its first line. Do not cite it as the net.
Do not paste `context.md` into the prompt. MCP resources expose the map and
the VISTA dashboard, not P.

## 2. The shape of one node

Every entry is the same five parts, and any of the middle three may be absent:

```text
### `morpheme:ident:path`                          ← id, citable

- kind: `morpheme` · family: `flow` · label: path  ← what it is
- source=`derived` stance=`ok`                     ← where it came from, whether it holds
- text: `path` (ident): derived (degree 1) — …     ← the content
- neighbors:                                       ← the edges out
  - `same_morpheme` → `page:src/extractum/domain.py#L87-97`
  - `same_morpheme` → `page:src/extractum/filetypes.py#L93-135`
```

`neighbors: _(none)_` means no outgoing edges. It does not mean the node is
isolated — edges are listed on the source side only, so something may still
point at it.

## 3. Ids are addresses

An id is not an opaque handle. Read it and you often have your answer already.

| Id form | Example | What it tells you |
| --- | --- | --- |
| `project:root` | `project:root` | The scanned directory |
| `path:<rel>` | `path:src/extractum/graph.py` | A location, readable or not |
| `file:<rel>` | `file:docs/extractum-hero.png` | The file itself |
| `page:<rel>#L<a>-<b>` | `page:src/extractum/cli.py#L54-77` | **Path and line range** — open it directly |
| `page:<rel>#p<n>` | `page:docs/extractum-hero.png#p1` | Page `n` of an image or PDF |
| `morpheme:<rule>:<stem>` | `morpheme:ident:path` | The word, and the rule that found it |
| `symbol:<path>:<qualname>` | `symbol:pkg/b.py:useful` | A definition — path and name |
| `entry:<name>` | `entry:demo` | A console script or `__main__` |
| `cycle:<n>` | `cycle:0` | An observed import cycle |
| `visual:<slug>:…` | `visual:docs_extractum-hero.png:e:camera` | Asset path with non-alphanumerics as `_` |
| `policy:<name>` | `policy:no-chaos` | An honesty rule |
| `domain:<label>` | `domain:software` | What the project was typed as |

The page id is the workhorse. `page:src/extractum/cli.py#L54-77` means you can
stop traversing and open `src/extractum/cli.py` at line 54.

## 4. Six traversals

**If I change this file, what moves?**
Read the map's `## predict` section, or walk reverse `imports` from the file.

```text
file:pkg/b.py ← imports ← file:pkg/a.py
              ← tests   ← file:tests/test_b.py
```

**Where is this name defined?**
`file:*` `defines` → `symbol:<path>:<qualname>`. Open the path.

**Where is this term actually used?**
Find `morpheme:<rule>:<stem>`, follow `same_morpheme`. Each target is a
path-and-line address.

```text
morpheme:ident:path → same_morpheme → page:src/extractum/domain.py#L87-97
                    → same_morpheme → page:src/extractum/filetypes.py#L93-135
```

**What does this file say, in order?**
Start at `file:<rel>`, follow `contains` to its pages, then chase `next_page`.
Reading order is only guaranteed within one file.

```text
file:AGENTS.md → contains → page:AGENTS.md#L1-4
                            → next_page → page:AGENTS.md#L5-13 → …
```

**Should I trust this?**
Read the morpheme's `text`. It is a full provenance sentence, not a label:

```text
`path` (ident): derived (degree 1) — tokenized a declaration line from source
text read from the file; corroborated across 2 independent files. A declaration
proves the name exists, not what it is for.
```

Degree, construction, corroboration, caveat — in that order. The caveat is the
part that usually matters.

**What did the picture show?**
From `file:<asset>` follow `depicts` to the caption page, and read the
`visual:<slug>:` subgraph for the scene:

```text
visual:docs_extractum-hero.png:world → filmed_by → …:e:camera
                                     → surrounds → …:region:2-0 → lies_on → …:physics:ground
```

Check the stance on each. In the run above `…:e:camera` is
`stance=insufficient` — a single frame carries no motion, so "camera at rest"
was not established.

**What did the scan miss?**
Read `map.coverage`. `truncated` must be false before you say anything about the
whole tree, and `opaque` counts files that were typed and measured but not read.

**What am I forbidden from claiming?**
The `policy:` nodes carry their rule in `text`. A `governs` edge binds a policy
to a specific node.

## 5. Five ways to misread this

**A morpheme is a word, not a topic.** The vocabulary of a Python project is
full of `morpheme:ident:str`, `ident:dict`, `ident:none`, `ident:def`. These are
type names and keywords, not what the project is about. Ranking morphemes by
weight tells you what the language looks like, not what the code does. Use the
domain node and README pages for subject matter.

**Corroboration is a floor.** A morpheme keeps at most six sources, so
"corroborated across 4 independent files" means *at least* four, and six means
six or more. The true frequency is in `weight`. Never report corroboration as a
total.

**`retrieved` and `same_morpheme` are one fact.** The page points at the
morpheme, the morpheme points back. Following both directions returns you to
where you started; it is not independent confirmation.

**The same stem under two rules is one word.** `morpheme:ident:path` and
`morpheme:heading:path` are the same token found two ways. Two nodes, one
witness.

**`insufficient` is a finding, not a gap.** It means the pipeline looked and
could not establish the thing, and a reason is usually attached. Quote the
reason. Do not route around it with a plausible guess.

## 6. Citing

Cite ids in backticks and let the reader verify:

```text
`page:src/extractum/graph.py#L21-71` defines the kind-to-family table.
```

When a claim depends on how far it sits from the evidence, say the degree.
When nothing supports it, the answer is the falsifier: **not in index /
insufficient**.

## 7. When the net is truncated

`context.md` ends with `truncated: true` when a budget cut it short. The
remainder is in `.extractum/context_net.md`. A truncated net is a partial view —
say so rather than describing the project as if you had all of it.

## 8. Verify locally

```powershell
extractum graph . --viz
```

Then open `.extractum/context.md` and follow one morpheme to its pages.
Or query without stuffing: `extractum repl . --exec "grep('TERM')"` / MCP `rlm_grep`.

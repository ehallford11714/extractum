# Extractum context graph — mixed-atlas

**Domain:** `software`  stance=`ok`
**Net:** 174 nodes · 312 edges · backend `extractum`

## How to read this

This is the complete net. Each node below is one section: id, kind/family/label, source/stance, text, then its outgoing edges. `neighbors: _(none)_` means no edges **out** — something may still point in.

**Ids are addresses.** Read them before you traverse:

```text
page:<path>#L<a>-<b>    path and line range — open the file directly
page:<path>#p<n>        page n of an image or PDF
page:<path>#L<a>-<b>    also a FASTA record (header + measured bases)
web:<source>:<id>       peripheral / validation (degree 3, not a project file)
morpheme:<rule>:<stem>  the word, and the rule that found it
visual:<slug>:…         asset path with non-alphanumerics as `_`
file:<path> · path:<path> · policy:<name> · domain:<label>
symbol:<path>:<qualname>  a definition — open path at that name
entry:<name> · package:<name> · cycle:<n>
```

Do not start from RAG or PageIndex. **Traversals.** Load `.extractum/context_map.md` first — that is the briefing for this project; every explanation in it comes from these files. What a change will touch: `file:*` reverse-`imports` (the predict section). Where a name is defined: `file:*` `defines` → `symbol:*`. What a file imports: `file:*` `imports` → `file:*`. What a function calls: `symbol:*` `calls` → `symbol:*`. Where a term is used: `morpheme:*` `same_morpheme` → page ids. What a file says in order: `file:*` `contains` → page, then `next_page`. What a FASTA file encodes: `file:*` `encodes` → sequence page. What a picture showed: load `.extractum/visual/<asset>/context_map.md` first, then `file:*` `depicts` → page, and `visual:<slug>:world` for the scene.

**Do not misread.** A morpheme is a word, not a topic — `ident:str` and `ident:def` are language, not subject matter. Source lists cap at 6, so corroboration is a floor, not a total. `retrieved` and `same_morpheme` are one fact in two directions, not two witnesses. `insufficient` is a finding with a reason attached — quote it rather than guessing around it.

Cite node `id` values as evidence. Do not invent why a line exists; silent git records and unlabeled images are `insufficient`. Literature nodes bolster search vocabulary — they are not proof a project file exists. Web nodes validate shared terms — they do not prove sequence identity. Falsifier: not in index / insufficient.

## Families

- families: `knowledge`=17, `taxon`=20, `context`=27, `flow`=110
- kinds: `authority`=2, `policy`=14, `path`=8, `archive`=1, `image`=1, `text`=3, `dataset`=1, `file`=1, `page`=9, `morpheme`=95, `domain`=1, `type`=1, `symbol`=2, `world`=1, `space`=10, `lighting`=1, `physics`=1, `support`=1, `feature`=12, `camera`=1, `vector`=1, `velocity`=1, `prediction`=1, `shot`=1, `window`=1, `structure`=3

## Mermaid spine

_Graph is large; mermaid omitted so the net is not truncated. Full adjacency is below._

## Net

### `authority:extractum`

- kind: `authority` · family: `knowledge` · label: extractum
- source=`extractum`
- neighbors: _(none)_

### `policy:insufficient-if-silent`

- kind: `policy` · family: `knowledge` · label: insufficient-if-silent
- source=`extractum`
- text: Do not invent why a line exists when the record is silent.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:no-chaos`

- kind: `policy` · family: `knowledge` · label: no-chaos
- source=`extractum`
- text: Do not claim chaos or Lyapunov exponents from git history.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:lit-not-project-history`

- kind: `policy` · family: `knowledge` · label: lit-not-project-history
- source=`extractum`
- text: Literature bolsters search context; it is not evidence a project file exists.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:web-not-observed`

- kind: `policy` · family: `knowledge` · label: web-not-observed
- source=`extractum`
- text: Web hits are peripheral context; they are not observed project files and do not prove sequence identity.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:falsifier-required`

- kind: `policy` · family: `knowledge` · label: falsifier-required
- source=`extractum`
- text: Claims need evidence ids; else falsifier: not in index / insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `project:root`

- kind: `path` · family: `taxon` · label: mixed-atlas
- source=`extractum`
- text: examples/mixed-atlas
- neighbors:
  - `contains` → `file:artifacts/release.zip`
  - `contains` → `file:assets/warehouse-floor.png`
  - `contains` → `file:data/metrics.csv`
  - `contains` → `file:data/metrics.npy`
  - `contains` → `file:notes.md`
  - `contains` → `file:README.md`
  - `contains` → `file:src/ingest.py`
  - `typed_as` → `domain:software`

### `file:artifacts/release.zip`

- kind: `archive` · family: `context` · label: artifacts/release.zip
- source=`fs`
- neighbors:
  - `contains` → `page:artifacts/release.zip#p1`

### `path:artifacts/release.zip`

- kind: `path` · family: `taxon` · label: artifacts/release.zip
- source=`fs`
- neighbors:
  - `contains` → `file:artifacts/release.zip`

### `file:assets/warehouse-floor.png`

- kind: `image` · family: `context` · label: assets/warehouse-floor.png
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- text: the warehouse packing station used as the ingest fixture
- neighbors:
  - `contains` → `page:assets/warehouse-floor.png#p1`
  - `depicts` → `page:assets/warehouse-floor.png#p1`
  - `captioned_by` → `page:assets/warehouse-floor.png#p1`
  - `depicts` → `visual:assets_warehouse-floor.png:world`
  - `visual_context` → `visual:assets_warehouse-floor.png:world`
  - `filmed_by` → `visual:assets_warehouse-floor.png:e:camera`

### `path:assets/warehouse-floor.png`

- kind: `path` · family: `taxon` · label: assets/warehouse-floor.png
- source=`fs`
- neighbors:
  - `contains` → `file:assets/warehouse-floor.png`

### `file:data/metrics.csv`

- kind: `text` · family: `context` · label: data/metrics.csv
- source=`fs`
- neighbors:
  - `contains` → `page:data/metrics.csv#L1-4`

### `path:data/metrics.csv`

- kind: `path` · family: `taxon` · label: data/metrics.csv
- source=`fs`
- neighbors:
  - `contains` → `file:data/metrics.csv`

### `file:data/metrics.npy`

- kind: `dataset` · family: `context` · label: data/metrics.npy
- source=`fs`
- neighbors:
  - `contains` → `page:data/metrics.npy#p1`

### `path:data/metrics.npy`

- kind: `path` · family: `taxon` · label: data/metrics.npy
- source=`fs`
- neighbors:
  - `contains` → `file:data/metrics.npy`

### `file:notes.md`

- kind: `text` · family: `context` · label: notes.md
- source=`fs`
- neighbors:
  - `contains` → `page:notes.md#L1-5`

### `path:notes.md`

- kind: `path` · family: `taxon` · label: notes.md
- source=`fs`
- neighbors:
  - `contains` → `file:notes.md`

### `file:README.md`

- kind: `text` · family: `context` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `page:README.md#L1-15`

### `path:README.md`

- kind: `path` · family: `taxon` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `file:README.md`

### `file:src/ingest.py`

- kind: `file` · family: `taxon` · label: src/ingest.py
- source=`fs`
- neighbors:
  - `contains` → `page:src/ingest.py#L1-8`
  - `contains` → `page:src/ingest.py#L9-13`
  - `contains` → `page:src/ingest.py#L14-21`
  - `defines` → `symbol:src/ingest.py:load_metrics`
  - `defines` → `symbol:src/ingest.py:main`

### `path:src/ingest.py`

- kind: `path` · family: `taxon` · label: src/ingest.py
- source=`fs`
- neighbors:
  - `contains` → `file:src/ingest.py`

### `page:artifacts/release.zip#p1`

- kind: `page` · family: `context` · label: shipped CLI archive
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:cli`
  - `retrieved` → `morpheme:label:archive`
  - `retrieved` → `morpheme:heading:shipped`
  - `retrieved` → `morpheme:heading:cli`
  - `retrieved` → `morpheme:heading:archive`
  - `retrieved` → `morpheme:filename:release`

### `page:assets/warehouse-floor.png#p1`

- kind: `page` · family: `context` · label: the warehouse packing station used as the ingest fixture
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:label:ingest`
  - `retrieved` → `morpheme:heading:ingest`
  - `retrieved` → `morpheme:label:used`
  - `retrieved` → `morpheme:label:fixture`
  - `retrieved` → `morpheme:caption:warehouse`
  - `retrieved` → `morpheme:caption:packing`
  - `retrieved` → `morpheme:caption:station`
  - `retrieved` → `morpheme:caption:used`
  - `retrieved` → `morpheme:caption:ingest`
  - `retrieved` → `morpheme:caption:fixture`
  - `retrieved` → `morpheme:heading:warehouse`
  - `retrieved` → `morpheme:heading:packing`
  - `retrieved` → `morpheme:heading:station`
  - `retrieved` → `morpheme:heading:used`
  - `retrieved` → `morpheme:heading:fixture`
  - `retrieved` → `morpheme:filename:warehouse`
  - `retrieved` → `morpheme:filename:floor`

### `page:data/metrics.csv#L1-4`

- kind: `page` · family: `context` · label: metrics.csv
- source=`pageindex`
- text: day,region,latency_ms,errors 2026-04-01,west,42,0 2026-04-02,east,55,1 2026-04-03,west,39,0
- neighbors:
  - `retrieved` → `morpheme:label:metrics`
  - `retrieved` → `morpheme:heading:metrics`
  - `retrieved` → `morpheme:filename:metrics`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:2026`
  - `retrieved` → `morpheme:heading:csv`
  - `retrieved` → `morpheme:label:west`
  - `retrieved` → `morpheme:label:day`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:latency`
  - `retrieved` → `morpheme:label:errors`
  - `retrieved` → `morpheme:label:east`

### `page:data/metrics.npy#p1`

- kind: `page` · family: `context` · label: numeric metrics snapshot
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:metrics`
  - `retrieved` → `morpheme:heading:metrics`
  - `retrieved` → `morpheme:filename:metrics`
  - `retrieved` → `morpheme:label:numeric`
  - `retrieved` → `morpheme:label:snapshot`
  - `retrieved` → `morpheme:heading:numeric`
  - `retrieved` → `morpheme:heading:snapshot`

### `page:notes.md#L1-5`

- kind: `page` · family: `context` · label: Operator notes
- source=`pageindex`
- text: # Operator notes  Ingest reads `data/metrics.csv`. The zip under `artifacts/` is the shipped CLI, not the dataset. The packing-station photograph is the fixture used in the warehouse example — do not treat the filename as a caption.
- neighbors:
  - `retrieved` → `morpheme:label:metrics`
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:label:ingest`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:cli`
  - `retrieved` → `morpheme:label:used`
  - `retrieved` → `morpheme:label:fixture`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:zip`
  - `retrieved` → `morpheme:label:operator`
  - `retrieved` → `morpheme:label:notes`
  - `retrieved` → `morpheme:heading:operator`
  - `retrieved` → `morpheme:heading:notes`
  - `retrieved` → `morpheme:filename:notes`
  - `retrieved` → `morpheme:label:artifacts`
  - `retrieved` → `morpheme:label:reads`
  - `retrieved` → `morpheme:label:dataset`
  - `retrieved` → `morpheme:label:photograph`
  - `retrieved` → `morpheme:label:example`
  - `retrieved` → `morpheme:label:treat`
  - `retrieved` → `morpheme:label:filename`
  - `retrieved` → `morpheme:label:caption`

### `page:README.md#L1-15`

- kind: `page` · family: `context` · label: Ingestion atlas
- source=`pageindex`
- text: # Ingestion atlas  A mixed tree: a small ingest script, a metrics CSV, a packing-station photo, and a release zip. Extractum's coverage section is the point — readable files and opaque ones are both counted.  ![the warehouse packing station used as the ingest fixture](assets/ware
- neighbors:
  - `retrieved` → `morpheme:label:metrics`
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:label:ingest`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:cli`
  - `retrieved` → `morpheme:label:used`
  - `retrieved` → `morpheme:label:fixture`
  - `retrieved` → `morpheme:label:archive`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:numeric`
  - `retrieved` → `morpheme:label:snapshot`
  - `retrieved` → `morpheme:label:atlas`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:zip`
  - `retrieved` → `morpheme:label:ingestion`
  - `retrieved` → `morpheme:heading:ingestion`
  - `retrieved` → `morpheme:heading:atlas`
  - `retrieved` → `morpheme:label:artifacts`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:mixed`
  - `retrieved` → `morpheme:label:release`
  - `retrieved` → `morpheme:label:extractum`
  - `retrieved` → `morpheme:label:tree`
  - `retrieved` → `morpheme:label:small`
  - `retrieved` → `morpheme:label:script`
  - `retrieved` → `morpheme:label:photo`
  - `retrieved` → `morpheme:label:coverage`
  - `retrieved` → `morpheme:label:section`
  - `retrieved` → `morpheme:label:point`

### `page:src/ingest.py#L1-8`

- kind: `page` · family: `context` · label: ingest.py
- source=`pageindex`
- text: """Load the metrics CSV. The npy snapshot is a cache, not a second source of truth."""  from __future__ import annotations  import csv from pathlib import Path
- neighbors:
  - `next_page` → `page:src/ingest.py#L9-13`
  - `retrieved` → `morpheme:filename:ingest`
  - `retrieved` → `morpheme:heading:ingest`

### `page:src/ingest.py#L9-13`

- kind: `page` · family: `context` · label: def load_metrics(path: Path) -> list[dict[str, str]]:
- source=`pageindex`
- text: def load_metrics(path: Path) -> list[dict[str, str]]:     with path.open(encoding="utf-8") as fh:         return list(csv.DictReader(fh))
- neighbors:
  - `next_page` → `page:src/ingest.py#L14-21`
  - `retrieved` → `morpheme:heading:metrics`
  - `retrieved` → `morpheme:filename:ingest`
  - `retrieved` → `morpheme:heading:path`
  - `retrieved` → `morpheme:heading:load`

### `page:src/ingest.py#L14-21`

- kind: `page` · family: `context` · label: def main() -> None:
- source=`pageindex`
- text: def main() -> None:     root = Path(__file__).resolve().parents[1]     rows = load_metrics(root / "data" / "metrics.csv")     print(f"{len(rows)} metric row(s)")   if __name__ == "__main__":     main()
- neighbors:
  - `retrieved` → `morpheme:filename:ingest`
  - `retrieved` → `morpheme:heading:main`

### `morpheme:label:metrics`

- kind: `morpheme` · family: `flow` · label: metrics
- source=`derived` stance=`ok`
- text: `metrics` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 4 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`
  - `same_morpheme` → `page:data/metrics.npy#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:metrics`

- kind: `morpheme` · family: `flow` · label: metrics
- source=`derived` stance=`ok`
- text: `metrics` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`
  - `same_morpheme` → `page:data/metrics.npy#p1`
  - `same_morpheme` → `page:src/ingest.py#L9-13`

### `morpheme:filename:ingest`

- kind: `morpheme` · family: `flow` · label: ingest
- source=`derived` stance=`ok`
- text: `ingest` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:src/ingest.py#L1-8`
  - `same_morpheme` → `page:src/ingest.py#L9-13`
  - `same_morpheme` → `page:src/ingest.py#L14-21`

### `morpheme:label:warehouse`

- kind: `morpheme` · family: `flow` · label: warehouse
- source=`derived` stance=`ok`
- text: `warehouse` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:packing`

- kind: `morpheme` · family: `flow` · label: packing
- source=`derived` stance=`ok`
- text: `packing` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:station`

- kind: `morpheme` · family: `flow` · label: station
- source=`derived` stance=`ok`
- text: `station` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:ingest`

- kind: `morpheme` · family: `flow` · label: ingest
- source=`derived` stance=`ok`
- text: `ingest` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:ingest`

- kind: `morpheme` · family: `flow` · label: ingest
- source=`derived` stance=`ok`
- text: `ingest` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:src/ingest.py#L1-8`

### `morpheme:heading:path`

- kind: `morpheme` · family: `flow` · label: path
- source=`derived` stance=`ok`
- text: `path` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/ingest.py#L9-13`

### `morpheme:label:shipped`

- kind: `morpheme` · family: `flow` · label: shipped
- source=`derived` stance=`ok`
- text: `shipped` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:cli`

- kind: `morpheme` · family: `flow` · label: cli
- source=`derived` stance=`ok`
- text: `cli` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:used`

- kind: `morpheme` · family: `flow` · label: used
- source=`derived` stance=`ok`
- text: `used` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:fixture`

- kind: `morpheme` · family: `flow` · label: fixture
- source=`derived` stance=`ok`
- text: `fixture` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:filename:metrics`

- kind: `morpheme` · family: `flow` · label: metrics
- source=`derived` stance=`ok`
- text: `metrics` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`
  - `same_morpheme` → `page:data/metrics.npy#p1`

### `morpheme:label:archive`

- kind: `morpheme` · family: `flow` · label: archive
- source=`derived` stance=`ok`
- text: `archive` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:numeric`

- kind: `morpheme` · family: `flow` · label: numeric
- source=`derived` stance=`ok`
- text: `numeric` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/metrics.npy#p1`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:snapshot`

- kind: `morpheme` · family: `flow` · label: snapshot
- source=`derived` stance=`ok`
- text: `snapshot` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/metrics.npy#p1`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:atlas`

- kind: `morpheme` · family: `flow` · label: atlas
- source=`derived` stance=`ok`
- text: `atlas` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:ident:load`

- kind: `morpheme` · family: `flow` · label: load
- source=`observed` stance=`ok`
- text: `load` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:metrics`

- kind: `morpheme` · family: `flow` · label: metrics
- source=`observed` stance=`ok`
- text: `metrics` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:main`

- kind: `morpheme` · family: `flow` · label: main
- source=`observed` stance=`ok`
- text: `main` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:caption:warehouse`

- kind: `morpheme` · family: `flow` · label: warehouse
- source=`attributed` stance=`ok`
- text: `warehouse` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:caption:packing`

- kind: `morpheme` · family: `flow` · label: packing
- source=`attributed` stance=`ok`
- text: `packing` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:caption:station`

- kind: `morpheme` · family: `flow` · label: station
- source=`attributed` stance=`ok`
- text: `station` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:caption:used`

- kind: `morpheme` · family: `flow` · label: used
- source=`attributed` stance=`ok`
- text: `used` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:caption:ingest`

- kind: `morpheme` · family: `flow` · label: ingest
- source=`attributed` stance=`ok`
- text: `ingest` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:caption:fixture`

- kind: `morpheme` · family: `flow` · label: fixture
- source=`attributed` stance=`ok`
- text: `fixture` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:label:2026`

- kind: `morpheme` · family: `flow` · label: 2026
- source=`derived` stance=`ok`
- text: `2026` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:data`

- kind: `morpheme` · family: `flow` · label: data
- source=`derived` stance=`ok`
- text: `data` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:zip`

- kind: `morpheme` · family: `flow` · label: zip
- source=`derived` stance=`ok`
- text: `zip` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:operator`

- kind: `morpheme` · family: `flow` · label: operator
- source=`derived` stance=`ok`
- text: `operator` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:notes`

- kind: `morpheme` · family: `flow` · label: notes
- source=`derived` stance=`ok`
- text: `notes` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:ingestion`

- kind: `morpheme` · family: `flow` · label: ingestion
- source=`derived` stance=`ok`
- text: `ingestion` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:shipped`

- kind: `morpheme` · family: `flow` · label: shipped
- source=`derived` stance=`ok`
- text: `shipped` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`

### `morpheme:heading:cli`

- kind: `morpheme` · family: `flow` · label: cli
- source=`derived` stance=`ok`
- text: `cli` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`

### `morpheme:heading:archive`

- kind: `morpheme` · family: `flow` · label: archive
- source=`derived` stance=`ok`
- text: `archive` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`

### `morpheme:heading:warehouse`

- kind: `morpheme` · family: `flow` · label: warehouse
- source=`derived` stance=`ok`
- text: `warehouse` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:heading:packing`

- kind: `morpheme` · family: `flow` · label: packing
- source=`derived` stance=`ok`
- text: `packing` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:heading:station`

- kind: `morpheme` · family: `flow` · label: station
- source=`derived` stance=`ok`
- text: `station` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:heading:used`

- kind: `morpheme` · family: `flow` · label: used
- source=`derived` stance=`ok`
- text: `used` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:heading:fixture`

- kind: `morpheme` · family: `flow` · label: fixture
- source=`derived` stance=`ok`
- text: `fixture` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:heading:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:heading:numeric`

- kind: `morpheme` · family: `flow` · label: numeric
- source=`derived` stance=`ok`
- text: `numeric` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.npy#p1`

### `morpheme:heading:snapshot`

- kind: `morpheme` · family: `flow` · label: snapshot
- source=`derived` stance=`ok`
- text: `snapshot` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.npy#p1`

### `morpheme:heading:operator`

- kind: `morpheme` · family: `flow` · label: operator
- source=`derived` stance=`ok`
- text: `operator` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:heading:notes`

- kind: `morpheme` · family: `flow` · label: notes
- source=`derived` stance=`ok`
- text: `notes` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:heading:ingestion`

- kind: `morpheme` · family: `flow` · label: ingestion
- source=`derived` stance=`ok`
- text: `ingestion` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:atlas`

- kind: `morpheme` · family: `flow` · label: atlas
- source=`derived` stance=`ok`
- text: `atlas` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:load`

- kind: `morpheme` · family: `flow` · label: load
- source=`derived` stance=`ok`
- text: `load` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/ingest.py#L9-13`

### `morpheme:heading:main`

- kind: `morpheme` · family: `flow` · label: main
- source=`derived` stance=`ok`
- text: `main` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/ingest.py#L14-21`

### `morpheme:filename:release`

- kind: `morpheme` · family: `flow` · label: release
- source=`derived` stance=`ok`
- text: `release` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:artifacts/release.zip#p1`

### `morpheme:filename:warehouse`

- kind: `morpheme` · family: `flow` · label: warehouse
- source=`derived` stance=`ok`
- text: `warehouse` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:filename:floor`

- kind: `morpheme` · family: `flow` · label: floor
- source=`derived` stance=`ok`
- text: `floor` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`

### `morpheme:label:west`

- kind: `morpheme` · family: `flow` · label: west
- source=`derived` stance=`ok`
- text: `west` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:filename:notes`

- kind: `morpheme` · family: `flow` · label: notes
- source=`derived` stance=`ok`
- text: `notes` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:artifacts`

- kind: `morpheme` · family: `flow` · label: artifacts
- source=`derived` stance=`ok`
- text: `artifacts` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:filename:readme`

- kind: `morpheme` · family: `flow` · label: readme
- source=`derived` stance=`ok`
- text: `readme` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:mixed`

- kind: `morpheme` · family: `flow` · label: mixed
- source=`derived` stance=`ok`
- text: `mixed` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:release`

- kind: `morpheme` · family: `flow` · label: release
- source=`derived` stance=`ok`
- text: `release` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:extractum`

- kind: `morpheme` · family: `flow` · label: extractum
- source=`derived` stance=`ok`
- text: `extractum` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:day`

- kind: `morpheme` · family: `flow` · label: day
- source=`derived` stance=`ok`
- text: `day` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:region`

- kind: `morpheme` · family: `flow` · label: region
- source=`derived` stance=`ok`
- text: `region` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:latency`

- kind: `morpheme` · family: `flow` · label: latency
- source=`derived` stance=`ok`
- text: `latency` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:errors`

- kind: `morpheme` · family: `flow` · label: errors
- source=`derived` stance=`ok`
- text: `errors` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:east`

- kind: `morpheme` · family: `flow` · label: east
- source=`derived` stance=`ok`
- text: `east` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/metrics.csv#L1-4`

### `morpheme:label:reads`

- kind: `morpheme` · family: `flow` · label: reads
- source=`derived` stance=`ok`
- text: `reads` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:dataset`

- kind: `morpheme` · family: `flow` · label: dataset
- source=`derived` stance=`ok`
- text: `dataset` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:photograph`

- kind: `morpheme` · family: `flow` · label: photograph
- source=`derived` stance=`ok`
- text: `photograph` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:example`

- kind: `morpheme` · family: `flow` · label: example
- source=`derived` stance=`ok`
- text: `example` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:treat`

- kind: `morpheme` · family: `flow` · label: treat
- source=`derived` stance=`ok`
- text: `treat` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:filename`

- kind: `morpheme` · family: `flow` · label: filename
- source=`derived` stance=`ok`
- text: `filename` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:caption`

- kind: `morpheme` · family: `flow` · label: caption
- source=`derived` stance=`ok`
- text: `caption` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-5`

### `morpheme:label:tree`

- kind: `morpheme` · family: `flow` · label: tree
- source=`derived` stance=`ok`
- text: `tree` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:small`

- kind: `morpheme` · family: `flow` · label: small
- source=`derived` stance=`ok`
- text: `small` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:script`

- kind: `morpheme` · family: `flow` · label: script
- source=`derived` stance=`ok`
- text: `script` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:photo`

- kind: `morpheme` · family: `flow` · label: photo
- source=`derived` stance=`ok`
- text: `photo` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:coverage`

- kind: `morpheme` · family: `flow` · label: coverage
- source=`derived` stance=`ok`
- text: `coverage` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:section`

- kind: `morpheme` · family: `flow` · label: section
- source=`derived` stance=`ok`
- text: `section` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:point`

- kind: `morpheme` · family: `flow` · label: point
- source=`derived` stance=`ok`
- text: `point` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:visual.modality:photo`

- kind: `morpheme` · family: `flow` · label: photo
- source=`observed` stance=`ok`
- text: `photo` (visual.modality): observed (degree 0) — read the asset's own frames from the file's bytes; a single source, so nothing corroborates it.
- neighbors: _(none)_

### `morpheme:visual.camera:camera_rest`

- kind: `morpheme` · family: `flow` · label: camera_rest
- source=`derived` stance=`ok`
- text: `camera_rest` (visual.camera): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.camera:camera`

- kind: `morpheme` · family: `flow` · label: camera
- source=`derived` stance=`ok`
- text: `camera` (visual.camera): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.camera:rest`

- kind: `morpheme` · family: `flow` · label: rest
- source=`derived` stance=`ok`
- text: `rest` (visual.camera): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.shot:continuous`

- kind: `morpheme` · family: `flow` · label: continuous
- source=`derived` stance=`ok`
- text: `continuous` (visual.shot): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:top_left`

- kind: `morpheme` · family: `flow` · label: top_left
- source=`derived` stance=`ok`
- text: `top_left` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:top`

- kind: `morpheme` · family: `flow` · label: top
- source=`derived` stance=`ok`
- text: `top` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:top_right`

- kind: `morpheme` · family: `flow` · label: top_right
- source=`derived` stance=`ok`
- text: `top_right` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:left`

- kind: `morpheme` · family: `flow` · label: left
- source=`derived` stance=`ok`
- text: `left` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:center`

- kind: `morpheme` · family: `flow` · label: center
- source=`derived` stance=`ok`
- text: `center` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:right`

- kind: `morpheme` · family: `flow` · label: right
- source=`derived` stance=`ok`
- text: `right` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:bottom_left`

- kind: `morpheme` · family: `flow` · label: bottom_left
- source=`derived` stance=`ok`
- text: `bottom_left` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:bottom`

- kind: `morpheme` · family: `flow` · label: bottom
- source=`derived` stance=`ok`
- text: `bottom` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.region:bottom_right`

- kind: `morpheme` · family: `flow` · label: bottom_right
- source=`derived` stance=`ok`
- text: `bottom_right` (visual.region): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.vector:camera_rest`

- kind: `morpheme` · family: `flow` · label: camera_rest
- source=`derived` stance=`ok`
- text: `camera_rest` (visual.vector): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `domain:software`

- kind: `domain` · family: `taxon` · label: software
- source=`domain` stance=`ok` confidence=0.7
- neighbors:
  - `typed_as` → `type:software`

### `type:software`

- kind: `type` · family: `taxon` · label: software
- source=`domain` stance=`ok`
- neighbors: _(none)_

### `symbol:src/ingest.py:load_metrics`

- kind: `symbol` · family: `taxon` · label: load_metrics
- source=`symbol.definition` stance=`ok`
- text: fn src/ingest.py:9
- neighbors: _(none)_

### `symbol:src/ingest.py:main`

- kind: `symbol` · family: `taxon` · label: main
- source=`symbol.definition` stance=`ok`
- text: fn src/ingest.py:14
- neighbors:
  - `calls` → `symbol:src/ingest.py:load_metrics`

### `authority:extractum-visual`

- kind: `authority` · family: `knowledge` · label: extractum-visual
- source=`extractum`
- neighbors: _(none)_

### `policy:visual-insufficient-if-unobserved`

- kind: `policy` · family: `knowledge` · label: visual-insufficient-if-unobserved
- source=`extractum`
- text: Do not invent identity, pose, objects, or causes the pixels did not show.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-tracks-are-not-identities`

- kind: `policy` · family: `knowledge` · label: visual-tracks-are-not-identities
- source=`extractum`
- text: Flow clusters are objects, not named characters. Identity stays insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-no-new-objects`

- kind: `policy` · family: `knowledge` · label: visual-no-new-objects
- source=`extractum`
- text: Do not add subjects or props absent from the net.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-no-teleport`

- kind: `policy` · family: `knowledge` · label: visual-no-teleport
- source=`extractum`
- text: An object's path must stay continuous inside a shot. No jump cuts.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-inertia`

- kind: `policy` · family: `knowledge` · label: visual-inertia
- source=`extractum`
- text: Velocity changes need an observed cause.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-object-permanence`

- kind: `policy` · family: `knowledge` · label: visual-object-permanence
- source=`extractum`
- text: A lost track dead-reckons; it does not spawn a new object.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `policy:visual-gravity-prior`

- kind: `policy` · family: `knowledge` · label: visual-gravity-prior
- source=`extractum`
- text: Gravity direction is a prior; its magnitude is insufficient without scale.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`
  - `governs` → `visual:assets_warehouse-floor.png:physics:gravity`

### `policy:visual-scale-insufficient`

- kind: `policy` · family: `knowledge` · label: visual-scale-insufficient
- source=`extractum`
- text: Units are image-normalized. Real-world distance and speed are insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`
  - `governs` → `visual:assets_warehouse-floor.png:world:space`

### `policy:visual-falsifier-required`

- kind: `policy` · family: `knowledge` · label: visual-falsifier-required
- source=`extractum`
- text: Claims need evidence ids; else falsifier: not observed / insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `visual:assets_warehouse-floor.png:world`

- kind: `world` · family: `taxon` · label: photo:assets/warehouse-floor.png
- source=`pixels` stance=`ok`
- neighbors:
  - `contains` → `visual:assets_warehouse-floor.png:world:space`
  - `contains` → `visual:assets_warehouse-floor.png:world:lighting`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:0-0`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:0-1`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:0-2`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:1-0`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:1-1`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:1-2`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:2-0`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:2-1`
  - `surrounds` → `visual:assets_warehouse-floor.png:region:2-2`
  - `contains` → `visual:assets_warehouse-floor.png:shot:0`
  - `contains` → `visual:assets_warehouse-floor.png:window:0-0`
  - `surrounds` → `visual:assets_warehouse-floor.png:structure:0`
  - `surrounds` → `visual:assets_warehouse-floor.png:structure:1`
  - `surrounds` → `visual:assets_warehouse-floor.png:structure:2`
  - `evidenced_by` → `file:assets/warehouse-floor.png`

### `visual:assets_warehouse-floor.png:world:space`

- kind: `space` · family: `context` · label: space
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:world:lighting`

- kind: `lighting` · family: `context` · label: lighting
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:physics:gravity`

- kind: `physics` · family: `knowledge` · label: gravity
- source=`prior` stance=`prior`
- neighbors:
  - `constrains` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:physics:ground`

- kind: `support` · family: `taxon` · label: ground-plane
- source=`prior` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:0-0`

- kind: `space` · family: `context` · label: top-left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:0-1`

- kind: `space` · family: `context` · label: top
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:0-2`

- kind: `space` · family: `context` · label: top-right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:1-0`

- kind: `space` · family: `context` · label: left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:1-1`

- kind: `space` · family: `context` · label: center
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:1-2`

- kind: `space` · family: `context` · label: right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:region:2-0`

- kind: `space` · family: `context` · label: bottom-left
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:region:2-1`

- kind: `space` · family: `context` · label: bottom
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:region:2-2`

- kind: `space` · family: `context` · label: bottom-right
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:salient:0`

- kind: `feature` · family: `flow` · label: salient:0
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:1`

- kind: `feature` · family: `flow` · label: salient:1
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:2`

- kind: `feature` · family: `flow` · label: salient:2
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:3`

- kind: `feature` · family: `flow` · label: salient:3
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:4`

- kind: `feature` · family: `flow` · label: salient:4
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:5`

- kind: `feature` · family: `flow` · label: salient:5
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:6`

- kind: `feature` · family: `flow` · label: salient:6
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:7`

- kind: `feature` · family: `flow` · label: salient:7
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:8`

- kind: `feature` · family: `flow` · label: salient:8
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:9`

- kind: `feature` · family: `flow` · label: salient:9
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:10`

- kind: `feature` · family: `flow` · label: salient:10
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:salient:11`

- kind: `feature` · family: `flow` · label: salient:11
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_warehouse-floor.png:world`

### `visual:assets_warehouse-floor.png:e:camera`

- kind: `camera` · family: `taxon` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `observes` → `visual:assets_warehouse-floor.png:world`
  - `has_vector` → `visual:assets_warehouse-floor.png:v:camera`
  - `predicts` → `visual:assets_warehouse-floor.png:prediction:camera`

### `visual:assets_warehouse-floor.png:v:camera`

- kind: `vector` · family: `flow` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `has_velocity` → `visual:assets_warehouse-floor.png:velocity:camera`

### `visual:assets_warehouse-floor.png:velocity:camera`

- kind: `velocity` · family: `flow` · label: camera-velocity
- source=`flow`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:prediction:camera`

- kind: `prediction` · family: `flow` · label: rest
- source=`predict` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:shot:0`

- kind: `shot` · family: `taxon` · label: shot 0
- source=`hist` stance=`ok`
- neighbors: _(none)_

### `visual:assets_warehouse-floor.png:window:0-0`

- kind: `window` · family: `context` · label: window:0-0
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_warehouse-floor.png:shot:0`

### `visual:assets_warehouse-floor.png:structure:0`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:structure:1`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_warehouse-floor.png:physics:ground`

### `visual:assets_warehouse-floor.png:structure:2`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_warehouse-floor.png:physics:ground`

# Extractum context graph — sales-dataset

**Domain:** `mixed/data/software`  stance=`ok`
**Net:** 173 nodes · 421 edges · backend `extractum`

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

- families: `knowledge`=17, `taxon`=17, `context`=29, `flow`=110
- kinds: `authority`=2, `policy`=14, `path`=8, `image`=1, `text`=4, `dataset`=1, `notebook`=1, `page`=10, `morpheme`=95, `domain`=1, `type`=1, `world`=1, `space`=10, `lighting`=1, `physics`=1, `support`=1, `feature`=12, `camera`=1, `vector`=1, `velocity`=1, `prediction`=1, `shot`=1, `window`=1, `structure`=3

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

- kind: `path` · family: `taxon` · label: sales-dataset
- source=`extractum`
- text: examples/sales-dataset
- neighbors:
  - `contains` → `file:assets/warehouse-floor.png`
  - `contains` → `file:data/orders.csv`
  - `contains` → `file:data/orders.parquet`
  - `contains` → `file:data/returns.csv`
  - `contains` → `file:notebooks/explore.ipynb`
  - `contains` → `file:README.md`
  - `contains` → `file:schema.md`
  - `typed_as` → `domain:mixed/data/software`

### `file:assets/warehouse-floor.png`

- kind: `image` · family: `context` · label: assets/warehouse-floor.png
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- text: warehouse packing station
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

### `file:data/orders.csv`

- kind: `text` · family: `context` · label: data/orders.csv
- source=`fs`
- neighbors:
  - `contains` → `page:data/orders.csv#L1-13`

### `path:data/orders.csv`

- kind: `path` · family: `taxon` · label: data/orders.csv
- source=`fs`
- neighbors:
  - `contains` → `file:data/orders.csv`

### `file:data/orders.parquet`

- kind: `dataset` · family: `context` · label: data/orders.parquet
- source=`fs`
- neighbors:
  - `contains` → `page:data/orders.parquet#p1`

### `path:data/orders.parquet`

- kind: `path` · family: `taxon` · label: data/orders.parquet
- source=`fs`
- neighbors:
  - `contains` → `file:data/orders.parquet`

### `file:data/returns.csv`

- kind: `text` · family: `context` · label: data/returns.csv
- source=`fs`
- neighbors:
  - `contains` → `page:data/returns.csv#L1-3`

### `path:data/returns.csv`

- kind: `path` · family: `taxon` · label: data/returns.csv
- source=`fs`
- neighbors:
  - `contains` → `file:data/returns.csv`

### `file:notebooks/explore.ipynb`

- kind: `notebook` · family: `context` · label: notebooks/explore.ipynb
- source=`fs`
- neighbors:
  - `contains` → `page:notebooks/explore.ipynb#L1-16`

### `path:notebooks/explore.ipynb`

- kind: `path` · family: `taxon` · label: notebooks/explore.ipynb
- source=`fs`
- neighbors:
  - `contains` → `file:notebooks/explore.ipynb`

### `file:README.md`

- kind: `text` · family: `context` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `page:README.md#L1-15`
  - `contains` → `page:README.md#L16-25`

### `path:README.md`

- kind: `path` · family: `taxon` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `file:README.md`

### `file:schema.md`

- kind: `text` · family: `context` · label: schema.md
- source=`fs`
- neighbors:
  - `contains` → `page:schema.md#L1-2`
  - `contains` → `page:schema.md#L3-13`
  - `contains` → `page:schema.md#L14-20`

### `path:schema.md`

- kind: `path` · family: `taxon` · label: schema.md
- source=`fs`
- neighbors:
  - `contains` → `file:schema.md`

### `page:assets/warehouse-floor.png#p1`

- kind: `page` · family: `context` · label: warehouse packing station
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:caption:warehouse`
  - `retrieved` → `morpheme:caption:packing`
  - `retrieved` → `morpheme:caption:station`
  - `retrieved` → `morpheme:heading:warehouse`
  - `retrieved` → `morpheme:heading:packing`
  - `retrieved` → `morpheme:heading:station`
  - `retrieved` → `morpheme:filename:warehouse`
  - `retrieved` → `morpheme:filename:floor`

### `page:data/orders.csv#L1-13`

- kind: `page` · family: `context` · label: orders.csv
- source=`pageindex`
- text: order_id,sku,qty,region,shipped_at,status 1001,WID-10,4,west,2026-01-08,shipped 1002,WID-10,2,east,2026-01-09,shipped 1003,WID-22,1,west,2026-01-11,shipped 1004,WID-10,8,south,2026-01-14,shipped 1005,WID-40,3,east,2026-02-02,shipped 1006,WID-22,5,north,2026-02-06,shipped 1007,WID
- neighbors:
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:wid`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:heading:orders`
  - `retrieved` → `morpheme:label:qty`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:west`
  - `retrieved` → `morpheme:heading:csv`
  - `retrieved` → `morpheme:label:sku`
  - `retrieved` → `morpheme:label:south`
  - `retrieved` → `morpheme:filename:orders`
  - `retrieved` → `morpheme:label:order`
  - `retrieved` → `morpheme:label:east`
  - `retrieved` → `morpheme:label:north`
  - `retrieved` → `morpheme:label:returned`
  - `retrieved` → `morpheme:label:status`
  - `retrieved` → `morpheme:label:held`

### `page:data/orders.parquet#p1`

- kind: `page` · family: `context` · label: columnar orders snapshot
- source=`reference:README.md#L1-15` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:heading:orders`
  - `retrieved` → `morpheme:label:columnar`
  - `retrieved` → `morpheme:label:snapshot`
  - `retrieved` → `morpheme:filename:orders`
  - `retrieved` → `morpheme:heading:columnar`
  - `retrieved` → `morpheme:heading:snapshot`

### `page:data/returns.csv#L1-3`

- kind: `page` · family: `context` · label: returns.csv
- source=`pageindex`
- text: return_id,order_id,sku,qty,region,reason R-11,1011,WID-40,2,west,damaged_carton R-08,1008,WID-40,1,south,wrong_sku
- neighbors:
  - `retrieved` → `morpheme:label:wid`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:qty`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:west`
  - `retrieved` → `morpheme:label:returns`
  - `retrieved` → `morpheme:heading:csv`
  - `retrieved` → `morpheme:heading:returns`
  - `retrieved` → `morpheme:label:sku`
  - `retrieved` → `morpheme:label:south`
  - `retrieved` → `morpheme:label:order`
  - `retrieved` → `morpheme:label:carton`
  - `retrieved` → `morpheme:filename:returns`
  - `retrieved` → `morpheme:label:reason`
  - `retrieved` → `morpheme:label:damaged`
  - `retrieved` → `morpheme:label:wrong`

### `page:notebooks/explore.ipynb#L1-16`

- kind: `page` · family: `context` · label: explore.ipynb
- source=`pageindex`
- text: # Explore orders  Quarterly units by region. Read the CSV; do not guess the parquet cells.  ``` import csv from collections import Counter from pathlib import Path  path = Path(__file__).resolve().parents[1] / "data" / "orders.csv" if "__file__" in dir() else Path("../data/orders
- neighbors:
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:qty`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:path`
  - `retrieved` → `morpheme:label:parquet`
  - `retrieved` → `morpheme:label:units`
  - `retrieved` → `morpheme:label:explore`
  - `retrieved` → `morpheme:label:read`
  - `retrieved` → `morpheme:label:````
  - `retrieved` → `morpheme:label:row`
  - `retrieved` → `morpheme:label:ipynb`
  - `retrieved` → `morpheme:heading:explore`
  - `retrieved` → `morpheme:heading:ipynb`
  - `retrieved` → `morpheme:filename:explore`
  - `retrieved` → `morpheme:label:quarterly`
  - `retrieved` → `morpheme:label:cells`
  - `retrieved` → `morpheme:label:counter`
  - `retrieved` → `morpheme:label:file`
  - `retrieved` → `morpheme:label:guess`
  - `retrieved` → `morpheme:label:collections`
  - `retrieved` → `morpheme:label:pathlib`
  - `retrieved` → `morpheme:label:resolve`

### `page:README.md#L1-15`

- kind: `page` · family: `context` · label: Regional orders dataset
- source=`pageindex`
- text: # Regional orders dataset  Quarterly units shipped by region. The canonical table is `data/orders.csv`. The [columnar orders snapshot](data/orders.parquet) is the same rows in parquet — Extractum will type it and measure it, not invent its cells.  ![warehouse packing station](ass
- neighbors:
  - `next_page` → `page:README.md#L16-25`
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:heading:orders`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:parquet`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:label:columnar`
  - `retrieved` → `morpheme:label:snapshot`
  - `retrieved` → `morpheme:label:units`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:dataset`
  - `retrieved` → `morpheme:label:````
  - `retrieved` → `morpheme:label:regional`
  - `retrieved` → `morpheme:heading:regional`
  - `retrieved` → `morpheme:heading:dataset`
  - `retrieved` → `morpheme:label:quarterly`
  - `retrieved` → `morpheme:label:cells`
  - `retrieved` → `morpheme:label:rows`
  - `retrieved` → `morpheme:label:extractum`
  - `retrieved` → `morpheme:label:assets`
  - `retrieved` → `morpheme:label:floor`
  - `retrieved` → `morpheme:label:png`
  - `retrieved` → `morpheme:label:text`

### `page:README.md#L16-25`

- kind: `page` · family: `context` · label: Files
- source=`pageindex`
- text: ## Files  | Path | What it is | | --- | --- | | `data/orders.csv` | shipped orders (read) | | `data/returns.csv` | returned units (read) | | `data/orders.parquet` | columnar snapshot (typed, not parsed) | | `notebooks/explore.ipynb` | group-by sketch | | `schema.md` | column dict
- neighbors:
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:path`
  - `retrieved` → `morpheme:label:warehouse`
  - `retrieved` → `morpheme:label:column`
  - `retrieved` → `morpheme:label:returns`
  - `retrieved` → `morpheme:label:parquet`
  - `retrieved` → `morpheme:label:packing`
  - `retrieved` → `morpheme:label:station`
  - `retrieved` → `morpheme:label:columnar`
  - `retrieved` → `morpheme:label:snapshot`
  - `retrieved` → `morpheme:label:units`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:explore`
  - `retrieved` → `morpheme:label:dictionary`
  - `retrieved` → `morpheme:label:returned`
  - `retrieved` → `morpheme:label:read`
  - `retrieved` → `morpheme:label:ipynb`
  - `retrieved` → `morpheme:label:files`
  - `retrieved` → `morpheme:heading:files`
  - `retrieved` → `morpheme:label:assets`
  - `retrieved` → `morpheme:label:floor`
  - `retrieved` → `morpheme:label:png`

### `page:schema.md#L1-2`

- kind: `page` · family: `context` · label: Column dictionary
- source=`pageindex`
- text: # Column dictionary
- neighbors:
  - `next_page` → `page:schema.md#L3-13`
  - `retrieved` → `morpheme:filename:schema`
  - `retrieved` → `morpheme:label:column`
  - `retrieved` → `morpheme:label:dictionary`
  - `retrieved` → `morpheme:heading:column`
  - `retrieved` → `morpheme:heading:dictionary`

### `page:schema.md#L3-13`

- kind: `page` · family: `context` · label: orders
- source=`pageindex`
- text: ## orders  | column | meaning | | --- | --- | | `order_id` | shipment identifier | | `sku` | stock keeping unit | | `qty` | units in the carton | | `region` | west / east / south / north | | `shipped_at` | calendar day the carton left | | `status` | shipped, held, or returned |
- neighbors:
  - `next_page` → `page:schema.md#L14-20`
  - `retrieved` → `morpheme:label:orders`
  - `retrieved` → `morpheme:label:shipped`
  - `retrieved` → `morpheme:heading:orders`
  - `retrieved` → `morpheme:label:qty`
  - `retrieved` → `morpheme:label:region`
  - `retrieved` → `morpheme:label:west`
  - `retrieved` → `morpheme:filename:schema`
  - `retrieved` → `morpheme:label:column`
  - `retrieved` → `morpheme:label:sku`
  - `retrieved` → `morpheme:label:south`
  - `retrieved` → `morpheme:label:order`
  - `retrieved` → `morpheme:label:east`
  - `retrieved` → `morpheme:label:carton`
  - `retrieved` → `morpheme:label:units`
  - `retrieved` → `morpheme:label:north`
  - `retrieved` → `morpheme:label:returned`
  - `retrieved` → `morpheme:label:status`
  - `retrieved` → `morpheme:label:held`
  - `retrieved` → `morpheme:label:meaning`
  - `retrieved` → `morpheme:label:shipment`

### `page:schema.md#L14-20`

- kind: `page` · family: `context` · label: returns
- source=`pageindex`
- text: ## returns  | column | meaning | | --- | --- | | `return_id` | return ticket | | `order_id` | originating shipment | | `reason` | damaged_carton or wrong_sku |
- neighbors:
  - `retrieved` → `morpheme:filename:schema`
  - `retrieved` → `morpheme:label:column`
  - `retrieved` → `morpheme:label:returns`
  - `retrieved` → `morpheme:heading:returns`
  - `retrieved` → `morpheme:label:sku`
  - `retrieved` → `morpheme:label:order`
  - `retrieved` → `morpheme:label:carton`
  - `retrieved` → `morpheme:label:reason`
  - `retrieved` → `morpheme:label:damaged`
  - `retrieved` → `morpheme:label:wrong`
  - `retrieved` → `morpheme:label:meaning`
  - `retrieved` → `morpheme:label:shipment`

### `morpheme:label:orders`

- kind: `morpheme` · family: `flow` · label: orders
- source=`derived` stance=`ok`
- text: `orders` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 5 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/orders.parquet#p1`
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:shipped`

- kind: `morpheme` · family: `flow` · label: shipped
- source=`derived` stance=`ok`
- text: `shipped` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:wid`

- kind: `morpheme` · family: `flow` · label: wid
- source=`derived` stance=`ok`
- text: `wid` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`

### `morpheme:label:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 4 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:heading:orders`

- kind: `morpheme` · family: `flow` · label: orders
- source=`derived` stance=`ok`
- text: `orders` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 4 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/orders.parquet#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:data`

- kind: `morpheme` · family: `flow` · label: data
- source=`derived` stance=`ok`
- text: `data` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:qty`

- kind: `morpheme` · family: `flow` · label: qty
- source=`derived` stance=`ok`
- text: `qty` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 4 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:region`

- kind: `morpheme` · family: `flow` · label: region
- source=`derived` stance=`ok`
- text: `region` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 5 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:west`

- kind: `morpheme` · family: `flow` · label: west
- source=`derived` stance=`ok`
- text: `west` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:path`

- kind: `morpheme` · family: `flow` · label: path
- source=`derived` stance=`ok`
- text: `path` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:filename:schema`

- kind: `morpheme` · family: `flow` · label: schema
- source=`derived` stance=`ok`
- text: `schema` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:schema.md#L1-2`
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:warehouse`

- kind: `morpheme` · family: `flow` · label: warehouse
- source=`derived` stance=`ok`
- text: `warehouse` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:column`

- kind: `morpheme` · family: `flow` · label: column
- source=`derived` stance=`ok`
- text: `column` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L1-2`
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:returns`

- kind: `morpheme` · family: `flow` · label: returns
- source=`derived` stance=`ok`
- text: `returns` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:heading:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`

### `morpheme:heading:returns`

- kind: `morpheme` · family: `flow` · label: returns
- source=`derived` stance=`ok`
- text: `returns` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:sku`

- kind: `morpheme` · family: `flow` · label: sku
- source=`derived` stance=`ok`
- text: `sku` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:south`

- kind: `morpheme` · family: `flow` · label: south
- source=`derived` stance=`ok`
- text: `south` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:parquet`

- kind: `morpheme` · family: `flow` · label: parquet
- source=`derived` stance=`ok`
- text: `parquet` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:packing`

- kind: `morpheme` · family: `flow` · label: packing
- source=`derived` stance=`ok`
- text: `packing` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:station`

- kind: `morpheme` · family: `flow` · label: station
- source=`derived` stance=`ok`
- text: `station` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/warehouse-floor.png#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:columnar`

- kind: `morpheme` · family: `flow` · label: columnar
- source=`derived` stance=`ok`
- text: `columnar` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/orders.parquet#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:snapshot`

- kind: `morpheme` · family: `flow` · label: snapshot
- source=`derived` stance=`ok`
- text: `snapshot` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/orders.parquet#p1`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:filename:orders`

- kind: `morpheme` · family: `flow` · label: orders
- source=`derived` stance=`ok`
- text: `orders` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/orders.parquet#p1`

### `morpheme:label:order`

- kind: `morpheme` · family: `flow` · label: order
- source=`derived` stance=`ok`
- text: `order` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:east`

- kind: `morpheme` · family: `flow` · label: east
- source=`derived` stance=`ok`
- text: `east` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:carton`

- kind: `morpheme` · family: `flow` · label: carton
- source=`derived` stance=`ok`
- text: `carton` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:units`

- kind: `morpheme` · family: `flow` · label: units
- source=`derived` stance=`ok`
- text: `units` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:filename:readme`

- kind: `morpheme` · family: `flow` · label: readme
- source=`derived` stance=`ok`
- text: `readme` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:explore`

- kind: `morpheme` · family: `flow` · label: explore
- source=`derived` stance=`ok`
- text: `explore` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:dataset`

- kind: `morpheme` · family: `flow` · label: dataset
- source=`derived` stance=`ok`
- text: `dataset` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:dictionary`

- kind: `morpheme` · family: `flow` · label: dictionary
- source=`derived` stance=`ok`
- text: `dictionary` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L1-2`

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

### `morpheme:label:north`

- kind: `morpheme` · family: `flow` · label: north
- source=`derived` stance=`ok`
- text: `north` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:returned`

- kind: `morpheme` · family: `flow` · label: returned
- source=`derived` stance=`ok`
- text: `returned` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:README.md#L16-25`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:read`

- kind: `morpheme` · family: `flow` · label: read
- source=`derived` stance=`ok`
- text: `read` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:````

- kind: `morpheme` · family: `flow` · label: ```
- source=`derived` stance=`ok`
- text: ````` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:row`

- kind: `morpheme` · family: `flow` · label: row
- source=`derived` stance=`ok`
- text: `row` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:ipynb`

- kind: `morpheme` · family: `flow` · label: ipynb
- source=`derived` stance=`ok`
- text: `ipynb` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:regional`

- kind: `morpheme` · family: `flow` · label: regional
- source=`derived` stance=`ok`
- text: `regional` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:files`

- kind: `morpheme` · family: `flow` · label: files
- source=`derived` stance=`ok`
- text: `files` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L16-25`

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

### `morpheme:heading:columnar`

- kind: `morpheme` · family: `flow` · label: columnar
- source=`derived` stance=`ok`
- text: `columnar` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/orders.parquet#p1`

### `morpheme:heading:snapshot`

- kind: `morpheme` · family: `flow` · label: snapshot
- source=`derived` stance=`ok`
- text: `snapshot` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/orders.parquet#p1`

### `morpheme:heading:explore`

- kind: `morpheme` · family: `flow` · label: explore
- source=`derived` stance=`ok`
- text: `explore` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:heading:ipynb`

- kind: `morpheme` · family: `flow` · label: ipynb
- source=`derived` stance=`ok`
- text: `ipynb` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:heading:regional`

- kind: `morpheme` · family: `flow` · label: regional
- source=`derived` stance=`ok`
- text: `regional` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:dataset`

- kind: `morpheme` · family: `flow` · label: dataset
- source=`derived` stance=`ok`
- text: `dataset` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:heading:files`

- kind: `morpheme` · family: `flow` · label: files
- source=`derived` stance=`ok`
- text: `files` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:heading:column`

- kind: `morpheme` · family: `flow` · label: column
- source=`derived` stance=`ok`
- text: `column` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:schema.md#L1-2`

### `morpheme:heading:dictionary`

- kind: `morpheme` · family: `flow` · label: dictionary
- source=`derived` stance=`ok`
- text: `dictionary` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:schema.md#L1-2`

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

### `morpheme:label:status`

- kind: `morpheme` · family: `flow` · label: status
- source=`derived` stance=`ok`
- text: `status` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:label:held`

- kind: `morpheme` · family: `flow` · label: held
- source=`derived` stance=`ok`
- text: `held` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/orders.csv#L1-13`
  - `same_morpheme` → `page:schema.md#L3-13`

### `morpheme:filename:returns`

- kind: `morpheme` · family: `flow` · label: returns
- source=`derived` stance=`ok`
- text: `returns` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`

### `morpheme:label:reason`

- kind: `morpheme` · family: `flow` · label: reason
- source=`derived` stance=`ok`
- text: `reason` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:damaged`

- kind: `morpheme` · family: `flow` · label: damaged
- source=`derived` stance=`ok`
- text: `damaged` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:wrong`

- kind: `morpheme` · family: `flow` · label: wrong
- source=`derived` stance=`ok`
- text: `wrong` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/returns.csv#L1-3`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:filename:explore`

- kind: `morpheme` · family: `flow` · label: explore
- source=`derived` stance=`ok`
- text: `explore` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:quarterly`

- kind: `morpheme` · family: `flow` · label: quarterly
- source=`derived` stance=`ok`
- text: `quarterly` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:cells`

- kind: `morpheme` · family: `flow` · label: cells
- source=`derived` stance=`ok`
- text: `cells` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:counter`

- kind: `morpheme` · family: `flow` · label: counter
- source=`derived` stance=`ok`
- text: `counter` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:file`

- kind: `morpheme` · family: `flow` · label: file
- source=`derived` stance=`ok`
- text: `file` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:rows`

- kind: `morpheme` · family: `flow` · label: rows
- source=`derived` stance=`ok`
- text: `rows` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:extractum`

- kind: `morpheme` · family: `flow` · label: extractum
- source=`derived` stance=`ok`
- text: `extractum` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:assets`

- kind: `morpheme` · family: `flow` · label: assets
- source=`derived` stance=`ok`
- text: `assets` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:floor`

- kind: `morpheme` · family: `flow` · label: floor
- source=`derived` stance=`ok`
- text: `floor` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:png`

- kind: `morpheme` · family: `flow` · label: png
- source=`derived` stance=`ok`
- text: `png` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`
  - `same_morpheme` → `page:README.md#L16-25`

### `morpheme:label:text`

- kind: `morpheme` · family: `flow` · label: text
- source=`derived` stance=`ok`
- text: `text` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-15`

### `morpheme:label:meaning`

- kind: `morpheme` · family: `flow` · label: meaning
- source=`derived` stance=`ok`
- text: `meaning` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:shipment`

- kind: `morpheme` · family: `flow` · label: shipment
- source=`derived` stance=`ok`
- text: `shipment` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:schema.md#L3-13`
  - `same_morpheme` → `page:schema.md#L14-20`

### `morpheme:label:guess`

- kind: `morpheme` · family: `flow` · label: guess
- source=`derived` stance=`ok`
- text: `guess` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:collections`

- kind: `morpheme` · family: `flow` · label: collections
- source=`derived` stance=`ok`
- text: `collections` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:pathlib`

- kind: `morpheme` · family: `flow` · label: pathlib
- source=`derived` stance=`ok`
- text: `pathlib` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

### `morpheme:label:resolve`

- kind: `morpheme` · family: `flow` · label: resolve
- source=`derived` stance=`ok`
- text: `resolve` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notebooks/explore.ipynb#L1-16`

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

### `domain:mixed/data/software`

- kind: `domain` · family: `taxon` · label: mixed/data/software
- source=`domain` stance=`ok` confidence=0.7
- neighbors:
  - `typed_as` → `type:mixed:data:software`

### `type:mixed:data:software`

- kind: `type` · family: `taxon` · label: mixed/data/software
- source=`domain` stance=`ok`
- neighbors: _(none)_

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

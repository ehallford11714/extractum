# Extractum context graph — lab-bench

**Domain:** `research/biology`  stance=`ok`
**Net:** 296 nodes · 532 edges · backend `extractum`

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

- families: `knowledge`=19, `taxon`=42, `context`=55, `flow`=180
- kinds: `authority`=2, `policy`=14, `path`=7, `text`=3, `image`=2, `video`=1, `page`=6, `morpheme`=109, `domain`=1, `type`=1, `world`=3, `space`=30, `lighting`=3, `physics`=3, `support`=3, `feature`=36, `camera`=3, `vector`=7, `velocity`=7, `prediction`=9, `shot`=3, `window`=5, `structure`=17, `object`=4, `permanence`=4, `contact`=1, `interaction`=12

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

- kind: `path` · family: `taxon` · label: lab-bench
- source=`extractum`
- text: examples/lab-bench
- neighbors:
  - `contains` → `file:assets/drop-still.caption`
  - `contains` → `file:assets/drop-still.png`
  - `contains` → `file:assets/drop.mp4`
  - `contains` → `file:assets/lab-bench.caption`
  - `contains` → `file:assets/lab-bench.png`
  - `contains` → `file:README.md`
  - `typed_as` → `domain:research/biology`

### `file:assets/drop-still.caption`

- kind: `text` · family: `context` · label: assets/drop-still.caption
- source=`fs`
- neighbors:
  - `contains` → `page:assets/drop-still.caption#L1-1`

### `path:assets/drop-still.caption`

- kind: `path` · family: `taxon` · label: assets/drop-still.caption
- source=`fs`
- neighbors:
  - `contains` → `file:assets/drop-still.caption`

### `file:assets/drop-still.png`

- kind: `image` · family: `context` · label: assets/drop-still.png
- source=`reference:README.md#L1-17` stance=`ok` confidence=0.5
- text: an orange sphere above a gray studio floor
- neighbors:
  - `contains` → `page:assets/drop-still.png#p1`
  - `depicts` → `page:assets/drop-still.png#p1`
  - `captioned_by` → `page:assets/drop-still.png#p1`
  - `depicts` → `visual:assets_drop-still.png:world`
  - `visual_context` → `visual:assets_drop-still.png:world`
  - `filmed_by` → `visual:assets_drop-still.png:e:camera`

### `path:assets/drop-still.png`

- kind: `path` · family: `taxon` · label: assets/drop-still.png
- source=`fs`
- neighbors:
  - `contains` → `file:assets/drop-still.png`

### `file:assets/drop.mp4`

- kind: `video` · family: `context` · label: assets/drop.mp4
- source=`visual:extractum-cv2` stance=`ok`
- text: video 18 frames · camera camera.rest · 1 shot(s) · 4 object(s) · rigid object.fall · rigid object.fall · rigid object.fall · rigid object.fall · predict ballistic ground_contact · predict ballistic ground_contact · predict rest · predict linear · near · approaches · near · approa
- neighbors:
  - `contains` → `page:assets/drop.mp4#p1`
  - `depicts` → `page:assets/drop.mp4#p1`
  - `captioned_by` → `page:assets/drop.mp4#p1`
  - `depicts` → `visual:assets_drop.mp4:world`
  - `visual_context` → `visual:assets_drop.mp4:world`
  - `filmed_by` → `visual:assets_drop.mp4:e:camera`
  - `shows` → `visual:assets_drop.mp4:object:0`
  - `shows` → `visual:assets_drop.mp4:object:1`
  - `shows` → `visual:assets_drop.mp4:object:2`
  - `shows` → `visual:assets_drop.mp4:object:3`

### `path:assets/drop.mp4`

- kind: `path` · family: `taxon` · label: assets/drop.mp4
- source=`fs`
- neighbors:
  - `contains` → `file:assets/drop.mp4`

### `file:assets/lab-bench.caption`

- kind: `text` · family: `context` · label: assets/lab-bench.caption
- source=`fs`
- neighbors:
  - `contains` → `page:assets/lab-bench.caption#L1-1`

### `path:assets/lab-bench.caption`

- kind: `path` · family: `taxon` · label: assets/lab-bench.caption
- source=`fs`
- neighbors:
  - `contains` → `file:assets/lab-bench.caption`

### `file:assets/lab-bench.png`

- kind: `image` · family: `context` · label: assets/lab-bench.png
- source=`reference:README.md#L1-17` stance=`ok` confidence=0.5
- text: a steel sphere and a brass cube on a wooden laboratory workbench
- neighbors:
  - `contains` → `page:assets/lab-bench.png#p1`
  - `depicts` → `page:assets/lab-bench.png#p1`
  - `captioned_by` → `page:assets/lab-bench.png#p1`
  - `depicts` → `visual:assets_lab-bench.png:world`
  - `visual_context` → `visual:assets_lab-bench.png:world`
  - `filmed_by` → `visual:assets_lab-bench.png:e:camera`

### `path:assets/lab-bench.png`

- kind: `path` · family: `taxon` · label: assets/lab-bench.png
- source=`fs`
- neighbors:
  - `contains` → `file:assets/lab-bench.png`

### `file:README.md`

- kind: `text` · family: `context` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `page:README.md#L1-17`

### `path:README.md`

- kind: `path` · family: `taxon` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `file:README.md`

### `page:assets/drop-still.caption#L1-1`

- kind: `page` · family: `context` · label: drop-still.caption
- source=`pageindex`
- text: an orange sphere above a gray studio floor
- neighbors:
  - `retrieved` → `morpheme:label:sphere`
  - `retrieved` → `morpheme:filename:drop`
  - `retrieved` → `morpheme:label:orange`
  - `retrieved` → `morpheme:label:drop`
  - `retrieved` → `morpheme:heading:drop`
  - `retrieved` → `morpheme:heading:caption`
  - `retrieved` → `morpheme:label:above`
  - `retrieved` → `morpheme:label:gray`
  - `retrieved` → `morpheme:label:studio`
  - `retrieved` → `morpheme:label:floor`
  - `retrieved` → `morpheme:filename:still`
  - `retrieved` → `morpheme:label:still`
  - `retrieved` → `morpheme:label:caption`
  - `retrieved` → `morpheme:heading:still`

### `page:assets/drop-still.png#p1`

- kind: `page` · family: `context` · label: an orange sphere above a gray studio floor
- source=`reference:README.md#L1-17` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:sphere`
  - `retrieved` → `morpheme:caption:sphere`
  - `retrieved` → `morpheme:filename:drop`
  - `retrieved` → `morpheme:label:orange`
  - `retrieved` → `morpheme:heading:sphere`
  - `retrieved` → `morpheme:label:above`
  - `retrieved` → `morpheme:label:gray`
  - `retrieved` → `morpheme:label:studio`
  - `retrieved` → `morpheme:label:floor`
  - `retrieved` → `morpheme:filename:still`
  - `retrieved` → `morpheme:caption:orange`
  - `retrieved` → `morpheme:caption:above`
  - `retrieved` → `morpheme:caption:gray`
  - `retrieved` → `morpheme:caption:studio`
  - `retrieved` → `morpheme:caption:floor`
  - `retrieved` → `morpheme:heading:orange`
  - `retrieved` → `morpheme:heading:above`
  - `retrieved` → `morpheme:heading:gray`
  - `retrieved` → `morpheme:heading:studio`
  - `retrieved` → `morpheme:heading:floor`

### `page:assets/drop.mp4#p1`

- kind: `page` · family: `context` · label: drop
- source=`visual:extractum-cv2` stance=`ok`
- text: video 18 frames · camera camera.rest · 1 shot(s) · 4 object(s) · rigid object.fall · rigid object.fall · rigid object.fall · rigid object.fall · predict ballistic ground_contact · predict ballistic ground_contact · predict rest · predict linear · near · approaches · near · approa
- neighbors:
  - `retrieved` → `morpheme:clip:object`
  - `retrieved` → `morpheme:clip:rigid`
  - `retrieved` → `morpheme:clip:fall`
  - `retrieved` → `morpheme:clip:predict`
  - `retrieved` → `morpheme:clip:top`
  - `retrieved` → `morpheme:clip:left`
  - `retrieved` → `morpheme:clip:right`
  - `retrieved` → `morpheme:clip:bottom`
  - `retrieved` → `morpheme:clip:camera`
  - `retrieved` → `morpheme:clip:rest`
  - `retrieved` → `morpheme:clip:ballistic`
  - `retrieved` → `morpheme:clip:ground`
  - `retrieved` → `morpheme:clip:contact`
  - `retrieved` → `morpheme:clip:near`
  - `retrieved` → `morpheme:clip:approaches`
  - `retrieved` → `morpheme:filename:drop`
  - `retrieved` → `morpheme:label:drop`
  - `retrieved` → `morpheme:heading:drop`
  - `retrieved` → `morpheme:label:object`
  - `retrieved` → `morpheme:label:rigid`
  - `retrieved` → `morpheme:label:fall`
  - `retrieved` → `morpheme:label:predict`
  - `retrieved` → `morpheme:clip:video`
  - `retrieved` → `morpheme:clip:frames`
  - `retrieved` → `morpheme:clip:shot`
  - `retrieved` → `morpheme:clip:linear`
  - `retrieved` → `morpheme:clip:center`
  - `retrieved` → `morpheme:label:top`
  - `retrieved` → `morpheme:label:left`
  - `retrieved` → `morpheme:label:right`
  - `retrieved` → `morpheme:label:bottom`

### `page:assets/lab-bench.caption#L1-1`

- kind: `page` · family: `context` · label: lab-bench.caption
- source=`pageindex`
- text: a steel sphere and a brass cube on a wooden laboratory workbench under a desk lamp
- neighbors:
  - `retrieved` → `morpheme:label:sphere`
  - `retrieved` → `morpheme:label:lab`
  - `retrieved` → `morpheme:label:bench`
  - `retrieved` → `morpheme:heading:caption`
  - `retrieved` → `morpheme:heading:lab`
  - `retrieved` → `morpheme:heading:bench`
  - `retrieved` → `morpheme:label:steel`
  - `retrieved` → `morpheme:label:brass`
  - `retrieved` → `morpheme:label:cube`
  - `retrieved` → `morpheme:label:wooden`
  - `retrieved` → `morpheme:label:laboratory`
  - `retrieved` → `morpheme:label:workbench`
  - `retrieved` → `morpheme:filename:lab`
  - `retrieved` → `morpheme:filename:bench`
  - `retrieved` → `morpheme:label:caption`

### `page:assets/lab-bench.png#p1`

- kind: `page` · family: `context` · label: a steel sphere and a brass cube on a wooden laboratory workbench
- source=`reference:README.md#L1-17` stance=`ok` confidence=0.5
- neighbors:
  - `retrieved` → `morpheme:label:sphere`
  - `retrieved` → `morpheme:caption:sphere`
  - `retrieved` → `morpheme:heading:sphere`
  - `retrieved` → `morpheme:label:steel`
  - `retrieved` → `morpheme:label:brass`
  - `retrieved` → `morpheme:label:cube`
  - `retrieved` → `morpheme:label:wooden`
  - `retrieved` → `morpheme:label:laboratory`
  - `retrieved` → `morpheme:label:workbench`
  - `retrieved` → `morpheme:filename:lab`
  - `retrieved` → `morpheme:filename:bench`
  - `retrieved` → `morpheme:caption:steel`
  - `retrieved` → `morpheme:caption:brass`
  - `retrieved` → `morpheme:caption:cube`
  - `retrieved` → `morpheme:caption:wooden`
  - `retrieved` → `morpheme:caption:laboratory`
  - `retrieved` → `morpheme:caption:workbench`
  - `retrieved` → `morpheme:heading:steel`
  - `retrieved` → `morpheme:heading:brass`
  - `retrieved` → `morpheme:heading:cube`

### `page:README.md#L1-17`

- kind: `page` · family: `context` · label: Lab bench (visual)
- source=`pageindex`
- text: # Lab bench (visual)  Two stills. Extractum does not invent motion from a filename. Each image gets its own scaffold at `.extractum/visual/<asset>/context_map.md`.  ![a steel sphere and a brass cube on a wooden laboratory workbench](assets/lab-bench.png)  ![an orange sphere above
- neighbors:
  - `retrieved` → `morpheme:label:sphere`
  - `retrieved` → `morpheme:label:lab`
  - `retrieved` → `morpheme:label:bench`
  - `retrieved` → `morpheme:label:orange`
  - `retrieved` → `morpheme:label:drop`
  - `retrieved` → `morpheme:heading:lab`
  - `retrieved` → `morpheme:heading:bench`
  - `retrieved` → `morpheme:label:above`
  - `retrieved` → `morpheme:label:gray`
  - `retrieved` → `morpheme:label:studio`
  - `retrieved` → `morpheme:label:floor`
  - `retrieved` → `morpheme:label:steel`
  - `retrieved` → `morpheme:label:brass`
  - `retrieved` → `morpheme:label:cube`
  - `retrieved` → `morpheme:label:wooden`
  - `retrieved` → `morpheme:label:laboratory`
  - `retrieved` → `morpheme:label:workbench`
  - `retrieved` → `morpheme:label:visual`
  - `retrieved` → `morpheme:label:extractum`
  - `retrieved` → `morpheme:label:assets`
  - `retrieved` → `morpheme:label:still`
  - `retrieved` → `morpheme:label:png`
  - `retrieved` → `morpheme:label:examples`

### `morpheme:clip:object`

- kind: `morpheme` · family: `flow` · label: object
- source=`derived` stance=`ok`
- text: `object` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:rigid`

- kind: `morpheme` · family: `flow` · label: rigid
- source=`derived` stance=`ok`
- text: `rigid` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:fall`

- kind: `morpheme` · family: `flow` · label: fall
- source=`derived` stance=`ok`
- text: `fall` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:predict`

- kind: `morpheme` · family: `flow` · label: predict
- source=`derived` stance=`ok`
- text: `predict` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:sphere`

- kind: `morpheme` · family: `flow` · label: sphere
- source=`derived` stance=`ok`
- text: `sphere` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 5 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:clip:top`

- kind: `morpheme` · family: `flow` · label: top
- source=`derived` stance=`ok`
- text: `top` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:left`

- kind: `morpheme` · family: `flow` · label: left
- source=`derived` stance=`ok`
- text: `left` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:right`

- kind: `morpheme` · family: `flow` · label: right
- source=`derived` stance=`ok`
- text: `right` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:bottom`

- kind: `morpheme` · family: `flow` · label: bottom
- source=`derived` stance=`ok`
- text: `bottom` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:lab`

- kind: `morpheme` · family: `flow` · label: lab
- source=`derived` stance=`ok`
- text: `lab` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:bench`

- kind: `morpheme` · family: `flow` · label: bench
- source=`derived` stance=`ok`
- text: `bench` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:caption:sphere`

- kind: `morpheme` · family: `flow` · label: sphere
- source=`attributed` stance=`ok`
- text: `sphere` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; corroborated across 2 independent files. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:clip:camera`

- kind: `morpheme` · family: `flow` · label: camera
- source=`derived` stance=`ok`
- text: `camera` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:rest`

- kind: `morpheme` · family: `flow` · label: rest
- source=`derived` stance=`ok`
- text: `rest` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:ballistic`

- kind: `morpheme` · family: `flow` · label: ballistic
- source=`derived` stance=`ok`
- text: `ballistic` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:ground`

- kind: `morpheme` · family: `flow` · label: ground
- source=`derived` stance=`ok`
- text: `ground` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:contact`

- kind: `morpheme` · family: `flow` · label: contact
- source=`derived` stance=`ok`
- text: `contact` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:near`

- kind: `morpheme` · family: `flow` · label: near
- source=`derived` stance=`ok`
- text: `near` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:approaches`

- kind: `morpheme` · family: `flow` · label: approaches
- source=`derived` stance=`ok`
- text: `approaches` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:filename:drop`

- kind: `morpheme` · family: `flow` · label: drop
- source=`derived` stance=`ok`
- text: `drop` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 3 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:orange`

- kind: `morpheme` · family: `flow` · label: orange
- source=`derived` stance=`ok`
- text: `orange` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:drop`

- kind: `morpheme` · family: `flow` · label: drop
- source=`derived` stance=`ok`
- text: `drop` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop.mp4#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:heading:drop`

- kind: `morpheme` · family: `flow` · label: drop
- source=`derived` stance=`ok`
- text: `drop` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:heading:caption`

- kind: `morpheme` · family: `flow` · label: caption
- source=`derived` stance=`ok`
- text: `caption` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`

### `morpheme:heading:sphere`

- kind: `morpheme` · family: `flow` · label: sphere
- source=`derived` stance=`ok`
- text: `sphere` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:heading:lab`

- kind: `morpheme` · family: `flow` · label: lab
- source=`derived` stance=`ok`
- text: `lab` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:heading:bench`

- kind: `morpheme` · family: `flow` · label: bench
- source=`derived` stance=`ok`
- text: `bench` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:object`

- kind: `morpheme` · family: `flow` · label: object
- source=`derived` stance=`ok`
- text: `object` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:above`

- kind: `morpheme` · family: `flow` · label: above
- source=`derived` stance=`ok`
- text: `above` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:gray`

- kind: `morpheme` · family: `flow` · label: gray
- source=`derived` stance=`ok`
- text: `gray` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:studio`

- kind: `morpheme` · family: `flow` · label: studio
- source=`derived` stance=`ok`
- text: `studio` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:floor`

- kind: `morpheme` · family: `flow` · label: floor
- source=`derived` stance=`ok`
- text: `floor` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:steel`

- kind: `morpheme` · family: `flow` · label: steel
- source=`derived` stance=`ok`
- text: `steel` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:brass`

- kind: `morpheme` · family: `flow` · label: brass
- source=`derived` stance=`ok`
- text: `brass` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:cube`

- kind: `morpheme` · family: `flow` · label: cube
- source=`derived` stance=`ok`
- text: `cube` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:wooden`

- kind: `morpheme` · family: `flow` · label: wooden
- source=`derived` stance=`ok`
- text: `wooden` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:laboratory`

- kind: `morpheme` · family: `flow` · label: laboratory
- source=`derived` stance=`ok`
- text: `laboratory` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:workbench`

- kind: `morpheme` · family: `flow` · label: workbench
- source=`derived` stance=`ok`
- text: `workbench` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:visual`

- kind: `morpheme` · family: `flow` · label: visual
- source=`derived` stance=`ok`
- text: `visual` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:filename:still`

- kind: `morpheme` · family: `flow` · label: still
- source=`derived` stance=`ok`
- text: `still` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:label:rigid`

- kind: `morpheme` · family: `flow` · label: rigid
- source=`derived` stance=`ok`
- text: `rigid` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:fall`

- kind: `morpheme` · family: `flow` · label: fall
- source=`derived` stance=`ok`
- text: `fall` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:predict`

- kind: `morpheme` · family: `flow` · label: predict
- source=`derived` stance=`ok`
- text: `predict` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:filename:lab`

- kind: `morpheme` · family: `flow` · label: lab
- source=`derived` stance=`ok`
- text: `lab` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:filename:bench`

- kind: `morpheme` · family: `flow` · label: bench
- source=`derived` stance=`ok`
- text: `bench` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:label:extractum`

- kind: `morpheme` · family: `flow` · label: extractum
- source=`derived` stance=`ok`
- text: `extractum` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:assets`

- kind: `morpheme` · family: `flow` · label: assets
- source=`derived` stance=`ok`
- text: `assets` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:still`

- kind: `morpheme` · family: `flow` · label: still
- source=`derived` stance=`ok`
- text: `still` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:caption`

- kind: `morpheme` · family: `flow` · label: caption
- source=`derived` stance=`ok`
- text: `caption` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`
  - `same_morpheme` → `page:assets/lab-bench.caption#L1-1`

### `morpheme:caption:orange`

- kind: `morpheme` · family: `flow` · label: orange
- source=`attributed` stance=`ok`
- text: `orange` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:caption:above`

- kind: `morpheme` · family: `flow` · label: above
- source=`attributed` stance=`ok`
- text: `above` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:caption:gray`

- kind: `morpheme` · family: `flow` · label: gray
- source=`attributed` stance=`ok`
- text: `gray` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:caption:studio`

- kind: `morpheme` · family: `flow` · label: studio
- source=`attributed` stance=`ok`
- text: `studio` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:caption:floor`

- kind: `morpheme` · family: `flow` · label: floor
- source=`attributed` stance=`ok`
- text: `floor` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:clip:video`

- kind: `morpheme` · family: `flow` · label: video
- source=`derived` stance=`ok`
- text: `video` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:frames`

- kind: `morpheme` · family: `flow` · label: frames
- source=`derived` stance=`ok`
- text: `frames` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:shot`

- kind: `morpheme` · family: `flow` · label: shot
- source=`derived` stance=`ok`
- text: `shot` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:linear`

- kind: `morpheme` · family: `flow` · label: linear
- source=`derived` stance=`ok`
- text: `linear` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:clip:center`

- kind: `morpheme` · family: `flow` · label: center
- source=`derived` stance=`ok`
- text: `center` (clip): derived (degree 1) — tokenized a summary measured from the asset's own pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:caption:steel`

- kind: `morpheme` · family: `flow` · label: steel
- source=`attributed` stance=`ok`
- text: `steel` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:caption:brass`

- kind: `morpheme` · family: `flow` · label: brass
- source=`attributed` stance=`ok`
- text: `brass` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:caption:cube`

- kind: `morpheme` · family: `flow` · label: cube
- source=`attributed` stance=`ok`
- text: `cube` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:caption:wooden`

- kind: `morpheme` · family: `flow` · label: wooden
- source=`attributed` stance=`ok`
- text: `wooden` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:caption:laboratory`

- kind: `morpheme` · family: `flow` · label: laboratory
- source=`attributed` stance=`ok`
- text: `laboratory` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:caption:workbench`

- kind: `morpheme` · family: `flow` · label: workbench
- source=`attributed` stance=`ok`
- text: `workbench` (caption): attributed (degree 2) — tokenized prose elsewhere in the project that points at this asset from a link or alt text an author wrote; a single source, so nothing corroborates it. The author described the asset; the pixels were not read.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:label:top`

- kind: `morpheme` · family: `flow` · label: top
- source=`derived` stance=`ok`
- text: `top` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:left`

- kind: `morpheme` · family: `flow` · label: left
- source=`derived` stance=`ok`
- text: `left` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:right`

- kind: `morpheme` · family: `flow` · label: right
- source=`derived` stance=`ok`
- text: `right` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:bottom`

- kind: `morpheme` · family: `flow` · label: bottom
- source=`derived` stance=`ok`
- text: `bottom` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop.mp4#p1`

### `morpheme:label:png`

- kind: `morpheme` · family: `flow` · label: png
- source=`derived` stance=`ok`
- text: `png` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:label:examples`

- kind: `morpheme` · family: `flow` · label: examples
- source=`derived` stance=`ok`
- text: `examples` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-17`

### `morpheme:heading:still`

- kind: `morpheme` · family: `flow` · label: still
- source=`derived` stance=`ok`
- text: `still` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.caption#L1-1`

### `morpheme:heading:orange`

- kind: `morpheme` · family: `flow` · label: orange
- source=`derived` stance=`ok`
- text: `orange` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:heading:above`

- kind: `morpheme` · family: `flow` · label: above
- source=`derived` stance=`ok`
- text: `above` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:heading:gray`

- kind: `morpheme` · family: `flow` · label: gray
- source=`derived` stance=`ok`
- text: `gray` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:heading:studio`

- kind: `morpheme` · family: `flow` · label: studio
- source=`derived` stance=`ok`
- text: `studio` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:heading:floor`

- kind: `morpheme` · family: `flow` · label: floor
- source=`derived` stance=`ok`
- text: `floor` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/drop-still.png#p1`

### `morpheme:heading:steel`

- kind: `morpheme` · family: `flow` · label: steel
- source=`derived` stance=`ok`
- text: `steel` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:heading:brass`

- kind: `morpheme` · family: `flow` · label: brass
- source=`derived` stance=`ok`
- text: `brass` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

### `morpheme:heading:cube`

- kind: `morpheme` · family: `flow` · label: cube
- source=`derived` stance=`ok`
- text: `cube` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:assets/lab-bench.png#p1`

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

### `morpheme:visual.modality:video`

- kind: `morpheme` · family: `flow` · label: video
- source=`observed` stance=`ok`
- text: `video` (visual.modality): observed (degree 0) — read the asset's own frames from the file's bytes; a single source, so nothing corroborates it.
- neighbors: _(none)_

### `morpheme:visual.object:rigid`

- kind: `morpheme` · family: `flow` · label: rigid
- source=`derived` stance=`ok`
- text: `rigid` (visual.object): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.motion:object_fall`

- kind: `morpheme` · family: `flow` · label: object_fall
- source=`derived` stance=`ok`
- text: `object_fall` (visual.motion): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.motion:independent_of_camera`

- kind: `morpheme` · family: `flow` · label: independent_of_camera
- source=`derived` stance=`ok`
- text: `independent_of_camera` (visual.motion): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.permanence:tracked`

- kind: `morpheme` · family: `flow` · label: tracked
- source=`derived` stance=`ok`
- text: `tracked` (visual.permanence): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.contact:ground_supported`

- kind: `morpheme` · family: `flow` · label: ground_supported
- source=`external` stance=`ok`
- text: `ground_supported` (visual.contact): external (degree 3) — named an assumption the physics pass starts from from a fixed prior, not this asset; a single source, so nothing corroborates it. A prior is an assumption; it is never evidence about the asset.
- neighbors: _(none)_

### `morpheme:visual.prediction:ballistic`

- kind: `morpheme` · family: `flow` · label: ballistic
- source=`derived` stance=`ok`
- text: `ballistic` (visual.prediction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.event:ground_contact`

- kind: `morpheme` · family: `flow` · label: ground_contact
- source=`external` stance=`ok`
- text: `ground_contact` (visual.event): external (degree 3) — named an assumption the physics pass starts from from a fixed prior, not this asset; a single source, so nothing corroborates it. A prior is an assumption; it is never evidence about the asset.
- neighbors: _(none)_

### `morpheme:visual.prediction:rest`

- kind: `morpheme` · family: `flow` · label: rest
- source=`derived` stance=`ok`
- text: `rest` (visual.prediction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.prediction:linear`

- kind: `morpheme` · family: `flow` · label: linear
- source=`derived` stance=`ok`
- text: `linear` (visual.prediction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.interaction:near`

- kind: `morpheme` · family: `flow` · label: near
- source=`derived` stance=`ok`
- text: `near` (visual.interaction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.interaction:approaches`

- kind: `morpheme` · family: `flow` · label: approaches
- source=`derived` stance=`ok`
- text: `approaches` (visual.interaction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.interaction:separates`

- kind: `morpheme` · family: `flow` · label: separates
- source=`derived` stance=`ok`
- text: `separates` (visual.interaction): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `morpheme:visual.vector:object_fall`

- kind: `morpheme` · family: `flow` · label: object_fall
- source=`derived` stance=`ok`
- text: `object_fall` (visual.vector): derived (degree 1) — named a quantity measured from pixels from frame-by-frame measurement; a single source, so nothing corroborates it. Measurements are image-normalized and carry no real-world scale.
- neighbors: _(none)_

### `domain:research/biology`

- kind: `domain` · family: `taxon` · label: research/biology
- source=`domain` stance=`ok` confidence=0.5833
- neighbors:
  - `typed_as` → `type:research:biology`

### `type:research:biology`

- kind: `type` · family: `taxon` · label: research/biology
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
  - `governs` → `visual:assets_drop.mp4:object:0`
  - `governs` → `visual:assets_drop.mp4:object:1`
  - `governs` → `visual:assets_drop.mp4:object:2`
  - `governs` → `visual:assets_drop.mp4:object:3`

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
  - `governs` → `visual:assets_drop.mp4:permanence:object:0`
  - `governs` → `visual:assets_drop.mp4:permanence:object:1`
  - `governs` → `visual:assets_drop.mp4:permanence:object:2`
  - `governs` → `visual:assets_drop.mp4:permanence:object:3`

### `policy:visual-gravity-prior`

- kind: `policy` · family: `knowledge` · label: visual-gravity-prior
- source=`extractum`
- text: Gravity direction is a prior; its magnitude is insufficient without scale.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`
  - `governs` → `visual:assets_drop-still.png:physics:gravity`
  - `governs` → `visual:assets_drop.mp4:physics:gravity`
  - `governs` → `visual:assets_lab-bench.png:physics:gravity`

### `policy:visual-scale-insufficient`

- kind: `policy` · family: `knowledge` · label: visual-scale-insufficient
- source=`extractum`
- text: Units are image-normalized. Real-world distance and speed are insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`
  - `governs` → `visual:assets_drop-still.png:world:space`
  - `governs` → `visual:assets_drop.mp4:world:space`
  - `governs` → `visual:assets_lab-bench.png:world:space`

### `policy:visual-falsifier-required`

- kind: `policy` · family: `knowledge` · label: visual-falsifier-required
- source=`extractum`
- text: Claims need evidence ids; else falsifier: not observed / insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum-visual`

### `visual:assets_drop-still.png:world`

- kind: `world` · family: `taxon` · label: photo:assets/drop-still.png
- source=`pixels` stance=`ok`
- neighbors:
  - `contains` → `visual:assets_drop-still.png:world:space`
  - `contains` → `visual:assets_drop-still.png:world:lighting`
  - `surrounds` → `visual:assets_drop-still.png:region:0-0`
  - `surrounds` → `visual:assets_drop-still.png:region:0-1`
  - `surrounds` → `visual:assets_drop-still.png:region:0-2`
  - `surrounds` → `visual:assets_drop-still.png:region:1-0`
  - `surrounds` → `visual:assets_drop-still.png:region:1-1`
  - `surrounds` → `visual:assets_drop-still.png:region:1-2`
  - `surrounds` → `visual:assets_drop-still.png:region:2-0`
  - `surrounds` → `visual:assets_drop-still.png:region:2-1`
  - `surrounds` → `visual:assets_drop-still.png:region:2-2`
  - `contains` → `visual:assets_drop-still.png:shot:0`
  - `contains` → `visual:assets_drop-still.png:window:0-0`
  - `surrounds` → `visual:assets_drop-still.png:structure:0`
  - `evidenced_by` → `file:assets/drop-still.png`
  - `same_camera_motion` → `visual:assets_drop.mp4:world`
  - `same_modality` → `visual:assets_lab-bench.png:world`
  - `same_camera_motion` → `visual:assets_lab-bench.png:world`

### `visual:assets_drop-still.png:world:space`

- kind: `space` · family: `context` · label: space
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:world:lighting`

- kind: `lighting` · family: `context` · label: lighting
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:physics:gravity`

- kind: `physics` · family: `knowledge` · label: gravity
- source=`prior` stance=`prior`
- neighbors:
  - `constrains` → `visual:assets_drop-still.png:physics:ground`

### `visual:assets_drop-still.png:physics:ground`

- kind: `support` · family: `taxon` · label: ground-plane
- source=`prior` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:0-0`

- kind: `space` · family: `context` · label: top-left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:0-1`

- kind: `space` · family: `context` · label: top
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:0-2`

- kind: `space` · family: `context` · label: top-right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:1-0`

- kind: `space` · family: `context` · label: left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:1-1`

- kind: `space` · family: `context` · label: center
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:1-2`

- kind: `space` · family: `context` · label: right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:region:2-0`

- kind: `space` · family: `context` · label: bottom-left
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop-still.png:physics:ground`

### `visual:assets_drop-still.png:region:2-1`

- kind: `space` · family: `context` · label: bottom
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop-still.png:physics:ground`

### `visual:assets_drop-still.png:region:2-2`

- kind: `space` · family: `context` · label: bottom-right
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop-still.png:physics:ground`

### `visual:assets_drop-still.png:salient:0`

- kind: `feature` · family: `flow` · label: salient:0
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:1`

- kind: `feature` · family: `flow` · label: salient:1
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:2`

- kind: `feature` · family: `flow` · label: salient:2
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:3`

- kind: `feature` · family: `flow` · label: salient:3
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:4`

- kind: `feature` · family: `flow` · label: salient:4
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:5`

- kind: `feature` · family: `flow` · label: salient:5
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:6`

- kind: `feature` · family: `flow` · label: salient:6
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:7`

- kind: `feature` · family: `flow` · label: salient:7
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:8`

- kind: `feature` · family: `flow` · label: salient:8
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:9`

- kind: `feature` · family: `flow` · label: salient:9
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:10`

- kind: `feature` · family: `flow` · label: salient:10
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:salient:11`

- kind: `feature` · family: `flow` · label: salient:11
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop-still.png:world`

### `visual:assets_drop-still.png:e:camera`

- kind: `camera` · family: `taxon` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `observes` → `visual:assets_drop-still.png:world`
  - `has_vector` → `visual:assets_drop-still.png:v:camera`
  - `predicts` → `visual:assets_drop-still.png:prediction:camera`

### `visual:assets_drop-still.png:v:camera`

- kind: `vector` · family: `flow` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `has_velocity` → `visual:assets_drop-still.png:velocity:camera`

### `visual:assets_drop-still.png:velocity:camera`

- kind: `velocity` · family: `flow` · label: camera-velocity
- source=`flow`
- neighbors: _(none)_

### `visual:assets_drop-still.png:prediction:camera`

- kind: `prediction` · family: `flow` · label: rest
- source=`predict` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop-still.png:shot:0`

- kind: `shot` · family: `taxon` · label: shot 0
- source=`hist` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop-still.png:window:0-0`

- kind: `window` · family: `context` · label: window:0-0
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_drop-still.png:shot:0`

### `visual:assets_drop-still.png:structure:0`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:world`

- kind: `world` · family: `taxon` · label: video:assets/drop.mp4
- source=`pixels` stance=`ok`
- neighbors:
  - `contains` → `visual:assets_drop.mp4:world:space`
  - `contains` → `visual:assets_drop.mp4:world:lighting`
  - `surrounds` → `visual:assets_drop.mp4:region:0-0`
  - `surrounds` → `visual:assets_drop.mp4:region:0-1`
  - `surrounds` → `visual:assets_drop.mp4:region:0-2`
  - `surrounds` → `visual:assets_drop.mp4:region:1-0`
  - `surrounds` → `visual:assets_drop.mp4:region:1-1`
  - `surrounds` → `visual:assets_drop.mp4:region:1-2`
  - `surrounds` → `visual:assets_drop.mp4:region:2-0`
  - `surrounds` → `visual:assets_drop.mp4:region:2-1`
  - `surrounds` → `visual:assets_drop.mp4:region:2-2`
  - `contains` → `visual:assets_drop.mp4:shot:0`
  - `contains` → `visual:assets_drop.mp4:window:0-7`
  - `contains` → `visual:assets_drop.mp4:window:8-15`
  - `contains` → `visual:assets_drop.mp4:window:16-17`
  - `contains` → `visual:assets_drop.mp4:object:0`
  - `contains` → `visual:assets_drop.mp4:object:1`
  - `contains` → `visual:assets_drop.mp4:object:2`
  - `contains` → `visual:assets_drop.mp4:object:3`
  - `surrounds` → `visual:assets_drop.mp4:structure:0`
  - `surrounds` → `visual:assets_drop.mp4:structure:1`
  - `surrounds` → `visual:assets_drop.mp4:structure:2`
  - `surrounds` → `visual:assets_drop.mp4:structure:3`
  - `surrounds` → `visual:assets_drop.mp4:structure:4`
  - `surrounds` → `visual:assets_drop.mp4:structure:5`
  - `surrounds` → `visual:assets_drop.mp4:structure:6`
  - `surrounds` → `visual:assets_drop.mp4:structure:7`
  - `surrounds` → `visual:assets_drop.mp4:structure:8`
  - `surrounds` → `visual:assets_drop.mp4:structure:9`
  - `evidenced_by` → `file:assets/drop.mp4`
  - `same_camera_motion` → `visual:assets_lab-bench.png:world`

### `visual:assets_drop.mp4:world:space`

- kind: `space` · family: `context` · label: space
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:world:lighting`

- kind: `lighting` · family: `context` · label: lighting
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:physics:gravity`

- kind: `physics` · family: `knowledge` · label: gravity
- source=`prior` stance=`prior`
- neighbors:
  - `constrains` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:physics:ground`

- kind: `support` · family: `taxon` · label: ground-plane
- source=`prior` stance=`insufficient`
- neighbors:
  - `supports` → `visual:assets_drop.mp4:object:2`

### `visual:assets_drop.mp4:region:0-0`

- kind: `space` · family: `context` · label: top-left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:0-1`

- kind: `space` · family: `context` · label: top
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:0-2`

- kind: `space` · family: `context` · label: top-right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:1-0`

- kind: `space` · family: `context` · label: left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:1-1`

- kind: `space` · family: `context` · label: center
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:1-2`

- kind: `space` · family: `context` · label: right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:region:2-0`

- kind: `space` · family: `context` · label: bottom-left
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:region:2-1`

- kind: `space` · family: `context` · label: bottom
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:region:2-2`

- kind: `space` · family: `context` · label: bottom-right
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:salient:0`

- kind: `feature` · family: `flow` · label: salient:0
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:1`

- kind: `feature` · family: `flow` · label: salient:1
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:2`

- kind: `feature` · family: `flow` · label: salient:2
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:3`

- kind: `feature` · family: `flow` · label: salient:3
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:4`

- kind: `feature` · family: `flow` · label: salient:4
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:5`

- kind: `feature` · family: `flow` · label: salient:5
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:6`

- kind: `feature` · family: `flow` · label: salient:6
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:7`

- kind: `feature` · family: `flow` · label: salient:7
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:8`

- kind: `feature` · family: `flow` · label: salient:8
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:9`

- kind: `feature` · family: `flow` · label: salient:9
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:10`

- kind: `feature` · family: `flow` · label: salient:10
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:salient:11`

- kind: `feature` · family: `flow` · label: salient:11
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_drop.mp4:world`

### `visual:assets_drop.mp4:e:camera`

- kind: `camera` · family: `taxon` · label: camera.rest
- source=`flow` stance=`ok`
- neighbors:
  - `observes` → `visual:assets_drop.mp4:world`
  - `has_vector` → `visual:assets_drop.mp4:v:camera`
  - `predicts` → `visual:assets_drop.mp4:prediction:camera`

### `visual:assets_drop.mp4:v:camera`

- kind: `vector` · family: `flow` · label: camera.rest
- source=`flow` stance=`ok`
- neighbors:
  - `has_velocity` → `visual:assets_drop.mp4:velocity:camera`

### `visual:assets_drop.mp4:velocity:camera`

- kind: `velocity` · family: `flow` · label: camera-velocity
- source=`flow`
- neighbors: _(none)_

### `visual:assets_drop.mp4:prediction:camera`

- kind: `prediction` · family: `flow` · label: rest
- source=`predict` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:shot:0`

- kind: `shot` · family: `taxon` · label: shot 0
- source=`hist` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:window:0-7`

- kind: `window` · family: `context` · label: window:0-7
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_drop.mp4:shot:0`
  - `next_window` → `visual:assets_drop.mp4:window:8-15`
  - `observes` → `visual:assets_drop.mp4:object:0`
  - `observes` → `visual:assets_drop.mp4:object:1`
  - `observes` → `visual:assets_drop.mp4:object:2`
  - `observes` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:window:8-15`

- kind: `window` · family: `context` · label: window:8-15
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_drop.mp4:shot:0`
  - `next_window` → `visual:assets_drop.mp4:window:16-17`
  - `observes` → `visual:assets_drop.mp4:object:0`
  - `observes` → `visual:assets_drop.mp4:object:1`
  - `observes` → `visual:assets_drop.mp4:object:2`
  - `observes` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:window:16-17`

- kind: `window` · family: `context` · label: window:16-17
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_drop.mp4:shot:0`
  - `observes` → `visual:assets_drop.mp4:object:0`
  - `observes` → `visual:assets_drop.mp4:object:1`
  - `observes` → `visual:assets_drop.mp4:object:2`
  - `observes` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:object:0`

- kind: `object` · family: `taxon` · label: object.fall
- source=`flow` stance=`insufficient` confidence=0.3
- neighbors:
  - `displaces` → `visual:assets_drop.mp4:v:object:0`
  - `predicts` → `visual:assets_drop.mp4:prediction:object:0`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:1`
  - `near` → `visual:assets_drop.mp4:object:1`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:1`
  - `approaches` → `visual:assets_drop.mp4:object:1`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:2`
  - `near` → `visual:assets_drop.mp4:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:2`
  - `approaches` → `visual:assets_drop.mp4:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:3`
  - `near` → `visual:assets_drop.mp4:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:3`
  - `approaches` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:v:object:0`

- kind: `vector` · family: `flow` · label: object.fall
- source=`flow` stance=`ok`
- neighbors:
  - `has_velocity` → `visual:assets_drop.mp4:velocity:object:0`
  - `independent_of` → `visual:assets_drop.mp4:e:camera`

### `visual:assets_drop.mp4:velocity:object:0`

- kind: `velocity` · family: `flow` · label: object:0-velocity
- source=`flow`
- neighbors:
  - `extrapolates_to` → `visual:assets_drop.mp4:prediction:object:0`

### `visual:assets_drop.mp4:permanence:object:0`

- kind: `permanence` · family: `context` · label: tracked
- source=`predict` stance=`ok`
- neighbors:
  - `updates` → `visual:assets_drop.mp4:object:0`

### `visual:assets_drop.mp4:object:1`

- kind: `object` · family: `taxon` · label: object.fall
- source=`flow` stance=`insufficient` confidence=0.3
- neighbors:
  - `displaces` → `visual:assets_drop.mp4:v:object:1`
  - `predicts` → `visual:assets_drop.mp4:prediction:object:1`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:1`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:1`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:near:object:2`
  - `near` → `visual:assets_drop.mp4:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:approaches:object:2`
  - `approaches` → `visual:assets_drop.mp4:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:near:object:3`
  - `near` → `visual:assets_drop.mp4:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:approaches:object:3`
  - `approaches` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:v:object:1`

- kind: `vector` · family: `flow` · label: object.fall
- source=`flow` stance=`ok`
- neighbors:
  - `has_velocity` → `visual:assets_drop.mp4:velocity:object:1`
  - `independent_of` → `visual:assets_drop.mp4:e:camera`

### `visual:assets_drop.mp4:velocity:object:1`

- kind: `velocity` · family: `flow` · label: object:1-velocity
- source=`flow`
- neighbors:
  - `extrapolates_to` → `visual:assets_drop.mp4:prediction:object:1`

### `visual:assets_drop.mp4:permanence:object:1`

- kind: `permanence` · family: `context` · label: tracked
- source=`predict` stance=`ok`
- neighbors:
  - `updates` → `visual:assets_drop.mp4:object:1`

### `visual:assets_drop.mp4:object:2`

- kind: `object` · family: `taxon` · label: object.fall
- source=`flow` stance=`insufficient` confidence=0.3
- neighbors:
  - `displaces` → `visual:assets_drop.mp4:v:object:2`
  - `supported_by` → `visual:assets_drop.mp4:physics:ground`
  - `predicts` → `visual:assets_drop.mp4:prediction:object:2`
  - `has_contact` → `visual:assets_drop.mp4:contact:object:2:ground`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:near:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:approaches:object:2`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:2:near:object:3`
  - `near` → `visual:assets_drop.mp4:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:2:separates:object:3`
  - `separates` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:v:object:2`

- kind: `vector` · family: `flow` · label: object.fall
- source=`flow` stance=`ok`
- neighbors:
  - `has_velocity` → `visual:assets_drop.mp4:velocity:object:2`
  - `independent_of` → `visual:assets_drop.mp4:e:camera`

### `visual:assets_drop.mp4:velocity:object:2`

- kind: `velocity` · family: `flow` · label: object:2-velocity
- source=`flow`
- neighbors:
  - `extrapolates_to` → `visual:assets_drop.mp4:prediction:object:2`

### `visual:assets_drop.mp4:permanence:object:2`

- kind: `permanence` · family: `context` · label: tracked
- source=`predict` stance=`ok`
- neighbors:
  - `updates` → `visual:assets_drop.mp4:object:2`

### `visual:assets_drop.mp4:object:3`

- kind: `object` · family: `taxon` · label: object.fall
- source=`flow` stance=`insufficient` confidence=0.3
- neighbors:
  - `displaces` → `visual:assets_drop.mp4:v:object:3`
  - `predicts` → `visual:assets_drop.mp4:prediction:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:near:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:0:approaches:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:near:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:1:approaches:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:2:near:object:3`
  - `participates_in` → `visual:assets_drop.mp4:interaction:object:2:separates:object:3`

### `visual:assets_drop.mp4:v:object:3`

- kind: `vector` · family: `flow` · label: object.fall
- source=`flow` stance=`ok`
- neighbors:
  - `has_velocity` → `visual:assets_drop.mp4:velocity:object:3`
  - `independent_of` → `visual:assets_drop.mp4:e:camera`

### `visual:assets_drop.mp4:velocity:object:3`

- kind: `velocity` · family: `flow` · label: object:3-velocity
- source=`flow`
- neighbors:
  - `extrapolates_to` → `visual:assets_drop.mp4:prediction:object:3`

### `visual:assets_drop.mp4:permanence:object:3`

- kind: `permanence` · family: `context` · label: tracked
- source=`predict` stance=`ok`
- neighbors:
  - `updates` → `visual:assets_drop.mp4:object:3`

### `visual:assets_drop.mp4:prediction:object:0`

- kind: `prediction` · family: `flow` · label: ballistic
- source=`predict` stance=`ok`
- neighbors:
  - `implies` → `visual:assets_drop.mp4:event:object:0:ground_contact`

### `visual:assets_drop.mp4:event:object:0:ground_contact`

- kind: `prediction` · family: `flow` · label: ground_contact
- source=`predict` stance=`insufficient`
- neighbors:
  - `contacts` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:prediction:object:1`

- kind: `prediction` · family: `flow` · label: ballistic
- source=`predict` stance=`ok`
- neighbors:
  - `implies` → `visual:assets_drop.mp4:event:object:1:ground_contact`

### `visual:assets_drop.mp4:event:object:1:ground_contact`

- kind: `prediction` · family: `flow` · label: ground_contact
- source=`predict` stance=`insufficient`
- neighbors:
  - `contacts` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:prediction:object:2`

- kind: `prediction` · family: `flow` · label: rest
- source=`predict` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:prediction:object:3`

- kind: `prediction` · family: `flow` · label: linear
- source=`predict` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:contact:object:2:ground`

- kind: `contact` · family: `context` · label: ground-contact
- source=`pixels` stance=`insufficient`
- neighbors:
  - `on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:interaction:object:0:near:object:1`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:0:approaches:object:1`

- kind: `interaction` · family: `flow` · label: approaches
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:0:near:object:2`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:0:approaches:object:2`

- kind: `interaction` · family: `flow` · label: approaches
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:0:near:object:3`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:0:approaches:object:3`

- kind: `interaction` · family: `flow` · label: approaches
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:1:near:object:2`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:1:approaches:object:2`

- kind: `interaction` · family: `flow` · label: approaches
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:1:near:object:3`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:1:approaches:object:3`

- kind: `interaction` · family: `flow` · label: approaches
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:2:near:object:3`

- kind: `interaction` · family: `flow` · label: near
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:interaction:object:2:separates:object:3`

- kind: `interaction` · family: `flow` · label: separates
- source=`flow` stance=`ok`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:0`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:structure:1`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:2`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:3`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:4`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:5`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_drop.mp4:structure:6`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:7`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:8`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_drop.mp4:structure:9`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors:
  - `rests_on` → `visual:assets_drop.mp4:physics:ground`

### `visual:assets_lab-bench.png:world`

- kind: `world` · family: `taxon` · label: photo:assets/lab-bench.png
- source=`pixels` stance=`ok`
- neighbors:
  - `contains` → `visual:assets_lab-bench.png:world:space`
  - `contains` → `visual:assets_lab-bench.png:world:lighting`
  - `surrounds` → `visual:assets_lab-bench.png:region:0-0`
  - `surrounds` → `visual:assets_lab-bench.png:region:0-1`
  - `surrounds` → `visual:assets_lab-bench.png:region:0-2`
  - `surrounds` → `visual:assets_lab-bench.png:region:1-0`
  - `surrounds` → `visual:assets_lab-bench.png:region:1-1`
  - `surrounds` → `visual:assets_lab-bench.png:region:1-2`
  - `surrounds` → `visual:assets_lab-bench.png:region:2-0`
  - `surrounds` → `visual:assets_lab-bench.png:region:2-1`
  - `surrounds` → `visual:assets_lab-bench.png:region:2-2`
  - `contains` → `visual:assets_lab-bench.png:shot:0`
  - `contains` → `visual:assets_lab-bench.png:window:0-0`
  - `surrounds` → `visual:assets_lab-bench.png:structure:0`
  - `surrounds` → `visual:assets_lab-bench.png:structure:1`
  - `surrounds` → `visual:assets_lab-bench.png:structure:2`
  - `surrounds` → `visual:assets_lab-bench.png:structure:3`
  - `surrounds` → `visual:assets_lab-bench.png:structure:4`
  - `surrounds` → `visual:assets_lab-bench.png:structure:5`
  - `evidenced_by` → `file:assets/lab-bench.png`

### `visual:assets_lab-bench.png:world:space`

- kind: `space` · family: `context` · label: space
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:world:lighting`

- kind: `lighting` · family: `context` · label: lighting
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:physics:gravity`

- kind: `physics` · family: `knowledge` · label: gravity
- source=`prior` stance=`prior`
- neighbors:
  - `constrains` → `visual:assets_lab-bench.png:physics:ground`

### `visual:assets_lab-bench.png:physics:ground`

- kind: `support` · family: `taxon` · label: ground-plane
- source=`prior` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:0-0`

- kind: `space` · family: `context` · label: top-left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:0-1`

- kind: `space` · family: `context` · label: top
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:0-2`

- kind: `space` · family: `context` · label: top-right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:1-0`

- kind: `space` · family: `context` · label: left
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:1-1`

- kind: `space` · family: `context` · label: center
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:1-2`

- kind: `space` · family: `context` · label: right
- source=`pixels` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:region:2-0`

- kind: `space` · family: `context` · label: bottom-left
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_lab-bench.png:physics:ground`

### `visual:assets_lab-bench.png:region:2-1`

- kind: `space` · family: `context` · label: bottom
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_lab-bench.png:physics:ground`

### `visual:assets_lab-bench.png:region:2-2`

- kind: `space` · family: `context` · label: bottom-right
- source=`pixels` stance=`ok`
- neighbors:
  - `lies_on` → `visual:assets_lab-bench.png:physics:ground`

### `visual:assets_lab-bench.png:salient:0`

- kind: `feature` · family: `flow` · label: salient:0
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:1`

- kind: `feature` · family: `flow` · label: salient:1
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:2`

- kind: `feature` · family: `flow` · label: salient:2
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:3`

- kind: `feature` · family: `flow` · label: salient:3
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:4`

- kind: `feature` · family: `flow` · label: salient:4
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:5`

- kind: `feature` · family: `flow` · label: salient:5
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:6`

- kind: `feature` · family: `flow` · label: salient:6
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:7`

- kind: `feature` · family: `flow` · label: salient:7
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:8`

- kind: `feature` · family: `flow` · label: salient:8
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:9`

- kind: `feature` · family: `flow` · label: salient:9
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:10`

- kind: `feature` · family: `flow` · label: salient:10
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:salient:11`

- kind: `feature` · family: `flow` · label: salient:11
- source=`pixels` stance=`insufficient`
- neighbors:
  - `anchors` → `visual:assets_lab-bench.png:world`

### `visual:assets_lab-bench.png:e:camera`

- kind: `camera` · family: `taxon` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `observes` → `visual:assets_lab-bench.png:world`
  - `has_vector` → `visual:assets_lab-bench.png:v:camera`
  - `predicts` → `visual:assets_lab-bench.png:prediction:camera`

### `visual:assets_lab-bench.png:v:camera`

- kind: `vector` · family: `flow` · label: camera.rest
- source=`flow` stance=`insufficient`
- neighbors:
  - `has_velocity` → `visual:assets_lab-bench.png:velocity:camera`

### `visual:assets_lab-bench.png:velocity:camera`

- kind: `velocity` · family: `flow` · label: camera-velocity
- source=`flow`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:prediction:camera`

- kind: `prediction` · family: `flow` · label: rest
- source=`predict` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:shot:0`

- kind: `shot` · family: `taxon` · label: shot 0
- source=`hist` stance=`ok`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:window:0-0`

- kind: `window` · family: `context` · label: window:0-0
- source=`slice` stance=`ok`
- neighbors:
  - `in_shot` → `visual:assets_lab-bench.png:shot:0`

### `visual:assets_lab-bench.png:structure:0`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:structure:1`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:structure:2`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:structure:3`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:structure:4`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

### `visual:assets_lab-bench.png:structure:5`

- kind: `structure` · family: `taxon` · label: structure
- source=`contour` stance=`insufficient`
- neighbors: _(none)_

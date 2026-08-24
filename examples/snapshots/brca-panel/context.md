# Extractum context graph — brca-panel

**Domain:** `research/biology`  stance=`ok`
**Net:** 110 nodes · 339 edges · backend `extractum`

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

- families: `knowledge`=14, `taxon`=7, `context`=9, `flow`=80
- kinds: `authority`=1, `policy`=5, `path`=5, `sequence`=1, `text`=3, `page`=5, `morpheme`=80, `domain`=1, `type`=1, `lit`=2, `web`=6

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

- kind: `path` · family: `taxon` · label: brca-panel
- source=`extractum`
- text: examples/brca-panel
- neighbors:
  - `contains` → `file:data/panel.fa`
  - `contains` → `file:data/variants.csv`
  - `contains` → `file:notes.md`
  - `contains` → `file:README.md`
  - `typed_as` → `domain:research/biology`

### `file:data/panel.fa`

- kind: `sequence` · family: `context` · label: data/panel.fa
- source=`fs`
- neighbors:
  - `contains` → `page:data/panel.fa#L1-3`
  - `encodes` → `page:data/panel.fa#L1-3`
  - `contains` → `page:data/panel.fa#L4-6`
  - `encodes` → `page:data/panel.fa#L4-6`

### `path:data/panel.fa`

- kind: `path` · family: `taxon` · label: data/panel.fa
- source=`fs`
- neighbors:
  - `contains` → `file:data/panel.fa`

### `file:data/variants.csv`

- kind: `text` · family: `context` · label: data/variants.csv
- source=`fs`
- neighbors:
  - `contains` → `page:data/variants.csv#L1-3`

### `path:data/variants.csv`

- kind: `path` · family: `taxon` · label: data/variants.csv
- source=`fs`
- neighbors:
  - `contains` → `file:data/variants.csv`

### `file:notes.md`

- kind: `text` · family: `context` · label: notes.md
- source=`fs`
- neighbors:
  - `contains` → `page:notes.md#L1-11`

### `path:notes.md`

- kind: `path` · family: `taxon` · label: notes.md
- source=`fs`
- neighbors:
  - `contains` → `file:notes.md`

### `file:README.md`

- kind: `text` · family: `context` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `page:README.md#L1-23`

### `path:README.md`

- kind: `path` · family: `taxon` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `file:README.md`

### `page:data/panel.fa#L1-3`

- kind: `page` · family: `context` · label: BRCA1 NM_007294.4
- source=`sequence:fasta` stance=`ok`
- text: BRCA1 NM_007294.4 >NM_007294.4 BRCA1 Homo sapiens breast cancer 1, CDS fragment (not the full transcript) length=80 alphabet=DNA gc=0.375 ATGGATTTATCTGCTCTTCGCGTTGAAGAAGTACAAAATGTCATTAATGCTATGCAGAAAATCTTAGAGTGTCCCATCTG [insufficient: a FASTA header is a label; it is not a BLAST h
- neighbors:
  - `next_page` → `page:data/panel.fa#L4-6`
  - `retrieved` → `morpheme:label:brca1`
  - `retrieved` → `morpheme:label:dna`
  - `retrieved` → `morpheme:label:cancer`
  - `retrieved` → `morpheme:label:call`
  - `retrieved` → `morpheme:label:007294`
  - `retrieved` → `morpheme:label:cds`
  - `retrieved` → `morpheme:label:clinical`
  - `retrieved` → `morpheme:filename:panel`
  - `retrieved` → `morpheme:label:fragment`
  - `retrieved` → `morpheme:label:breast`
  - `retrieved` → `morpheme:label:full`
  - `retrieved` → `morpheme:label:transcript`
  - `retrieved` → `morpheme:label:fasta`
  - `retrieved` → `morpheme:label:label`
  - `retrieved` → `morpheme:heading:brca1`
  - `retrieved` → `morpheme:heading:007294`
  - `retrieved` → `morpheme:label:homo`
  - `retrieved` → `morpheme:label:sapiens`
  - `retrieved` → `morpheme:label:length`
  - `retrieved` → `morpheme:label:alphabet`
  - `retrieved` → `morpheme:label:insufficient`
  - `retrieved` → `morpheme:label:header`
  - `retrieved` → `morpheme:label:blast`
  - `retrieved` → `morpheme:label:hit`
  - `retrieved` → `morpheme:label:375`
  - `retrieved` → `morpheme:label:atggatttatctgctcttcgcgttgaagaagtacaaaatgtcattaatgctatgcagaaaatcttagagtgtcccatctg`

### `page:data/panel.fa#L4-6`

- kind: `page` · family: `context` · label: TP53 NM_000546.6
- source=`sequence:fasta` stance=`ok`
- text: TP53 NM_000546.6 >NM_000546.6 TP53 Homo sapiens tumor protein p53, CDS fragment (not the full transcript) length=80 alphabet=DNA gc=0.525 ATGGAGGAGCCGCAGTCAGATCCTAGCGTCGAGCCCCCTCTGAGTCAGGAAACATTTTCAGACCTATGGAAACTACTTCC [insufficient: a FASTA header is a label; it is not a BLAST h
- neighbors:
  - `retrieved` → `morpheme:label:tp53`
  - `retrieved` → `morpheme:label:dna`
  - `retrieved` → `morpheme:label:call`
  - `retrieved` → `morpheme:label:000546`
  - `retrieved` → `morpheme:heading:tp53`
  - `retrieved` → `morpheme:label:cds`
  - `retrieved` → `morpheme:label:clinical`
  - `retrieved` → `morpheme:filename:panel`
  - `retrieved` → `morpheme:label:fragment`
  - `retrieved` → `morpheme:label:full`
  - `retrieved` → `morpheme:label:transcript`
  - `retrieved` → `morpheme:label:fasta`
  - `retrieved` → `morpheme:label:label`
  - `retrieved` → `morpheme:label:p53`
  - `retrieved` → `morpheme:heading:000546`
  - `retrieved` → `morpheme:label:homo`
  - `retrieved` → `morpheme:label:sapiens`
  - `retrieved` → `morpheme:label:length`
  - `retrieved` → `morpheme:label:alphabet`
  - `retrieved` → `morpheme:label:insufficient`
  - `retrieved` → `morpheme:label:header`
  - `retrieved` → `morpheme:label:blast`
  - `retrieved` → `morpheme:label:hit`
  - `retrieved` → `morpheme:label:tumor`
  - `retrieved` → `morpheme:label:protein`
  - `retrieved` → `morpheme:label:525`
  - `retrieved` → `morpheme:label:atggaggagccgcagtcagatcctagcgtcgagccccctctgagtcaggaaacattttcagacctatggaaactacttcc`

### `page:data/variants.csv#L1-3`

- kind: `page` · family: `context` · label: variants.csv
- source=`pageindex`
- text: gene,accession,hgvs_c,consequence,note BRCA1,NM_007294.4,c.68_69del,frameshift,teaching row — not a clinical call TP53,NM_000546.6,c.524G>A,missense,teaching row — not a clinical call
- neighbors:
  - `retrieved` → `morpheme:label:tp53`
  - `retrieved` → `morpheme:label:brca1`
  - `retrieved` → `morpheme:label:call`
  - `retrieved` → `morpheme:label:007294`
  - `retrieved` → `morpheme:label:000546`
  - `retrieved` → `morpheme:label:clinical`
  - `retrieved` → `morpheme:label:gene`
  - `retrieved` → `morpheme:label:variants`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:teaching`
  - `retrieved` → `morpheme:label:row`
  - `retrieved` → `morpheme:heading:variants`
  - `retrieved` → `morpheme:heading:csv`
  - `retrieved` → `morpheme:filename:variants`
  - `retrieved` → `morpheme:label:accession`
  - `retrieved` → `morpheme:label:hgvs`
  - `retrieved` → `morpheme:label:consequence`
  - `retrieved` → `morpheme:label:note`
  - `retrieved` → `morpheme:label:4,c`
  - `retrieved` → `morpheme:label:del`
  - `retrieved` → `morpheme:label:frameshift`
  - `retrieved` → `morpheme:label:6,c`
  - `retrieved` → `morpheme:label:missense`
  - `associated_with` → `page:data/panel.fa#L1-3`
  - `associated_with` → `page:data/panel.fa#L4-6`

### `page:notes.md#L1-11`

- kind: `page` · family: `context` · label: Mechanisms on this panel
- source=`pageindex`
- text: # Mechanisms on this panel  BRCA1 participates in homologous-recombination repair of double-strand DNA breaks. When BRCA1 is lost, unrepaired DNA persists and this increases the risk of breast and ovarian cancer.  TP53 is associated with the G1/S DNA-damage checkpoint. If TP53 is
- neighbors:
  - `retrieved` → `morpheme:label:tp53`
  - `retrieved` → `morpheme:label:brca1`
  - `retrieved` → `morpheme:label:panel`
  - `retrieved` → `morpheme:label:dna`
  - `retrieved` → `morpheme:label:cancer`
  - `retrieved` → `morpheme:label:call`
  - `retrieved` → `morpheme:heading:panel`
  - `retrieved` → `morpheme:label:gene`
  - `retrieved` → `morpheme:label:breast`
  - `retrieved` → `morpheme:label:fasta`
  - `retrieved` → `morpheme:label:label`
  - `retrieved` → `morpheme:label:row`
  - `retrieved` → `morpheme:label:mechanisms`
  - `retrieved` → `morpheme:heading:mechanisms`
  - `retrieved` → `morpheme:label:accession`
  - `retrieved` → `morpheme:label:hgvs`
  - `retrieved` → `morpheme:label:consequence`
  - `retrieved` → `morpheme:filename:notes`
  - `retrieved` → `morpheme:label:risk`
  - `retrieved` → `morpheme:label:ovarian`
  - `retrieved` → `morpheme:label:damage`
  - `retrieved` → `morpheme:label:these`
  - `retrieved` → `morpheme:label:participates`
  - `retrieved` → `morpheme:label:homologous`
  - `retrieved` → `morpheme:label:recombination`
  - `retrieved` → `morpheme:label:repair`
  - `retrieved` → `morpheme:label:double`
  - `retrieved` → `morpheme:label:strand`
  - `retrieved` → `morpheme:label:breaks`

### `page:README.md#L1-23`

- kind: `page` · family: `context` · label: BRCA / TP53 hereditary cancer panel
- source=`pageindex`
- text: # BRCA / TP53 hereditary cancer panel  This folder is a two-gene hereditary cancer panel: short public RefSeq CDS prefixes for BRCA1 and TP53. BRCA1 is a caretaker gene that repairs DNA. Germline BRCA1 mutations increase the risk of hereditary breast and ovarian cancer. TP53 enco
- neighbors:
  - `retrieved` → `morpheme:label:tp53`
  - `retrieved` → `morpheme:label:brca1`
  - `retrieved` → `morpheme:label:panel`
  - `retrieved` → `morpheme:label:dna`
  - `retrieved` → `morpheme:label:cancer`
  - `retrieved` → `morpheme:label:call`
  - `retrieved` → `morpheme:label:007294`
  - `retrieved` → `morpheme:label:000546`
  - `retrieved` → `morpheme:heading:tp53`
  - `retrieved` → `morpheme:heading:panel`
  - `retrieved` → `morpheme:label:cds`
  - `retrieved` → `morpheme:label:clinical`
  - `retrieved` → `morpheme:label:hereditary`
  - `retrieved` → `morpheme:label:fragment`
  - `retrieved` → `morpheme:label:gene`
  - `retrieved` → `morpheme:label:data`
  - `retrieved` → `morpheme:label:variants`
  - `retrieved` → `morpheme:label:csv`
  - `retrieved` → `morpheme:label:breast`
  - `retrieved` → `morpheme:label:full`
  - `retrieved` → `morpheme:label:transcript`
  - `retrieved` → `morpheme:label:p53`
  - `retrieved` → `morpheme:label:teaching`
  - `retrieved` → `morpheme:label:public`
  - `retrieved` → `morpheme:label:ref`
  - `retrieved` → `morpheme:label:seq`
  - `retrieved` → `morpheme:label:brca`
  - `retrieved` → `morpheme:heading:brca`
  - `retrieved` → `morpheme:heading:hereditary`
  - `retrieved` → `morpheme:heading:cancer`
  - `retrieved` → `morpheme:label:tumor`
  - `retrieved` → `morpheme:label:risk`
  - `retrieved` → `morpheme:label:ovarian`
  - `retrieved` → `morpheme:label:damage`
  - `retrieved` → `morpheme:label:these`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:genome`
  - `retrieved` → `morpheme:label:rna`

### `morpheme:label:tp53`

- kind: `morpheme` · family: `flow` · label: tp53
- source=`derived` stance=`ok`
- text: `tp53` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 4 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:brca1`

- kind: `morpheme` · family: `flow` · label: brca1
- source=`derived` stance=`ok`
- text: `brca1` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 4 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:panel`

- kind: `morpheme` · family: `flow` · label: panel
- source=`derived` stance=`ok`
- text: `panel` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:dna`

- kind: `morpheme` · family: `flow` · label: dna
- source=`derived` stance=`ok`
- text: `dna` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:cancer`

- kind: `morpheme` · family: `flow` · label: cancer
- source=`derived` stance=`ok`
- text: `cancer` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:call`

- kind: `morpheme` · family: `flow` · label: call
- source=`derived` stance=`ok`
- text: `call` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 4 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:007294`

- kind: `morpheme` · family: `flow` · label: 007294
- source=`derived` stance=`ok`
- text: `007294` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:000546`

- kind: `morpheme` · family: `flow` · label: 000546
- source=`derived` stance=`ok`
- text: `000546` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 3 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:heading:tp53`

- kind: `morpheme` · family: `flow` · label: tp53
- source=`derived` stance=`ok`
- text: `tp53` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:heading:panel`

- kind: `morpheme` · family: `flow` · label: panel
- source=`derived` stance=`ok`
- text: `panel` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:cds`

- kind: `morpheme` · family: `flow` · label: cds
- source=`derived` stance=`ok`
- text: `cds` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:clinical`

- kind: `morpheme` · family: `flow` · label: clinical
- source=`derived` stance=`ok`
- text: `clinical` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:hereditary`

- kind: `morpheme` · family: `flow` · label: hereditary
- source=`derived` stance=`ok`
- text: `hereditary` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:filename:panel`

- kind: `morpheme` · family: `flow` · label: panel
- source=`derived` stance=`ok`
- text: `panel` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:fragment`

- kind: `morpheme` · family: `flow` · label: fragment
- source=`derived` stance=`ok`
- text: `fragment` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:gene`

- kind: `morpheme` · family: `flow` · label: gene
- source=`derived` stance=`ok`
- text: `gene` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:data`

- kind: `morpheme` · family: `flow` · label: data
- source=`derived` stance=`ok`
- text: `data` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:variants`

- kind: `morpheme` · family: `flow` · label: variants
- source=`derived` stance=`ok`
- text: `variants` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (label): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:breast`

- kind: `morpheme` · family: `flow` · label: breast
- source=`derived` stance=`ok`
- text: `breast` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 3 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:full`

- kind: `morpheme` · family: `flow` · label: full
- source=`derived` stance=`ok`
- text: `full` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:transcript`

- kind: `morpheme` · family: `flow` · label: transcript
- source=`derived` stance=`ok`
- text: `transcript` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:fasta`

- kind: `morpheme` · family: `flow` · label: fasta
- source=`derived` stance=`ok`
- text: `fasta` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:label`

- kind: `morpheme` · family: `flow` · label: label
- source=`derived` stance=`ok`
- text: `label` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:p53`

- kind: `morpheme` · family: `flow` · label: p53
- source=`derived` stance=`ok`
- text: `p53` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:teaching`

- kind: `morpheme` · family: `flow` · label: teaching
- source=`derived` stance=`ok`
- text: `teaching` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:row`

- kind: `morpheme` · family: `flow` · label: row
- source=`derived` stance=`ok`
- text: `row` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:public`

- kind: `morpheme` · family: `flow` · label: public
- source=`derived` stance=`ok`
- text: `public` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:ref`

- kind: `morpheme` · family: `flow` · label: ref
- source=`derived` stance=`ok`
- text: `ref` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:seq`

- kind: `morpheme` · family: `flow` · label: seq
- source=`derived` stance=`ok`
- text: `seq` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:mechanisms`

- kind: `morpheme` · family: `flow` · label: mechanisms
- source=`derived` stance=`ok`
- text: `mechanisms` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:brca`

- kind: `morpheme` · family: `flow` · label: brca
- source=`derived` stance=`ok`
- text: `brca` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:heading:brca1`

- kind: `morpheme` · family: `flow` · label: brca1
- source=`derived` stance=`ok`
- text: `brca1` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`

### `morpheme:heading:007294`

- kind: `morpheme` · family: `flow` · label: 007294
- source=`derived` stance=`ok`
- text: `007294` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`

### `morpheme:heading:000546`

- kind: `morpheme` · family: `flow` · label: 000546
- source=`derived` stance=`ok`
- text: `000546` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:heading:variants`

- kind: `morpheme` · family: `flow` · label: variants
- source=`derived` stance=`ok`
- text: `variants` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:heading:csv`

- kind: `morpheme` · family: `flow` · label: csv
- source=`derived` stance=`ok`
- text: `csv` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:heading:mechanisms`

- kind: `morpheme` · family: `flow` · label: mechanisms
- source=`derived` stance=`ok`
- text: `mechanisms` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:heading:brca`

- kind: `morpheme` · family: `flow` · label: brca
- source=`derived` stance=`ok`
- text: `brca` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:heading:hereditary`

- kind: `morpheme` · family: `flow` · label: hereditary
- source=`derived` stance=`ok`
- text: `hereditary` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:heading:cancer`

- kind: `morpheme` · family: `flow` · label: cancer
- source=`derived` stance=`ok`
- text: `cancer` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:homo`

- kind: `morpheme` · family: `flow` · label: homo
- source=`derived` stance=`ok`
- text: `homo` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:sapiens`

- kind: `morpheme` · family: `flow` · label: sapiens
- source=`derived` stance=`ok`
- text: `sapiens` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:length`

- kind: `morpheme` · family: `flow` · label: length
- source=`derived` stance=`ok`
- text: `length` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:alphabet`

- kind: `morpheme` · family: `flow` · label: alphabet
- source=`derived` stance=`ok`
- text: `alphabet` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:insufficient`

- kind: `morpheme` · family: `flow` · label: insufficient
- source=`derived` stance=`ok`
- text: `insufficient` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:header`

- kind: `morpheme` · family: `flow` · label: header
- source=`derived` stance=`ok`
- text: `header` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:blast`

- kind: `morpheme` · family: `flow` · label: blast
- source=`derived` stance=`ok`
- text: `blast` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:hit`

- kind: `morpheme` · family: `flow` · label: hit
- source=`derived` stance=`ok`
- text: `hit` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:tumor`

- kind: `morpheme` · family: `flow` · label: tumor
- source=`derived` stance=`ok`
- text: `tumor` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:filename:variants`

- kind: `morpheme` · family: `flow` · label: variants
- source=`derived` stance=`ok`
- text: `variants` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:accession`

- kind: `morpheme` · family: `flow` · label: accession
- source=`derived` stance=`ok`
- text: `accession` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:hgvs`

- kind: `morpheme` · family: `flow` · label: hgvs
- source=`derived` stance=`ok`
- text: `hgvs` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:consequence`

- kind: `morpheme` · family: `flow` · label: consequence
- source=`derived` stance=`ok`
- text: `consequence` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:filename:notes`

- kind: `morpheme` · family: `flow` · label: notes
- source=`derived` stance=`ok`
- text: `notes` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:risk`

- kind: `morpheme` · family: `flow` · label: risk
- source=`derived` stance=`ok`
- text: `risk` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:ovarian`

- kind: `morpheme` · family: `flow` · label: ovarian
- source=`derived` stance=`ok`
- text: `ovarian` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:damage`

- kind: `morpheme` · family: `flow` · label: damage
- source=`derived` stance=`ok`
- text: `damage` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:these`

- kind: `morpheme` · family: `flow` · label: these
- source=`derived` stance=`ok`
- text: `these` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:filename:readme`

- kind: `morpheme` · family: `flow` · label: readme
- source=`derived` stance=`ok`
- text: `readme` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:genome`

- kind: `morpheme` · family: `flow` · label: genome
- source=`derived` stance=`ok`
- text: `genome` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:rna`

- kind: `morpheme` · family: `flow` · label: rna
- source=`derived` stance=`ok`
- text: `rna` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-23`

### `morpheme:label:375`

- kind: `morpheme` · family: `flow` · label: 375
- source=`derived` stance=`ok`
- text: `375` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`

### `morpheme:label:atggatttatctgctcttcgcgttgaagaagtacaaaatgtcattaatgctatgcagaaaatcttagagtgtcccatctg`

- kind: `morpheme` · family: `flow` · label: atggatttatctgctcttcgcgttgaagaagtacaaaatgtcattaatgctatgcagaaaatcttagagtgtcccatctg
- source=`derived` stance=`ok`
- text: `atggatttatctgctcttcgcgttgaagaagtacaaaatgtcattaatgctatgcagaaaatcttagagtgtcccatctg` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L1-3`

### `morpheme:label:protein`

- kind: `morpheme` · family: `flow` · label: protein
- source=`derived` stance=`ok`
- text: `protein` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:525`

- kind: `morpheme` · family: `flow` · label: 525
- source=`derived` stance=`ok`
- text: `525` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:atggaggagccgcagtcagatcctagcgtcgagccccctctgagtcaggaaacattttcagacctatggaaactacttcc`

- kind: `morpheme` · family: `flow` · label: atggaggagccgcagtcagatcctagcgtcgagccccctctgagtcaggaaacattttcagacctatggaaactacttcc
- source=`derived` stance=`ok`
- text: `atggaggagccgcagtcagatcctagcgtcgagccccctctgagtcaggaaacattttcagacctatggaaactacttcc` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/panel.fa#L4-6`

### `morpheme:label:note`

- kind: `morpheme` · family: `flow` · label: note
- source=`derived` stance=`ok`
- text: `note` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:4,c`

- kind: `morpheme` · family: `flow` · label: 4,c
- source=`derived` stance=`ok`
- text: `4,c` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:del`

- kind: `morpheme` · family: `flow` · label: del
- source=`derived` stance=`ok`
- text: `del` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:frameshift`

- kind: `morpheme` · family: `flow` · label: frameshift
- source=`derived` stance=`ok`
- text: `frameshift` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:6,c`

- kind: `morpheme` · family: `flow` · label: 6,c
- source=`derived` stance=`ok`
- text: `6,c` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:missense`

- kind: `morpheme` · family: `flow` · label: missense
- source=`derived` stance=`ok`
- text: `missense` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:data/variants.csv#L1-3`

### `morpheme:label:participates`

- kind: `morpheme` · family: `flow` · label: participates
- source=`derived` stance=`ok`
- text: `participates` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:homologous`

- kind: `morpheme` · family: `flow` · label: homologous
- source=`derived` stance=`ok`
- text: `homologous` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:recombination`

- kind: `morpheme` · family: `flow` · label: recombination
- source=`derived` stance=`ok`
- text: `recombination` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:repair`

- kind: `morpheme` · family: `flow` · label: repair
- source=`derived` stance=`ok`
- text: `repair` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:double`

- kind: `morpheme` · family: `flow` · label: double
- source=`derived` stance=`ok`
- text: `double` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:strand`

- kind: `morpheme` · family: `flow` · label: strand
- source=`derived` stance=`ok`
- text: `strand` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `morpheme:label:breaks`

- kind: `morpheme` · family: `flow` · label: breaks
- source=`derived` stance=`ok`
- text: `breaks` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:notes.md#L1-11`

### `domain:research/biology`

- kind: `domain` · family: `taxon` · label: research/biology
- source=`domain` stance=`ok` confidence=1.0
- neighbors:
  - `typed_as` → `type:research:biology`
  - `informed_by` → `lit:openalex:W1963945445`
  - `cites` → `lit:openalex:W1963945445`
  - `informed_by` → `lit:openalex:W2152061234`
  - `cites` → `lit:openalex:W2152061234`
  - `informed_by` → `web:ncbi:NM_007294.4`
  - `informed_by` → `web:wikipedia:BRCA1`
  - `informed_by` → `web:europepmc:7545954`
  - `informed_by` → `web:ncbi:NM_000546.6`
  - `informed_by` → `web:wikipedia:P53`
  - `informed_by` → `web:europepmc:12085209`

### `type:research:biology`

- kind: `type` · family: `taxon` · label: research/biology
- source=`domain` stance=`ok`
- neighbors: _(none)_

### `lit:openalex:W1963945445`

- kind: `lit` · family: `knowledge` · label: A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1
- source=`openalex` stance=`ok` confidence=0.75
- neighbors:
  - `validates_term` → `page:data/panel.fa#L1-3`

### `lit:openalex:W2152061234`

- kind: `lit` · family: `knowledge` · label: The IARC TP53 database: new online mutation analysis and recommendations to users
- source=`openalex` stance=`ok` confidence=0.75
- neighbors:
  - `validates_term` → `page:data/panel.fa#L4-6`

### `web:ncbi:NM_007294.4`

- kind: `web` · family: `knowledge` · label: NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA
- source=`ncbi` stance=`external` confidence=0.8
- text: NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA length=7088 Homo sapiens
- neighbors:
  - `validates_term` → `page:data/panel.fa#L1-3`
  - `associated_with` → `page:data/panel.fa#L1-3`
  - `describes` → `page:data/panel.fa#L1-3`

### `web:wikipedia:BRCA1`

- kind: `web` · family: `knowledge` · label: BRCA1
- source=`wikipedia` stance=`external` confidence=0.55
- text: Breast cancer type 1 susceptibility protein is a protein that in humans is encoded by the BRCA1 gene. BRCA1 is a caretaker gene (responsible for repairing DNA), a type of tumor suppressor gene. If BRCA1 is damaged by a BRCA1 mutation, damaged DNA is not repaired properly, and thi
- neighbors:
  - `validates_term` → `page:data/panel.fa#L1-3`
  - `associated_with` → `page:data/panel.fa#L1-3`
  - `may_cause` → `page:data/panel.fa#L1-3`
  - `describes` → `page:data/panel.fa#L1-3`

### `web:europepmc:7545954`

- kind: `web` · family: `knowledge` · label: A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1
- source=`europepmc` stance=`external` confidence=0.7
- text: A strong candidate for the 17q-linked BRCA1 gene. The predicted protein is 1863 amino acids.
- neighbors:
  - `validates_term` → `page:data/panel.fa#L1-3`
  - `associated_with` → `page:data/panel.fa#L1-3`
  - `describes` → `page:data/panel.fa#L1-3`

### `web:ncbi:NM_000546.6`

- kind: `web` · family: `knowledge` · label: NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA
- source=`ncbi` stance=`external` confidence=0.8
- text: NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA length=2512 Homo sapiens
- neighbors:
  - `validates_term` → `page:data/panel.fa#L4-6`
  - `associated_with` → `page:data/panel.fa#L4-6`
  - `describes` → `page:data/panel.fa#L4-6`

### `web:wikipedia:P53`

- kind: `web` · family: `knowledge` · label: P53
- source=`wikipedia` stance=`external` confidence=0.55
- text: p53, also known as tumor protein p53, TP53, cellular tumor antigen p53, or transformation-related protein 53 (TRP53) is a regulatory transcription factor protein that is often mutated in human cancers. Hence TP53 is classified as a tumor suppressor gene. p53 prevents genome mutat
- neighbors:
  - `validates_term` → `page:data/panel.fa#L4-6`
  - `prevents` → `page:data/panel.fa#L4-6`

### `web:europepmc:12085209`

- kind: `web` · family: `knowledge` · label: The IARC TP53 database: new online mutation analysis and recommendations to users
- source=`europepmc` stance=`external` confidence=0.7
- text: The IARC TP53 database compiles TP53 mutations in human cancers.
- neighbors:
  - `validates_term` → `page:data/panel.fa#L4-6`

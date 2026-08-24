# Tutorial — provenance degrees and the second pass

Every morpheme in the graph says where it came from, how far that is from the asset it describes, and what it does *not* establish. Records that come back `insufficient` get a second look once the whole project is known.

## 1. The degree ladder

Degree is **distance, not quality**. A low degree means few steps stand between the asset and the claim, so you know exactly what would have to be wrong for the claim to be wrong.

| Degree | Label | Meaning |
| --- | --- | --- |
| 0 | `observed` | read directly off the asset |
| 1 | `derived` | computed from an observation by a fixed rule |
| 2 | `attributed` | stated about the asset by another source |
| 3 | `external` | carried in from outside the project |
| — | `insufficient` | nothing observed supports this |

Corroboration is tracked **separately** and counts distinct files, because one source repeated ten times is still one source.

## 2. Reading an explanation

```text
`class` (ident): derived (degree 1) — tokenized a declaration line from source text
read from the file; a single source, so nothing corroborates it.
A declaration proves the name exists, not what it is for.
```

Four things, in order: the degree, the construction that produced it, how many independent files back it, and the caveat that keeps you from over-reading it.

```text
`png` (label): derived (degree 1) — tokenized body text from text read from the
file; corroborated across 2 independent files.
```

## 3. Construction rules

A morpheme records the rule that built it, so the degree is a fact about the pipeline rather than a guess:

| Rule | Degree | Construction |
| --- | --- | --- |
| `visual.decode` | 0 | read the asset's own frames |
| `heading.text` | 1 | tokenized a document heading |
| `ident.declaration` | 1 | tokenized a declaration line |
| `ident.module` | 1 | tokenized the module name |
| `phrase.capitalized` | 1 | matched a capitalized multi-word phrase |
| `label.text` | 1 | tokenized body text |
| `filename.stem` | 1 | tokenized the file name |
| `clip.visual`, `visual.measure` | 1 | measured from the asset's own pixels |
| `caption.vision` | 2 | a vision model's reading |
| `caption.sidecar` | 2 | a caption an author wrote beside the asset |
| `caption.reference` | 2 | prose elsewhere in the project pointing at the asset |
| `visual.prior` | 3 | an assumption the physics pass starts from |
| `lit.record` | 3 | a literature record |

When several rules produce the same morpheme, the **closest** one sets the degree and the rest stay listed, so the judgement can be checked.

## 4. The second pass

The first pass reads each file alone, so an unlabeled image has nothing to go on and is honestly marked `insufficient`. But by the time every page is indexed, the project itself may already describe that asset. That is real evidence written by an author; it simply was not visible while the file was read in isolation.

Given a README like this:

```markdown
![the ingestion pipeline, from crawl to embedding](assets/flow.png)

See the [operator dashboard mockup](assets/dash.png) for the UI.

There is also assets/orphan.png in the bundle.
```

```powershell
extractum map .
```

```json
{
  "resolved": [
    {"path": "assets/dash.png", "via": "README.md#L1-9", "form": "link"},
    {"path": "assets/flow.png", "via": "README.md#L1-9", "form": "alt"}
  ],
  "unresolved": [
    {"path": "assets/orphan.png",
     "reason": "no vision model ran and nothing in the project describes this image"}
  ],
  "resolved_count": 2,
  "unresolved_count": 1
}
```

Evidence is ranked by what it was written for: **alt text** describes the asset, a **link label** names it, a passing **sentence** merely mentions it. A resolved page becomes `attributed` (degree 2), never `observed` — an author described the image, but the pixels still were not read.

The third image stays `insufficient` and gains a **reason**. A gap with a stated reason is useful; a gap that is silently filled is not.

Clips get reasons that point at a remedy:

```text
background agreement was 0.1, too low to separate camera motion from subject motion
a single frame carries no motion evidence, so camera and objects cannot be read
only 3 track(s) survived; the scene has too little texture to follow
no frames were decoded — install extractum[video] or check the file
```

The second pass runs **before** RAG, so a page it resolves contributes morphemes like any other rather than being indexed as a dead end. Disable it with `--no-enrich`.

## 5. What the second pass will not do

It will not read the filename as a description. `sunset_beach.png` with nothing pointing at it stays `insufficient` — the name is a label an author chose, not evidence of content.

It will not let frequency stand in for evidence. A morpheme whose every source is an unresolved page is `insufficient` no matter how often it was counted:

```python
morpheme = {"stem": "img", "kind": "filename", "weight": 99.0, "sources": [...]}
# every source is an insufficient page →
# stance "insufficient", degree None
```

It will not let an asset describe itself; a reference is only accepted from a *different* page.

## 6. The whole-project view

```json
{"degrees": {"derived": 46, "insufficient": 12, "attributed": 7}, "morpheme_count": 65}
```

This is a health signal. Mostly `derived` means the vocabulary comes from the project's own text. A large `attributed` share means you are leaning on captions and prose about assets rather than the assets themselves. A large `insufficient` share means the index has gaps worth filling — run a vision model, or write the alt text.

## 7. Verify locally

```powershell
pytest tests/test_provenance.py -q
```

Optional CodeEvolve (`pip install extractum[graph]`, MCP `rlm_provenance`
with `codeevolve=true`) attaches git-derived nodes at **degree 1**. Those
nodes are not observed file content and do not establish why a line exists.

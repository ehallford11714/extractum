![Extractum](docs/extractum-hero.png)

# Extractum

Native **search + context graph** for any project — **every file type** in the tree (code, docs, notebooks, office documents, images, video, archives, data, binaries). Agents load one absorbable net:

**`.extractum/context.md`** — complete graph (nodes, edges, families, domain, pages, morphemes with **provenance degrees**, image captions, **visual physics**, lit).

Open **`.extractum/graph.html`** to pan/zoom the same net. Compressed summary: `.extractum/context_map.md`.

The graph does **not** invent git history. Silent records and unlabeled images stay `insufficient`. Literature bolsters *search context*, not fake project files.

Optional provenance engine: [CodeEvolve](https://github.com/ehallford11714/codeevolve) (`pip install extractum[graph]`).

## Install

```powershell
pip install -e .
pip install -e ".[dev]"      # pytest
pip install -e ".[hf]"       # local SLM / vision (transformers, torch, huggingface_hub)
pip install -e ".[graph]"    # codeevolve>=0.25.0
pip install -e ".[video]"    # opencv-python, numpy (visual physics)
```

```powershell
python -m extractum providers
python -m extractum graph .
python -m extractum viz .
```

Then open `.extractum/context.md` (agent net) and `.extractum/graph.html` (zoomable viz).

## CLI

```text
extractum ingest <path|owner/repo|url>
extractum index
extractum search "auth"
extractum search --pageindex "auth"
extractum rag "auth"
extractum domain
extractum research
extractum graph --viz --out .extractum/context.md
extractum map --budget 8000
extractum viz --out .extractum/graph.html
extractum visual assets/clip.mp4 --horizon 12
extractum visual photo.jpg --full
extractum providers
```

`graph` / `map` / `viz` take `--max-files N`, `--no-visual`, `--no-video`, `--visual-max-frames N`, `--no-enrich`.

## Whole-directory scan

Every file under the root is indexed, **including the ones that cannot be read**. A map listing only the files it understood looks complete while hiding the rest.

| Modality | Read as |
| --- | --- |
| `code`, `text`, `pdf` | text, split at declarations or headings |
| `notebook` (`.ipynb`) | markdown + code cells |
| `office` (`.docx .pptx .xlsx .odt`) | text runs — no extra dependency |
| `image`, `video` | caption + visual physics |
| `archive` (`.zip .tar .whl`) | member listing |
| `audio`, `data`, `model`, `font`, `binary` | typed and measured only |

Files are typed by **magic number first**, so an extensionless blob lands in the right modality and a mislabeled one is reported rather than followed:

```text
mislabeled.txt
png image · 108B · extension says .txt, bytes say png
[insufficient: png carries no text to read]
```

Opaque files record the format, size, and structure that really were observed — never the filename as a stand-in for content:

```text
release.zip
zip archive · 208B · 2 member(s): bin/tool, LICENSE
[insufficient: zip carries no text to read]
```

The map reports coverage per modality, so you can see how much of the tree reached the graph:

```text
## coverage (every file, including the unreadable ones)
- files: 42 indexed / 42 seen
- readable: 34  opaque: 8
  - code: 28 file(s), 28 read, 0 opaque
  - archive: 1 file(s), 0 read, 1 opaque
```

Truncation is never silent — a capped scan says `[TRUNCATED — raise --max-files]`.

Walkthrough: **[docs/scanning.md](docs/scanning.md)**.

## Provenance degrees

Every morpheme records **how far it sits from the asset it describes**, the rule that built it, and what it does not establish.

| Degree | Label | Meaning |
| --- | --- | --- |
| 0 | `observed` | read directly off the asset |
| 1 | `derived` | computed from an observation by a fixed rule |
| 2 | `attributed` | stated about the asset by another source |
| 3 | `external` | carried in from outside the project |
| — | `insufficient` | nothing observed supports this |

```text
`class` (ident): derived (degree 1) — tokenized a declaration line from source text
read from the file; a single source, so nothing corroborates it.
A declaration proves the name exists, not what it is for.
```

Corroboration counts distinct **files**, not repeats — one source ten times is still one source.

### Second pass

Records that come back `insufficient` are revisited once the whole project is indexed, because prose elsewhere may already describe an asset that could not be read alone:

```text
- second pass: resolved=2 unresolved=1
  - resolved `assets/dash.png` via link in `README.md#L1-9`
  - resolved `assets/flow.png` via alt in `README.md#L1-9`
  - insufficient `assets/orphan.png` — no vision model ran and nothing in the project describes this image
```

Resolved assets become `attributed`, never `observed` — an author described the image; the pixels still were not read. Whatever stays unresolved gains a **reason**, so the gap is actionable rather than silent.

Walkthrough: **[docs/provenance.md](docs/provenance.md)**.

## Visual intelligence

Images and clips are read as **scenes**, not filenames. Extractum samples frames, separates camera motion from subject motion, tracks what moves, and predicts where it goes.

```text
world → shot → window → { camera, object → { velocity, prediction, contact }, structure, interaction }
```

- **Surroundings** — 9-region spatial map, lighting, salient points
- **Shots / cuts** — histogram-correlation boundaries, per-window timeline
- **Camera** — consensus of background tracks (`camera.rest` / `pan` / `tilt` / `push`)
- **Objects** — coherent-motion clusters, kinematics, `object.fall` / `rise` / `traverse` / `rest`, HOG people
- **Prediction** — ballistic / linear / rest rollout with ground contact
- **Interactions** — approaching, separating, co-moving pairs

Per asset, Extractum writes `.extractum/visual/<asset>/physics.json` and `context_map.md`; the subgraph merges into the project net under the file node via `depicts`.

Motion labels are **camera-relative**; predictions are **image-space** (where a thing lands in frame). With `altervision` installed, clips route to it; otherwise the native OpenCV path runs. Without `opencv-python`, Extractum degrades to a NumPy grid estimate and marks results `insufficient`.

Walkthrough with real output: **[docs/visual.md](docs/visual.md)**.

`--provider auto|openai|anthropic|grok|kimi|openrouter|custom` plus `--model`, `--api-key`, `--base-url`.

**auto:** local SLM/vision if device RAM/GPU allow; else first configured cloud key. `EXTRACTUM_SKIP_HF=1` forces skip. Index/graph/map work **offline** (heuristic).

## Providers

Env keys (never commit `.env`): `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `XAI_API_KEY` / `GROK_API_KEY`, `MOONSHOT_API_KEY` / `KIMI_API_KEY`, `OPENROUTER_API_KEY`. Copy `examples/models.json` to `.extractum/models.json` (`slm`, `embed`, `vision` ids). Gated HF models: `HF_TOKEN` / `HUGGING_FACE_HUB_TOKEN` (fail closed if missing).

Azure/Google are not in CodeEvolve’s catalog, so Extractum does not invent them.

## Viz (zoom)

`graph.html` is self-contained (inline SVG + JS, **no CDN, no npm**).

- Wheel zoom, drag pan
- Buttons: **+** / **−** / **Fit** / **Reset**
- Click a node: id, kind, label, source, neighbors
- Kind checkboxes filter the net

## Honesty

- No chaos/Lyapunov claims
- No invented “why this line exists”
- Image filename is not a caption (`insufficient` until a vision model, sidecar, or project prose describes it)
- Frequency is not evidence — a morpheme whose every source is unresolved stays `insufficient`
- A resolved caption is `attributed`, never `observed`; the pixels were not read
- Unresolved records carry a stated reason, never a silent gap
- An unreadable file records its format and size, never its filename as content
- A truncated scan says so; coverage counts opaque files rather than dropping them
- Lit `informed_by` / `cites` domain nodes only — never proof a file exists
- Pixels give no metric scale: speeds are frame fractions per second, never m/s, and `g` is never asserted
- A tracked blob is not an identity — objects stay `object:N` unless a detector names them
- When no background majority agrees, camera and objects go `insufficient` rather than guessing

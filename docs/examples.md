# Tutorial — Extractum at work

The purpose is to **enrich one specific project** and hand over every
explanation that project already contains. Not a generic briefing. Not a
retriever. The map cites the files in *that* tree; what the tree does not say
stays `insufficient`.

Five small trees live under [`examples/`](../examples/README.md). Each was run
once. The maps below are the real output, copied to
[`examples/snapshots/`](../examples/snapshots/). Start each map at
`## this project`.

![Extractum at work](extractum-at-work.png)

```powershell
pip install -e ".[dev,video]"
$env:EXTRACTUM_SKIP_HF = "1"
$env:EXTRACTUM_DISABLE_WEB = "1"
python examples/run_all.py
```

`extractum graph` / `extractum map` **print** that briefing. The same text is
saved as `examples/snapshots/<name>/context_map.md`. Start at `## this project`.

---

## 1. A code project — `auth-service`

A login package: `tokens.py` is the hub, `auth` is the console entry, tests
import both `login` and `tokens`.

```powershell
extractum graph examples/auth-service --no-research
```

What the briefing actually wrote — first the project's own words, then the
structure those words sit in:

```text
## this project
- Small login toolkit. Session tokens are minted after a password check.  `README.md#L1-10`
- enter `auth` → `authpkg.cli:main` — Console entry for a one-shot login.
- `src/authpkg/tokens.py` — Mint and verify opaque session tokens.

## architecture
- hub `src/authpkg/tokens.py` importers=3 imports=0
- hub `src/authpkg/login.py` importers=3 imports=1
- package `authpkg` files=4

## predict (if this file changes, these files move)
- `src/authpkg/tokens.py` → `src/authpkg/__init__.py`, `src/authpkg/login.py`,
  `tests/test_login.py`, `src/authpkg/cli.py`

## entry
- `auth` → `authpkg.cli:main` stance=ok

## tests
- `tests/test_login.py` tests `src/authpkg/login.py`
- `tests/test_login.py` tests `src/authpkg/tokens.py`
```

There is no git history in the fixture, so `## recent` is omitted when there
are no commits to count.

Full map: [`examples/snapshots/auth-service/context_map.md`](../examples/snapshots/auth-service/context_map.md).

---

## 2. A dataset — `sales-dataset`

CSV is text. Parquet is `data`. A notebook and a schema sit beside them. The
packing-station photograph is generated; the README's alt text is what names it.

![warehouse packing station](../examples/sales-dataset/assets/warehouse-floor.png)

```powershell
extractum graph examples/sales-dataset --no-research
```

Pages include the table itself, not a paraphrase of the filename:

```text
- `data/orders.csv#L1-13` orders.csv — order_id,sku,qty,region,shipped_at,status 1001,WID-10,…
- `data/returns.csv#L1-3` returns.csv — return_id,order_id,sku,qty,region,reason …
- `notebooks/explore.ipynb#L1-16` explore.ipynb — # Explore orders …
```

Parquet cells are not parsed. The README link attributes the file:

```text
- resolved `data/orders.parquet` via link in `README.md#L1-15`
- resolved `assets/warehouse-floor.png` via alt in `README.md#L1-15`
- insufficient `assets/warehouse-floor.png` — a single frame carries no motion evidence
```

Coverage counts every file:

```text
- files: 7 indexed / 7 seen
  - text: 4   image: 1   data: 1   notebook: 1
```

The photo still gets a visual scaffold (scene + surroundings). Motion stays
`insufficient`. Map:
[`examples/snapshots/sales-dataset/visual/assets_warehouse-floor.png/context_map.md`](../examples/snapshots/sales-dataset/visual/assets_warehouse-floor.png/context_map.md).

---

## 3. Images and a clip — `lab-bench`

Two generated stills, plus `drop.mp4` (written by `run_all.py` when OpenCV is
present). Each asset has its own scaffold.

![steel sphere and brass cube on a workbench](../examples/lab-bench/assets/lab-bench.png)

![orange sphere above a gray studio floor](../examples/lab-bench/assets/drop-still.png)

```powershell
extractum visual examples/lab-bench/assets/lab-bench.png
extractum graph examples/lab-bench --no-research
```

A still is still a map. From the workbench scaffold:

```text
# extractum visual scaffold — assets/lab-bench.png
## scene
- caption source=`reference:README.md#L1-17` — a steel sphere and a brass cube
  on a wooden laboratory workbench
- motion: insufficient — a single frame carries no track

## surroundings
- top-left brightness=78.8 …
- center brightness=117.13 …
- bottom-left … ground
```

The drop still is the same kind of reading: scene and lighting, no invented
trajectory. The clip is where predicted landing comes from:

```text
- `assets/drop.mp4` video … camera=camera.rest objects=4
  - predict `object:0` mode=ballistic events=['ground_contact'] stance=ok
```

`object:0` is a tracked blob, not “the orange sphere.” Identity stays
`insufficient`. Fragments of one marker can appear as more than one object;
Extractum does not merge them.

| Asset | Load first |
| --- | --- |
| Workbench still | [`snapshots/lab-bench/visual/assets_lab-bench.png/context_map.md`](../examples/snapshots/lab-bench/visual/assets_lab-bench.png/context_map.md) |
| Drop still | [`snapshots/lab-bench/visual/assets_drop-still.png/context_map.md`](../examples/snapshots/lab-bench/visual/assets_drop-still.png/context_map.md) |
| Drop clip | [`snapshots/lab-bench/visual/assets_drop.mp4/context_map.md`](../examples/snapshots/lab-bench/visual/assets_drop.mp4/context_map.md) |

---

## 4. A mixed tree — `mixed-atlas`

Code, CSV, a generated photo, an npy snapshot, and a zip. The coverage
section is the point.

```powershell
extractum graph examples/mixed-atlas --no-research
```

```text
## symbols
- `load_metrics` fn `src/ingest.py:9`
- `main` fn `src/ingest.py:14`

## pages
- `data/metrics.csv#L1-4` metrics.csv — day,region,latency_ms,errors …
- `data/metrics.npy#p1` numeric metrics snapshot
- `artifacts/release.zip#p1` shipped CLI archive

## provenance
- resolved `artifacts/release.zip` via link in `README.md#L1-15`
- resolved `data/metrics.npy` via link in `README.md#L1-15`
```

The zip is listed, not unpacked as prose. The npy is typed and attributed from
the README — its cells are not invented.

---

## 5. A cancer panel — `brca-panel`

This is the case for FASTA plus grounded peripheral context. A two-gene teaching
panel (`BRCA1`, `TP53`) ships short public RefSeq CDS prefixes — not a full
transcript, not a diagnostic. One run writes the sequences as citeable pages
and then asks the public web whether those **same names** exist.

```powershell
extractum graph examples/brca-panel
```

The snapshot used recorded Wikipedia / NCBI / Europe PMC responses
(`examples/fixtures/brca-panel/`, outside the project tree) so it stays
reproducible offline. Live runs hit those APIs unless `EXTRACTUM_DISABLE_WEB=1`.

`## this project` is the science the tree already stated. Then the same
eight semantic layers on every tree — entities, roles, grain, schema,
composition, mechanism, limits, questions — plus semantics, elements,
associations, and causal. Degree 3 when a sentence came from Wikipedia or
NCBI rather than these files.

```text
## this project
- This folder is a two-gene hereditary cancer panel: short public RefSeq CDS
  prefixes for BRCA1 and TP53. BRCA1 is a caretaker gene that repairs DNA.

## semantics
- BRCA1 — a caretaker gene (responsible for repairing DNA) … stance=external degree=3
- BRCA1 NM_007294.4 — NM_007294.4 BRCA1 Homo sapiens … (observed FASTA defline)

## elements
- sequence `data/panel.fa#L1-3` BRCA1 NM_007294.4 — length=80 DNA
- table `data/variants.csv` gene=BRCA1, accession=NM_007294.4, …

## associations
- BRCA1 / NM_007294.4 in `data/variants.csv` refers to the BRCA1 FASTA record
- BRCA1 on `data/panel.fa#L1-3` is discussed by BRCA1: caretaker gene …

## causal
- If BRCA1 is damaged by a BRCA1 mutation → damaged DNA is not repaired …
  stance=external degree=3
```

`## sequences` still lists the measured records. `## peripheral` prints the
extract, not “validates TERM”. Degree 3. A Wikipedia page about BRCA1 does
not prove this 80-base fragment is that locus.

```text
## peripheral (external, grounded)
- `BRCA1` on `data/panel.fa#L1-3`: BRCA1 is a caretaker gene …
  https://en.wikipedia.org/wiki/BRCA1 stance=external degree=3
- web hits are peripheral context; they do not prove sequence identity
```

That is the acceleration: an agent reads the fragment, what the names mean,
what sits next to them, and which causes the sources already stated — without
inventing a clinical call from the bases.

Full map: [`examples/snapshots/brca-panel/context_map.md`](../examples/snapshots/brca-panel/context_map.md).

```text
- files: 7 indexed / 7 seen
  - text: 3   archive: 1   image: 1   data: 1   code: 1
```

---

## What to take from this

| You have | Extractum writes | You load |
| --- | --- | --- |
| Any project | a briefing from *these* files, plus what they do not explain | `.extractum/context_map.md` → `## this project` |
| A package | imports, symbols, entries, tests, blast radius | the same map |
| CSV / notebook | the rows and cells as pages | the same map, then cite `page:data/orders.csv#L1-13` |
| Parquet / npy / zip | type + size, then an attribution if the README links it | coverage + provenance |
| A photograph | a visual scaffold (scene, surroundings) | `.extractum/visual/<asset>/context_map.md` |
| A clip | objects, camera, predicted landing | that asset's visual map |
| FASTA | one page per record (header, length, alphabet, GC) | `## sequences`, then `page:data/panel.fa#L1-3` |
| A gene / accession the project already named | grounded Wikipedia / NCBI / papers | `## peripheral` — degree 3, not identity |

Do not start from `search` / `rag`. Filename is not a caption. A pixel is not a
metre. `insufficient` is a finding with a reason.

After the map: MCP `rlm_window` / `extractum repl` to grep and get one id.
Do not paste `context.md`. See [MCP.md](MCP.md) and [rlm.md](rlm.md).

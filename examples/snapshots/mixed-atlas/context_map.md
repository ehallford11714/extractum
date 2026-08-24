# context map — mixed-atlas
root: examples/mixed-atlas
domain: software (software) stance=ok
modalities: {'text': 3, 'archive': 1, 'image': 1, 'data': 1, 'code': 1}
purpose: enrich this project; every explanation is from these files

## this project
- A mixed tree: a small ingest script, a metrics CSV, a packing-station photo, and a release zip.  `README.md#L1-15`
- The [numeric metrics snapshot](data/metrics.npy) is `data`, not a table of invented cells.  `README.md#L1-15`
- Ingest reads `data/metrics.csv`.  `notes.md#L1-5`
- The zip under `artifacts/` is the shipped CLI, not the dataset.  `notes.md#L1-5`

## entities
- `load_metrics` fn `src/ingest.py`  `file:src/ingest.py`
- `main` fn `src/ingest.py`  `file:src/ingest.py`
- `assets/warehouse-floor.png` image — the warehouse packing station used as the ingest fixture  `assets/warehouse-floor.png#p1`

## grain
- `artifacts/release.zip` typed via link in `README.md#L1-15` — contents not parsed stance=derived degree=1  `README.md#L1-15`
- `assets/warehouse-floor.png` typed via alt in `README.md#L1-15` — contents not parsed stance=derived degree=1  `README.md#L1-15`
- `data/metrics.npy` typed via link in `README.md#L1-15` — contents not parsed stance=derived degree=1  `README.md#L1-15`

## schema
- table `data/metrics.csv` columns: `day`, `region`, `latency_ms`, `errors`  `data/metrics.csv#L1-4`

## elements
- table `data/metrics.csv` day=2026-04-01, region=west, latency_ms=42, errors=0  `data/metrics.csv#L1-4`
- table `data/metrics.csv` day=2026-04-02, region=east, latency_ms=55, errors=1  `data/metrics.csv#L1-4`
- table `data/metrics.csv` day=2026-04-03, region=west, latency_ms=39, errors=0  `data/metrics.csv#L1-4`

## composition
- table `data/metrics.csv` ⊃ 3 row(s) stance=derived degree=1
- project ⊃ 7 file(s) (text=3, archive=1, image=1, data=1, code=1) stance=derived degree=1

## limits
- filename is not a caption; a single frame is not motion stance=derived degree=1
- import resolution is a rule, not a runtime guarantee stance=derived degree=1
- insufficient `assets/warehouse-floor.png` — a single frame carries no motion evidence, so camera and objects cannot be read

## questions
- answered: `load_metrics`, `main`, `assets/warehouse-floor.png` stance=derived degree=1
- answered: table/column meanings cited in schema or headers stance=derived degree=1  `data/metrics.csv#L1-4`
- insufficient: cells of opaque formats (parquet / npy / zip)
- insufficient: object identity and motion on a still
- insufficient: why a line exists (silent git / no history)

## architecture
- insufficient: no internal imports resolved

## predict (if this file changes, these files move)
- insufficient: no reverse-import walk

## symbols
- `load_metrics` fn `src/ingest.py:9`
- `main` fn `src/ingest.py:14`

## entry
- insufficient: no console scripts or __main__

## tests
- insufficient: no test-to-subject imports

## image captions
- `assets/warehouse-floor.png#p1` source=`reference:README.md#L1-15` stance=`ok` — the warehouse packing station used as the ingest fixture

## visual (physics + objects)
- `assets/warehouse-floor.png` photo backend=`extractum-cv2` frames=1 shots=1 camera=camera.rest objects=0 movers=0 interactions=0 map=`.extractum/visual/assets_warehouse-floor.png/context_map.md`
  - surroundings: top-left=72.89, top=94.87, top-right=63.82, left=90.8, center=138.08, right=80.39

## coverage (every file, including the unreadable ones)
- files: 7 indexed / 7 seen
- readable: 7  opaque: 0
  - text: 3 file(s), 3 read, 0 opaque
  - archive: 1 file(s), 1 read, 0 opaque
  - image: 1 file(s), 1 read, 0 opaque
  - data: 1 file(s), 1 read, 0 opaque
  - code: 1 file(s), 1 read, 0 opaque

## provenance
- degree = steps from the asset; 0 observed → 3 external
- degrees: derived=85, attributed=6, observed=4
- second pass: resolved=3 unresolved=1
  - resolved `artifacts/release.zip` via link in `README.md#L1-15`
  - resolved `assets/warehouse-floor.png` via alt in `README.md#L1-15`
  - resolved `data/metrics.npy` via link in `README.md#L1-15`
  - insufficient `assets/warehouse-floor.png` — a single frame carries no motion evidence, so camera and objects cannot be read

Do not start from RAG or PageIndex.
Falsifier: not in index / insufficient.
Complete net: `.extractum/context.md`.
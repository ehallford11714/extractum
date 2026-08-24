# context map — sales-dataset
root: examples/sales-dataset
domain: mixed/data/software (mixed/data/software) stance=ok
modalities: {'text': 4, 'image': 1, 'data': 1, 'notebook': 1}
purpose: enrich this project; every explanation is from these files

## this project
- Quarterly units shipped by region.  `README.md#L1-15`
- The canonical table is `data/orders.csv`.  `README.md#L1-15`
- Parquet is `data` — opaque, then resolved from this README as `attributed` if the second pass can see the link.  `README.md#L1-15`
- | Path | What it is | | --- | --- | | `data/orders.csv` | shipped orders (read) | | `data/returns.csv` | returned units (read) | | `data/orders.parquet` | columnar snapshot (typed, not parsed) | | `notebooks/explore.ipynb` | group-by sketc…  `README.md#L16-25`

## entities
- `assets/warehouse-floor.png` image — warehouse packing station  `assets/warehouse-floor.png#p1`

## grain
- `assets/warehouse-floor.png` typed via alt in `README.md#L1-15` — contents not parsed stance=derived degree=1  `README.md#L1-15`
- `data/orders.parquet` typed via link in `README.md#L1-15` — contents not parsed stance=derived degree=1  `README.md#L1-15`

## schema
- `order_id` — shipment identifier  `schema.md#L3-13`
- `sku` — stock keeping unit  `schema.md#L3-13`
- `qty` — units in the carton  `schema.md#L3-13`
- `region` — west / east / south / north  `schema.md#L3-13`
- `shipped_at` — calendar day the carton left  `schema.md#L3-13`
- `status` — shipped, held, or returned  `schema.md#L3-13`
- `return_id` — return ticket  `schema.md#L14-20`
- `order_id` — originating shipment  `schema.md#L14-20`

## elements
- table `data/orders.csv` order_id=1001, sku=WID-10, qty=4, region=west, shipped_at=2026-01-08, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1002, sku=WID-10, qty=2, region=east, shipped_at=2026-01-09, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1003, sku=WID-22, qty=1, region=west, shipped_at=2026-01-11, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1004, sku=WID-10, qty=8, region=south, shipped_at=2026-01-14, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1005, sku=WID-40, qty=3, region=east, shipped_at=2026-02-02, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1006, sku=WID-22, qty=5, region=north, shipped_at=2026-02-06, status=shipped  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1007, sku=WID-10, qty=2, region=west, shipped_at=2026-02-18, status=held  `data/orders.csv#L1-13`
- table `data/orders.csv` order_id=1008, sku=WID-40, qty=1, region=south, shipped_at=2026-03-01, status=shipped  `data/orders.csv#L1-13`

## composition
- table `data/orders.csv` ⊃ 8 row(s) stance=derived degree=1
- `data/orders.csv` — shipped orders (read)  `README.md#L16-25`
- `data/returns.csv` — returned units (read)  `README.md#L16-25`
- `data/orders.parquet` — columnar snapshot (typed, not parsed)  `README.md#L16-25`
- `notebooks/explore.ipynb` — group-by sketch  `README.md#L16-25`
- `schema.md` — column dictionary  `README.md#L16-25`
- `assets/warehouse-floor.png` — packing station photograph  `README.md#L16-25`
- project ⊃ 7 file(s) (text=4, image=1, data=1, notebook=1) stance=derived degree=1

## mechanism
- Parquet is `data` — opaque — resolved from this README as `attributed` if the second pass can see the link  `README.md#L1-15`

## limits
- filename is not a caption; a single frame is not motion stance=derived degree=1
- insufficient `assets/warehouse-floor.png` — a single frame carries no motion evidence, so camera and objects cannot be read

## questions
- answered: `assets/warehouse-floor.png` stance=derived degree=1
- answered: table/column meanings cited in schema or headers stance=derived degree=1  `schema.md#L3-13`
- insufficient: cells of opaque formats (parquet / npy / zip)
- insufficient: object identity and motion on a still

## image captions
- `assets/warehouse-floor.png#p1` source=`reference:README.md#L1-15` stance=`ok` — warehouse packing station

## visual (physics + objects)
- `assets/warehouse-floor.png` photo backend=`extractum-cv2` frames=1 shots=1 camera=camera.rest objects=0 movers=0 interactions=0 map=`.extractum/visual/assets_warehouse-floor.png/context_map.md`
  - surroundings: top-left=72.89, top=94.87, top-right=63.82, left=90.8, center=138.08, right=80.39

## coverage (every file, including the unreadable ones)
- files: 7 indexed / 7 seen
- readable: 7  opaque: 0
  - text: 4 file(s), 4 read, 0 opaque
  - image: 1 file(s), 1 read, 0 opaque
  - data: 1 file(s), 1 read, 0 opaque
  - notebook: 1 file(s), 1 read, 0 opaque

## provenance
- degree = steps from the asset; 0 observed → 3 external
- degrees: derived=91, attributed=3, observed=1
- second pass: resolved=2 unresolved=1
  - resolved `assets/warehouse-floor.png` via alt in `README.md#L1-15`
  - resolved `data/orders.parquet` via link in `README.md#L1-15`
  - insufficient `assets/warehouse-floor.png` — a single frame carries no motion evidence, so camera and objects cannot be read

Do not start from RAG or PageIndex.
Falsifier: not in index / insufficient.
Complete net: `.extractum/context.md`.
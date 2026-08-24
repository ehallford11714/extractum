# context map — lab-bench
root: examples/lab-bench
domain: research/biology (research/biology) stance=ok
modalities: {'text': 3, 'image': 2, 'video': 1}
purpose: enrich this project; every explanation is from these files

## this project
- A still only has scene and surroundings; motion stays `insufficient`.  `README.md#L1-17`
- an orange sphere above a gray studio floor  `assets/drop-still.caption#L1-1`
- a steel sphere and a brass cube on a wooden laboratory workbench under a desk lamp  `assets/lab-bench.caption#L1-1`

## entities
- `assets/drop-still.png` image — an orange sphere above a gray studio floor  `assets/drop-still.png#p1`
- `assets/drop.mp4` video — video 18 frames · camera camera.rest · 1 shot(s) · 4 object(s) · rigid object.f…  `assets/drop.mp4#p1`
- `assets/lab-bench.png` image — a steel sphere and a brass cube on a wooden laboratory workbench  `assets/lab-bench.png#p1`

## grain
- `assets/drop-still.png` typed via alt in `README.md#L1-17` — contents not parsed stance=derived degree=1  `README.md#L1-17`
- `assets/lab-bench.png` typed via alt in `README.md#L1-17` — contents not parsed stance=derived degree=1  `README.md#L1-17`

## composition
- project ⊃ 6 file(s) (text=3, image=2, video=1) stance=derived degree=1

## limits
- filename is not a caption; a single frame is not motion stance=derived degree=1
- insufficient `assets/drop-still.png` — a single frame carries no motion evidence, so camera and objects cannot be read
- insufficient `assets/lab-bench.png` — a single frame carries no motion evidence, so camera and objects cannot be read

## questions
- answered: `assets/drop-still.png`, `assets/drop.mp4`, `assets/lab-bench.png` stance=derived degree=1
- insufficient: cells of opaque formats (parquet / npy / zip)
- insufficient: object identity and motion on a still

## pages
- `README.md#L1-17` Lab bench (visual) — # Lab bench (visual) Two stills. Extractum does not invent motion from a filename. Each image gets its own scaffold at …
- `assets/drop-still.caption#L1-1` drop-still.caption — an orange sphere above a gray studio floor
- `assets/lab-bench.caption#L1-1` lab-bench.caption — a steel sphere and a brass cube on a wooden laboratory workbench under a desk lamp
- `assets/drop-still.png#p1` an orange sphere above a gray studio floor — an orange sphere above a gray studio floor
- `assets/drop.mp4#p1` drop — video 18 frames · camera camera.rest · 1 shot(s) · 4 object(s) · rigid object.fall · rigid object.fall · rigid object.f…
- `assets/lab-bench.png#p1` a steel sphere and a brass cube on a wooden laboratory work… — a steel sphere and a brass cube on a wooden laboratory workbench

## image captions
- `assets/drop-still.png#p1` source=`reference:README.md#L1-17` stance=`ok` — an orange sphere above a gray studio floor
- `assets/lab-bench.png#p1` source=`reference:README.md#L1-17` stance=`ok` — a steel sphere and a brass cube on a wooden laboratory workbench

## visual (physics + objects)
- `assets/drop-still.png` photo backend=`extractum-cv2` frames=1 shots=1 camera=camera.rest objects=0 movers=0 interactions=0 map=`.extractum/visual/assets_drop-still.png/context_map.md`
  - surroundings: top-left=24.96, top=36.56, top-right=28.21, left=29.85, center=42.52, right=32.77
- `assets/drop.mp4` video backend=`extractum-cv2` frames=18 shots=1 camera=camera.rest objects=4 movers=4 interactions=12 map=`.extractum/visual/assets_drop.mp4/context_map.md`
  - surroundings: top-left=76.48, top=69.73, top-right=67.65, left=72.33, center=66.85, right=68.32
  - predict `object:0` mode=ballistic events=['ground_contact'] stance=ok
  - predict `object:1` mode=ballistic events=['ground_contact'] stance=ok
  - predict `object:2` mode=rest events=[] stance=ok
  - predict `object:3` mode=linear events=[] stance=ok
- `assets/lab-bench.png` photo backend=`extractum-cv2` frames=1 shots=1 camera=camera.rest objects=0 movers=0 interactions=0 map=`.extractum/visual/assets_lab-bench.png/context_map.md`
  - surroundings: top-left=78.8, top=92.22, top-right=59.63, left=72.34, center=117.13, right=94.16

## coverage (every file, including the unreadable ones)
- files: 6 indexed / 6 seen
- readable: 6  opaque: 0
  - text: 3 file(s), 3 read, 0 opaque
  - image: 2 file(s), 2 read, 0 opaque
  - video: 1 file(s), 1 read, 0 opaque

## provenance
- degree = steps from the asset; 0 observed → 3 external
- degrees: derived=121, attributed=12, observed=3, external=2
- second pass: resolved=2 unresolved=2
  - resolved `assets/drop-still.png` via alt in `README.md#L1-17`
  - resolved `assets/lab-bench.png` via alt in `README.md#L1-17`
  - insufficient `assets/drop-still.png` — a single frame carries no motion evidence, so camera and objects cannot be read
  - insufficient `assets/lab-bench.png` — a single frame carries no motion evidence, so camera and objects cannot be read

Do not start from RAG or PageIndex.
Falsifier: not in index / insufficient.
Complete net: `.extractum/context.md`.
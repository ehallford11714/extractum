# extractum visual scaffold — assets/warehouse-floor.png
modality: photo  backend: extractum-cv2  frames: 1  fps: 1.0  duration: 1.0s  size: [1536, 1024]
camera: camera.rest speed=0.0 stance=insufficient
objects: 0  movers: 0  structures: 3

This map is the scaffold for the asset. Motion labels are camera-relative; predictions are image-space (where a thing lands in frame). No metres.

## scene
- space aspect=1.5 ground_y=0.72 units=image-normalized
- lighting mean=94.44 stable=True
- caption source=`reference:README.md#L1-15` — the warehouse packing station used as the ingest fixture
- motion: insufficient — a single frame carries no track

## surroundings
- `visual:assets_warehouse-floor.png:region:0-0` top-left brightness=72.89 edges=0.0389
- `visual:assets_warehouse-floor.png:region:0-1` top brightness=94.87 edges=0.0398
- `visual:assets_warehouse-floor.png:region:0-2` top-right brightness=63.82 edges=0.0973
- `visual:assets_warehouse-floor.png:region:1-0` left brightness=90.8 edges=0.0178
- `visual:assets_warehouse-floor.png:region:1-1` center brightness=138.08 edges=0.0206
- `visual:assets_warehouse-floor.png:region:1-2` right brightness=80.39 edges=0.051
- `visual:assets_warehouse-floor.png:region:2-0` bottom-left brightness=86.91 edges=0.0287 ground
- `visual:assets_warehouse-floor.png:region:2-1` bottom brightness=115.44 edges=0.0442 ground
- `visual:assets_warehouse-floor.png:region:2-2` bottom-right brightness=106.66 edges=0.0467 ground
- `visual:assets_warehouse-floor.png:salient:0` salient uv=[0.9655, 0.5732] stance=insufficient (a corner, not a thing)
- `visual:assets_warehouse-floor.png:salient:1` salient uv=[0.4447, 0.6289] stance=insufficient (a corner, not a thing)
- `visual:assets_warehouse-floor.png:salient:2` salient uv=[0.4727, 0.9072] stance=insufficient (a corner, not a thing)
- `visual:assets_warehouse-floor.png:salient:3` salient uv=[0.7741, 0.624] stance=insufficient (a corner, not a thing)
- `visual:assets_warehouse-floor.png:salient:4` salient uv=[0.4622, 0.9688] stance=insufficient (a corner, not a thing)
- `visual:assets_warehouse-floor.png:salient:5` salient uv=[0.3457, 0.5957] stance=insufficient (a corner, not a thing)

## objects
- insufficient: no coherent motion clusters observed — stills have no tracks

## predict (where it lands in frame)
- insufficient: a still has no rollout — camera and objects stay at rest

## camera
- `visual:assets_warehouse-floor.png:e:camera` camera.rest speed=0.0 stability=0.0 stance=insufficient
- reason: a single frame carries no motion evidence

## shots
- `visual:assets_warehouse-floor.png:shot:0` still · 1 frame
- `visual:assets_warehouse-floor.png:shot:0` frames=0-0 windows=None

## structures
- `visual:assets_warehouse-floor.png:structure:0` structure bbox=[0.0, 0.0, 1.0, 1.0]
- `visual:assets_warehouse-floor.png:structure:1` structure bbox=[0.5375, 0.4789, 1.0, 1.0]
- `visual:assets_warehouse-floor.png:structure:2` structure bbox=[0.5969, 0.9343, 0.85, 1.0]

## interactions
- insufficient: no shared-frame relations observed

## physics
- gravity=[0.0, 1.0] stance=prior magnitude=insufficient
- ground_y=0.72 stance=insufficient  scale=insufficient (image-normalized)

## claims
- Camera motion reads as camera.rest  evidence=visual:assets_warehouse-floor.png:e:camera,visual:assets_warehouse-floor.png:v:camera  falsifier=not observed / insufficient
- Still frame — no motion evidence  evidence=visual:assets_warehouse-floor.png:world  falsifier=not observed / insufficient

Falsifier: not observed / insufficient.
Complete net: `.extractum/visual/assets_warehouse-floor.png/context.md`. This scaffold: `.extractum/visual/assets_warehouse-floor.png/context_map.md`.
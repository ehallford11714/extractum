# extractum visual scaffold — assets/drop-still.png
modality: photo  backend: extractum-cv2  frames: 1  fps: 1.0  duration: 1.0s  size: [1536, 1024]
camera: camera.rest speed=0.0 stance=insufficient
objects: 0  movers: 0  structures: 1

This map is the scaffold for the asset. Motion labels are camera-relative; predictions are image-space (where a thing lands in frame). No metres.

## scene
- space aspect=1.5 ground_y=0.72 units=image-normalized
- lighting mean=49.84 stable=True
- caption source=`reference:README.md#L1-17` — an orange sphere above a gray studio floor
- motion: insufficient — a single frame carries no track

## surroundings
- `visual:assets_drop-still.png:region:0-0` top-left brightness=24.96 edges=0.0047
- `visual:assets_drop-still.png:region:0-1` top brightness=36.56 edges=0.0151
- `visual:assets_drop-still.png:region:0-2` top-right brightness=28.21 edges=0.0
- `visual:assets_drop-still.png:region:1-0` left brightness=29.85 edges=0.0019
- `visual:assets_drop-still.png:region:1-1` center brightness=42.52 edges=0.0018
- `visual:assets_drop-still.png:region:1-2` right brightness=32.77 edges=0.0
- `visual:assets_drop-still.png:region:2-0` bottom-left brightness=68.32 edges=0.0025 ground
- `visual:assets_drop-still.png:region:2-1` bottom brightness=97.91 edges=0.0101 ground
- `visual:assets_drop-still.png:region:2-2` bottom-right brightness=87.18 edges=0.0057 ground
- `visual:assets_drop-still.png:salient:0` salient uv=[0.3496, 0.2793] stance=insufficient (a corner, not a thing)
- `visual:assets_drop-still.png:salient:1` salient uv=[0.3314, 0.3164] stance=insufficient (a corner, not a thing)
- `visual:assets_drop-still.png:salient:2` salient uv=[0.332, 0.2842] stance=insufficient (a corner, not a thing)
- `visual:assets_drop-still.png:salient:3` salient uv=[0.3392, 0.2793] stance=insufficient (a corner, not a thing)
- `visual:assets_drop-still.png:salient:4` salient uv=[0.3685, 0.3164] stance=insufficient (a corner, not a thing)
- `visual:assets_drop-still.png:salient:5` salient uv=[0.3555, 0.292] stance=insufficient (a corner, not a thing)

## objects
- insufficient: no coherent motion clusters observed — stills have no tracks

## predict (where it lands in frame)
- insufficient: a still has no rollout — camera and objects stay at rest

## camera
- `visual:assets_drop-still.png:e:camera` camera.rest speed=0.0 stability=0.0 stance=insufficient
- reason: a single frame carries no motion evidence

## shots
- `visual:assets_drop-still.png:shot:0` still · 1 frame
- `visual:assets_drop-still.png:shot:0` frames=0-0 windows=None

## structures
- `visual:assets_drop-still.png:structure:0` structure bbox=[0.2031, 0.1784, 0.4125, 0.493]

## interactions
- insufficient: no shared-frame relations observed

## physics
- gravity=[0.0, 1.0] stance=prior magnitude=insufficient
- ground_y=0.72 stance=insufficient  scale=insufficient (image-normalized)

## claims
- Camera motion reads as camera.rest  evidence=visual:assets_drop-still.png:e:camera,visual:assets_drop-still.png:v:camera  falsifier=not observed / insufficient
- Still frame — no motion evidence  evidence=visual:assets_drop-still.png:world  falsifier=not observed / insufficient

Falsifier: not observed / insufficient.
Complete net: `.extractum/visual/assets_drop-still.png/context.md`. This scaffold: `.extractum/visual/assets_drop-still.png/context_map.md`.
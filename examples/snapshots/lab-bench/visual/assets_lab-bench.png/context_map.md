# extractum visual scaffold — assets/lab-bench.png
modality: photo  backend: extractum-cv2  frames: 1  fps: 1.0  duration: 1.0s  size: [1536, 1024]
camera: camera.rest speed=0.0 stance=insufficient
objects: 0  movers: 0  structures: 6

This map is the scaffold for the asset. Motion labels are camera-relative; predictions are image-space (where a thing lands in frame). No metres.

## scene
- space aspect=1.5 ground_y=0.72 units=image-normalized
- lighting mean=73.11 stable=True
- caption source=`reference:README.md#L1-17` — a steel sphere and a brass cube on a wooden laboratory workbench
- motion: insufficient — a single frame carries no track

## surroundings
- `visual:assets_lab-bench.png:region:0-0` top-left brightness=78.8 edges=0.0119
- `visual:assets_lab-bench.png:region:0-1` top brightness=92.22 edges=0.0016
- `visual:assets_lab-bench.png:region:0-2` top-right brightness=59.63 edges=0.0075
- `visual:assets_lab-bench.png:region:1-0` left brightness=72.34 edges=0.0265
- `visual:assets_lab-bench.png:region:1-1` center brightness=117.13 edges=0.0366
- `visual:assets_lab-bench.png:region:1-2` right brightness=94.16 edges=0.0285
- `visual:assets_lab-bench.png:region:2-0` bottom-left brightness=41.91 edges=0.0 ground
- `visual:assets_lab-bench.png:region:2-1` bottom brightness=54.97 edges=0.0 ground
- `visual:assets_lab-bench.png:region:2-2` bottom-right brightness=47.06 edges=0.0 ground
- `visual:assets_lab-bench.png:salient:0` salient uv=[0.7461, 0.3936] stance=insufficient (a corner, not a thing)
- `visual:assets_lab-bench.png:salient:1` salient uv=[0.6491, 0.3945] stance=insufficient (a corner, not a thing)
- `visual:assets_lab-bench.png:salient:2` salient uv=[0.7051, 0.4287] stance=insufficient (a corner, not a thing)
- `visual:assets_lab-bench.png:salient:3` salient uv=[0.2826, 0.5312] stance=insufficient (a corner, not a thing)
- `visual:assets_lab-bench.png:salient:4` salient uv=[0.5612, 0.5488] stance=insufficient (a corner, not a thing)
- `visual:assets_lab-bench.png:salient:5` salient uv=[0.7832, 0.1553] stance=insufficient (a corner, not a thing)

## objects
- insufficient: no coherent motion clusters observed — stills have no tracks

## predict (where it lands in frame)
- insufficient: a still has no rollout — camera and objects stay at rest

## camera
- `visual:assets_lab-bench.png:e:camera` camera.rest speed=0.0 stability=0.0 stance=insufficient
- reason: a single frame carries no motion evidence

## shots
- `visual:assets_lab-bench.png:shot:0` still · 1 frame
- `visual:assets_lab-bench.png:shot:0` frames=0-0 windows=None

## structures
- `visual:assets_lab-bench.png:structure:0` structure bbox=[0.0, 0.2113, 1.0, 0.5962]
- `visual:assets_lab-bench.png:structure:1` structure bbox=[0.6031, 0.0, 1.0, 0.3099]
- `visual:assets_lab-bench.png:structure:2` structure bbox=[0.0, 0.0188, 0.5188, 0.0423]
- `visual:assets_lab-bench.png:structure:3` structure bbox=[0.4813, 0.2254, 0.6781, 0.2911]
- `visual:assets_lab-bench.png:structure:4` structure bbox=[0.8688, 0.2207, 1.0, 0.2676]
- `visual:assets_lab-bench.png:structure:5` structure bbox=[0.4719, 0.446, 0.5437, 0.5258]

## interactions
- insufficient: no shared-frame relations observed

## physics
- gravity=[0.0, 1.0] stance=prior magnitude=insufficient
- ground_y=0.72 stance=insufficient  scale=insufficient (image-normalized)

## claims
- Camera motion reads as camera.rest  evidence=visual:assets_lab-bench.png:e:camera,visual:assets_lab-bench.png:v:camera  falsifier=not observed / insufficient
- Still frame — no motion evidence  evidence=visual:assets_lab-bench.png:world  falsifier=not observed / insufficient

Falsifier: not observed / insufficient.
Complete net: `.extractum/visual/assets_lab-bench.png/context.md`. This scaffold: `.extractum/visual/assets_lab-bench.png/context_map.md`.
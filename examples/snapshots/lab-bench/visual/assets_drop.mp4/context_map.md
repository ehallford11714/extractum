# extractum visual scaffold — assets/drop.mp4
modality: video  backend: extractum-cv2  frames: 18  fps: 6.0  duration: 3.0s  size: [240, 180]
camera: camera.rest speed=0.0002 stance=ok
objects: 4  movers: 4  structures: 10

This map is the scaffold for the asset. Motion labels are camera-relative; predictions are image-space (where a thing lands in frame). No metres.

## scene
- space aspect=1.333 ground_y=0.72 units=image-normalized
- lighting mean=76.34 stable=True

## surroundings
- `visual:assets_drop.mp4:region:0-0` top-left brightness=76.48 edges=0.1202
- `visual:assets_drop.mp4:region:0-1` top brightness=69.73 edges=0.1002
- `visual:assets_drop.mp4:region:0-2` top-right brightness=67.65 edges=0.0825
- `visual:assets_drop.mp4:region:1-0` left brightness=72.33 edges=0.0931
- `visual:assets_drop.mp4:region:1-1` center brightness=66.85 edges=0.0437
- `visual:assets_drop.mp4:region:1-2` right brightness=68.32 edges=0.0915
- `visual:assets_drop.mp4:region:2-0` bottom-left brightness=87.59 edges=0.0431 ground
- `visual:assets_drop.mp4:region:2-1` bottom brightness=89.42 edges=0.0604 ground
- `visual:assets_drop.mp4:region:2-2` bottom-right brightness=88.65 edges=0.0669 ground
- `visual:assets_drop.mp4:salient:0` salient uv=[0.2583, 0.2722] stance=insufficient (a corner, not a thing)
- `visual:assets_drop.mp4:salient:1` salient uv=[0.3, 0.3167] stance=insufficient (a corner, not a thing)
- `visual:assets_drop.mp4:salient:2` salient uv=[0.325, 0.25] stance=insufficient (a corner, not a thing)
- `visual:assets_drop.mp4:salient:3` salient uv=[0.2542, 0.3444] stance=insufficient (a corner, not a thing)
- `visual:assets_drop.mp4:salient:4` salient uv=[0.3458, 0.3444] stance=insufficient (a corner, not a thing)
- `visual:assets_drop.mp4:salient:5` salient uv=[0.325, 0.5222] stance=insufficient (a corner, not a thing)

## objects
- `visual:assets_drop.mp4:object:0` rigid motion=object.fall speed_image=0.1377 speed_rel_camera=0.1374 heading=89.63 supported=False
- `visual:assets_drop.mp4:object:1` rigid motion=object.fall speed_image=0.1244 speed_rel_camera=0.1242 heading=89.86 supported=False
- `visual:assets_drop.mp4:object:2` rigid motion=object.fall speed_image=0.0567 speed_rel_camera=0.0565 heading=90.11 supported=True
- `visual:assets_drop.mp4:object:3` rigid motion=object.fall speed_image=0.028 speed_rel_camera=0.0278 heading=84.23 supported=False

## predict (where it lands in frame)
- `object:0` mode=ballistic events=['ground_contact'] stance=ok
  - ground_contact t=19 uv=[0.301, 0.6154]
- `object:1` mode=ballistic events=['ground_contact'] stance=ok
  - ground_contact t=19 uv=[0.3008, 0.6866]
- `object:2` mode=rest events=[] stance=ok
- `object:3` mode=linear events=[] stance=ok

## camera
- `visual:assets_drop.mp4:e:camera` camera.rest speed=0.0002 stability=0.819 stance=ok

## shots
- `visual:assets_drop.mp4:shot:0` frames=0-17 windows=None

## structures
- `visual:assets_drop.mp4:structure:0` structure bbox=[0.0, 0.7056, 1.0, 0.85]
- `visual:assets_drop.mp4:structure:1` structure bbox=[0.2375, 0.1556, 0.4042, 0.3667]
- `visual:assets_drop.mp4:structure:2` structure bbox=[0.2208, 0.4222, 0.3708, 0.6333]
- `visual:assets_drop.mp4:structure:3` structure bbox=[0.2458, 0.0167, 0.4042, 0.15]
- `visual:assets_drop.mp4:structure:4` structure bbox=[0.125, 0.2889, 0.225, 0.5556]
- `visual:assets_drop.mp4:structure:5` structure bbox=[0.7667, 0.6, 0.9083, 0.7722]

## interactions
- `visual:assets_drop.mp4:interaction:object:0:near:object:1` object:0 near object:1 d_min=0.019
- `visual:assets_drop.mp4:interaction:object:0:approaches:object:1` object:0 approaches object:1 d_min=0.019
- `visual:assets_drop.mp4:interaction:object:0:near:object:2` object:0 near object:2 d_min=0.0755
- `visual:assets_drop.mp4:interaction:object:0:approaches:object:2` object:0 approaches object:2 d_min=0.0755
- `visual:assets_drop.mp4:interaction:object:0:near:object:3` object:0 near object:3 d_min=0.127
- `visual:asse
…[truncated to budget]

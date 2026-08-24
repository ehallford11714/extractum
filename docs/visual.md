# Tutorial — visual intelligence

Extractum reads images and clips as **scenes**: what is around, what moves, and where it is going. This walks through one clip end to end.

## 1. Install

```powershell
pip install -e ".[video]"     # opencv-python, numpy
```

Without OpenCV, Extractum still runs but falls back to a coarse NumPy grid estimate and marks the results `insufficient`. If [`altervision`](https://github.com/ehallford11714/altervision) is installed, clips route to it and its net is merged in under the same file node.

## 2. Read one asset

```powershell
extractum visual assets/drop.mp4 --horizon 10
```

```json
{
  "path": "drop.mp4",
  "modality": "video",
  "backend": "extractum-cv2",
  "frames": 18,
  "duration_s": 3.0,
  "nodes": 69,
  "edges": 104,
  "objects": [
    {
      "id": "visual:drop.mp4:object:0",
      "model": "rigid",
      "identity": "insufficient",
      "bbox": [0.2287, 0.4306, 0.386, 0.7046],
      "motion": "object.fall",
      "kinematics": {"vx": 0.0004, "vy": 0.1308, "speed": 0.1308, "heading_deg": 89.82, "accel": 0.1072},
      "relative":   {"vx": 0.0004, "vy": 0.1305, "speed": 0.1305, "heading_deg": 89.83},
      "independent_of_camera": true,
      "supported": true,
      "permanence": "tracked",
      "prediction": {"mode": "linear", "horizon": 10, "events": ["ground_contact"], "stance": "ok"}
    }
  ],
  "predictions": [
    {"object": "object:0", "mode": "linear",
     "events": [{"kind": "ground_contact", "t": 18, "uv": [0.2911, 0.5784]}]}
  ]
}
```

Reading it: something rigid is falling almost straight down (`heading_deg` 89.8, where 90° is down), it is moving on its own rather than being dragged by the camera, and within 10 predicted frames it reaches the ground plane.

Add `--full` to print the whole net instead of the budgeted map.

## 3. What the numbers mean

| Field | Meaning |
| --- | --- |
| `speed`, `vx`, `vy` | Frame fractions per second — `0.13` is 13% of frame height per second |
| `heading_deg` | 0° right, 90° down, 180° left |
| `kinematics` | Raw image-space motion |
| `relative` | Same motion with camera motion subtracted |
| `accel`, `curvature` | Change in speed and in direction along the track |
| `supported` | The track sits at or below the estimated ground plane |
| `permanence` | `tracked` if followed continuously, `reacquired` if stitched across a dropout |

There is **no metric scale**. Pixels cannot tell you meters, so Extractum never reports m/s and never asserts the magnitude of gravity — only its direction, as a prior.

## 4. The subgraph

Each asset produces a net that hangs off its file node by `depicts`:

```text
world
├── shot ──→ window ──→ camera
│                   └─→ object ──→ velocity
│                              ├─→ prediction ──→ contact
│                              └─→ interaction
├── structure   (static scene geometry)
├── region      (9-cell surroundings map)
└── physics     (gravity direction, ground plane)
```

Node ids are namespaced per asset, so `visual:assets_drop.mp4:object:0` never collides with another clip. Cite these ids rather than describing a thumbnail.

## 5. Whole project

```powershell
extractum map .
```

```json
{
  "visual": [
    {
      "path": "assets/drop.mp4",
      "modality": "video",
      "camera": "camera.rest",
      "camera_stance": "ok",
      "objects": 2,
      "movers": 2,
      "interactions": 2,
      "predictions": [
        {"object": "object:0", "mode": "linear", "events": ["ground_contact"], "stance": "ok"},
        {"object": "object:1", "mode": "rest", "events": [], "stance": "ok"}
      ],
      "map": ".extractum/visual/assets_drop.mp4/context_map.md",
      "stance": "ok"
    },
    {
      "path": "assets/still.png",
      "modality": "photo",
      "camera_stance": "insufficient",
      "objects": 0,
      "stance": "insufficient"
    }
  ]
}
```

The still is `insufficient` on camera and objects, and that is correct: one frame carries no motion evidence. It still gets a **visual scaffold** — scene, surroundings, objects, predicted landing — the same role the project map has for code. Motion stays `insufficient` with a reason; the map is not a one-liner.

Artifacts per asset:

```text
.extractum/visual/<asset>/physics.json      full observations
.extractum/visual/<asset>/context_map.md    visual scaffold — load this first
.extractum/visual/<asset>/context.md        complete citeable visual net
```

The project map's `## visual (physics + objects)` section points at these files. Do not treat that project heading as the complete visual briefing.
Query a visual id the same way as any other: MCP `rlm_get` / REPL `get(id)` — do not paste the visual `context.md`.

Flags: `--no-visual` skips visual analysis entirely, `--no-video` keeps images but skips clips, `--visual-max-frames N` caps sampling.

## 6. How the reading is made

1. **Sample** frames toward a target fps, so a long clip costs a bounded number of frames.
2. **Cut detection** — histogram correlation between neighbors splits the clip into shots, then into windows.
3. **Track** — pyramidal Lucas-Kanade follows corner features; lost features are re-seeded.
4. **Consensus** — the most common track velocity is taken as the static world. This is what the camera is doing.
5. **Cluster** — tracks that hold constant separation across shared frames belong to one rigid body. Separation, not average velocity, is the test, because points on an accelerating object do not share an average velocity.
6. **Stitch** — a cluster that reappears where the previous one was heading is the same object continuing, not a new one.
7. **Predict** — a rollout in image space: ballistic if the track shows downward acceleration, linear if steady, rest if slow, clamped at the ground plane.

## 7. Where it stays quiet

Consensus needs a background majority. In a featureless or near-fully-moving frame, no majority exists, so camera motion cannot be separated from subject motion. Extractum then reports `stance: insufficient` and downgrades object confidence rather than inventing a reading.

Likewise:

- `identity: insufficient` — a tracked blob is not a named thing. Only a detector (HOG people) sets `human`.
- `magnitude: insufficient` on gravity — direction is a prior, strength is unmeasurable without scale.
- Fast motion relative to object size outruns optical flow. Fragments that never share a frame stay separate objects; merging them would be a guess.

## 8. Verify locally

```powershell
pytest tests/test_visual.py -q
```

The suite is skipped automatically when OpenCV or NumPy is absent.

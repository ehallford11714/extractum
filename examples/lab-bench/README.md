# Lab bench (visual)

Two stills. Extractum does not invent motion from a filename. Each image gets
its own scaffold at `.extractum/visual/<asset>/context_map.md`.

![a steel sphere and a brass cube on a wooden laboratory workbench](assets/lab-bench.png)

![an orange sphere above a gray studio floor](assets/drop-still.png)

```text
extractum graph examples/lab-bench --no-research
extractum visual examples/lab-bench/assets/lab-bench.png
```

Load that asset's visual map first. Query ids with `rlm_get` / `get(id)`.

`assets/drop.mp4` (written by `examples/run_all.py` when OpenCV is present) is
the moving version of the orange sphere — that is where predicted landing
comes from. A still only has scene and surroundings; motion stays `insufficient`.

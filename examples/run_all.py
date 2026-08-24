"""Rebuild example artifacts: optional drop clip, then Extractum maps.

Usage (from the extractum repo root):

    python examples/run_all.py
"""

from __future__ import annotations

import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SNAPSHOTS = ROOT / "snapshots"


def _write_opaque_data() -> None:
    parquet = ROOT / "sales-dataset" / "data" / "orders.parquet"
    # Magic only — Extractum types this as data and does not parse cells.
    parquet.write_bytes(b"PAR1" + b"\x00" * 60)

    npy = ROOT / "mixed-atlas" / "data" / "metrics.npy"
    npy.write_bytes(b"\x93NUMPY" + b"\x01\x00" + b"\x00" * 54)

    zpath = ROOT / "mixed-atlas" / "artifacts" / "release.zip"
    zpath.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("LICENSE", "MIT\n")
        zf.writestr("bin/tool", "placeholder-binary\n")

    src = ROOT / "sales-dataset" / "assets" / "warehouse-floor.png"
    dest = ROOT / "mixed-atlas" / "assets" / "warehouse-floor.png"
    if src.is_file():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)


def _write_drop_clip() -> Path | None:
    """Orange square falling toward a gray floor — same idea as drop-still.png."""
    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
    except ImportError:
        return None
    dest = ROOT / "lab-bench" / "assets" / "drop.mp4"
    dest.parent.mkdir(parents=True, exist_ok=True)
    w, h, fps = 240, 180, 12.0
    writer = cv2.VideoWriter(str(dest), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not writer.isOpened():
        return None
    # Irregular static blobs, not a regular grid (grids slide under LK).
    rng = np.random.default_rng(7)
    bg = rng.integers(40, 90, size=(h, w, 3), dtype=np.uint8)
    for _ in range(60):
        bx = int(rng.integers(0, w - 10))
        by = int(rng.integers(0, h - 10))
        size = int(rng.integers(4, 9))
        bg[by : by + size, bx : bx + size] = int(rng.integers(130, 200))
    bg[150:, :] = 110
    marker = rng.integers(150, 245, size=(24, 24, 3), dtype=np.uint8)
    marker[::6, :] = 30
    marker[:, ::6] = 30
    for t in range(36):
        frame = bg.copy()
        y = min(int(10 + 0.09 * t * t), 126)
        frame[y : y + 24, 60:84] = marker
        writer.write(frame)
    writer.release()
    return dest


def _snapshot(project: Path) -> None:
    store = project / ".extractum"
    dest = SNAPSHOTS / project.name
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    def _copy_md(src: Path, target: Path) -> None:
        text = src.read_text(encoding="utf-8")
        text = text.replace(str(project), f"examples/{project.name}")
        text = text.replace(str(project).replace("\\", "/"), f"examples/{project.name}")
        target.write_text(text, encoding="utf-8")

    for name in ("context_map.md", "context.md"):
        src = store / name
        if src.is_file():
            _copy_md(src, dest / name)
    visual = store / "visual"
    if visual.is_dir():
        for md in visual.glob("*/context_map.md"):
            target = dest / "visual" / md.parent.name
            target.mkdir(parents=True, exist_ok=True)
            _copy_md(md, target / "context_map.md")


def _brca_fetch():
    import importlib.util

    path = ROOT / "fixtures" / "brca-panel" / "fetch.py"
    spec = importlib.util.spec_from_file_location("brca_web_fetch", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod.fixture_fetch


def run_extractum(project: Path, *, research: bool = False, fetch=None, visual: bool = True) -> None:
    from extractum.pipeline import analyze_project

    os.environ.setdefault("EXTRACTUM_SKIP_HF", "1")
    os.environ.setdefault("EXTRACTUM_DISABLE_WEB", "1")
    analyze_project(
        project,
        research=research,
        fetch=fetch,
        use_codeevolve=False,
        write_md=True,
        write_viz=False,
        visual=visual,
        budget=12000,
    )
    _snapshot(project)


def main() -> None:
    _write_opaque_data()
    clip = _write_drop_clip()
    print("drop.mp4", clip or "(opencv missing — stills only)")
    for name in ("auth-service", "sales-dataset", "lab-bench", "mixed-atlas"):
        project = ROOT / name
        print("extractum", project)
        run_extractum(project)
        print("  wrote", SNAPSHOTS / name)
    print("extractum", ROOT / "brca-panel")
    run_extractum(ROOT / "brca-panel", research=True, fetch=_brca_fetch(), visual=False)
    print("  wrote", SNAPSHOTS / "brca-panel")


if __name__ == "__main__":
    main()

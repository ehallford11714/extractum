"""Load the metrics CSV. The npy snapshot is a cache, not a second source of truth."""

from __future__ import annotations

import csv
from pathlib import Path


def load_metrics(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    rows = load_metrics(root / "data" / "metrics.csv")
    print(f"{len(rows)} metric row(s)")


if __name__ == "__main__":
    main()

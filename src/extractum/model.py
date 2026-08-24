"""One-shot project model: structure + behavior + contracts + predicted blast radius.

This is the scaffold. PageIndex and RAG are internals that feed it; an agent
loads the map, not a retriever. Prediction is the reverse of the import graph:
if this file changes, these files move.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from extractum.deps import analyze_imports
from extractum.ingest import git_file_churn
from extractum.paths import store_dir
from extractum.salience import rank_model
from extractum.surface import analyze_surface
from extractum.symbols import analyze_symbols


def build_model(root: Path, *, persist: bool = True, max_files: int = 20000) -> dict[str, Any]:
    root = Path(root)
    deps = analyze_imports(root, max_files=max_files)
    imports = list(deps.get("imports") or [])
    sym = analyze_symbols(root, imports, max_files=max_files)
    symbols = list(sym.get("symbols") or [])
    calls = list(sym.get("calls") or [])
    tests = list(sym.get("tests") or [])
    surface = analyze_surface(root, imports, symbols)
    salience = rank_model(imports=imports, symbols=symbols, calls=calls, tests=tests)
    churn = git_file_churn(root)
    payload = {
        "modules": deps.get("modules") or [],
        "imports": imports,
        "cycles": deps.get("cycles") or [],
        "symbols": symbols,
        "calls": calls,
        "tests": tests,
        "surface": surface,
        "salience": salience,
        "churn": churn,
        "counts": {
            **(deps.get("counts") or {}),
            **{f"symbol_{k}": v for k, v in (sym.get("counts") or {}).items()},
            "entries": len(surface.get("entries") or []),
            "env": len(surface.get("env") or []),
            "churn_files": len(churn),
        },
    }
    if persist:
        dest = store_dir(root)
        (dest / "model.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def model_summary(model: dict[str, Any] | None) -> dict[str, Any]:
    if not model:
        return {}
    sal = model.get("salience") or {}
    return {
        "modules": len(model.get("modules") or []),
        "symbols": len(model.get("symbols") or []),
        "imports_internal": (model.get("counts") or {}).get("internal", 0),
        "imports_unresolved": (model.get("counts") or {}).get("unresolved", 0),
        "cycles": len(model.get("cycles") or []),
        "hubs": [h.get("path") for h in (sal.get("hubs") or [])[:6]],
        "untested": list(sal.get("untested") or [])[:6],
        "entries": [e.get("name") for e in ((model.get("surface") or {}).get("entries") or [])[:6]],
    }

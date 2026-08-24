"""Project contracts: entry points, env keys, declared vs imported deps.

Everything here is read off a manifest or an AST call. A requirement name that
does not match an import top-level is reported as a comparison, not as a
judgment that the extra is unused at runtime.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any

from extractum.paths import walk_files

_ENV_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_REQ = re.compile(r"^([A-Za-z0-9_.-]+)")


def analyze_surface(
    root: Path,
    imports: list[dict[str, Any]] | None = None,
    symbols: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    root = Path(root)
    manifest = _pyproject(root) or {}
    pkg_json = _package_json(root)
    scripts = dict(manifest.get("scripts") or {})
    extras = dict(manifest.get("extras") or {})
    declared = list(manifest.get("dependencies") or [])
    if pkg_json:
        scripts.update(pkg_json.get("bin") or {})
        declared.extend(pkg_json.get("dependencies") or [])

    entries = _entries(root, scripts, symbols or [])
    env = _env_keys(root)
    imported_top = sorted(
        {
            str(i.get("name") or "").split(".", 1)[0]
            for i in imports or []
            if i.get("kind") == "third_party" and i.get("name")
        }
    )
    declared_norm = {_norm(d): d for d in declared}
    imported_norm = {_norm(n): n for n in imported_top}
    undeclared = sorted(n for n, raw in imported_norm.items() if n not in declared_norm and raw)
    unused = sorted(d for n, d in declared_norm.items() if n not in imported_norm)

    return {
        "entries": entries,
        "env": env,
        "scripts": scripts,
        "extras": {k: list(v) for k, v in extras.items()},
        "declared": declared,
        "imported_third_party": imported_top,
        "undeclared_imports": undeclared,
        "declared_not_imported": unused,
        "manifest": manifest.get("path") or pkg_json.get("path") if pkg_json else manifest.get("path"),
    }


def _pyproject(root: Path) -> dict[str, Any] | None:
    path = root / "pyproject.toml"
    if not path.is_file():
        return None
    data = _read_toml(path)
    if not data:
        return None
    project = data.get("project") or {}
    scripts = dict(project.get("scripts") or {})
    optional = project.get("optional-dependencies") or {}
    deps = [_req_name(x) for x in (project.get("dependencies") or []) if _req_name(x)]
    poetry = (data.get("tool") or {}).get("poetry") or {}
    if not scripts:
        scripts = dict((poetry.get("scripts") or {}))
    if not deps:
        deps = [_req_name(k) for k in (poetry.get("dependencies") or {}) if k != "python"]
    return {
        "path": "pyproject.toml",
        "scripts": scripts,
        "extras": {k: [_req_name(x) for x in v] for k, v in optional.items()},
        "dependencies": deps,
    }


def _package_json(root: Path) -> dict[str, Any] | None:
    path = root / "package.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    bin_field = data.get("bin") or {}
    if isinstance(bin_field, str):
        bin_field = {str(data.get("name") or "bin"): bin_field}
    deps = list((data.get("dependencies") or {}).keys())
    return {"path": "package.json", "bin": dict(bin_field), "dependencies": deps}


def _read_toml(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        import tomllib

        return tomllib.loads(text)
    except ImportError:
        pass
    try:
        import tomli

        return tomli.loads(text)
    except ImportError:
        return {}
    except Exception:
        return {}


def _req_name(raw: Any) -> str:
    m = _REQ.match(str(raw).strip())
    return m.group(1) if m else ""


def _norm(name: str) -> str:
    return name.lower().replace("-", "_").replace(".", "_")


def _entries(
    root: Path,
    scripts: dict[str, str],
    symbols: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    by_qual: dict[tuple[str, str], dict[str, Any]] = {}
    for s in symbols:
        by_qual[(str(s.get("path") or ""), str(s.get("qualname") or ""))] = s
        by_qual[(str(s.get("path") or ""), str(s.get("name") or ""))] = s
    for name, target in scripts.items():
        module, _, attr = target.partition(":")
        path = _module_to_path(root, module)
        sid = ""
        if path and attr:
            hit = by_qual.get((path, attr))
            sid = str((hit or {}).get("id") or "")
        out.append(
            {
                "id": f"entry:{name}",
                "name": name,
                "target": target,
                "path": path,
                "symbol": sid,
                "rule": "entry.console_scripts",
                "stance": "ok" if path else "insufficient",
                "reason": "" if path else "console script did not resolve to a project file",
            }
        )
    for s in symbols:
        if str(s.get("qualname") or "") == "__main__" or (
            str(s.get("name") or "") == "main" and str(s.get("path") or "").endswith("__main__.py")
        ):
            out.append(
                {
                    "id": f"entry:{s.get('path')}:main",
                    "name": "__main__",
                    "target": f"{s.get('path')}:{s.get('qualname')}",
                    "path": s.get("path"),
                    "symbol": s.get("id"),
                    "rule": "entry.console_scripts",
                    "stance": "ok",
                    "reason": "",
                }
            )
    return out


def _module_to_path(root: Path, module: str) -> str:
    dotted = module.strip()
    if not dotted:
        return ""
    parts = dotted.split(".")
    candidates = [
        root.joinpath(*parts).with_suffix(".py"),
        root.joinpath("src", *parts).with_suffix(".py"),
        root.joinpath(*parts, "__init__.py"),
        root.joinpath("src", *parts, "__init__.py"),
    ]
    for c in candidates:
        if c.is_file():
            return c.relative_to(root).as_posix()
    return ""


def _env_keys(root: Path) -> list[dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for path in walk_files(root, max_files=8000):
        if path.suffix.lower() != ".py":
            continue
        rel = path.relative_to(root).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            key = _env_from(node)
            if key and _ENV_KEY.match(key):
                found.setdefault(
                    key,
                    {
                        "key": key,
                        "path": rel,
                        "lineno": int(getattr(node, "lineno", 0) or 0),
                        "rule": "env.getenv",
                        "stance": "ok",
                    },
                )
    return list(found.values())


def _env_from(node: ast.AST) -> str:
    if isinstance(node, ast.Subscript):
        if _is_environ(node.value) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
            return node.slice.value
    if isinstance(node, ast.Call):
        func = node.func
        name = ""
        if isinstance(func, ast.Name):
            name = func.id
        elif isinstance(func, ast.Attribute):
            name = func.attr
        if name in {"getenv", "get"} and node.args:
            arg0 = node.args[0]
            if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                if name == "get" and not _is_environ(func if isinstance(func, ast.Name) else getattr(func, "value", None)):
                    # environ.get or os.environ.get only
                    if isinstance(func, ast.Attribute) and _is_environ(func.value):
                        return arg0.value
                    return ""
                if name == "getenv":
                    return arg0.value
    return ""


def _is_environ(node: ast.AST | None) -> bool:
    if isinstance(node, ast.Name) and node.id in {"environ", "os"}:
        return True
    if isinstance(node, ast.Attribute) and node.attr == "environ":
        return True
    return False

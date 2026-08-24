"""Import graph: observed statements, resolved targets, cycles.

Resolution is a rule, not a runtime guarantee. A name that does not match a
file, the standard library, or an obvious third-party top-level stays
insufficient rather than being guessed into existence.
"""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from extractum.paths import CODE_EXT, walk_files

_STDLIB = frozenset(getattr(sys, "stdlib_module_names", ()) or ())

_JS_FROM = re.compile(
    r"""(?:import|export)\s+(?:[\w*{}\s,]+?\s+from\s+)?['"]([^'"]+)['"]"""
    r"""|require\s*\(\s*['"]([^'"]+)['"]\s*\)"""
    r"""|import\s*\(\s*['"]([^'"]+)['"]\s*\)""",
)
_GO_IMPORT = re.compile(r"""import\s+(?:\w+\s+)?["']([^"']+)["']""")
_GO_BLOCK = re.compile(r"import\s*\((.*?)\)", re.S)
_GO_BLOCK_LINE = re.compile(r"""["']([^"']+)["']""")
_RUST_USE = re.compile(r"^\s*(?:pub\s+)?use\s+([a-zA-Z_][\w:]*)", re.M)
_RUST_MOD = re.compile(r"^\s*(?:pub\s+)?mod\s+([a-zA-Z_]\w*)", re.M)
_JAVA_IMPORT = re.compile(r"^\s*import\s+(?:static\s+)?([a-zA-Z_][\w.]*)", re.M)
_JAVA_PKG = re.compile(r"^\s*package\s+([a-zA-Z_][\w.]*)", re.M)


@dataclass
class Import:
    source: str
    name: str
    lineno: int = 0
    kind: str = "unresolved"  # internal | stdlib | third_party | unresolved
    target: str = ""
    optional: bool = False
    parser: str = "ast"
    stance: str = "ok"
    reason: str = ""
    rule: str = "import.statement"
    names: list[str] = field(default_factory=list)
    alias: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "name": self.name,
            "lineno": self.lineno,
            "kind": self.kind,
            "target": self.target,
            "optional": self.optional,
            "parser": self.parser,
            "stance": self.stance,
            "reason": self.reason,
            "rule": self.rule,
            "names": list(self.names),
            "alias": self.alias,
        }


@dataclass
class Cycle:
    members: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {"members": list(self.members), "size": len(self.members)}


def analyze_imports(root: Path, *, max_files: int = 20000) -> dict[str, Any]:
    """Walk code files and return the resolved import graph."""
    root = Path(root)
    files = [p for p in walk_files(root, max_files=max_files) if p.suffix.lower() in CODE_EXT]
    rels = [p.relative_to(root).as_posix() for p in files]
    py_files = [p for p in files if p.suffix.lower() == ".py"]
    index = _python_index(root, py_files)
    imports: list[Import] = []
    for path in files:
        rel = path.relative_to(root).as_posix()
        ext = path.suffix.lower()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if ext == ".py":
            imports.extend(_python_imports(rel, text, index))
        elif ext in {".js", ".jsx", ".ts", ".tsx"}:
            imports.extend(_js_imports(rel, text, rels))
        elif ext == ".go":
            imports.extend(_go_imports(rel, text, rels))
        elif ext == ".rs":
            imports.extend(_rust_imports(rel, text, rels))
        elif ext == ".java":
            imports.extend(_java_imports(rel, text, rels))
    cycles = _cycles([i for i in imports if i.kind == "internal" and i.target])
    internals = sorted({i.source for i in imports} | {i.target for i in imports if i.target})
    return {
        "modules": internals,
        "imports": [i.to_dict() for i in imports],
        "cycles": [c.to_dict() for c in cycles],
        "index": {k: v for k, v in index.items() if not k.startswith(".")},
        "counts": {
            "files": len(files),
            "imports": len(imports),
            "internal": sum(1 for i in imports if i.kind == "internal"),
            "stdlib": sum(1 for i in imports if i.kind == "stdlib"),
            "third_party": sum(1 for i in imports if i.kind == "third_party"),
            "unresolved": sum(1 for i in imports if i.kind == "unresolved"),
            "optional": sum(1 for i in imports if i.optional),
            "cycles": len(cycles),
        },
    }


def _python_index(root: Path, py_files: list[Path]) -> dict[str, str]:
    """Dotted module name → relative path. src/ layout is a root as well as the project root."""
    roots = [root]
    for extra in ("src", "lib"):
        p = root / extra
        if p.is_dir():
            roots.append(p)
    index: dict[str, str] = {}
    for path in py_files:
        rel = path.relative_to(root).as_posix()
        for base in roots:
            try:
                parts = list(path.relative_to(base).parts)
            except ValueError:
                continue
            if parts[-1] == "__init__.py":
                parts = parts[:-1]
            else:
                parts[-1] = Path(parts[-1]).stem
            if not parts:
                continue
            dotted = ".".join(parts)
            index.setdefault(dotted, rel)
            index.setdefault(parts[-1], rel)
    return index


def _python_imports(rel: str, text: str, index: dict[str, str]) -> list[Import]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [
            Import(
                source=rel,
                name="<unparseable>",
                kind="unresolved",
                stance="insufficient",
                reason="the file did not parse as Python",
                rule="import.unresolved",
                parser="ast",
            )
        ]
    out: list[Import] = []
    pkg = _package_of(rel, index)

    class V(ast.NodeVisitor):
        def _visit(self, node: ast.AST, *, optional: bool) -> None:
            if isinstance(node, ast.Try):
                inner = optional or _handles_import_error(node)
                for child in node.body:
                    self._visit(child, optional=inner)
                for child in (*node.handlers, *node.orelse, *node.finalbody):
                    self._visit(child, optional=False)
                return
            if isinstance(node, ast.Import):
                for alias in node.names:
                    out.append(_resolve_python(rel, alias.name, node.lineno, index, optional=optional, names=[], alias=alias.asname or alias.name.split(".")[0]))
            elif isinstance(node, ast.ImportFrom):
                module = _from_module(pkg, node)
                names = [a.name for a in node.names if a.name != "*"]
                alias = ""
                if len(node.names) == 1 and node.names[0].asname:
                    alias = node.names[0].asname
                if node.module is None and node.level:
                    # from . import x  — each name is a sibling module
                    for a in node.names:
                        target_name = f"{module}.{a.name}".strip(".") if module else a.name
                        out.append(
                            _resolve_python(
                                rel,
                                target_name,
                                node.lineno,
                                index,
                                optional=optional,
                                names=[],
                                alias=a.asname or a.name,
                            )
                        )
                    return
                parent_name = module or (node.module or "")
                out.append(
                    _resolve_python(
                        rel,
                        parent_name,
                        node.lineno,
                        index,
                        optional=optional,
                        names=names,
                        alias=alias,
                    )
                )
                # from pkg import b — b may be a submodule, not an attribute
                for n in names:
                    sub = f"{parent_name}.{n}" if parent_name else n
                    if _lookup(sub, index):
                        out.append(
                            _resolve_python(
                                rel,
                                sub,
                                node.lineno,
                                index,
                                optional=optional,
                                names=[],
                                alias=n,
                            )
                        )
            elif isinstance(node, ast.Call) and _is_dynamic_import(node):
                arg = node.args[0] if node.args else None
                name = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else ""
                out.append(
                    Import(
                        source=rel,
                        name=name or "<dynamic>",
                        lineno=getattr(node, "lineno", 0),
                        kind="unresolved",
                        stance="insufficient",
                        reason="dynamic import — the name is not a literal module path"
                        if not name
                        else "dynamic import — not resolved against the tree",
                        rule="import.unresolved",
                    )
                )
            else:
                for child in ast.iter_child_nodes(node):
                    self._visit(child, optional=optional)

        def visit_Module(self, node: ast.Module) -> None:
            for child in node.body:
                self._visit(child, optional=False)

    V().visit(tree)
    return out


def _package_of(rel: str, index: dict[str, str]) -> str:
    for name, path in index.items():
        if path == rel and "." in name:
            return name.rsplit(".", 1)[0]
    parts = Path(rel).parts
    if parts and parts[0] == "src" and len(parts) > 2:
        return ".".join(Path(p).stem if p.endswith(".py") else p for p in parts[1:-1])
    if len(parts) > 1:
        return ".".join(Path(p).stem if p.endswith(".py") else p for p in parts[:-1])
    return ""


def _from_module(pkg: str, node: ast.ImportFrom) -> str:
    name = node.module or ""
    if not node.level:
        return name
    parts = pkg.split(".") if pkg else []
    up = node.level - 1
    if up:
        parts = parts[:-up] if up < len(parts) else []
    if name:
        parts.append(name)
    return ".".join(p for p in parts if p)


def _resolve_python(
    rel: str,
    name: str,
    lineno: int,
    index: dict[str, str],
    *,
    optional: bool,
    names: list[str],
    alias: str,
) -> Import:
    name = (name or "").strip(".")
    rule = "import.optional" if optional else "import.statement"
    if not name:
        return Import(
            source=rel,
            name=name or ".",
            lineno=lineno,
            kind="unresolved",
            optional=optional,
            stance="insufficient",
            reason="relative import did not resolve to a module name",
            rule="import.unresolved",
            names=names,
            alias=alias,
        )
    target = _lookup(name, index)
    if target and target != rel:
        return Import(
            source=rel,
            name=name,
            lineno=lineno,
            kind="internal",
            target=target,
            optional=optional,
            stance="ok",
            rule="import.resolved",
            names=names,
            alias=alias,
        )
    if target == rel:
        return Import(
            source=rel,
            name=name,
            lineno=lineno,
            kind="internal",
            target=target,
            optional=optional,
            stance="ok",
            rule="import.resolved",
            names=names,
            alias=alias,
        )
    top = name.split(".", 1)[0]
    if top in _STDLIB:
        return Import(
            source=rel,
            name=name,
            lineno=lineno,
            kind="stdlib",
            optional=optional,
            stance="ok",
            rule=rule,
            names=names,
            alias=alias,
        )
    # A dotted name whose first segment is a project package but whose tail
    # is missing is unresolved, not third-party.
    if top in index and "." in name:
        return Import(
            source=rel,
            name=name,
            lineno=lineno,
            kind="unresolved",
            optional=optional,
            stance="insufficient",
            reason="no matching file",
            rule="import.unresolved",
            names=names,
            alias=alias,
        )
    if optional:
        return Import(
            source=rel,
            name=name,
            lineno=lineno,
            kind="third_party",
            optional=True,
            stance="ok",
            rule="import.optional",
            names=names,
            alias=alias,
        )
    return Import(
        source=rel,
        name=name,
        lineno=lineno,
        kind="third_party",
        optional=False,
        stance="ok",
        rule=rule,
        names=names,
        alias=alias,
    )


def _lookup(name: str, index: dict[str, str]) -> str:
    if name in index:
        return index[name]
    # from pkg import mod — already handled; try parents for namespace packages
    if "." in name:
        parent = name.rsplit(".", 1)[0]
        if parent in index:
            # imported a name from a module, not a submodule
            return ""
    return ""


def _handles_import_error(node: ast.Try) -> bool:
    for h in node.handlers:
        if h.type is None:
            return True
        names = _exc_names(h.type)
        if names & {"ImportError", "ModuleNotFoundError", "Exception", "BaseException"}:
            return True
    return False


def _exc_names(node: ast.AST | None) -> set[str]:
    if node is None:
        return set()
    if isinstance(node, ast.Name):
        return {node.id}
    if isinstance(node, ast.Tuple):
        out: set[str] = set()
        for elt in node.elts:
            out |= _exc_names(elt)
        return out
    if isinstance(node, ast.Attribute):
        return {node.attr}
    return set()


def _is_dynamic_import(node: ast.Call) -> bool:
    func = node.func
    if isinstance(func, ast.Name) and func.id in {"__import__", "import_module"}:
        return True
    if isinstance(func, ast.Attribute) and func.attr in {"import_module", "__import__"}:
        return True
    return False


def _js_imports(rel: str, text: str, rels: list[str]) -> list[Import]:
    out: list[Import] = []
    for m in _JS_FROM.finditer(text):
        spec = next((g for g in m.groups() if g), "")
        if not spec:
            continue
        lineno = text[: m.start()].count("\n") + 1
        out.append(_heuristic_resolve(rel, spec, lineno, rels, parser="heuristic"))
    return out


def _go_imports(rel: str, text: str, rels: list[str]) -> list[Import]:
    out: list[Import] = []
    for m in _GO_BLOCK.finditer(text):
        for spec in _GO_BLOCK_LINE.findall(m.group(1)):
            lineno = text[: m.start()].count("\n") + 1
            out.append(_heuristic_resolve(rel, spec, lineno, rels, parser="heuristic"))
    for m in _GO_IMPORT.finditer(text):
        if "(" in m.group(0):
            continue
        lineno = text[: m.start()].count("\n") + 1
        out.append(_heuristic_resolve(rel, m.group(1), lineno, rels, parser="heuristic"))
    return out


def _rust_imports(rel: str, text: str, rels: list[str]) -> list[Import]:
    out: list[Import] = []
    for m in _RUST_USE.finditer(text):
        spec = m.group(1).split("::", 1)[0]
        lineno = text[: m.start()].count("\n") + 1
        out.append(_heuristic_resolve(rel, spec, lineno, rels, parser="heuristic"))
    for m in _RUST_MOD.finditer(text):
        spec = m.group(1)
        lineno = text[: m.start()].count("\n") + 1
        out.append(_heuristic_resolve(rel, spec, lineno, rels, parser="heuristic"))
    return out


def _java_imports(rel: str, text: str, rels: list[str]) -> list[Import]:
    out: list[Import] = []
    for m in _JAVA_IMPORT.finditer(text):
        lineno = text[: m.start()].count("\n") + 1
        out.append(_heuristic_resolve(rel, m.group(1), lineno, rels, parser="heuristic"))
    return out


def _heuristic_resolve(rel: str, spec: str, lineno: int, rels: list[str], *, parser: str) -> Import:
    """Best-effort path match for non-Python imports. Parser is always heuristic."""
    if spec.startswith("."):
        target = _resolve_relative_asset(rel, spec, rels)
        if target:
            return Import(
                source=rel,
                name=spec,
                lineno=lineno,
                kind="internal",
                target=target,
                parser=parser,
                stance="ok",
                rule="import.resolved",
            )
        return Import(
            source=rel,
            name=spec,
            lineno=lineno,
            kind="unresolved",
            parser=parser,
            stance="insufficient",
            reason="no matching file",
            rule="import.unresolved",
        )
    stem = spec.rstrip("/").split("/")[-1].split("::")[-1].split(".")[-1]
    hits = [r for r in rels if Path(r).stem == stem and r != rel]
    if len(hits) == 1:
        return Import(
            source=rel,
            name=spec,
            lineno=lineno,
            kind="internal",
            target=hits[0],
            parser=parser,
            stance="ok",
            rule="import.resolved",
        )
    if spec.startswith(("/", "std", "java.", "javax.", "kotlin.")):
        return Import(
            source=rel,
            name=spec,
            lineno=lineno,
            kind="stdlib",
            parser=parser,
            stance="ok",
            rule="import.statement",
        )
    return Import(
        source=rel,
        name=spec,
        lineno=lineno,
        kind="third_party",
        parser=parser,
        stance="ok",
        rule="import.statement",
    )


def _resolve_relative_asset(rel: str, spec: str, rels: list[str]) -> str:
    base = Path(rel).parent
    raw = spec.split("?")[0].split("#")[0]
    candidate = (base / raw).as_posix()
    for ext in ("", ".js", ".ts", ".tsx", ".jsx", ".json"):
        hit = candidate + ext
        if hit in rels:
            return hit
        idx = f"{candidate}/index{ext}" if ext else ""
        if idx and idx in rels:
            return idx
    return ""


def _cycles(imports: Iterable[Import]) -> list[Cycle]:
    graph: dict[str, set[str]] = {}
    for imp in imports:
        if imp.target:
            graph.setdefault(imp.source, set()).add(imp.target)
            graph.setdefault(imp.target, set())
    sccs = _tarjan(graph)
    out = [Cycle(members=sorted(c)) for c in sccs if len(c) > 1]
    for node, succs in graph.items():
        if node in succs:
            out.append(Cycle(members=[node]))
    # stable, unique
    seen: set[tuple[str, ...]] = set()
    unique: list[Cycle] = []
    for c in out:
        key = tuple(c.members)
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


def _tarjan(graph: dict[str, set[str]]) -> list[list[str]]:
    index = 0
    stack: list[str] = []
    on: set[str] = set()
    idx: dict[str, int] = {}
    low: dict[str, int] = {}
    sccs: list[list[str]] = []

    def strong(v: str) -> None:
        nonlocal index
        idx[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on.add(v)
        for w in graph.get(v, ()):
            if w not in idx:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in graph:
        if v not in idx:
            strong(v)
    return sccs

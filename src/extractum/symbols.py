"""Defined names, resolved calls, and test-to-subject links.

A symbol is a definition the parser observed. A call is emitted only when both
ends resolve; getattr, computed names, and unbound attributes stay
insufficient. Tests cover *subjects* (modules they import), not lines.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from extractum.paths import CODE_EXT, walk_files

_JS_FN = re.compile(
    r"(?:export\s+)?(?:async\s+)?function\s+(\w+)"
    r"|(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\("
    r"|(?:export\s+)?class\s+(\w+)"
)
_GO_FN = re.compile(r"func\s+(?:\(\s*\w+\s+\*?\w+\s*\)\s+)?(\w+)\s*\(")
_RUST_FN = re.compile(
    r"(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?fn\s+(\w+)"
    r"|(?:pub(?:\([^)]+\))?\s+)?(?:struct|enum|trait)\s+(\w+)"
)
_JAVA_TYPE = re.compile(r"(?:public|protected|private)?\s*(?:static\s+)?(?:class|interface|enum)\s+(\w+)")
_JAVA_FN = re.compile(
    r"(?:public|protected|private)\s+(?:static\s+)?[\w.<>,\[\]\s]+\s+(\w+)\s*\("
)


@dataclass
class Symbol:
    id: str
    path: str
    qualname: str
    name: str
    kind: str
    lineno: int
    end_lineno: int = 0
    private: bool = False
    parser: str = "ast"
    annotated: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "path": self.path,
            "qualname": self.qualname,
            "name": self.name,
            "kind": self.kind,
            "lineno": self.lineno,
            "end_lineno": self.end_lineno or self.lineno,
            "private": self.private,
            "parser": self.parser,
            "annotated": self.annotated,
        }


@dataclass
class Call:
    caller: str
    callee: str
    callee_name: str
    path: str
    lineno: int
    stance: str = "ok"
    reason: str = ""
    rule: str = "call.direct"

    def to_dict(self) -> dict[str, Any]:
        return {
            "caller": self.caller,
            "callee": self.callee,
            "callee_name": self.callee_name,
            "path": self.path,
            "lineno": self.lineno,
            "stance": self.stance,
            "reason": self.reason,
            "rule": self.rule,
        }


def symbol_id(path: str, qualname: str) -> str:
    return f"symbol:{path}:{qualname}"[:180]


def is_test_path(rel: str) -> bool:
    name = Path(rel).name
    posix = rel.replace("\\", "/")
    return (
        name.startswith("test_")
        or name.endswith("_test.py")
        or name.endswith("_test.go")
        or "/tests/" in f"/{posix}/"
        or posix.startswith("tests/")
    )


def analyze_symbols(
    root: Path,
    imports: list[dict[str, Any]] | None = None,
    *,
    max_files: int = 20000,
) -> dict[str, Any]:
    root = Path(root)
    files = [p for p in walk_files(root, max_files=max_files) if p.suffix.lower() in CODE_EXT]
    by_path: dict[str, list[ImportBind]] = {}
    for row in imports or []:
        by_path.setdefault(str(row.get("source") or ""), []).append(ImportBind.from_row(row))

    symbols: list[Symbol] = []
    calls: list[Call] = []
    tests: list[dict[str, Any]] = []
    index: dict[str, list[Symbol]] = {}

    for path in files:
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        ext = path.suffix.lower()
        if ext == ".py":
            found, local_calls = _python_file(rel, text, by_path.get(rel) or [])
        else:
            found = _heuristic_symbols(rel, text, ext)
            local_calls = []
        symbols.extend(found)
        calls.extend(local_calls)
        index[rel] = found

    # Second pass: resolve Attribute calls against imported modules' symbols
    symbols_by_path = {p: index.get(p) or [] for p in index}

    resolved_calls: list[Call] = []
    for c in calls:
        resolved_calls.append(c)

    # Fill callees that named an imported symbol now that every file is indexed
    for c in resolved_calls:
        if c.callee or c.stance == "insufficient":
            continue
        binds = by_path.get(c.path) or []
        hit = _resolve_name(c.callee_name, binds, symbols_by_path, index.get(c.path) or [])
        if hit:
            c.callee = hit
            c.stance = "ok"
            c.rule = "call.direct"
            c.reason = ""

    for row in imports or []:
        src = str(row.get("source") or "")
        tgt = str(row.get("target") or "")
        if tgt and is_test_path(src) and not is_test_path(tgt) and row.get("kind") == "internal":
            tests.append(
                {
                    "source": src,
                    "target": tgt,
                    "rule": "test.imports_subject",
                    "stance": "ok",
                }
            )

    return {
        "symbols": [s.to_dict() for s in symbols],
        "calls": [c.to_dict() for c in resolved_calls],
        "tests": tests,
        "counts": {
            "symbols": len(symbols),
            "public": sum(1 for s in symbols if not s.private),
            "calls": len(resolved_calls),
            "calls_resolved": sum(1 for c in resolved_calls if c.callee),
            "calls_unresolved": sum(1 for c in resolved_calls if not c.callee),
            "tests": len(tests),
        },
    }


@dataclass
class ImportBind:
    name: str
    alias: str
    target: str
    names: list[str] = field(default_factory=list)
    kind: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> ImportBind:
        alias = str(row.get("alias") or "")
        name = str(row.get("name") or "")
        return cls(
            name=name,
            alias=alias or name.split(".")[-1],
            target=str(row.get("target") or ""),
            names=list(row.get("names") or []),
            kind=str(row.get("kind") or ""),
        )


def _python_file(rel: str, text: str, binds: list[ImportBind]) -> tuple[list[Symbol], list[Call]]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [], []
    symbols: list[Symbol] = []
    calls: list[Call] = []
    locals_by_fn: dict[str, set[str]] = {}

    def add(qual: str, name: str, kind: str, node: ast.AST, *, annotated: bool = False) -> Symbol:
        lineno = int(getattr(node, "lineno", 1) or 1)
        end = int(getattr(node, "end_lineno", lineno) or lineno)
        sym = Symbol(
            id=symbol_id(rel, qual),
            path=rel,
            qualname=qual,
            name=name,
            kind=kind,
            lineno=lineno,
            end_lineno=end,
            private=name.startswith("_") and name != "__init__",
            annotated=annotated,
        )
        symbols.append(sym)
        return sym

    def walk(node: ast.AST, prefix: str, caller: Symbol | None) -> None:
        if isinstance(node, ast.ClassDef):
            qual = f"{prefix}.{node.name}" if prefix else node.name
            sym = add(qual, node.name, "class", node)
            for child in node.body:
                walk(child, qual, caller)
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            qual = f"{prefix}.{node.name}" if prefix else node.name
            kind = "method" if prefix and not prefix.endswith(node.name) else "fn"
            if isinstance(node, ast.AsyncFunctionDef):
                kind = "async" if kind == "fn" else "method"
            annotated = node.returns is not None
            sym = add(qual, node.name, kind, node, annotated=annotated)
            locals_by_fn[qual] = {a.arg for a in node.args.args}
            for child in node.body:
                walk(child, prefix, sym)
            return
        if isinstance(node, ast.Call) and caller is not None:
            calls.append(_call_from(rel, caller, node, binds, symbols))
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Call)):
                walk(child, prefix, caller)
            else:
                walk(child, prefix, caller)

    for child in tree.body:
        walk(child, "", None)
    return symbols, calls


def _call_from(
    rel: str,
    caller: Symbol,
    node: ast.Call,
    binds: list[ImportBind],
    local: list[Symbol],
) -> Call:
    func = node.func
    lineno = int(getattr(node, "lineno", 0) or 0)
    if isinstance(func, ast.Name):
        name = func.id
        hit = next((s.id for s in local if s.name == name and "." not in s.qualname), "")
        if hit:
            return Call(caller=caller.id, callee=hit, callee_name=name, path=rel, lineno=lineno)
        imported = _imported_symbol(name, binds)
        if imported:
            return Call(
                caller=caller.id,
                callee=imported,
                callee_name=name,
                path=rel,
                lineno=lineno,
            )
        return Call(
            caller=caller.id,
            callee="",
            callee_name=name,
            path=rel,
            lineno=lineno,
            stance="insufficient",
            reason="name did not resolve to a definition or an import",
            rule="call.unresolved",
        )
    if isinstance(func, ast.Attribute):
        if isinstance(func.value, ast.Name) and func.value.id == "self":
            return Call(
                caller=caller.id,
                callee="",
                callee_name=func.attr,
                path=rel,
                lineno=lineno,
                stance="insufficient",
                reason="bound method — not resolved across instances",
                rule="call.unresolved",
            )
        if isinstance(func.value, ast.Name):
            mod = func.value.id
            bind = next((b for b in binds if b.alias == mod or b.name.split(".")[-1] == mod), None)
            if bind and bind.target:
                return Call(
                    caller=caller.id,
                    callee=symbol_id(bind.target, func.attr),
                    callee_name=f"{mod}.{func.attr}",
                    path=rel,
                    lineno=lineno,
                )
        return Call(
            caller=caller.id,
            callee="",
            callee_name=_attr_name(func),
            path=rel,
            lineno=lineno,
            stance="insufficient",
            reason="attribute call did not resolve to an imported module",
            rule="call.unresolved",
        )
    if isinstance(func, ast.Call) or _is_getattr(func):
        return Call(
            caller=caller.id,
            callee="",
            callee_name="<dynamic>",
            path=rel,
            lineno=lineno,
            stance="insufficient",
            reason="computed or getattr name",
            rule="call.unresolved",
        )
    return Call(
        caller=caller.id,
        callee="",
        callee_name="<unknown>",
        path=rel,
        lineno=lineno,
        stance="insufficient",
        reason="call form was not a name or an imported attribute",
        rule="call.unresolved",
    )


def _imported_symbol(name: str, binds: list[ImportBind]) -> str:
    for b in binds:
        if name in b.names and b.target:
            return symbol_id(b.target, name)
        if b.alias == name and b.target and not b.names:
            return ""
    return ""


def _resolve_name(
    name: str,
    binds: list[ImportBind],
    by_path: dict[str, list[Symbol]],
    local: list[Symbol],
) -> str:
    if "." in name:
        mod, attr = name.split(".", 1)
        bind = next((b for b in binds if b.alias == mod or b.name.split(".")[-1] == mod), None)
        if bind and bind.target:
            for s in by_path.get(bind.target) or []:
                if s.name == attr and "." not in s.qualname.replace(f"{s.name}", s.name, 1):
                    if s.qualname == attr or s.qualname.endswith("." + attr):
                        return s.id
            return symbol_id(bind.target, attr)
        return ""
    for s in local:
        if s.name == name and s.qualname == name:
            return s.id
    return _imported_symbol(name, binds)


def _attr_name(node: ast.Attribute) -> str:
    parts: list[str] = [node.attr]
    cur: ast.AST = node.value
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
    return ".".join(reversed(parts))


def _is_getattr(func: ast.AST) -> bool:
    return isinstance(func, ast.Name) and func.id == "getattr"


def _heuristic_symbols(rel: str, text: str, ext: str) -> list[Symbol]:
    pats: list[re.Pattern[str]]
    if ext in {".js", ".jsx", ".ts", ".tsx"}:
        pats = [_JS_FN]
    elif ext == ".go":
        pats = [_GO_FN]
    elif ext == ".rs":
        pats = [_RUST_FN]
    elif ext == ".java":
        pats = [_JAVA_TYPE, _JAVA_FN]
    else:
        return []
    found: list[Symbol] = []
    seen: set[str] = set()
    for pat in pats:
        for m in pat.finditer(text):
            name = next((g for g in m.groups() if g), "")
            if not name or name in seen:
                continue
            seen.add(name)
            lineno = text[: m.start()].count("\n") + 1
            found.append(
                Symbol(
                    id=symbol_id(rel, name),
                    path=rel,
                    qualname=name,
                    name=name,
                    kind="fn",
                    lineno=lineno,
                    private=name.startswith("_"),
                    parser="heuristic",
                )
            )
    return found


def public_symbols(symbols: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return [s for s in symbols if not s.get("private")]

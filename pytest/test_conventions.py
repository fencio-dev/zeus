"""House rules enforced across the fencio-dev/zeus repository.

Mirrors fencio-dev/network_detonator conventions:
 - Python lines are at most 80 characters;
 - every function and class has a docstring;
 - every function with arguments documents them under Args:, and every
   function returning a value documents it under Returns: (or Yields:).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PY_DIRS = ("zeus_guard", "benchmarks", "examples", "adapters", "space")
PY_FILES = sorted(
    p
    for sub in PY_DIRS
    if (ROOT / sub).exists()
    for p in (ROOT / sub).rglob("*.py")
    if "__pycache__" not in p.parts
)


def rel_name(path: Path) -> str:
    """Return path relative to repository root for readable test IDs."""
    return str(path.relative_to(ROOT))


@pytest.mark.parametrize("path", PY_FILES, ids=rel_name)
def test_lines_at_most_80_chars(path: Path) -> None:
    """Verify every Python file obeys the 80-character line limit."""
    long_lines = [
        num
        for num, line in enumerate(path.read_text().splitlines(), 1)
        if len(line) > 80
    ]
    assert not long_lines, f"{rel_name(path)} lines > 80 chars: {long_lines}"


def _own_nodes(fn: ast.AST) -> list[ast.AST]:
    """Collect AST nodes inside fn excluding nested function bodies."""
    nodes: list[ast.AST] = []
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        nodes.append(node)
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stack.extend(ast.iter_child_nodes(node))
    return nodes


@pytest.mark.parametrize("path", PY_FILES, ids=rel_name)
def test_every_class_and_function_documented(path: Path) -> None:
    """Verify every class and function defines a docstring."""
    tree = ast.parse(path.read_text())
    missing = [
        f"{node.name}:{node.lineno}"
        for node in ast.walk(tree)
        if isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        )
        and not ast.get_docstring(node)
    ]
    assert not missing, f"{rel_name(path)} missing docstrings: {missing}"


@pytest.mark.parametrize("path", PY_FILES, ids=rel_name)
def test_args_and_returns_documented(path: Path) -> None:
    """Verify functions document Args: and Returns:/Yields: in docstrings."""
    tree = ast.parse(path.read_text())
    problems: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        doc = ast.get_docstring(node) or ""
        args = [
            a.arg
            for a in node.args.args + node.args.kwonlyargs
            if a.arg not in ("self", "cls")
        ]
        has_return = any(
            isinstance(n, ast.Return) and n.value is not None
            for n in _own_nodes(node)
        )
        has_yield = any(
            isinstance(n, (ast.Yield, ast.YieldFrom))
            for n in _own_nodes(node)
        )
        if args and "Args:" not in doc:
            problems.append(f"{node.name}:{node.lineno} missing Args:")
        if has_return and "Returns:" not in doc:
            problems.append(f"{node.name}:{node.lineno} missing Returns:")
        if has_yield and "Yields:" not in doc:
            problems.append(f"{node.name}:{node.lineno} missing Yields:")
    assert not problems, f"{rel_name(path)}: {problems}"

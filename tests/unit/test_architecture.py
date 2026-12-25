"""Keeps the two rules that let us change the screens later (docs/adr/0001)."""

import ast
from pathlib import Path

import sips

ROOT = Path(sips.__file__).parent


def imports_of(file: Path) -> set[str]:
    """Every module that a file imports, found by reading its code without running it."""
    names = set()
    for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            # "from . import x" would hide the package name, so we do not use it.
            assert node.level == 0, f"{file}: write the full name, for example sips.contracts"
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def test_only_the_ui_uses_the_ui():
    for file in ROOT.rglob("*.py"):
        if file.is_relative_to(ROOT / "ui") or file == ROOT / "__main__.py":
            continue
        for name in imports_of(file):
            assert name.split(".")[0] not in {"PySide6", "shiboken6"}, f"{file} imports {name}"
            assert name != "sips.ui" and not name.startswith("sips.ui."), f"{file} imports {name}"


def test_contracts_do_not_depend_on_other_packages():
    for file in (ROOT / "contracts").rglob("*.py"):
        for name in imports_of(file):
            if name.startswith("sips."):
                assert name.startswith("sips.contracts"), f"{file} imports {name}"

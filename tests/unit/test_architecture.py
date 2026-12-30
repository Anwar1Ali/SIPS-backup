"""Keeps the parts of SIPS independent of each other (docs/adr/0003)."""

import ast
from pathlib import Path

import sips

ROOT = Path(sips.__file__).parent

# Which other SIPS packages each package may import. A new package needs a line here.
ALLOWED = {
    "contracts": set(),
    "samples": {"contracts"},
    "workflow": {"contracts"},
    "ui": {"contracts", "workflow"},
    "design": {"contracts"},
    "imaging": {"contracts"},
    "detection": {"contracts"},
    # These come with their stories:
    "inspection": {"contracts"},
    "review": {"contracts"},
    "insights": {"contracts"},
    "storage": {"contracts"},
    "reporting": {"contracts"},
}

# The files outside the packages. They join the parts, so they may import all of them.
JOINING_FILES = {"__init__.py", "__main__.py", "app.py"}

# The only package that may import each of these libraries.
HOME_OF_LIBRARY = {"PySide6": "ui", "shiboken6": "ui", "gerbonara": "design", "PIL": "imaging"}


def imports_of(file: Path) -> set[str]:
    """Every module that a file imports, found by reading its code without running it."""
    names = set()
    for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            # "from . import x" would hide the package name, so we do not use it.
            assert node.level == 0, f"{file}: write the full name, for example sips.contracts"
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def broken_rules(root: Path) -> list[str]:
    problems = []
    for file in sorted(root.rglob("*.py")):
        place = file.relative_to(root)
        if len(place.parts) == 1:
            if place.name not in JOINING_FILES:
                problems.append(f"{place}: put this file inside a package")
            continue
        package = place.parts[0]
        if package not in ALLOWED:
            problems.append(f"{place}: add the package {package} to ALLOWED and to docs/adr")
            continue
        for name in sorted(imports_of(file)):
            library, _, rest = name.partition(".")
            if library == "sips":
                other = rest.split(".")[0]
                if other != package and other not in ALLOWED[package]:
                    problems.append(f"{place}: {package} must not import {name}")
            elif HOME_OF_LIBRARY.get(library, package) != package:
                problems.append(f"{place}: only {HOME_OF_LIBRARY[library]} may import {library}")
    return problems


def test_the_parts_do_not_know_each_other():
    problems = broken_rules(ROOT)
    assert not problems, "\n".join(problems)


def test_the_check_finds_broken_rules(tmp_path):
    for place, code in {
        "app.py": "import sips.design",  # allowed: this file joins the parts
        "design/reader.py": "import gerbonara\nfrom sips.contracts import Design",  # allowed
        "design/bad.py": "import sips.detection",
        "ui/bad.py": "from sips import design\nimport gerbonara.rs274x",
        "contracts/bad.py": "from sips.workflow import InspectionWorkflow",
        "extra/new.py": "",
        "tools.py": "",
    }.items():
        file = tmp_path / place
        file.parent.mkdir(exist_ok=True)
        file.write_text(code, encoding="utf-8")

    problems = "\n".join(broken_rules(tmp_path))

    assert len(problems.splitlines()) == 6, problems
    assert "design must not import sips.detection" in problems
    assert "ui must not import sips.design" in problems
    assert "only design may import gerbonara" in problems
    assert "contracts must not import sips.workflow" in problems
    assert "add the package extra" in problems
    assert "put this file inside a package" in problems

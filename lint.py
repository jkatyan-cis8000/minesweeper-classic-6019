#!/usr/bin/env python3
"""Linter for Minesweeper source architecture.

Enforces:
- Every source file lives in exactly one layer directory under src/
- Imports respect the forward dependency direction
- No file exceeds 300 lines
"""

import ast
import sys
from pathlib import Path


SRC_DIR = Path(__file__).parent / "src"
LAYERS = ["types", "config", "repo", "service", "runtime", "ui", "providers", "utils"]

# Legal imports per layer
ALLOWED_IMPORTS = {
    "types": {"types"},
    "config": {"types", "config"},
    "repo": {"types", "config", "repo"},
    "service": {"src", "types", "config", "repo", "providers", "service"},
    "runtime": {"src", "types", "config", "repo", "service", "providers", "runtime"},
    "ui": {"src", "types", "config", "service", "runtime", "providers", "ui"},
    "providers": {"src", "types", "config", "utils", "providers", "random"},
    "utils": {"utils"},
}

# Standard library modules that are allowed for import
STDLIB_MODULES = {
    "random", "sys", "os", "json", "collections", "typing", "functools",
    "itertools", "string", "re", "datetime", "time", "math", "abc", "argparse"
}

MAX_LINES = 300


def get_layer(file_path: Path) -> str | None:
    """Determine the layer of a source file."""
    try:
        rel_path = file_path.relative_to(SRC_DIR)
        parts = rel_path.parts
        if parts and parts[0] in LAYERS:
            return parts[0]
    except ValueError:
        pass
    return None


def get_imports(file_path: Path) -> list[str]:
    """Extract all imports from a Python file."""
    imports = []
    try:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(file_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)
    except SyntaxError:
        pass
    return imports


def check_file(file_path: Path) -> list[str]:
    """Check a single file for violations."""
    violations = []

    # Check line count
    try:
        source = file_path.read_text(encoding="utf-8")
        lines = source.splitlines()
        if len(lines) > MAX_LINES:
            violations.append(
                f"{file_path}:{len(lines)}: File exceeds {MAX_LINES} lines ({len(lines)} lines)"
            )
    except Exception:
        return violations

    # Determine layer
    layer = get_layer(file_path)
    if layer is None:
        violations.append(
            f"{file_path}:1: File does not live in a layer directory under src/"
        )
        return violations

    # Check imports
    imports = get_imports(file_path)
    allowed = ALLOWED_IMPORTS[layer]

    for imp in imports:
        # Get the module name (handle src.layername format)
        parts = imp.split(".")
        if len(parts) >= 2 and parts[0] == "src":
            module_name = parts[1]
        else:
            module_name = parts[0]
        # Allow standard library modules
        if module_name in STDLIB_MODULES:
            continue
        # Check against allowed layer imports
        if module_name not in allowed:
            violations.append(
                f"{file_path}: illegal import '{imp}' - layer '{layer}' may only import from {allowed}"
            )

    return violations


def main() -> int:
    """Run the linter."""
    all_violations = []

    # Find all Python files under src/
    for py_file in SRC_DIR.rglob("*.py"):
        violations = check_file(py_file)
        all_violations.extend(violations)

    if all_violations:
        print("Lint violations found:")
        for v in all_violations:
            print(f"  {v}")
        return 1

    print("No lint violations found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Reusable orchestration layer for cext-review-toolkit."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"

SCANNERS = {
    "error_paths": SCRIPTS_DIR / "scan_error_paths.py",
    "format_strings": SCRIPTS_DIR / "scan_format_strings.py",
    "gil_usage": SCRIPTS_DIR / "scan_gil_usage.py",
    "module_state": SCRIPTS_DIR / "scan_module_state.py",
    "null_checks": SCRIPTS_DIR / "scan_null_checks.py",
    "pyerr_clear": SCRIPTS_DIR / "scan_pyerr_clear.py",
    "refcounts": SCRIPTS_DIR / "scan_refcounts.py",
    "resource_lifecycle": SCRIPTS_DIR / "scan_resource_lifecycle.py",
    "type_slots": SCRIPTS_DIR / "scan_type_slots.py",
    "version_compat": SCRIPTS_DIR / "scan_version_compat.py",
}


def discover_extension(target: str) -> dict[str, Any]:
    """Discover the C extension layout."""
    script = SCRIPTS_DIR / "discover_extension.py"

    result = subprocess.run(
        [sys.executable, str(script), target],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or f"discover_extension.py exited with {result.returncode}"
        )

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Invalid JSON from discover_extension.py") from exc

    if "error" in data:
        raise RuntimeError(data["error"])

    return data


def run_scanner(
    name: str,
    target: str,
    *,
    min_python: str | None = None,
) -> dict[str, Any]:
    """Run one scanner and return its JSON result."""
    script = SCANNERS.get(name)

    if script is None:
        raise ValueError(f"Unknown scanner: {name}")

    command = [
        sys.executable,
        str(script),
        target,
    ]

    if name == "version_compat" and min_python:
        command.extend(["--min-python", min_python])

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or f"{name} scanner exited with {result.returncode}"
        )

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON from {name} scanner") from exc

    return data


def review(
    target: str,
    *,
    scanners: list[str] | None = None,
    min_python: str | None = None,
) -> dict[str, Any]:
    """Run discovery and the requested scanners."""
    discovery = discover_extension(target)

    selected = scanners or ["refcounts"]

    results: dict[str, Any] = {}

    for name in selected:
        results[name] = run_scanner(
            name,
            target,
            min_python=min_python,
        )

    return {
        "toolkit": "cext-review-toolkit",
        "target": str(Path(target).resolve()),
        "discovery": discovery,
        "scanners": results,
    }


def main() -> None:
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    result = review(target)
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
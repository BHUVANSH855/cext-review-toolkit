from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScannerInfo:
    name: str
    description: str
    category: str
    requires_options: tuple[str, ...] = ()


SCANNERS = {
    "error_paths": ScannerInfo(
        name="error_paths",
        description=(
            "Find missing NULL checks, missing exception handling, "
            "exception clobbering, and unchecked PyArg parsing."
        ),
        category="correctness",
    ),
    "format_strings": ScannerInfo(
        name="format_strings",
        description=(
            "Validate CPython format strings against their "
            "variadic arguments."
        ),
        category="correctness",
    ),
    "gil_usage": ScannerInfo(
        name="gil_usage",
        description=(
            "Check GIL discipline, mismatched thread macros, "
            "Python API calls without the GIL, and blocking calls."
        ),
        category="concurrency",
    ),
    "module_state": ScannerInfo(
        name="module_state",
        description="Analyze module initialization and mutable module state.",
        category="module-safety",
    ),
    "null_checks": ScannerInfo(
        name="null_checks",
        description=(
            "Find unchecked allocations, dereferences before NULL checks, "
            "and unchecked PyArg parsing."
        ),
        category="memory-safety",
    ),
    "pyerr_clear": ScannerInfo(
        name="pyerr_clear",
        description=(
            "Audit PyErr_Clear() calls for unsafe exception swallowing."
        ),
        category="error-handling",
    ),
    "refcounts": ScannerInfo(
        name="refcounts",
        description=(
            "Audit reference counting and borrowed-reference "
            "lifetime hazards."
        ),
        category="memory-safety",
    ),
    "resource_lifecycle": ScannerInfo(
        name="resource_lifecycle",
        description=(
            "Track non-PyObject resource allocations and missing "
            "cleanup on exit paths."
        ),
        category="resource-safety",
    ),
    "type_slots": ScannerInfo(
        name="type_slots",
        description="Analyze CPython type definitions and slot correctness.",
        category="type-safety",
    ),
    "version_compat": ScannerInfo(
        name="version_compat",
        description=(
            "Check CPython API usage against deprecated/removed APIs "
            "and version guards."
        ),
        category="compatibility",
        requires_options=("min_python",),
    ),
}


def list_scanner_info() -> list[dict[str, object]]:
    """Return metadata for all scanners currently exposed through MCP."""
    return [
        {
            "name": info.name,
            "description": info.description,
            "category": info.category,
            "requires_options": list(info.requires_options),
        }
        for info in sorted(
            SCANNERS.values(),
            key=lambda item: item.name,
        )
    ]
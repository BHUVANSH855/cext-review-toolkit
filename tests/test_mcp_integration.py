from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from openai.mcp_server.server import review_extension


FIXTURE = (
    REPO_ROOT
    / "tests"
    / "fixtures"
    / "simple_extension"
)


EXPECTED_SCANNERS = {
    "error_paths",
    "format_strings",
    "gil_usage",
    "module_state",
    "null_checks",
    "pyerr_clear",
    "refcounts",
    "resource_lifecycle",
    "type_slots",
    "version_compat",
}


def test_review_extension_discovers_c_extension() -> None:
    result = review_extension(str(FIXTURE))

    assert result["toolkit"] == "cext-review-toolkit"
    assert result["discovery"]["extensions"]

    extension = result["discovery"]["extensions"][0]

    assert extension["module_name"] == "hello"
    assert extension["detection_method"] == "setup_py"

    assert set(result["scanners"]) == EXPECTED_SCANNERS


def test_review_extension_runs_selected_scanner() -> None:
    result = review_extension(
        str(FIXTURE),
        ["module_state"],
    )

    assert set(result["scanners"]) == {"module_state"}
    assert result["scanners"]["module_state"]["findings"]


def test_review_extension_runs_multiple_selected_scanners() -> None:
    result = review_extension(
        str(FIXTURE),
        ["refcounts", "null_checks", "type_slots"],
    )

    assert set(result["scanners"]) == {
        "refcounts",
        "null_checks",
        "type_slots",
    }


def test_review_extension_passes_min_python_to_version_compat() -> None:
    result = review_extension(
        str(FIXTURE),
        ["version_compat"],
        min_python="3.9",
    )

    assert set(result["scanners"]) == {"version_compat"}
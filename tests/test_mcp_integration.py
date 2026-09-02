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


def test_review_extension_discovers_c_extension() -> None:
    result = review_extension(str(FIXTURE))

    assert result["toolkit"] == "cext-review-toolkit"
    assert result["discovery"]["extensions"]

    extension = result["discovery"]["extensions"][0]

    assert extension["module_name"] == "hello"
    assert extension["detection_method"] == "setup_py"

    assert set(result["scanners"]) == {
        "error_paths",
        "gil_usage",
        "module_state",
        "null_checks",
        "refcounts",
    }
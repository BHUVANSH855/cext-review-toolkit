from __future__ import annotations

import asyncio
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


REPO_ROOT = Path(__file__).resolve().parents[1]
SERVER = REPO_ROOT / "openai" / "mcp_server" / "server.py"


async def _list_tools():
    server_params = StdioServerParameters(
        command="python",
        args=[str(SERVER)],
        cwd=str(REPO_ROOT),
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            return await session.list_tools()


def test_mcp_server_exposes_cext_health() -> None:
    result = asyncio.run(_list_tools())

    names = {tool.name for tool in result.tools}

    assert "cext_health" in names


def test_mcp_server_exposes_review_tools() -> None:
    result = asyncio.run(_list_tools())

    names = {tool.name for tool in result.tools}

    assert {
        "cext_health",
        "list_scanners",
        "scanner_catalog",
        "review_extension",
    }.issubset(names)
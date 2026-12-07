"""Fuzz tests for agudeza-bisociation-engine."""
from __future__ import annotations

import io
import json

from agudeza_bisociation_engine import (
    apply_gracian_razor,
    collide_bisociation_frames,
    extract_axioms_and_parables,
)
from agudeza_bisociation_engine.mcp_server import (
    MAX_STDIN_LINE_BYTES,
    handle_rpc_request,
    run_stdio_server,
)


def test_fuzz_empty_and_malformed_inputs() -> None:
    assert collide_bisociation_frames([])["match_count"] == 0
    assert apply_gracian_razor("")["original_sentence_count"] == 0
    assert extract_axioms_and_parables("")["axiom_count"] == 0


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{bad json\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]


def test_fuzz_mcp_unknown_method_and_tool() -> None:
    resp_m = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "nope/method"})
    assert resp_m is not None
    assert resp_m["error"]["code"] == -32601

    resp_t = handle_rpc_request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "unknown_tool", "arguments": {}},
    })
    assert resp_t is not None
    assert resp_t["result"]["isError"] is True
    assert "error" in json.loads(resp_t["result"]["content"][0]["text"])

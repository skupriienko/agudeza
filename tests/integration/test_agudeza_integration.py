"""Integration tests for agudeza CLI and MCP server."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agudeza.cli import main as cli_main
from agudeza.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_cli_all_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    col_file = tmp_path / "col.json"
    col_file.write_text(
        json.dumps({"problem_invariants": ["anomaly_detection", "isolation"]}),
        encoding="utf-8",
    )
    assert cli_main(["collide", str(col_file)]) == 0
    assert json.loads(capsys.readouterr().out)["match_count"] >= 1

    assert cli_main(["razor", "--text", "Rust prevents memory corruption."]) == 0
    assert json.loads(capsys.readouterr().out)["kept_sentence_count"] == 1

    assert cli_main(["axioms", "--text", "If tests fail then block merge."]) == 0
    assert json.loads(capsys.readouterr().out)["axiom_count"] == 1

    note_file = tmp_path / "note.md"
    note_file.write_text("If tests fail then block merge.\nPure Rust is fast.", encoding="utf-8")
    assert cli_main(["distill", str(note_file)]) == 0
    assert json.loads(capsys.readouterr().out)["axioms"]["axiom_count"] == 1

    assert cli_main(["scan-notes", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["file_count"] == 1

    bis_file = tmp_path / "bis.json"
    bis_file.write_text(
        json.dumps(
            {"problem_invariants": ["isolation"], "problem_text": "Pure Rust isolates faults."}
        ),
        encoding="utf-8",
    )
    assert cli_main(["bisociate", str(bis_file)]) == 0
    assert json.loads(capsys.readouterr().out)["collision"]["match_count"] >= 1

    assert cli_main(["catalog"]) == 0
    assert json.loads(capsys.readouterr().out)["catalog_count"] == 6

    assert cli_main(["benchmark", "--iterations", "10"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True


def test_mcp_protocol_and_tools() -> None:
    init = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert init["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert PROTOCOL_VERSION == "2026-07-28"

    listed = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert listed is not None
    assert len(listed["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    call_res = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "agudeza_collide_frames",
                "arguments": {"problem_invariants": ["anomaly_detection", "isolation"]},
            },
        }
    )
    assert call_res is not None
    assert call_res["result"]["isError"] is False
    payload = json.loads(call_res["result"]["content"][0]["text"])
    assert payload["match_count"] >= 1

"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for agudeza."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

from .engine import (
    apply_gracian_razor,
    bisociate,
    collide_bisociation_frames,
    distill_text,
    extract_axioms_and_parables,
    get_catalog,
    scan_notes,
)
from .rust_core import benchmark_backends

SERVER_NAME = "agudeza-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "agudeza_collide_frames",
        "description": "Pair engineering problem invariants with distant physics/biology/jurisprudence mechanisms.",
        "inputSchema": {
            "type": "object",
            "required": ["problem_invariants"],
            "properties": {
                "problem_invariants": {"type": "array"},
                "mechanism_catalog": {"type": "array"},
            },
        },
    },
    {
        "name": "agudeza_gracian_razor",
        "description": "Score paragraph information density and strip low-entropy filler sentences.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}, "min_density": {"type": "number"}},
        },
    },
    {
        "name": "agudeza_extract_axioms",
        "description": "Distill Markdown/PKM notes into testable IF-THEN maxims.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}},
        },
    },
    {
        "name": "agudeza_distill_text",
        "description": "Run Gracian Razor compression and axiom extraction together.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}, "min_density": {"type": "number"}},
        },
    },
    {
        "name": "agudeza_scan_notes",
        "description": "Scan a local Markdown directory for density and axioms.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "min_density": {"type": "number"}},
        },
    },
    {
        "name": "agudeza_bisociate",
        "description": "Run bisociation matching and problem description compression.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "problem_invariants": {"type": "array"},
                "problem_text": {"type": "string"},
            },
        },
    },
    {
        "name": "agudeza_catalog",
        "description": "Return the built-in cross-domain mechanism catalog.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "agudeza_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "agudeza_collide_frames":
        return collide_bisociation_frames(args["problem_invariants"], args.get("mechanism_catalog"))
    if name == "agudeza_gracian_razor":
        return apply_gracian_razor(
            str(args["text"]), min_density=float(args.get("min_density", 0.65))
        )
    if name == "agudeza_extract_axioms":
        return extract_axioms_and_parables(str(args["text"]))
    if name == "agudeza_distill_text":
        return distill_text(str(args["text"]), min_density=float(args.get("min_density", 0.65)))
    if name == "agudeza_scan_notes":
        return scan_notes(
            Path(str(args.get("path", "."))), min_density=float(args.get("min_density", 0.65))
        )
    if name == "agudeza_bisociate":
        return bisociate(args)
    if name == "agudeza_catalog":
        return get_catalog()
    if name == "agudeza_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()

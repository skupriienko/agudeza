"""Command-line interface for agudeza-bisociation-engine (9 subcommands)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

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


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agudeza-bisociation-engine",
        description="Koestler/Gracian cross-domain bisociation matcher, Gracian Razor, and IF-THEN axiom distiller.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_col = sub.add_parser("collide", help="Match engineering invariants against cross-domain mechanisms")
    p_col.add_argument("input_json", type=Path)
    p_col.add_argument("--json", action="store_true")

    p_raz = sub.add_parser("razor", help="Score information density and strip filler sentences")
    p_raz.add_argument("target", nargs="?", default=None)
    p_raz.add_argument("--text", default=None)
    p_raz.add_argument("--min-density", type=float, default=0.65)
    p_raz.add_argument("--json", action="store_true")

    p_ax = sub.add_parser("axioms", help="Distill Markdown/PKM notes into testable IF-THEN axioms")
    p_ax.add_argument("target", nargs="?", default=None)
    p_ax.add_argument("--text", default=None)
    p_ax.add_argument("--json", action="store_true")

    p_dis = sub.add_parser("distill", help="Run Gracian Razor and axiom extraction on a file")
    p_dis.add_argument("input_file", type=Path)
    p_dis.add_argument("--min-density", type=float, default=0.65)
    p_dis.add_argument("--json", action="store_true")

    p_scan = sub.add_parser("scan-notes", help="Scan a Markdown directory for density and axioms")
    p_scan.add_argument("path", type=Path, default=Path("."), nargs="?")
    p_scan.add_argument("--min-density", type=float, default=0.65)
    p_scan.add_argument("--json", action="store_true")

    p_bis = sub.add_parser("bisociate", help="Run bisociation matching and problem prose compression")
    p_bis.add_argument("input_json", type=Path)
    p_bis.add_argument("--json", action="store_true")

    p_cat = sub.add_parser("catalog", help="Print built-in cross-domain mechanism catalog")
    p_cat.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "collide":
        payload = _read_json_input(args.input_json)
        invs = payload["problem_invariants"] if isinstance(payload, dict) else payload
        cat = payload.get("mechanism_catalog") if isinstance(payload, dict) else None
        _emit(collide_bisociation_frames(invs, cat), as_json=True)
        return 0
    if args.command == "razor":
        if args.text is not None:
            content = str(args.text)
        elif args.target is not None:
            content = Path(args.target).read_text(encoding="utf-8")
        else:
            parser.error("razor requires either a file path or --text")
        _emit(apply_gracian_razor(content, min_density=args.min_density), as_json=True)
        return 0
    if args.command == "axioms":
        if args.text is not None:
            content = str(args.text)
        elif args.target is not None:
            content = Path(args.target).read_text(encoding="utf-8")
        else:
            parser.error("axioms requires either a file path or --text")
        _emit(extract_axioms_and_parables(content), as_json=True)
        return 0
    if args.command == "distill":
        content = args.input_file.read_text(encoding="utf-8")
        _emit(distill_text(content, min_density=args.min_density), as_json=True)
        return 0
    if args.command == "scan-notes":
        _emit(scan_notes(args.path, min_density=args.min_density), as_json=True)
        return 0
    if args.command == "bisociate":
        payload = _read_json_input(args.input_json)
        _emit(bisociate(payload), as_json=True)
        return 0
    if args.command == "catalog":
        _emit(get_catalog(), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

# `agudeza` Technical Specification

## 1. Purpose & Scope

`agudeza` is a zero-dependency Python + Pure Safe Rust (`#![forbid(unsafe_code)]`) engine for:
1. **Cross-Domain Bisociation (`collide_bisociation_frames`, `bisociate`)**: Structural isomorphism scoring between engineering problem invariants and curated mechanisms from physics, biology, and jurisprudence.
2. **Gracian Razor (`apply_gracian_razor`)**: Information-density sentence scoring and filler-clause stripping with deterministic compression metrics.
3. **Axiom & Parable Distillation (`extract_axioms_and_parables`, `distill_text`, `scan_notes`)**: Extraction of causal `IF -> THEN` operational maxims from raw technical notes and Markdown PKM vaults.

## 2. Architecture

| Layer | Module | Responsibility |
| :--- | :--- | :--- |
| Public API | `src/agudeza/engine.py` | High-level Python functions (`collide_bisociation_frames`, `apply_gracian_razor`, `extract_axioms_and_parables`, `distill_text`, `scan_notes`, `bisociate`, `get_catalog`) |
| Execution Bridge | `src/agudeza/rust_core/worker.py`, `fallback.py` | Persistent/one-shot subprocess bridge to `agudeza-worker` with exact pure-Python parity fallback |
| Pure Safe Rust Core | `rust/src/lib.rs`, `rust/src/main.rs` | `#![forbid(unsafe_code)]` NDJSON worker (`agudeza-worker`) implementing zero-dependency JSON parser and parity scoring engines |
| CLI | `src/agudeza/cli.py` | 9 subcommands (`collide`, `razor`, `axioms`, `distill`, `scan-notes`, `bisociate`, `catalog`, `benchmark`, `mcp`) |
| MCP Server | `src/agudeza/mcp_server.py` | Stdio JSON-RPC 2.0 server (`protocolVersion: 2026-07-28`, 4 MiB line guard, 8 tools) |

## 3. Invariants & Guarantees

- **Zero Runtime Dependencies**: Standard library only in Python; zero external crates in `rust/Cargo.toml`.
- **Memory Safety**: `#![forbid(unsafe_code)]` enforced at crate root in `rust/src/lib.rs`.
- **Backend Parity**: `backend="rust"` and `backend="python"` produce identical structural outputs (excluding the `"backend"` metadata field).
- **Bounded Scoring**:
  - `0.0 <= isomorphism_score <= 1.0`
  - `0.0 <= compression_ratio <= 1.0`
  - `kept_sentence_count + stripped_sentence_count == original_sentence_count`
- **MCP Input Guard**: Lines exceeding `4_194_304` bytes (`MAX_STDIN_LINE_BYTES`) are rejected safely without OOM.

## 4. Interfaces

### CLI Entrypoints
- `agudeza <subcommand> ...`
- `agudeza-mcp` (stdio JSON-RPC 2.0)

### MCP Tools (`protocolVersion: 2026-07-28`)
- `agudeza_collide_frames`
- `agudeza_gracian_razor`
- `agudeza_extract_axioms`
- `agudeza_distill_text`
- `agudeza_scan_notes`
- `agudeza_bisociate`
- `agudeza_get_catalog`
- `agudeza_benchmark_backends`

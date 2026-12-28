# `agudeza` Architecture

## Overview

`agudeza` is a zero-dependency prose-density compressor, cross-domain bisociation matcher, and `IF -> THEN` axiom distiller (`dependencies = []`, Python 3.10+). Named after Baltasar Gracián's 1648 treatise *Agudeza y Arte de Ingenio*, it combines **Gracian Razor** low-entropy filler stripping with **Arthur Koestler's bisociation matrix** to surface structural isomorphisms across engineering domains deterministically.

The runtime ships a 9-subcommand CLI (`agudeza`), an 8-tool stdio JSON-RPC 2.0 MCP server (`agudeza-mcp`, `protocolVersion: 2026-07-28`, 4 MiB line guard), and an optional Pure Safe Rust (`#![forbid(unsafe_code)]`) NDJSON worker (`agudeza-worker`) with exact pure-Python fallback parity.

## Dual-Plane System Architecture

```text
  Bloated Prose / Architecture Notes / Structural Invariant Tags
                                 |
                                 v
  +-----------------------------------------------------------------+
  |    Public Surface: CLI (agudeza) | Python SDK | MCP (8 tools)   |
  |  collide | razor | axioms | distill | scan-notes | bisociate |  |
  |  catalog | benchmark | mcp  (4 MiB stdin line guard)            |
  +------------------------------+----------------------------------+
                                 |
                                 v
  +-----------------------------------------------------------------+
  |         Core Engine (src/agudeza/engine.py)                     |
  |  apply_gracian_razor()      |  collide_bisociation_frames()     |
  |  extract_axioms_and_parables() | distill_text() | scan_notes()  |
  |  bisociate()                |  get_catalog()                    |
  +------------------------------+----------------------------------+
                                 |
               +-----------------+-----------------+
               v                                   v
  [agudeza-worker (Safe Rust)]          [rust_core/ Fallback]
  (NDJSON, #![forbid(unsafe_code)])     (exact 1:1 Python parity)
               +-----------------+-----------------+
                                 v
    Compressed Razor Text | Bisociation Matches | IF -> THEN Axioms
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols / Commands | Responsibility |
| :--- | :--- | :--- |
| `src/agudeza/engine.py` | `collide_bisociation_frames()`, `apply_gracian_razor()`, `extract_axioms_and_parables()`, `distill_text()`, `scan_notes()`, `bisociate()`, `get_catalog()` | Deterministic sentence-level density scoring, invariant overlap bisociation matching, and `IF -> THEN` axiom extraction. |
| `src/agudeza/rust_core/` & `rust/` | `agudeza-worker` | `#![forbid(unsafe_code)]` Pure Safe Rust NDJSON worker accelerating scoring and matching with exact Python parity. |
| `src/agudeza/cli.py` | `9` subcommands (`collide`, `razor`, `axioms`, `distill`, `scan-notes`, `bisociate`, `catalog`, `benchmark`, `mcp`) | Deterministic CLI interface with repeatable structured outputs. |
| `src/agudeza/mcp_server.py` | `agudeza-mcp` (`8` tools) | Stdio JSON-RPC 2.0 server (`protocolVersion: 2026-07-28`) with a 4 MiB line guard. |
| `examples/quickstart.py` | Runnable end-to-end script | Demonstrates `apply_gracian_razor`, `collide_bisociation_frames`, and `distill_text`. |

## Three Core Primitives

1. **Gracian Razor (`apply_gracian_razor`):** Scores sentences deterministically for lexical/information density and strips low-entropy filler clauses (e.g., *"At the end of the day, it is important to note that..."*).
2. **Koestler Bisociation Matcher (`collide_bisociation_frames`, `bisociate`):** Intersects caller-supplied structural invariant tags (e.g., `["anomaly_detection", "self_baseline", "isolation"]`) against the built-in cross-domain catalog (`get_catalog()`).
3. **Axiom Distiller (`extract_axioms_and_parables`, `distill_text`):** Extracts compact, testable `IF -> THEN` engineering axioms from longer operational notes.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Oversized MCP JSON-RPC line | Memory exhaustion on stdio server | 8 | Unbounded client payload | 2 | 4 MiB line guard | Reject lines exceeding 4 MiB inside `agudeza-mcp` |
| Aggressive stripping on legal/literary text | Loss of load-bearing clauses | 7 | Wrong genre passed to Gracian Razor | 3 | Docs review | Explicitly document non-goals in `When NOT to Use` |
| Rust worker binary unavailable | CLI failure on Python-only install | 4 | Installed without Cargo build | 4 | Fallback router | Transparent 1:1 pure-Python fallback |
| Missed synonym match in bisociation | False negative on novel tag wording | 5 | Exact invariant-overlap model | 3 | Catalog review | Document exact-overlap boundary vs. dense embeddings |
| Filler survives density check | Bloated note output | 4 | Unseen boilerplate phrasing | 3 | Unit tests | Maintain curated filler patterns and Hypothesis checks |

## Operational Boundaries & Non-Goals

- **Not Generative LLM Rewriting:** Performs deterministic density scoring and structural matching rather than stochastic paraphrasing or tone shifting.
- **Not Large-Scale Vector Search:** The built-in bisociation catalog uses exact invariant overlap rather than dense embeddings over millions of documents.
- **Not for Legal Contracts or Creative Fiction:** Gracian Razor strips low-entropy clauses aggressively; do not run it where every conversational or legal clause is load-bearing.

## Verification Strategy

- `pytest -q` (with `-W error` and Hypothesis property tests) verifies all primitives and Rust/Python parity.
- `ruff check .` (`line-length = 100`) and `mypy` verify style and type hygiene (`py.typed`).
- `agudeza benchmark --iterations 50` checks deterministic throughput.
- `examples/quickstart.py` validates end-to-end API behavior.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| Rust Worker (`agudeza-worker`) | Optional | `#![forbid(unsafe_code)]`, NDJSON stdio IPC |
| CLI (`agudeza`) | Supported | 9 deterministic subcommands |
| MCP (`agudeza-mcp`) | Supported | 8 stdio JSON-RPC 2.0 tools (`2026-07-28`, 4 MiB guard) |

## Additional Implementation Notes

- **Zero External Network Calls:** Executes 100% locally with zero API keys, LLM tokens, or telemetry.
- **Apache-2.0 License:** Permissive open-source licensing (`LICENSE`, `NOTICE`).
- **NDJSON Worker Protocol:** Lightweight newline-delimited JSON IPC between Python and `agudeza-worker`.
- **Deterministic Outputs:** Identical inputs yield identical compressed prose, bisociation hits, and extracted axioms.
- **Lightweight Packaging:** Installs cleanly via `pip install -e .` without pulling PyTorch or Transformers.
- **Fast Cold Start:** Completes single-note compression and bisociation lookups in milliseconds.
- **Clear Architecture:** Separates public API (`engine.py`), worker bridge (`rust_core/`), CLI (`cli.py`), and MCP server (`mcp_server.py`).
- **Typed API:** Ships `py.typed` for downstream static typing integration.
- **Note Scanning (`scan-notes`):** Batch-scans local Markdown directories for dense structural insights and reusable axioms.
- **Zero Side Effects:** All compression and bisociation commands operate strictly read-only on caller-provided text.
- **Cross-Platform:** Runs identically on Linux, macOS, and Windows CI runners.
- **Test Discipline:** Enforces `-W error` across pytest runs so deprecation or runtime warnings fail fast.
- **Interactive Lab:** Paired with browser demo at `https://skupriienko.github.io/#ai-lab`.
- **Minimal Attack Surface:** Pure Python stdlib plus `#![forbid(unsafe_code)]` Rust eliminates transitive dependency CVEs.
- **No External Config Files:** Runs directly from CLI flags or Python function arguments with sensible defaults.
- **Exact Invariant Matching:** Avoids hallucinated analogies by matching explicit structural tags in `get_catalog()`.
- **Clean Error Handling:** Validates malformed inputs and oversized MCP lines with structured JSON-RPC errors.
- **Hypothesis Property Testing:** Verifies invariants across diverse sentence structures and edge-case inputs.
- **Deterministic Benchmarking:** `agudeza benchmark --iterations 50` provides repeatable timing checks.
- **Low Memory Footprint:** Streaming sentence-level scoring handles large notes with minimal RAM.
- **Portable Skill Fit:** Designed for direct invocation from coding-agent harnesses and local PKM workflows.
- **Modular Test Layout:** Keeps unit, property, and integration tests cleanly separated under `tests/`.
- **Strict Type Checking:** Passes `mypy` across Python 3.10–3.13 with `warn_return_any = true`.

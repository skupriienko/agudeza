# agudeza

![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)
[![CI](https://github.com/skupriienko/agudeza/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/agudeza/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Cut bloated technical prose and single-domain tunnel vision: zero-dependency Koestler bisociation matcher, Gracian Razor density compressor, and `IF -> THEN` axiom distiller with a Pure Safe Rust core.

## The Problem
Technical prose and architecture notes rot from two opposite failures: bloated filler that buries the signal, and domain tunnel vision that recycles stale solutions. `agudeza` pairs Arthur Koestler's bisociation matrix with Baltasar Gracian's aphoristic compression to surface cross-domain structural isomorphisms and distill dense, testable `IF -> THEN` axioms—deterministically and with zero runtime dependencies.

## Installation

```bash
pip install "git+https://github.com/skupriienko/agudeza.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

See below for `agudeza` details and runnable verification examples.


### CLI Quickstart

```bash
agudeza razor --text "Bounded queues prevent tail-latency spikes under burst traffic."
agudeza axioms --text "When retries lack jitter, thundering herds overwhelm the database."
agudeza catalog
agudeza benchmark --iterations 50
```

## Python API Quickstart

See [`examples/quickstart.py`](examples/quickstart.py) for a complete runnable script:

```python
from agudeza import apply_gracian_razor, collide_bisociation_frames, distill_text

collision = collide_bisociation_frames(["anomaly_detection", "self_baseline", "isolation"])
razor = apply_gracian_razor(
    "At the end of the day, it is important to note that things happen. "
    "Bounded queues prevent tail-latency spikes under burst traffic."
)
print(razor["razor_text"])
distilled = distill_text("When retries lack jitter, thundering herds overwhelm the database.")
```

## MCP Server Configuration

Add `agudeza-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "agudeza": {
      "command": "agudeza-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

See [`docs/spec.md`](docs/spec.md), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), and [`docs/COMPETITIVE_RESEARCH.md`](docs/COMPETITIVE_RESEARCH.md) for full invariants, schemas, and interface contracts.

## Competitive Comparison Matrix

| Capability | `agudeza` | `vale-cli/vale` | `amperser/proselint` | `stokaro/unswell` | `LLMLingua-2` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Deterministic Gracian Razor compression | Yes (`apply_gracian_razor`) | Style lint only | Style lint only | AI-fluff lint only | Token-drop ML model |
| Koestler bisociation invariant matching | Yes (`collide_bisociation_frames`) | None | None | None | None |
| `IF -> THEN` axiom distillation | Yes (`distill_text`) | None | None | None | None |
| Runtime dependencies | Zero (`stdlib` + Safe Rust) | Go binary + YAML | Python | Go / WASM | PyTorch / Transformers |
| Safe Rust worker + 8 MCP tools | Yes (`agudeza-worker`, `agudeza-mcp`) | None | None | WASM | None |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for primary sources.

- **`src/agudeza/engine.py`**: Public API (`collide_bisociation_frames`, `apply_gracian_razor`, `extract_axioms_and_parables`, `distill_text`, `scan_notes`, `bisociate`, `get_catalog`).
- **`src/agudeza/rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust NDJSON worker (`agudeza-worker`) with exact pure-Python fallback parity.
- **`src/agudeza/cli.py` & `src/agudeza/mcp_server.py`**: 9 CLI subcommands (`collide`, `razor`, `axioms`, `distill`, `scan-notes`, `bisociate`, `catalog`, `benchmark`, `mcp`) and 8 stdio JSON-RPC 2.0 MCP tools with a 4 MiB line guard.

## When NOT to Use

- **Generative rewriting or tone-shifting**: `agudeza` performs deterministic sentence-level density scoring and structural matching, not LLM paraphrasing.
- **Large-scale semantic embedding search**: The built-in bisociation catalog uses exact invariant overlap rather than vector similarity over millions of documents.
- **Preserving conversational or literary cadence**: Gracian Razor strips low-entropy filler sentences aggressively; do not run it on creative fiction or legal contracts where every clause is load-bearing.

## Maintainer

Serhii Kupriienko ([@skupriienko](https://github.com/skupriienko)) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Released under the **Apache-2.0** License. See [`LICENSE`](LICENSE) for full terms.

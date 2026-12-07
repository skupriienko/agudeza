# agudeza-bisociation-engine

[![CI](https://github.com/skupriienko/agudeza-bisociation-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/agudeza-bisociation-engine/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency Koestler/Gracian cross-domain bisociation matcher, Gracian Razor information-density prose compressor, and IF->THEN axiom distiller with Pure Safe Rust core.

## Why It Exists

Technical prose and creative problem-solving suffer from two opposite pathologies: bloated filler that buries signal, and tunnel vision locked inside a single domain's vocabulary. `agudeza-bisociation-engine` pairs Arthur Koestler's bisociation matrix with Baltasar Gracian's aphoristic compression to surface cross-domain structural isomorphisms and distill dense, actionable axioms.

## First-Principles Architecture

- **`engine.py`**:
  - `collide_bisociation_frames` & `bisociate` — Matches problem structures against curated physics, biology, and jurisprudence mechanism catalogs via structural isomorphism scoring.
  - `apply_gracian_razor` — Strips filler clauses and measures information-density compression ratio.
  - `extract_axioms_and_parables` & `distill_text` — Distills raw notes into crisp `IF -> THEN` operational axioms.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker (`agudeza-worker`) with exact pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`collide`, `razor`, `axioms`, `distill`, `scan-notes`, `bisociate`, `catalog`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/agudeza-bisociation-engine.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
agudeza-bisociation-engine razor --text "In order to succeed, we must test. Tests catch bugs."
agudeza-bisociation-engine axioms --text "When queues grow unbounded, latency spikes."
agudeza-bisociation-engine catalog
agudeza-bisociation-engine benchmark --iterations 200
```

## Python API Quickstart

```python
from agudeza_bisociation_engine import apply_gracian_razor, distill_text

compressed = apply_gracian_razor("In order to succeed, we must test. Tests catch bugs.")
distilled = distill_text("When retries lack jitter, thundering herds overwhelm the database.")
```

## MCP Server Configuration

Add `agudeza-bisociation-engine-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "agudeza-bisociation-engine": {
      "command": "agudeza-bisociation-engine-mcp",
      "args": []
    }
  }
}
```

## License

Released under the **Apache-2.0** License. See [`LICENSE`](LICENSE) for full terms.

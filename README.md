# agudeza-bisociation-engine

> **Zero-Dependency Koestler/Gracian Cross-Domain Bisociation Matcher, Gracian Razor Prose Compressor, and IF-THEN Axiom Distiller.**

- **Version:** `1.0.0` · **License:** `Apache-2.0`
- **Runtime Dependencies:** `0` (`Python >=3.10` stdlib + `#![forbid(unsafe_code)]` Pure Safe Rust worker `agudeza-worker`)
- **MCP Protocol:** `2026-07-28` (`agudeza-bisociation-engine-mcp`, 8 tools, 4 MiB stdin guard)

## Quickstart

```bash
pip install -e .
agudeza-bisociation-engine razor --text "In order to succeed, we must test. Tests catch bugs."
agudeza-bisociation-engine benchmark --iterations 200
```

## CLI Subcommands (9)

- `collide <problem.json>` — Cross-domain structural isomorphism matching against physics/biology/jurisprudence mechanisms
- `razor <file_or_text>` — Score paragraph information density and strip low-entropy filler sentences
- `axioms <file_or_text>` — Distill Markdown/PKM notes into testable `IF -> THEN` maxims
- `distill <file>` — Combined Gracian Razor compression and axiom extraction
- `scan-notes <path>` — Scan a directory of Markdown notes for density and axioms
- `bisociate <problem.json>` — Combined bisociation matching and problem statement compression
- `catalog` — Print built-in cross-domain mechanism catalog
- `benchmark` — Python fallback vs Pure Safe Rust worker latency comparison
- `mcp` — Stdio JSON-RPC 2.0 MCP server (`2026-07-28`)

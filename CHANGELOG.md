# Changelog

All notable changes to `agudeza` are documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed repository, Python package, CLI entrypoint (`agudeza`), and MCP server (`agudeza-mcp`) from `agudeza-bisociation-engine` to `agudeza`.
- Updated `pyproject.toml` with pain-first description, repository URLs, and package metadata.
- Polished `README.md` with version badge, verified examples, technical architecture reference, `When NOT to Use`, and maintainer section.

### Added
- `examples/quickstart.py` demonstrating bisociation frame collision, Gracian Razor, axiom extraction, and distillation.
- `docs/spec.md` technical specification covering architecture, invariants, and interfaces.

## [1.0.0] - 2026-12-07

### Added
- Initial release of `agudeza-bisociation-engine` with Pure Safe Rust (`#![forbid(unsafe_code)]`) core, Python fallback parity, 9 CLI subcommands, and stdio MCP server (`protocolVersion: 2026-07-28`).

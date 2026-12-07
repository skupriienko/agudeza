"""agudeza-bisociation-engine: Zero-dependency bisociation, Gracian Razor, and axiom engine."""
from __future__ import annotations

from .engine import (
    apply_gracian_razor,
    bisociate,
    collide_bisociation_frames,
    distill_text,
    extract_axioms_and_parables,
    get_catalog,
    scan_notes,
)
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "apply_gracian_razor",
    "benchmark_backends",
    "bisociate",
    "collide_bisociation_frames",
    "distill_text",
    "extract_axioms_and_parables",
    "get_catalog",
    "scan_notes",
    "using_rust_backend",
]

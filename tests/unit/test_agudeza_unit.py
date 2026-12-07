"""Unit and Rust/Python parity tests for agudeza-bisociation-engine."""
from __future__ import annotations

import pytest

from agudeza_bisociation_engine import (
    apply_gracian_razor,
    collide_bisociation_frames,
    extract_axioms_and_parables,
    using_rust_backend,
)


def _strip_backend(res: dict[str, object]) -> dict[str, object]:
    return {k: v for k, v in res.items() if k != "backend"}


def test_rust_python_parity_all_engines() -> None:
    if not using_rust_backend():
        pytest.skip("Rust worker binary not built")

    invs = ["anomaly_detection", "self_baseline", "isolation"]
    assert _strip_backend(collide_bisociation_frames(invs, backend="rust")) == _strip_backend(
        collide_bisociation_frames(invs, backend="python")
    )

    prose = "At the end of the day, it is important to note that things happen. Pure Rust prevents memory corruption."
    assert _strip_backend(apply_gracian_razor(prose, backend="rust")) == _strip_backend(
        apply_gracian_razor(prose, backend="python")
    )

    notes = (
        "- If latency exceeds 200ms then shed non-critical load.\n"
        "- If error rate spikes -> open circuit breaker.\n"
        "When queue depth rises, apply backpressure.\n"
    )
    assert _strip_backend(extract_axioms_and_parables(notes, backend="rust")) == _strip_backend(
        extract_axioms_and_parables(notes, backend="python")
    )

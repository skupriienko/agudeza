"""Deterministic mutation tests for agudeza-bisociation-engine."""
from __future__ import annotations

from agudeza_bisociation_engine import (
    apply_gracian_razor,
    collide_bisociation_frames,
    extract_axioms_and_parables,
)


def test_mutation_shared_invariants_create_matches() -> None:
    empty = collide_bisociation_frames(["nonexistent_invariant_xyz"])
    matched = collide_bisociation_frames(["anomaly_detection", "self_baseline"])
    assert empty["match_count"] == 0
    assert matched["match_count"] >= 1


def test_mutation_cliche_filler_gets_stripped() -> None:
    dense = apply_gracian_razor("Rust enforces memory safety without garbage collection.")
    filler = apply_gracian_razor("At the end of the day, it is important to note that things happen.")
    assert dense["kept_sentence_count"] == 1
    assert filler["stripped_sentence_count"] == 1


def test_mutation_causal_form_yields_axiom() -> None:
    plain = extract_axioms_and_parables("Latency was 200ms yesterday.")
    causal = extract_axioms_and_parables("If latency exceeds 200ms then shed load.")
    assert plain["axiom_count"] == 0
    assert causal["axiom_count"] == 1

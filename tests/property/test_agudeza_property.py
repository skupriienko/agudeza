"""Hypothesis property tests for agudeza."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from agudeza import (
    apply_gracian_razor,
    collide_bisociation_frames,
    extract_axioms_and_parables,
)


@settings(deadline=None)
@given(st.lists(st.text(min_size=1, max_size=20), max_size=6))
def test_collide_bounds(invs: list[str]) -> None:
    res = collide_bisociation_frames(invs, backend="python")
    for m in res["matches"]:
        assert 0.0 <= m["isomorphism_score"] <= 1.0


@settings(deadline=None)
@given(st.text(max_size=150))
def test_razor_partition(text: str) -> None:
    res = apply_gracian_razor(text, backend="python")
    assert (
        res["kept_sentence_count"] + res["stripped_sentence_count"]
        == res["original_sentence_count"]
    )
    assert 0.0 <= res["compression_ratio"] <= 1.0
    assert 0.0 <= res["mean_density"] <= 1.0


@settings(deadline=None)
@given(st.text(max_size=120))
def test_axioms_non_negative(text: str) -> None:
    res = extract_axioms_and_parables(text, backend="python")
    assert res["axiom_count"] == len(res["axioms"])

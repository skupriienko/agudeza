"""Quickstart example for agudeza: bisociation, Gracian Razor, and axiom distillation."""
from __future__ import annotations

from agudeza import (
    apply_gracian_razor,
    bisociate,
    collide_bisociation_frames,
    distill_text,
    extract_axioms_and_parables,
    get_catalog,
    using_rust_backend,
)


def main() -> None:
    print(f"Using Rust backend: {using_rust_backend()}")

    # 1. Cross-domain bisociation frame collision
    collision = collide_bisociation_frames(
        ["anomaly_detection", "self_baseline", "isolation"],
    )
    print(f"Bisociation matches: {collision['match_count']}")
    for match in collision["matches"][:2]:
        print(
            f"  - [{match['domain']}] {match['mechanism']} "
            f"(score={match['isomorphism_score']:.2f})"
        )

    # 2. Gracian Razor information-density compression
    prose = (
        "At the end of the day, it is important to note that things happen. "
        "Bounded queues prevent tail-latency spikes under burst traffic."
    )
    razor = apply_gracian_razor(prose)
    print(
        f"Razor kept {razor['kept_sentence_count']}/{razor['original_sentence_count']} "
        f"sentences (compression={razor['compression_ratio']:.2f}): {razor['razor_text']}"
    )

    # 3. IF -> THEN operational axiom extraction
    notes = "When retries lack jitter, thundering herds overwhelm the database."
    axioms = extract_axioms_and_parables(notes)
    print(f"Extracted {axioms['axiom_count']} axiom(s): {axioms['axioms']}")

    # 4. Combined distillation & full bisociation bundle
    distilled = distill_text(prose + " " + notes)
    print(f"Distilled backend: {distilled['backend']}")

    bundle = bisociate(
        {
            "problem_invariants": ["backpressure", "queue_bound"],
            "problem_text": "Unbounded queues cause cascading out-of-memory failures.",
        }
    )
    print(f"Bundle matches: {bundle['collision']['match_count']}")
    print(f"Built-in catalog size: {get_catalog()['catalog_count']}")


if __name__ == "__main__":
    main()

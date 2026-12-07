"""Public high-level API for agudeza-bisociation-engine."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .rust_core import (
    apply_gracian_razor_raw,
    collide_bisociation_frames_raw,
    extract_axioms_and_parables_raw,
)
from .rust_core.fallback import BUILTIN_CATALOG


def collide_bisociation_frames(
    problem_invariants: Sequence[str],
    mechanism_catalog: Sequence[Mapping[str, Any]] | None = None,
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Pair engineering problem invariants with distant physics/biology/jurisprudence mechanisms."""
    return collide_bisociation_frames_raw(problem_invariants, mechanism_catalog, backend=backend)


def apply_gracian_razor(
    text: str,
    *,
    min_density: float = 0.65,
    backend: str = "auto",
) -> dict[str, Any]:
    """Score paragraph information density and strip low-entropy filler sentences."""
    return apply_gracian_razor_raw(text, min_density=min_density, backend=backend)


def extract_axioms_and_parables(text: str, *, backend: str = "auto") -> dict[str, Any]:
    """Distill Markdown/PKM notes into testable IF -> THEN maxims."""
    return extract_axioms_and_parables_raw(text, backend=backend)


def distill_text(text: str, *, min_density: float = 0.65, backend: str = "auto") -> dict[str, Any]:
    """Run Gracian Razor compression and IF -> THEN axiom extraction together."""
    razor = apply_gracian_razor(text, min_density=min_density, backend=backend)
    axioms = extract_axioms_and_parables(text, backend=backend)
    return {
        "razor": razor,
        "axioms": axioms,
        "backend": razor["backend"],
    }


def scan_notes(notes_dir: Path, *, min_density: float = 0.65, backend: str = "auto") -> dict[str, Any]:
    """Scan a directory of Markdown notes for density and axioms."""
    if not notes_dir.exists():
        raise FileNotFoundError(f"Notes directory does not exist: {notes_dir}")
    files = sorted(notes_dir.rglob("*.md"))
    combined = "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in files)
    distilled = distill_text(combined, min_density=min_density, backend=backend)
    return {
        "notes_dir": str(notes_dir),
        "file_count": len(files),
        "razor": distilled["razor"],
        "axioms": distilled["axioms"],
        "backend": distilled["backend"],
    }


def bisociate(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run bisociation matching plus Gracian Razor compression on problem description."""
    collision = collide_bisociation_frames(
        bundle.get("problem_invariants", []),
        bundle.get("mechanism_catalog"),
        backend=backend,
    )
    razor = apply_gracian_razor(str(bundle.get("problem_text", "")), backend=backend)
    return {
        "collision": collision,
        "razor": razor,
        "backend": collision["backend"],
    }


def get_catalog() -> dict[str, Any]:
    """Return the built-in cross-domain bisociation mechanism catalog."""
    return {"catalog_count": len(BUILTIN_CATALOG), "mechanisms": BUILTIN_CATALOG}

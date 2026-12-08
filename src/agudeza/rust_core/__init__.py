"""Rust-first dispatch layer with exact pure-Python fallback parity."""
from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'agudeza-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def collide_bisociation_frames_raw(
    problem_invariants: Sequence[str],
    mechanism_catalog: Sequence[Mapping[str, Any]] | None = None,
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_invs = [str(s) for s in problem_invariants]
    norm_cat = [dict(c) for c in mechanism_catalog] if mechanism_catalog else []
    res = _dispatch(
        "collide_bisociation_frames",
        {"problem_invariants": norm_invs, "mechanism_catalog": norm_cat},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.collide_bisociation_frames(norm_invs, norm_cat or None)
    )


def apply_gracian_razor_raw(
    text: str,
    *,
    min_density: float = 0.65,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = str(text)
    res = _dispatch(
        "apply_gracian_razor",
        {"text": norm, "min_density": min_density},
        backend,
    )
    return res if res is not None else fallback.apply_gracian_razor(norm, min_density=min_density)


def extract_axioms_and_parables_raw(text: str, *, backend: str = "auto") -> dict[str, Any]:
    norm = str(text)
    res = _dispatch("extract_axioms_and_parables", {"text": norm}, backend)
    return res if res is not None else fallback.extract_axioms_and_parables(norm)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    invs = ["anomaly_detection", "self_baseline", "isolation"]
    prose = "At the end of the day, it is important to note that things happen. Pure Rust prevents memory corruption."
    notes = "- If latency exceeds 200ms then shed non-critical load.\nWhen queue depth rises, apply backpressure."

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.collide_bisociation_frames(invs)
        fallback.apply_gracian_razor(prose)
        fallback.extract_axioms_and_parables(notes)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            collide_bisociation_frames_raw(invs, backend="rust")
            apply_gracian_razor_raw(prose, backend="rust")
            extract_axioms_and_parables_raw(notes, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }

"""Pure-Python fallback parity engine for agudeza."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

BUILTIN_CATALOG: list[dict[str, Any]] = [
    {
        "domain": "biology",
        "name": "Thymic Negative Selection",
        "invariants": ["anomaly_detection", "self_baseline", "isolation", "zero_signatures"],
        "mechanism": "Eliminate T-cells that react to Self; pass only Non-Self structural deviations.",
    },
    {
        "domain": "biology",
        "name": "Myelin Synaptic Pruning",
        "invariants": ["feedback_loop", "decay", "pruning", "graph_traversal"],
        "mechanism": "Strengthen repeatedly traversed pathways and prune unused connections.",
    },
    {
        "domain": "physics",
        "name": "Thermodynamic Hysteresis Buffer",
        "invariants": ["threshold_trigger", "cooldown", "stability", "oscillation_damping"],
        "mechanism": "Separate activation and recovery thresholds to prevent rapid state flapping.",
    },
    {
        "domain": "physics",
        "name": "Roche Tidal Limit",
        "invariants": ["coupling_overhead", "scale_collapse", "coordination_cost", "team_size"],
        "mechanism": "Exceeding critical coupling radius tears coherent structure apart.",
    },
    {
        "domain": "jurisprudence",
        "name": "Collateral Estoppel",
        "invariants": ["precedent_conflict", "immutability", "audit_trail", "consistency"],
        "mechanism": "Prevent re-litigating settled invariants against historical ledger.",
    },
    {
        "domain": "jurisprudence",
        "name": "Strict Liability Firewall",
        "invariants": ["blast_radius", "isolation", "gate", "deterministic_veto"],
        "mechanism": "Enforce hard boundary invariants regardless of caller intent.",
    },
]

FILLER_CLICHES: tuple[str, ...] = (
    "in order to",
    "it is important to note",
    "at the end of the day",
    "needless to say",
    "as a matter of fact",
    "moving forward",
    "all things considered",
    "it goes without saying",
)


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _tokenize_words(text: str) -> list[str]:
    tokens: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            tokens.append("".join(cur))
            cur.clear()
    if cur:
        tokens.append("".join(cur))
    return tokens


def _split_sentences_preserve(text: str) -> list[str]:
    out: list[str] = []
    cur: list[str] = []
    for ch in text:
        cur.append(ch)
        if ch in ".!?":
            trimmed = "".join(cur).strip()
            if trimmed:
                out.append(trimmed)
            cur.clear()
    trimmed = "".join(cur).strip()
    if trimmed:
        out.append(trimmed)
    return out


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "worker": "python-fallback",
        "forbid_unsafe": True,
    }


def collide_bisociation_frames(
    problem_invariants: Sequence[str],
    mechanism_catalog: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    prob_invs = {s.strip().lower() for s in problem_invariants if isinstance(s, str) and s.strip()}

    catalog: list[tuple[str, str, set[str], str]] = []
    if mechanism_catalog:
        for item in mechanism_catalog:
            dom_raw = item.get("domain")
            domain = dom_raw.strip().lower() if isinstance(dom_raw, str) else "general"
            name_raw = item.get("name")
            name = name_raw.strip() if isinstance(name_raw, str) else "unnamed"
            mech_raw = item.get("mechanism")
            mechanism = mech_raw.strip() if isinstance(mech_raw, str) else ""
            invs_raw = item.get("invariants")
            invs: set[str] = set()
            if isinstance(invs_raw, Sequence) and not isinstance(invs_raw, (str, bytes)):
                invs = {s.strip().lower() for s in invs_raw if isinstance(s, str) and s.strip()}
            catalog.append((domain, name, invs, mechanism))
    if not catalog:
        for b in BUILTIN_CATALOG:
            catalog.append(
                (
                    str(b["domain"]),
                    str(b["name"]),
                    set(b["invariants"]),
                    str(b["mechanism"]),
                )
            )

    scored: list[tuple[float, str, str, list[str], str]] = []
    for dom, name, invs, mech in catalog:
        union_cnt = len(prob_invs | invs)
        shared = sorted(prob_invs & invs)
        score = (len(shared) / union_cnt) if union_cnt > 0 else 0.0
        if shared:
            scored.append((score, dom, name, shared, mech))

    scored.sort(key=lambda x: (-x[0], x[1], x[2]))

    matches = [
        {
            "domain": dom,
            "name": name,
            "isomorphism_score": round(score, 4),
            "shared_invariants": shared,
            "mechanism": mech,
        }
        for score, dom, name, shared, mech in scored
    ]

    return {
        "problem_invariant_count": len(prob_invs),
        "match_count": len(matches),
        "top_match": matches[0] if matches else None,
        "matches": matches,
        "backend": "python",
    }


def apply_gracian_razor(text: str, *, min_density: float = 0.65) -> dict[str, Any]:
    min_d = _clamp(float(min_density), 0.0, 1.0)
    sentences = _split_sentences_preserve(text)
    kept: list[str] = []
    stripped: list[str] = []
    sum_density = 0.0

    for sent in sentences:
        lower = sent.lower()
        tokens = _tokenize_words(sent)
        unique = set(tokens)
        lexical_diversity = (len(unique) / len(tokens)) if tokens else 0.0
        filler_hits = sum(1 for c in FILLER_CLICHES if c in lower)
        penalty = filler_hits * 0.35
        density = _clamp(lexical_diversity - penalty, 0.0, 1.0)
        sum_density += density

        if density >= min_d and tokens:
            kept.append(sent)
        else:
            stripped.append(sent)

    orig_count = len(sentences)
    kept_count = len(kept)
    stripped_count = len(stripped)
    compression_ratio = (stripped_count / orig_count) if orig_count > 0 else 0.0
    mean_density = (sum_density / orig_count) if orig_count > 0 else 0.0

    return {
        "original_sentence_count": orig_count,
        "kept_sentence_count": kept_count,
        "stripped_sentence_count": stripped_count,
        "compression_ratio": round(compression_ratio, 4),
        "mean_density": round(mean_density, 4),
        "razor_text": " ".join(kept),
        "stripped_sentences": stripped,
        "backend": "python",
    }


def extract_axioms_and_parables(text: str) -> dict[str, Any]:
    axioms: list[dict[str, str]] = []
    for raw_line in text.splitlines():
        trimmed = raw_line.strip().lstrip("-*").strip()
        if not trimmed:
            continue
        lower = trimmed.lower()
        cond_opt: tuple[str, str] | None = None

        if_pos = lower.find("if ")
        if if_pos != -1:
            after_if = trimmed[if_pos + 3 :]
            after_if_lower = lower[if_pos + 3 :]
            then_pos = after_if_lower.find(" then ")
            if then_pos != -1:
                c = after_if[:then_pos].strip().rstrip(",")
                q = after_if[then_pos + 6 :].strip().rstrip(".")
                if c and q:
                    cond_opt = (c, q)
            else:
                arrow_pos = after_if.find("->")
                if arrow_pos != -1:
                    c = after_if[:arrow_pos].strip().rstrip(",")
                    q = after_if[arrow_pos + 2 :].strip().rstrip(".")
                    if c and q:
                        cond_opt = (c, q)
        else:
            when_pos = lower.find("when ")
            if when_pos != -1:
                after_when = trimmed[when_pos + 5 :]
                comma_pos = after_when.find(",")
                if comma_pos != -1:
                    c = after_when[:comma_pos].strip()
                    q = after_when[comma_pos + 1 :].strip().rstrip(".")
                    if c and q:
                        cond_opt = (c, q)

        if cond_opt is not None:
            cond, cons = cond_opt
            axioms.append(
                {
                    "condition": cond,
                    "consequence": cons,
                    "axiom": f"IF {cond} THEN {cons}",
                    "source_line": trimmed,
                }
            )

    return {
        "axiom_count": len(axioms),
        "axioms": axioms,
        "backend": "python",
    }

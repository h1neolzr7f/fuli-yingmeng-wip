"""Reusable CMA-ES curriculum stage-gating and checkpoint resume validation helpers."""

from __future__ import annotations

from typing import Any


def validate_resume_state(state: dict[str, Any], expected_dim: int) -> tuple[int, list[float]]:
    """Validate that a saved CMA state vector matches the expected NGAINS dimensionality."""
    if "stage" not in state or "x" not in state:
        raise ValueError("Invalid CMA resume state: missing 'stage' or 'x' fields")
    vec = [float(v) for v in state["x"]]
    if len(vec) != expected_dim:
        raise ValueError(
            f"CMA resume dimension mismatch: state has {len(vec)} weights, "
            f"but current config expects {expected_dim} (check NGAINS)"
        )
    return int(state["stage"]), vec


def should_advance_stage(
    eval_row: dict[str, Any],
    *,
    min_nohit: float | None = None,
    max_edge: float | None = None,
    min_kills_frac: float | None = None,
    total_seeds: int = 200,
) -> tuple[bool, list[str]]:
    """Return (advance, reasons) for performance-gated curriculum progression."""
    reasons: list[str] = []
    if min_nohit is not None:
        nohit = float(eval_row.get("nohit", eval_row.get("noHitFrac", 0.0)))
        if nohit < min_nohit:
            reasons.append(f"nohit {nohit:.3f} < gate {min_nohit:.3f}")
    if max_edge is not None:
        edge = float(eval_row.get("edge", eval_row.get("edgeFrac", 1.0)))
        if edge > max_edge:
            reasons.append(f"edge {edge:.3f} > gate {max_edge:.3f}")
    if min_kills_frac is not None and total_seeds > 0:
        kf = float(eval_row.get("kills", 0)) / float(total_seeds)
        if kf < min_kills_frac:
            reasons.append(f"kills_frac {kf:.3f} < gate {min_kills_frac:.3f}")
    return (len(reasons) == 0), reasons

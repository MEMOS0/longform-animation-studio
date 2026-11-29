"""Storyboard pacing validation for director-seed boards.

These checks enforce intentional shot rhythm and coverage variety. They are
craft warnings, not audience-retention predictions.
"""
from __future__ import annotations

from statistics import median
from typing import Any

EXPECTED_AVERAGE = {
    "action_or_event_dense": 8.5,
    "mixed": 11.0,
    "dialogue_forward": 12.5,
    "sparse_reconsolidation": 15.0,
}
DETAIL_TERMS = ("insert", "detail", "reaction", "closeup", "macro", "bridge")


def evaluate_storyboard_pacing(scenes: list[dict[str, Any]], boards: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows = []
    warnings: list[str] = []
    strengths: list[str] = []
    for scene in scenes:
        sid = scene.get("scene_id", "scene")
        board = boards.get(sid) or {}
        if isinstance(board.get("data"), dict):
            board = board["data"]
        shots = board.get("shots") or []
        if not shots:
            continue
        durations = [float(shot.get("duration_seconds") or 0) for shot in shots]
        count = max(1, len(durations))
        avg = sum(durations) / count
        med = median(durations)
        longest = max(durations)
        detail_count = sum(1 for shot in shots if any(term in str(shot.get("shot_size", "")).lower() for term in DETAIL_TERMS))
        detail_ratio = detail_count / count
        dialogue_count = sum(1 for shot in shots if str(shot.get("dialogue") or "").strip())
        mode = str((scene.get("sound_design") or {}).get("mode_intent") or "mixed")
        expected = EXPECTED_AVERAGE.get(mode, 12.0)
        row = {
            "scene_id": sid,
            "mode_intent": mode,
            "shot_count": len(shots),
            "average_shot_seconds": round(avg, 2),
            "median_shot_seconds": round(med, 2),
            "longest_shot_seconds": round(longest, 2),
            "detail_or_reaction_ratio": round(detail_ratio, 3),
            "dialogue_shot_count": dialogue_count,
        }
        rows.append(row)
        if avg > expected + 4.0:
            warnings.append(f"{sid}: average shot length {avg:.1f}s is too slow for {mode} intent; add reaction/detail/proof coverage or compress")
        if longest > 34.0:
            warnings.append(f"{sid}: longest shot is {longest:.1f}s; only deliberate sparse reconsolidation should hold that long without new information")
        if detail_ratio < 0.22:
            warnings.append(f"{sid}: too little insert/reaction/detail coverage; power shifts may become theatrical dialogue rather than directed cinema")
        if dialogue_count >= 3 and detail_count == 0:
            warnings.append(f"{sid}: dialogue exists without visual reaction/detail alternatives")
        if avg <= expected + 2.0 and detail_ratio >= 0.25:
            strengths.append(f"{sid}: varied pacing with reaction/detail coverage")
    score = 1.0 if rows else 0.0
    if rows:
        score = max(0.0, 1.0 - len(warnings) / max(1, len(rows) * 1.5))
    return {
        "score_0_to_1": round(score, 2),
        "rows": rows,
        "warnings": warnings,
        "strengths": strengths,
        "craft_rule": "Director-seed pacing should be intentionally varied: dialogue/power turns need reaction and insert coverage, action needs shorter kinetic shots, sparse scenes may hold longer only when new information or emotional reconsolidation is visible.",
        "evidence_boundary": "Shot-length norms are craft heuristics informed by analyzed media, not causal retention targets.",
    }

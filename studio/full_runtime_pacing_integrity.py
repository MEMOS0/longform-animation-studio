"""Full-runtime pacing and dialogue/action density integrity.

Evaluates how sound/dialogue/action modes distribute across the complete minute
map. Heuristic creative warning system, not a retention curve predictor.
"""
from __future__ import annotations

import re
from typing import Any

from .sound_envelope_planning import classify_scene_sound_mode

MIDPOINT_PRESSURE = re.compile(r"accus|public|collapse|attack|separat|expos|failure|maximum|threshold|arrest|framed|betray|midpoint|turn|discover|conversion|gaze|force|forced|rescue|inversion", re.I)
TIME_RE = re.compile(r"^([0-9]+(?:\.[0-9]+)?)-([0-9]+(?:\.[0-9]+)?)")


def _duration(scene: dict[str, Any]) -> tuple[float, float, float]:
    match = TIME_RE.search(str(scene.get("time_range") or ""))
    if not match:
        return 0.0, 0.0, 0.0
    start, end = float(match.group(1)), float(match.group(2))
    return start, end, max(0.0, end - start)


def evaluate_full_runtime_pacing(premise: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Runtime pacing requires scenes."}
    rows = []
    for scene in scenes:
        start, end, duration = _duration(scene)
        rows.append({
            "scene_id": scene.get("scene_id"),
            "start": start,
            "end": end,
            "duration": duration,
            "mode": classify_scene_sound_mode(scene),
            "objective": str(scene.get("objective") or ""),
        })
    total = sum(row["duration"] for row in rows)
    bounds_continuous = all(abs(rows[i]["end"] - rows[i + 1]["start"]) <= 0.21 for i in range(len(rows) - 1)) and rows[0]["start"] <= 0.21 and total > 0
    mode_seconds: dict[str, float] = {}
    for row in rows:
        mode_seconds[row["mode"]] = mode_seconds.get(row["mode"], 0.0) + row["duration"]

    longest_same_run = 0.0
    current_mode = None
    current = 0.0
    for row in rows:
        if row["mode"] == current_mode:
            current += row["duration"]
        else:
            current_mode = row["mode"]
            current = row["duration"]
        longest_same_run = max(longest_same_run, current)
    midpoint = rows[0]["start"] + total / 2 if total else 0
    midpoint_row = next((row for row in rows if row["start"] <= midpoint < row["end"]), rows[len(rows) // 2])
    midpoint_index = rows.index(midpoint_row)
    sparse_after_midpoint = any(row["mode"] == "sparse_reconsolidation" for row in rows[midpoint_index + 1:])
    action_positions = [i for i, row in enumerate(rows) if row["mode"] == "action_or_event_dense"]
    long_action_run = any(all(rows[j]["mode"] == "action_or_event_dense" for j in range(i, min(i + 3, len(rows)))) for i in action_positions if i + 2 < len(rows))
    durations = [row["duration"] for row in rows if row["duration"]]
    mean_duration = sum(durations) / len(durations) if durations else 0
    variance = sum((x - mean_duration) ** 2 for x in durations) / len(durations) if durations else 0
    duration_cv = (variance ** 0.5 / mean_duration) if mean_duration else 0
    largest_scene_ratio = max(durations) / total if total else 1

    checks = {
        "minute_map_is_continuous": bounds_continuous,
        "sound_modes_have_multiple_pressure_registers": len(mode_seconds) >= 2,
        "no_single_mode_monopolizes_runtime": total > 0 and max(mode_seconds.values()) / total <= 0.68,
        "same_mode_run_does_not_flatten_runtime": total > 0 and longest_same_run / total <= 0.48,
        "midpoint_contains_a_power_information_or_public_pressure_turn": bool(MIDPOINT_PRESSURE.search(midpoint_row["objective"] + " " + str((scenes[midpoint_index].get("turn") or "")))),
        "quiet_reconsolidation_follows_midpoint_pressure": sparse_after_midpoint or rows[-1]["mode"] in {"sparse_reconsolidation", "mixed"},
        "action_density_does_not_form_an_unbroken_late_wall": not long_action_run,
        "final_scene_is_not_only_an_action_peak": rows[-1]["mode"] != "action_or_event_dense" or str((scenes[-1].get("sound_design") or {}).get("mode_intent") or "") == "action_or_event_dense" and str((premise or {}).get("channel_contract") or "") == "compressed_creature_survival",
        "scene_durations_vary_with_dramatic_function": duration_cv >= 0.10,
        "no_single_scene_swallows_the_film": largest_scene_ratio <= 0.36,
    }
    labels = {
        "minute_map_is_continuous": "scene minute ranges are missing, discontinuous, or overlapping",
        "sound_modes_have_multiple_pressure_registers": "the runtime uses only one sound/dialogue/action register",
        "no_single_mode_monopolizes_runtime": "one sonic/dramatic mode monopolizes the film instead of alternating pressure and processing",
        "same_mode_run_does_not_flatten_runtime": "a long same-mode run flattens the middle of the runtime",
        "midpoint_contains_a_power_information_or_public_pressure_turn": "the midpoint minute does not clearly invert power, information, exposure, or public pressure",
        "quiet_reconsolidation_follows_midpoint_pressure": "midpoint pressure is not followed by quieter proof, contact, consequence, or reconsolidation space",
        "action_density_does_not_form_an_unbroken_late_wall": "late action forms an unbroken wall without orientation or consequence space",
        "final_scene_is_not_only_an_action_peak": "the final scene peaks as action without relational/material aftermath",
        "scene_durations_vary_with_dramatic_function": "scene durations are too uniform to express setup, rupture, investigation, and resolution differences",
        "no_single_scene_swallows_the_film": "one scene swallows too much runtime for an eight-sequence architecture",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "scene_modes_by_minute": rows,
        "mode_seconds": {key: round(value, 2) for key, value in mode_seconds.items()},
        "mode_ratios": {key: round(value / total, 3) for key, value in mode_seconds.items()} if total else {},
        "duration_coefficient_of_variation": round(duration_cv, 3),
        "midpoint_scene": midpoint_row["scene_id"],
        "craft_rule": "Full-runtime pacing is minute-level orchestration: continuous time coverage, varied scene durations, alternating dialogue/action/proof/quiet registers, a legible midpoint inversion, post-midpoint reconsolidation, no unbroken late action wall, and an ending that lands consequence rather than only spectacle.",
    }

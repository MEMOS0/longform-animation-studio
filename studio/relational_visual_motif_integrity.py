"""Relational visual-motif transformation integrity.

This validator checks whether a repeatable hand/object/body/spatial motif changes
meaning across vulnerability, pressure, and final repair/cost/chosen bond. It is a
creative warning system derived from hit/low visual evidence, not a performance
predictor.
"""
from __future__ import annotations

import re
from typing import Any

VULNERABLE_TERMS = re.compile(r"vulnerable|secret protection|held|close|care|shelter|protect", re.I)
PRESSURE_TERMS = re.compile(r"pressure|extraction|hidden|controlled|exposed|seized|reinterpreted|proof|witness|investigation|preparation|agency", re.I)
FINAL_TERMS = re.compile(r"consent|restitution|repair|cost|shared|opened|communal|chosen bond|belonging|return|left|transformed", re.I)
GENERIC_SPECTACLE_ONLY = re.compile(r"^(?:epic|beautiful|spectacular|dramatic|cinematic)\W*$", re.I)
GENERIC_OBJECT_TOKENS = {"object", "space", "light", "lights", "color", "colour"}


def object_meaning_tokens(object_name: str) -> list[str]:
    """Return identity tokens specific enough to stage a meaning-carrier object.

    Multiword objects should not earn credit from generic words such as "light";
    short object names such as "key" still count when they are the whole identity.
    """
    tokens = re.findall(r"[a-z0-9]+", object_name.lower())
    specific = [token for token in tokens if len(token) >= 4 and token not in GENERIC_OBJECT_TOKENS]
    if specific:
        return specific
    fallback = [token for token in tokens if token not in GENERIC_OBJECT_TOKENS]
    return fallback or tokens



def _scene_staging_text(scene: dict[str, Any], visual: dict[str, Any]) -> str:
    parts = [
        visual.get("first_image"),
        visual.get("final_image"),
        visual.get("vertical_composition"),
        scene.get("objective"),
        scene.get("conflict"),
        scene.get("turn"),
        scene.get("protagonist_decision"),
    ]
    return "\n".join(str(part or "") for part in parts).lower()


def evaluate_relational_visual_motif(premise: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "A repeatable relational visual motif must transform across vulnerability, pressure, and final cost/repair/chosen bond."}
    object_name = str((premise.get("meaning_carrier") or {}).get("object_or_space") or "").lower()
    object_tokens = object_meaning_tokens(object_name)
    rows = []
    for scene in scenes:
        visual = scene.get("visual_action") or {}
        text = str(visual.get("relational_visual_motif_state") or "").strip()
        lower = text.lower()
        staging = _scene_staging_text(scene, visual)
        motif_object_hit = bool(object_tokens) and any(token in lower for token in object_tokens)
        staging_object_hit = bool(object_tokens) and any(token in staging for token in object_tokens)
        rows.append({
            "scene_id": scene.get("scene_id"),
            "text": text,
            "lower": lower,
            "staging_object_hit": staging_object_hit,
            "motif_object_hit": motif_object_hit,
            "object_recurs_in_motif_and_staging": motif_object_hit and staging_object_hit,
        })
    coverage = sum(1 for row in rows if row["text"]) / len(rows)
    distinct = len({row["lower"] for row in rows if row["lower"]})
    early = rows[: max(1, len(rows) // 3)]
    middle_start = max(1, len(rows) // 3)
    middle_end = max(middle_start + 1, (len(rows) * 2) // 3)
    middle = rows[middle_start:middle_end]
    final = rows[-2:] if len(rows) >= 2 else rows[-1:]
    motif_object_coverage = sum(1 for row in rows if row["motif_object_hit"]) / len(rows)
    recurring_rows = [row for row in rows if row["object_recurs_in_motif_and_staging"]]
    recurrence_coverage = len(recurring_rows) / len(rows)

    def phase_has_recurrence(phase_rows: list[dict[str, Any]]) -> bool:
        return any(row["object_recurs_in_motif_and_staging"] for row in phase_rows)

    same_object_recurs_across_phases = bool(object_tokens) and recurrence_coverage >= 0.5 and phase_has_recurrence(early) and phase_has_recurrence(middle) and phase_has_recurrence(final)
    checks = {
        "motif_state_is_explicit_across_scenes": coverage >= 0.75,
        "motif_states_are_not_template_repetition": distinct >= min(3, len(rows)),
        "motif_is_tied_to_meaning_carrier_or_space": not object_tokens or motif_object_coverage >= 0.6,
        "same_motif_recurs_in_staged_action_across_phases": not object_tokens or same_object_recurs_across_phases,
        "early_state_establishes_vulnerable_or_protective_relation": any(VULNERABLE_TERMS.search(row["text"]) for row in early),
        "middle_state_pressures_exposes_or_reinterprets_the_bond": any(PRESSURE_TERMS.search(row["text"]) for row in middle),
        "final_state_transforms_into_cost_repair_or_chosen_bond": any(FINAL_TERMS.search(row["text"]) for row in final),
        "final_motif_is_not_generic_spectacle_only": not all((not row["text"]) or GENERIC_SPECTACLE_ONLY.search(row["text"]) for row in final),
    }
    labels = {
        "motif_state_is_explicit_across_scenes": "most scenes lack an explicit relational visual motif state",
        "motif_states_are_not_template_repetition": "relational motif states repeat as a template instead of transforming",
        "motif_is_tied_to_meaning_carrier_or_space": "the motif is not visibly tied to the premise meaning-carrier object/space",
        "same_motif_recurs_in_staged_action_across_phases": "the same motif does not recur in the scene's visible staging across opening, middle, and ending phases; unrelated or absent props cannot carry the transformation",
        "early_state_establishes_vulnerable_or_protective_relation": "the opening movement does not establish the motif as vulnerable/protective relation",
        "middle_state_pressures_exposes_or_reinterprets_the_bond": "the middle does not pressure, expose, seize, witness, or reinterpret the relational motif",
        "final_state_transforms_into_cost_repair_or_chosen_bond": "the ending does not transform the motif into cost, consent, repair, communal consequence, or chosen bond",
        "final_motif_is_not_generic_spectacle_only": "the final visual motif is generic spectacle rather than transformed relational evidence",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(1 for ok in checks.values() if ok) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "motif_states": rows,
        "craft_rule": "A repeatable relational visual motif must transform across vulnerability, pressure, and final cost/repair/chosen bond; genre icons and spectacle cannot substitute for that transformation chain.",
    }

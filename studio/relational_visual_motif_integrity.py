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


def evaluate_relational_visual_motif(premise: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "A repeatable relational visual motif must transform across vulnerability, pressure, and final cost/repair/chosen bond."}
    rows = []
    for scene in scenes:
        visual = scene.get("visual_action") or {}
        text = str(visual.get("relational_visual_motif_state") or "").strip()
        rows.append({"scene_id": scene.get("scene_id"), "text": text, "lower": text.lower()})
    object_name = str((premise.get("meaning_carrier") or {}).get("object_or_space") or "").lower()
    object_tokens = [token for token in re.findall(r"[a-z0-9]+", object_name) if len(token) >= 4]
    coverage = sum(1 for row in rows if row["text"]) / len(rows)
    distinct = len({row["lower"] for row in rows if row["lower"]})
    early = rows[: max(1, len(rows) // 3)]
    middle_start = max(1, len(rows) // 3)
    middle_end = max(middle_start + 1, (len(rows) * 2) // 3)
    middle = rows[middle_start:middle_end]
    final = rows[-2:] if len(rows) >= 2 else rows[-1:]
    checks = {
        "motif_state_is_explicit_across_scenes": coverage >= 0.75,
        "motif_states_are_not_template_repetition": distinct >= min(3, len(rows)),
        "motif_is_tied_to_meaning_carrier_or_space": not object_tokens or any(all(token in row["lower"] for token in object_tokens[:1]) for row in rows),
        "early_state_establishes_vulnerable_or_protective_relation": any(VULNERABLE_TERMS.search(row["text"]) for row in early),
        "middle_state_pressures_exposes_or_reinterprets_the_bond": any(PRESSURE_TERMS.search(row["text"]) for row in middle),
        "final_state_transforms_into_cost_repair_or_chosen_bond": any(FINAL_TERMS.search(row["text"]) for row in final),
        "final_motif_is_not_generic_spectacle_only": not all((not row["text"]) or GENERIC_SPECTACLE_ONLY.search(row["text"]) for row in final),
    }
    labels = {
        "motif_state_is_explicit_across_scenes": "most scenes lack an explicit relational visual motif state",
        "motif_states_are_not_template_repetition": "relational motif states repeat as a template instead of transforming",
        "motif_is_tied_to_meaning_carrier_or_space": "the motif is not visibly tied to the premise meaning-carrier object/space",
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

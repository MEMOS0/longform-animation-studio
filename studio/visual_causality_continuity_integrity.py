"""Cross-scene visual causality and continuity integrity.

Checks whether images are directed as consequential visual evidence rather than
slot-filled scene decorations. Creative warning system only; it does not predict
comprehension, retention, or audience response.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

VISUAL_CONCRETE_TERMS = re.compile(r"\b(?:object|proof|ledger|paper|key|cup|vial|tool|hand|body|face|eye|gaze|jaw|breath|door|threshold|table|floor|machine|bench|crowd|audience|room|space|window|light|food|cloth|wound|scar|mark|trace|photograph|witness|work|labor|meal)\w*", re.I)
BEHAVIOR_TERMS = re.compile(r"\b(?:open|close|lower|lift|carry|hide|shield|place|hold|touch|turn|step|cross|enter|leave|look|meet|avoid|reach|share|return|measure|repair|feed|kneel|walk|guide|refuse|accept)\w*", re.I)
CONTINUITY_MARKERS = re.compile(r"\b(?:same|original|reused|return|after|carry|carries|carried|again|still|threshold|proof|object|space|room|door|table|bench|machine|crowd|audience|workshop|wound|trace|mark|following|result|because|protagonist|caregiver|rival|authority|creature)\w*", re.I)
VISIBLE_REACTION_TERMS = re.compile(r"\b(?:eye|eyes|gaze|jaw|mouth|hand|hands|breath|shoulder|still|stills|freeze|freezes|look|looks|turns|drops|tighten|soften|tremble|blink|nod|face)\w*", re.I)
GENERIC_FINAL_PATTERN = re.compile(r"visible after the power shift|its meaning altered by", re.I)


def _norm(value: Any) -> str:
    return str(value or "").strip().lower()


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 4 and w not in {"with", "from", "into", "after", "before", "while", "their", "there", "protagonist", "visible", "image"}}


def evaluate_visual_causality_continuity(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Visual continuity requires scene-level images."}
    rows = []
    for scene in scenes:
        visual = scene.get("visual_action") or {}
        rows.append({
            "scene_id": scene.get("scene_id"),
            "first": _norm(visual.get("first_image")),
            "final": _norm(visual.get("final_image")),
            "face": _norm(visual.get("face_reaction")),
            "vertical": _norm(visual.get("vertical_composition")),
            "turn": _norm(scene.get("turn")),
        })

    finals = [row["final"] for row in rows]
    verticals = [row["vertical"] for row in rows]
    faces = [row["face"] for row in rows]
    final_duplicate = Counter(finals).most_common(1)[0][1] / len(finals) if finals else 1.0
    vertical_duplicate = Counter(verticals).most_common(1)[0][1] / len(verticals) if verticals else 1.0
    face_duplicate = Counter(faces).most_common(1)[0][1] / len(faces) if faces else 1.0

    boundary_scores = []
    for before, after in zip(rows, rows[1:]):
        overlap = _words(before["final"] + " " + before["turn"]) & _words(after["first"])
        boundary_scores.append(bool(overlap) or bool(CONTINUITY_MARKERS.search(after["first"])))

    final_has_action = sum(1 for row in rows if BEHAVIOR_TERMS.search(row["final"]))
    final_has_concrete = sum(1 for row in rows if VISUAL_CONCRETE_TERMS.search(row["final"]))
    reactions_visible = sum(1 for row in rows if VISIBLE_REACTION_TERMS.search(row["face"]))
    opening = rows[0]
    closing = rows[-1]
    opening_close_overlap = _words(opening["first"] + " " + opening["final"]) & _words(closing["first"] + " " + closing["final"])

    checks = {
        "every_scene_has_distinct_entry_and_exit_images": all(row["first"] and row["final"] and row["first"] != row["final"] for row in rows),
        "final_images_are_scene_specific_not_repeated": final_duplicate < 0.5,
        "final_images_are_behavioral_not_power-shift_labels": final_has_action / len(rows) >= 0.75 and not any(GENERIC_FINAL_PATTERN.search(row["final"]) for row in rows),
        "final_images_carry_material_or_spatial_evidence": final_has_concrete / len(rows) >= 0.75,
        "vertical_compositions_vary_with_power_geography": vertical_duplicate < 0.75,
        "face_reactions_are_visible_and_scene_specific": face_duplicate < 0.75 and reactions_visible / len(rows) >= 0.75,
        "scene_boundaries_preserve_object_space_body_or_consequence_continuity": sum(boundary_scores) / len(boundary_scores) >= 0.65 if boundary_scores else True,
        "ending_rhymes_with_or_transforms_the_opening_visual_world": bool(opening_close_overlap) or bool(CONTINUITY_MARKERS.search(closing["first"] + " " + closing["final"])),
    }
    labels = {
        "every_scene_has_distinct_entry_and_exit_images": "some scenes lack distinct entry/exit images, so visual causality cannot be tracked",
        "final_images_are_scene_specific_not_repeated": "final images repeat across scenes instead of changing with each turn",
        "final_images_are_behavioral_not_power-shift_labels": "final images label a power shift or meaning change instead of showing behavior/proof/space that enacts it",
        "final_images_carry_material_or_spatial_evidence": "too few final images contain concrete object, body, proof, or spatial evidence",
        "vertical_compositions_vary_with_power_geography": "vertical/spatial composition repeats as a generic rule rather than evolving with each arena",
        "face_reactions_are_visible_and_scene_specific": "face reactions are generic emotional labels rather than scene-specific visible behavior",
        "scene_boundaries_preserve_object_space_body_or_consequence_continuity": "scene transitions reset too cleanly; preserve object, space, body, proof, or consequence continuity",
        "ending_rhymes_with_or_transforms_the_opening_visual_world": "the ending does not visibly rhyme with or transform the opening social/material world",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "scene_boundary_continuity": boundary_scores,
        "duplicate_ratios": {"final_image": round(final_duplicate, 3), "vertical_composition": round(vertical_duplicate, 3), "face_reaction": round(face_duplicate, 3)},
        "craft_rule": "Visual continuity is causal direction: each scene must enter and exit through consequential images, carry object/space/body/proof continuity across boundaries, vary power geography, make reactions visible, and transform the opening world in the ending rather than merely labeling a power shift.",
    }

"""Cross-scene lighting/color arc integrity."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

MOTIVATION = re.compile(r"work|care|control|competence|procedure|risk|humiliation|attack|accus|exposure|proof|causal|reconsolidation|choice|restoration|return|consent|communal|spectacle|visibility|legible", re.I)
GENERIC_DARK = re.compile(r"^(?:dark|moody|cinematic|dramatic lighting|nice colors?)[. ]*$", re.I)
TRANSFORM = re.compile(r"transform|return|becomes|replaces|shared|open|communal|free|chosen|restor", re.I)
EARLY_RESOLUTION = re.compile(r"golden resolution|triumphant glow|heroic golden|warm closure|solved warmth", re.I)


def evaluate_lighting_color_arc(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    rows = []
    for scene in scenes:
        design = (scene.get("visual_action") or {}).get("lighting_color_design") or {}
        rows.append({"scene_id": scene.get("scene_id"), "design": design, "text": " ".join(str(v or "") for v in design.values()).lower()})
    missing = [row["scene_id"] for row in rows if len(row["design"]) < 5]
    key_values = [str(row["design"].get("key_light") or "") for row in rows]
    dup = Counter(key_values).most_common(1)[0][1] / len(key_values) if key_values else 1
    first, midpoint, final = rows[0], rows[len(rows)//2], rows[-1]
    opening_terms = set(re.findall(r"cold|public|overhead|hostile|vertical|spectacle|shadow|glare", first["text"]))
    final_text = final["text"]
    checks = {
        "every_scene_has_structured_lighting_design": not missing,
        "lighting_varies_by_power_arena": dup < 0.75,
        "lighting_is_visibility_motivated_not_decorative": sum(1 for row in rows if MOTIVATION.search(row["text"]) and not GENERIC_DARK.match(row["text"])) / len(rows) >= 0.75,
        "early_light_does_not_declare_resolution_before_change": not any(EARLY_RESOLUTION.search(row["text"]) for row in rows[: max(1, len(rows)//2)]),
        "midpoint_has_exposure_or_visibility_shift": bool(re.search(r"expos|public|maximum|attack|accus|shadow|contrast|visibility|harsh", midpoint["text"])),
        "proof_or_reconsolidation_light_prioritizes_readability": any(re.search(r"proof|evidence|object|hands|breath|witness|readable", row["text"]) for row in rows[len(rows)//2:]),
        "ending_transforms_opening_lighting_motif": bool(opening_terms) and bool(TRANSFORM.search(final_text)) and bool(set(re.findall(r"cold|public|warm|communal|shadow|glare|vertical|horizontal", final_text)) & opening_terms),
    }
    labels = {
        "every_scene_has_structured_lighting_design": "some scenes lack structured key/color/contrast/visibility lighting direction",
        "lighting_varies_by_power_arena": "lighting repeats as a template instead of changing with social/spatial power",
        "lighting_is_visibility_motivated_not_decorative": "lighting is decorative or generically dark rather than motivated by visibility, proof, labor, threat, consent, or exposure",
        "early_light_does_not_declare_resolution_before_change": "early lighting declares golden resolution/heroic closure before behavior earns it",
        "midpoint_has_exposure_or_visibility_shift": "the midpoint does not visibly alter exposure, contrast, shadow, or legibility",
        "proof_or_reconsolidation_light_prioritizes_readability": "proof/reconsolidation scenes do not make objects, hands, witnesses, breath, or evidence readable",
        "ending_transforms_opening_lighting_motif": "the ending does not transform the opening lighting/color power motif",
    }
    warnings = [label for key,label in labels.items() if not checks[key]]
    score = sum(1 for ok in checks.values() if ok)/len(checks)
    return {"applies": True, "score_0_to_1": round(score,3), "warnings": warnings, "checks": checks, "missing_design_scenes": missing, "craft_rule": "Lighting/color is causal direction: motivated visibility, changing power arenas, midpoint exposure shifts, readable proof/reconsolidation, and an ending that transforms the opening lighting motif rather than simply becoming brighter.", "evidence_boundary": "Creative warning system only; not a cinematographic quality or audience-response prediction."}

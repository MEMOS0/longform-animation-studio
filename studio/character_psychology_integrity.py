"""Character-psychology integrity for long-form melodrama/fantasy planning.

This validator checks whether protagonist, antagonist, and vulnerable-anchor
psychology are specific enough to generate behavior under pressure. It is a
creative warning system, not a performance predictor.
"""
from __future__ import annotations

import re
from typing import Any

REQUIRED_PROTAGONIST = [
    "public_mask",
    "private_wound",
    "misbelief",
    "defensive_strategy",
    "contradiction",
    "moral_line",
    "agency_mechanism",
    "attachment_pattern",
    "change_proof",
]
BEHAVIOR_TERMS = re.compile(r"accept|ask|listen|open|share|return|release|choose|apolog|repair|feed|protect|work|trust|let|allow|stay|leave|help|tell|admit|give", re.I)
STATUS_ONLY_TERMS = re.compile(r"rich|wealthy|status|powerful|winner|respected|famous|royal|married|chosen one", re.I)


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return ""


def evaluate_character_psychology_integrity(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not (premise.get("protagonist") or premise.get("emotional_engine")):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Character psychology must produce behavior under pressure, not just labels."}
    psych = premise.get("character_psychology") or {}
    protagonist = psych.get("protagonist") or {}
    antagonist = psych.get("antagonist_shadow") or {}
    vulnerable = psych.get("vulnerable_anchor") or {}
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    ending = "\n".join(_text(scene) for scene in scenes[-2:]).lower() + "\n" + _text(architecture.get("ending_payoff") or {}).lower()

    missing = [field for field in REQUIRED_PROTAGONIST if len(str(protagonist.get(field) or "").strip()) < 12]
    change = str(protagonist.get("change_proof") or "")
    contradiction = str(protagonist.get("contradiction") or "").strip().lower()
    moral = str(protagonist.get("moral_line") or "").strip().lower()
    scene_psych = [scene.get("character_psychology") or {} for scene in scenes]
    scene_coverage = sum(1 for row in scene_psych if row.get("misbelief_test") and row.get("defensive_behavior") and row.get("change_seed"))
    has_vulnerable_anchor = bool(re.search(r"child|creature|animal|dragon|monster|mermaid|wolf|orphan|heir", full))
    antagonist_present = bool(re.search(r"antagonist|villain|guild|trust|stepbrother|power_figure|authority|betray", full))

    checks = {
        "protagonist_matrix_complete": not missing,
        "misbelief_is_specific_false_rule": bool(protagonist.get("misbelief")) and not re.fullmatch(r"(?:she|he|they)?\s*(?:is|feels)?\s*(?:sad|afraid|angry|insecure)\.?", str(protagonist.get("misbelief") or "").strip().lower()),
        "contradiction_distinct_from_moral_line": bool(contradiction and moral and contradiction != moral),
        "agency_is_constrained_behavior_not_power": bool(protagonist.get("agency_mechanism")) and not re.fullmatch(r"(?:hidden )?(?:power|magic|wealth|status|royal blood)\.?", str(protagonist.get("agency_mechanism") or "").strip().lower()),
        "change_proof_is_behavioral": bool(BEHAVIOR_TERMS.search(change)) and not (STATUS_ONLY_TERMS.search(change) and not BEHAVIOR_TERMS.search(change)),
        "scenes_test_misbelief_before_final_change": bool(scenes) and scene_coverage >= max(1, int(len(scenes) * 0.6)),
        "final_change_is_enacted_not_declared": bool(BEHAVIOR_TERMS.search(ending)) and any(term in ending for term in ["choose", "open", "share", "return", "accept", "repair", "free", "home", "together", "by choice"]),
        "antagonist_has_control_psychology": not antagonist_present or all(str(antagonist.get(field) or "").strip() for field in ["control_strategy", "fear", "self_justification", "contradiction"]),
        "vulnerable_anchor_has_interiority_and_boundary": not has_vulnerable_anchor or all(str(vulnerable.get(field) or "").strip() for field in ["fear_response", "trust_signal", "autonomy_boundary", "change_proof"]),
    }
    warnings = []
    if missing:
        warnings.append("protagonist psychology matrix missing or too thin: " + ", ".join(missing))
    if not checks["misbelief_is_specific_false_rule"]:
        warnings.append("misbelief is an emotion label rather than a false survival rule")
    if not checks["contradiction_distinct_from_moral_line"]:
        warnings.append("contradiction duplicates the moral line or is missing; interiority needs behavior that conflicts with values")
    if not checks["agency_is_constrained_behavior_not_power"]:
        warnings.append("agency mechanism is generic power/status rather than constrained choices the protagonist can make before empowerment")
    if not checks["change_proof_is_behavioral"]:
        warnings.append("change proof is not behavioral; define what the protagonist can do at the end that was impossible at the beginning")
    if scenes and not checks["scenes_test_misbelief_before_final_change"]:
        warnings.append("scenes do not consistently test misbelief/defensive behavior/change seeds; psychology may remain backstory instead of direction")
    if scenes and not checks["final_change_is_enacted_not_declared"]:
        warnings.append("ending does not enact the psychological change through visible behavior")
    if antagonist_present and not checks["antagonist_has_control_psychology"]:
        warnings.append("antagonist lacks control strategy, fear, self-justification, and contradiction; cruelty risks becoming flat evil")
    if has_vulnerable_anchor and not checks["vulnerable_anchor_has_interiority_and_boundary"]:
        warnings.append("child/creature anchor lacks fear response, trust signal, autonomy boundary, and change proof; risk of cute object rather than person")
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "scene_psychology_coverage_ratio": round(scene_coverage / max(1, len(scenes)), 3) if scenes else 0.0,
        "craft_rule": "Character psychology works when a public mask, wound, misbelief, defensive strategy, contradiction, moral line, constrained agency, attachment pattern, and behavioral change proof generate scene choices. Antagonists need control psychology rather than flat evil; vulnerable children/creatures need fear/trust/autonomy interiority rather than cute-object function.",
    }

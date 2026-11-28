"""Coercive-sacrifice exit-autonomy integrity checks.

Derived from Drama Spotlight hit/medium/low comparison. Transparent creative
warnings, not performance predictions.
"""
from __future__ import annotations

import re
from typing import Any


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def _ending_text(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[str] = []

    def walk(value: Any, key: str = "") -> None:
        if re.search(r"ending|finale|final|resolution|epilogue|closing", key.lower()):
            parts.append(_text(value))
        if isinstance(value, dict):
            for child_key, child in value.items():
                walk(child, str(child_key))

    walk(architecture)
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        parts.append(_text(architecture["sequences"][-1]))
    parts.append(_text(scenes[-2:]))
    joined = "\n".join(parts).lower()
    return joined or full[-max(1, len(full) // 4):]


def _sequence_slice(architecture: Any, index: int) -> str:
    if isinstance(architecture, dict):
        sequences = architecture.get("sequences")
        if isinstance(sequences, list) and sequences:
            return _text(sequences[index])
    return ""


def _relational_coercion(text: str) -> bool:
    coercion = re.compile(r"give up|sacrific\w+|needs? (?:it|this|the title) more|family needs|heir|last wish|blessing|for (?:her|his) own good|protection")
    intimate = re.compile(r"first love|ex\b|fiancé|fiance|husband|wife|partner|lover|wedding|marry")
    return any(
        intimate.search(text[max(0, match.start() - 140): match.end() + 140])
        for match in coercion.finditer(text)
    )


def evaluate_coercive_sacrifice_exit_autonomy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    coercive_sacrifice = _relational_coercion(full)
    exit_action = bool(re.search(r"cancel\w* (?:the )?wedding|walk(?:s|ed)? away|\b(?:leave|leaves|left)\b(?!\s+(?:work\b|the job\b|her job\b|his job\b))|sever(?:ed|ing)? ties|cut ties|(?:chooses|chose|choosing) (?:her|his|their) [^\n.]{0,30}career", full))
    vocation = bool(re.search(r"medical career|international medical|research\b|hospital|institute|lab\b|scientist|doctor|profession|school|business|career", full))
    exit_vocation = exit_action and vocation
    if not (coercive_sacrifice and exit_vocation):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = "\n".join([_text(premise), _sequence_slice(architecture, 0), _text(scenes[:2])]).lower()
    end = _ending_text(architecture, scenes, full)
    checks = {
        "opening_demand_is_moralized_institutional_sacrifice": bool(re.search(r"family needs|heir|blood|alliance|last wish|owe|debt|title|protection|tradition|elders|institution", opening)),
        "betrayal_is_already_material_not_only_a_threat": bool(re.search(r"pregnant|medical report|slept|cheat|death|died|gave .*to her|transfer|signed|title|shares|evidence", full)),
        "protagonist_exits_early_instead_of_enduring": bool(re.search(r"cancel\w* (?:the )?wedding|cut ties|sever\w* ties|walk(?:s|ed)? away|leave|left|not going to marry|refuse", full)),
        "exit_has_concrete_vocation_or_independent_infrastructure": bool(re.search(r"medical career|international medical|research|hospital|institute|lab|scientist|doctor|profession|school|business|work", full)),
        "departure_is_procedurally_visible_not_a_tantrum": bool(re.search(r"cancelled|canceled|booking|empty closet|things were gone|moved out|security|flight|airport|papers|application|resignation|invitation", full)),
        "betrayer_initially_misreads_boundary_as_performance": bool(re.search(r"tantrum|game|ploy|lie|hired someone|mood|dramatic|come back|she will return|just angry", full)),
        "apology_is_structurally_cross_examined_not_accepted": bool(re.search(r"why didn't|if you love me|not the kind of love|arrogance|selfishness|looked down|pattern|never .*vacation|sacrificing your fiance", full)),
        "betrayer_suffering_or_rescue_does_not_purchase_forgiveness": bool(re.search(r"shielded|saved me|blood|hospital|regret|begging|sorry|waited", full)) and bool(re.search(r"impossible|no\b|not forgive|cannot go back|past the point|refus|do not want", end)),
        "rival_is_not_treated_as_the_whole_problem": bool(re.search(r"never (?:about|was) (?:her|sophia|isabelle)|not .*fault|your arrogance|your selfishness|system|choice you made", full)),
        "ending_centers_professional_recognition_or_self_built_life": bool(re.search(r"career|research|institute|scientist|doctor|work|future|new life|wedding.*chosen|peace|joy|independent", end)),
        "new_romance_if_present_is_nonpossessive_and_not_the_reward": not bool(re.search(r"new (?:husband|fiance|love) (?:saves|owns|claims)|instantly falls in love|romance fixes", end)) and bool(re.search(r"warmth|openness|protect|respect|choice|peace|joy|no deceit|nonpossessive|not as.*boss|wedding|future", end)),
        "closure_object_or_ritual_marks_final_boundary": bool(re.search(r"letter|grave|daisy|ring|invitation|wedding|umbrella|final goodbye|walked away|not meet again", end)),
    }
    labels = {
        "opening_demand_is_moralized_institutional_sacrifice": "the opening sacrifice is private preference rather than moralized family/institutional pressure",
        "betrayal_is_already_material_not_only_a_threat": "the betrayal remains a threat without material evidence or consequence",
        "protagonist_exits_early_instead_of_enduring": "the protagonist endures coercion instead of making an early boundary-setting exit",
        "exit_has_concrete_vocation_or_independent_infrastructure": "the exit is disappearance or romance substitution rather than concrete vocation/independent infrastructure",
        "departure_is_procedurally_visible_not_a_tantrum": "the departure lacks procedural/social evidence that it is real",
        "betrayer_initially_misreads_boundary_as_performance": "the betrayer immediately understands the boundary, removing the crucial misrecognition beat",
        "apology_is_structurally_cross_examined_not_accepted": "the apology is accepted or generic rather than cross-examined as a structural pattern",
        "betrayer_suffering_or_rescue_does_not_purchase_forgiveness": "betrayer suffering/self-sacrifice purchases forgiveness too cheaply",
        "rival_is_not_treated_as_the_whole_problem": "the rival is treated as the whole problem rather than the chooser's values and pattern",
        "ending_centers_professional_recognition_or_self_built_life": "the ending centers male regret instead of professional recognition or a self-built life",
        "new_romance_if_present_is_nonpossessive_and_not_the_reward": "new romance becomes ownership/reward rather than a nonpossessive contrast",
        "closure_object_or_ritual_marks_final_boundary": "the ending lacks a concrete object or ritual that marks the final boundary",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Coercive-sacrifice exit-autonomy drama works when family/institutional pressure demands the protagonist's body, title, or future; the protagonist exits into concrete vocation, the betrayer first misreads the boundary as performance, apology is cross-examined as a pattern, suffering does not purchase forgiveness, and closure centers self-built life rather than romantic possession.",
    }

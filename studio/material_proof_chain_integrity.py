"""Material proof-chain integrity for accusation, identity, inheritance, and mystery stories.

Transparent creative warning system, not a performance predictor. Encodes a
cross-channel doctrine: truth should move through concrete objects, records,
witnesses, and procedure rather than being solved by assertion or surprise evidence.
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


def evaluate_material_proof_chain_integrity(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    premise_text = _text(premise).lower()
    architecture_text = _text(architecture).lower()
    scenes_text = _text(scenes).lower()
    full = "\n".join([premise_text, architecture_text, scenes_text])
    opening_source = "\n".join([premise_text, architecture_text[: max(1, len(architecture_text) * 2 // 5)], _text(scenes[: max(1, len(scenes) // 3)]).lower() if scenes else ""])
    ending_source = "\n".join(part for part in [architecture_text, scenes_text] if part.strip()) or premise_text
    ending = ending_source[-max(1, len(ending_source) // 3) :] if ending_source else ""

    truth_problem = bool(re.search(r"accus|framed?|fraud|theft|stolen|lie|liar|secret|hidden identity|paternity|dna|custody|inheritance|heir|betray|crime|murder|mystery|missing|false|truth|proof", full))
    investigation = bool(re.search(r"evidence|proof|prove|verify|investigat|witness|record|document|dna|test|footage|camera|recorder|ledger|object|clue", full))
    if not (truth_problem and investigation):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    proof_object = r"dna|birth certificate|medical record|record(?:ing|er)?|document|ledger|receipt|letter|photograph|photo|video|footage|camera|security|key|ring|toy|teddy|map|object|artifact|tool|witness|testimony|contract|invoice|fingerprint|forensic|lab|test"
    procedure = r"dna test|blood test|lab|laboratory|court|lawyer|police|doctor|hospital|school|security review|expert|audit|chain of custody|cross[- ]?examin|verify|verification|compare|timestamp|metadata|procedure|trial|hearing|investigation"
    suppression = r"forg(?:e|ed|ery)|destroy(?:s|ed)? evidence|tamper|bribe|threaten|hide(?:s|n)? the truth|suppress|plant(?:s|ed)?|steal(?:s|ing)? the (?:proof|evidence)|erase|delete(?:s|d)?|blackmail|gaslight|discredit"

    proof_positions = [m.start() for m in re.finditer(proof_object, full)]
    reveal_positions = [m.start() for m in re.finditer(r"reveal|expose|confess|truth comes out|publicly correct|vindicat|exonerat", full)]
    early_proof = bool(proof_positions and proof_positions[0] < len(full) * 0.45)
    proof_before_reveal = bool(proof_positions and reveal_positions and min(proof_positions) < max(reveal_positions))

    checks = {
        "central_truth_question_is_specific": bool(re.search(r"who|whose|whether|is (?:she|he|they) (?:his|her|their)|did .*steal|who framed|what happened|real culprit|true identity|biological|paternity|rightful heir", full)),
        "proof_has_concrete_material_carrier": bool(re.search(proof_object, full)),
        "proof_enters_before_late_reversal": early_proof and proof_before_reveal,
        "proof_chain_has_multiple_independent_legs": sum(bool(re.search(pattern, full)) for pattern in [r"dna|lab|test|medical", r"record|document|ledger|contract|certificate", r"witness|testimony|confession", r"camera|footage|video|photograph|security", r"object|toy|teddy|map|key|ring|artifact|tool"]) >= 3,
        "evidence_is_contested_or_interpreted_not_self_executing": bool(re.search(r"doesn.?t prove|not enough|still doesn.?t|question(?:s|ed)? the evidence|chain of custody|tamper|ambiguous|interpret|authenticate|verify|cross[- ]?check|counterfeit|forgery|inadmissible|contest", full)),
        "verification_uses_procedure_or_independent_institution": bool(re.search(procedure, full)),
        "antagonist_actively_controls_or_attacks_proof": bool(re.search(suppression, full)),
        "proof_object_carries_emotional_or_relational_meaning": bool(re.search(r"teddy|toy|letter|photograph|photo|ring|keepsake|gift|song|map|home|mother|father|child|belonging|care|memory", full)),
        "truth_changes_material_power_not_only_reputation": bool(re.search(r"inheritance|custody|assets?|company|position|title|investment|lawsuit|court|arrest|fired|stripped|returned|restitution|debt|property|money|shares", ending)),
        "ending_answers_opening_truth_question": bool(re.search(r"truth|vindicat|exonerat|proven|proof|confess|expos|rightful|paternity|biological|chosen family|family photo|restored|justice|identity", ending)),
        "climax_is_not_solved_by_unseeded_surprise_evidence": bool(re.search(r"planted|seeded|earlier|first appeared|recurring|recurs|returns|previously seen|already introduced", full)) or bool(proof_before_reveal),
        "public_correction_is_proportional_to_public_harm": bool(re.search(r"public|witnesses|family|court|media|crowd|assembly|announcement|press|wedding|school|village|kingdom|community", ending)) if re.search(r"public|humiliat|accus|scandal|crowd|wedding|family", opening_source) else True,
    }
    labels = {
        "central_truth_question_is_specific": "central truth problem is vague rather than a specific identity, theft, framing, paternity, or event question",
        "proof_has_concrete_material_carrier": "proof remains talk/opinion instead of a concrete object, record, witness, test, image, or document",
        "proof_enters_before_late_reversal": "proof appears too late, so reversal risks feeling like a shortcut",
        "proof_chain_has_multiple_independent_legs": "proof chain depends on one leg instead of independent material, record, witness, image, or test corroboration",
        "evidence_is_contested_or_interpreted_not_self_executing": "evidence acts as instant verdict rather than facing authentication, interpretation, or resistance",
        "verification_uses_procedure_or_independent_institution": "verification lacks procedure or independent institutional confirmation",
        "antagonist_actively_controls_or_attacks_proof": "antagonist does not actively suppress, forge, discredit, or control proof",
        "proof_object_carries_emotional_or_relational_meaning": "proof object is inert information rather than carrying care, belonging, memory, or relational meaning",
        "truth_changes_material_power_not_only_reputation": "truth revelation changes reputation only, without material power, custody, assets, position, legal, or restitution consequences",
        "ending_answers_opening_truth_question": "ending does not clearly answer the opening truth question",
        "climax_is_not_solved_by_unseeded_surprise_evidence": "climax risks being solved by unseeded surprise evidence",
        "public_correction_is_proportional_to_public_harm": "public harm is not answered by proportionate communal correction",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A material proof chain works when a specific truth question is carried by concrete emotionally meaningful evidence, corroborated through independent records/tests/witnesses/procedure, contested and attacked before it can win, and resolved through material public correction rather than surprise exposition.",
    }

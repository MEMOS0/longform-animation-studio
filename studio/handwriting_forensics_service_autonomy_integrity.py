"""Handwriting-forensics service-autonomy integrity checks.

Derived from Ember Rising Stories' undercover-bartender wedding-fraud evidence.
Creative warnings only, not performance predictions.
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


def _ending(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[Any] = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act", "final_image"):
            if key in architecture:
                parts.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            parts.extend(architecture["sequences"][-2:])
    parts.extend(scenes[-max(1, min(3, len(scenes))):])
    return (_text(parts) or full[-max(1, len(full) // 3):]).lower()


def evaluate_handwriting_forensics_service_autonomy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    handwriting = bool(re.search(r"handwriting|hand-letter|lettering|signature|notary|vows?|ink|calligraphy|chalk|backward|initial", full))
    service = bool(re.search(r"bartender|server|waiter|waitress|pour|bar|caterer|staff|valet", full))
    fraud = bool(re.search(r"forgery|fraud|deed|loan|house|asset|mortgage|fake signature|stole|theft", full))
    family = bool(re.search(r"father|mother|daughter|son|parent|family", full))
    if not (handwriting and service and fraud and family):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "service_observation_rule_is_established_before_judgment": bool(re.search(r"watch how .*treats? the one who pours|how .*treats? .*staff|thank you|service|pours?|valet|waiter", full)),
        "undercover_family_deception_is_not_costless": bool(re.search(r"undercover|disguis|apron|pretend|lying|spy|stalking|banned|hidden|should have knocked|lied", full)),
        "artisan_protagonist_has_independent_craft_and economic_identity": bool(re.search(r"lettering|shop|studio|rate|contract|business|paintbrush|work|earned|own house|full price", full)),
        "asset_fraud_has_concrete_family_cost": bool(re.search(r"mother.?s house|deed|loan|mortgage|locks|drilled|collateral|home|studio|evict|repossess", full)),
        "handwriting_microfeatures_are_specific_and_memorial": bool(re.search(r"backward|tiny .*letter|inside the|signature|loop|slant|initial|in my own hand|mother|memorial|habit", full)),
        "copied_object_explains_false_signature": bool(re.search(r"copied|thank.you card|card went missing|stolen note|traced|forged|copy", full)),
        "documentary_corroboration_extends_beyond_handwriting": bool(re.search(r"notary|journal|thumbprint|public record|lender|witness|video|detective|court|police|paper trail", full)),
        "protagonist_leads_exposure_rather_than_being_rescued": bool(re.search(r"i can read|bring the proof|invited.*detective|she found|stand next to|publicly|vows|front of everybody", full)),
        "public_ceremony_contract_is_reversed_into_evidence_event": bool(re.search(r"wedding|altar|vows|ceremony|aisle|who gives|in front of everybody|guests", full)),
        "family_repair_requires_accountability_not_revelation_alone": bool(re.search(r"sorry|missed|chose|letters|read|ask.*face|no more|stood there|accountab|apolog", full)),
        "hidden_observer_must_shift_to_direct asking": bool(re.search(r"ask me|to my face|front door|no more aprons|no more tests|don.?t spy|ask every day", ending)),
        "economic_restoration_preserves_craft_at fair value": bool(re.search(r"rate|full price|contract|commission|label|shop|studio|work|double|triple|earned", ending)),
        "ending_replaces_giving_away_with_walking_with_or_standing_beside": bool(re.search(r"walk.*home|stand there|beside|with me|come in|ask|not giving.*away", ending)),
    }
    labels = {
        "service_observation_rule_is_established_before_judgment": "the service-observation moral rule should be established before it judges the antagonist",
        "undercover_family_deception_is_not_costless": "undercover family surveillance must carry deception/stalking cost rather than being cute espionage",
        "artisan_protagonist_has_independent_craft_and economic_identity": "the heroine needs independent craft, clients, rates, ownership, or professional identity",
        "asset_fraud_has_concrete_family_cost": "fraud should threaten a concrete home/studio/family asset, not remain abstract debt",
        "handwriting_microfeatures_are_specific_and_memorial": "handwriting proof needs specific microfeatures tied to memory or identity, not generic bad penmanship",
        "copied_object_explains_false_signature": "the false signature should have a copied-source mechanism explaining what the forger imitated and missed",
        "documentary_corroboration_extends_beyond_handwriting": "handwriting must be corroborated by notary records, thumbprints, public records, witnesses, or police procedure",
        "protagonist_leads_exposure_rather_than_being_rescued": "the wronged protagonist should assemble and lead the exposure rather than be rescued by the powerful parent",
        "public_ceremony_contract_is_reversed_into_evidence_event": "the wedding/ceremony should be transformed from status ritual into public evidence event",
        "family_repair_requires_accountability_not_revelation_alone": "hidden-family repair requires accountability for absence/deception, not only identity revelation",
        "hidden_observer_must_shift_to_direct asking": "the undercover observer must accept direct-asking boundaries after exposure",
        "economic_restoration_preserves_craft_at fair value": "restoration should preserve the artisan's craft at fair value rather than make family approval the reward",
        "ending_replaces_giving_away_with_walking_with_or_standing_beside": "the ending should replace patriarchal giving-away/rescue with walking-with, standing-beside, or chosen daily contact",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Handwriting-forensics wedding fraud works when service observation exposes character, undercover family deception carries cost, the artisan heroine has independent craft/economic identity, asset theft is concrete, copied handwriting is betrayed by memorial microfeatures, notary/witness/procedure corroborate proof, the victim leads the public evidence event, and family repair converts surveillance into direct asking plus fairly paid craft restoration.",
    }

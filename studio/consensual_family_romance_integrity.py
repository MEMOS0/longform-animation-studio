"""Consensual family-romance integrity checks.

Derived from Asal zindagi's ordinary emotional-romance comparison. Creative
warnings only; not performance predictions.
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


def evaluate_consensual_family_romance_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    romance = bool(re.search(r"romance|romantic|in love|love interest|courtship|couple|marriage|nikah|wedding|bride|groom|husband|wife|proposal|engagement|relationship", full))
    family = bool(re.search(r"family|mother|father|parents|amma|abba|mom|dad|guardian|household", full))
    emotional = bool(re.search(r"care|grief|trauma|consent|choice|permission|feelings|heart|emotional|ordinary|shop|work", full))
    if not (romance and family and emotional):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    coercion = bool(re.search(r"kidnap|abduct|force(?:d|s)? (?:her|him|them)|coerce|blackmail|threaten|against (?:her|his|their) will|unconscious.*(?:marry|nikah|wedding)|if you refuse", full))
    coercion_condemned = bool(re.search(r"wrong|violation|crime|cannot consent|without consent|unforgivable|guilt|apolog|repent|answer for|consequence|not love", full))
    release = bool(re.search(r"release|free|let(?:ting)? (?:her|him|them) go|return(?:s|ed)? home|no longer captive|allowed to leave", full))
    accountability = bool(re.search(r"apolog|admit|confess|truth|answer for|accept(?:ed)? punishment|restitution|crime|wrong|unforgivable", full))
    renewed_or_justice = bool(re.search(r"renewed consent|freely chose|chooses? freely|annul|divorce|new choice|without threat|asked again|she leaves|he leaves|reported|arrested|imprisoned|justice", full))
    coercion_repaired = bool(release and accountability and renewed_or_justice)

    checks = {
        "ordinary_life_and_work_identity_are_established_before_romance": bool(re.search(r"shop|work|job|market|home|mother|father|breakfast|bicycle|routine|rent|small business|ordinary", full)),
        "attraction_grows_through_repeated_low_stakes_encounters": bool(re.search(r"again|returns?|meet|meeting|conversation|talk|laugh|tease|gift|walk|messages?|repeated|slowly|gradually", full)),
        "courtship_uses_transparent_permission_and_revocable_choice": bool(re.search(r"tell (?:your )?(?:mother|mom|parents)|permission|if she agrees|choice|you can leave|decide|consent|not forcing|no pressure|right to refuse", full)),
        "care_during_grief_or_illness_is_not_romantic_payment": bool(re.search(r"grief|trauma|faint|hospital|ill|cries?|loss|mother.*(?:death|truth)|rest", full) and re.search(r"not owe|no repayment|does not demand|care|stay|support|you are not alone|without asking", full)),
        "family_arrangement_conflict_is_refused_explicitly_before_crisis_pressure": bool(re.search(r"arranged|engagement|family chose|parents decided|business partner.*daughter|refuse|won't marry|will not marry|my choice|cannot accept", full)),
        "proposal_is_processual_family_consent_not_surprise_ownership": bool(re.search(r"ask.*hand|bring.*proposal|family.*proposal|if .*agrees|consent|willing|accept|permission|blessing", full)),
        "marriage_or_commitment_has_explicit_mutual_verbal_consent": bool(
            re.search(r"both (?:agree|accept|say)|each (?:accepts?|says)|mutual (?:choice|consent)", ending)
            or len(re.findall(r"\bi accept\b|\bi do\b|qabool(?: hai)?|\bshe says yes\b|\bhe says yes\b", ending)) >= 2
        ),
        "coercion_or_abduction_is_not_redeemed_by_care_alone": (not coercion) or (coercion_condemned and coercion_repaired),
        "ending_restores_family_blessing_and_ordinary_shared_life": bool(re.search(r"blessing|forgive|family|breakfast|home|together|peace|happiness|ordinary life|parents|mother|father", ending)),
        "romance_preserves_agency_beyond_capture_or_rescue": bool(re.search(r"choice|consent|refuse|decide|work|shop|dream|independent|permission|not forcing|mutual", full)),
    }
    labels = {
        "ordinary_life_and_work_identity_are_established_before_romance": "romance begins without ordinary work, family routine, economic texture, or a protagonist identity beyond being desired",
        "attraction_grows_through_repeated_low_stakes_encounters": "attraction is instant possession rather than accumulated through repeated conversation, teasing, messages, gifts, or low-stakes encounters",
        "courtship_uses_transparent_permission_and_revocable_choice": "courtship hides the relationship, removes the partner's right to leave, or treats pressure as romantic persistence",
        "care_during_grief_or_illness_is_not_romantic_payment": "care during grief/illness becomes a debt the cared-for person must repay romantically",
        "family_arrangement_conflict_is_refused_explicitly_before_crisis_pressure": "family-arranged conflict is resolved by accident, injury, guilt, or parental pressure rather than explicit refusal and chosen love",
        "proposal_is_processual_family_consent_not_surprise_ownership": "the proposal bypasses processual consent/family negotiation and frames commitment as ownership or surprise capture",
        "marriage_or_commitment_has_explicit_mutual_verbal_consent": "the ending lacks explicit mutual verbal consent to marriage/commitment",
        "coercion_or_abduction_is_not_redeemed_by_care_alone": "kidnapping, threats, forced marriage, or coercive pursuit are softened by later care without condemnation, release, accountability, and meaningful choice",
        "ending_restores_family_blessing_and_ordinary_shared_life": "the ending stops at wedding spectacle rather than family repair, blessing, and ordinary shared life",
        "romance_preserves_agency_beyond_capture_or_rescue": "romance depends on capture/rescue rather than preserving the partner's choices, work, refusal, consent, and independent life",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "An ordinary family-centered romance works when work and household identity precede attraction, repeated low-stakes encounters build feeling, outings are transparent and revocable, care during grief is not romantic repayment, family-arrangement pressure is explicitly refused, proposal and marriage include processual mutual consent, coercion is never redeemed by care alone, and the ending restores family blessing plus ordinary shared life.",
    }

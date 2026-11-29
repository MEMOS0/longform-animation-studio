"""Creative warnings for disguised family-selection labor-competence melodrama.

Derived from Nana Drama Studio's hit/medium/low child/family comparison. These
are transparent craft checks, not performance predictions.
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


def evaluate_disguised_family_selection_labor_competence_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    disguise = bool(re.search(r"disguis|beggar costume|pretend\w* (?:to be )?(?:broke|poor)|hidden billionaire|secret billionaire|real identity|window cleaner|mover|act too far", full))
    family_selection = bool(re.search(r"stepmother|new mom|choose.*mom|pick.*wife|child custody|guardianship|daughter|child|kid|family", full))
    labor = bool(re.search(r"truck|freight|warehouse|boxes|logistics|bill of lading|port|weight station|driver|work boots|manual labor|delivery", full))
    if not (disguise and family_selection and labor):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "disguise_tests_care_not_only_greed": bool(re.search(r"who really cares|not after my wallet|accept me|not my money|sincere|real mom|evil stepmother", full)),
        "deception_has_child_welfare_or_informed_consent_cost": bool(re.search(r"careless dad|let your daughter go out in rags|hates liars|lied to me|took the act too far|what kind of father|secret", full)),
        "child_choice_is_desire_not_final_safeguarding_authority": bool(re.search(r"i picked you|i chose|want.*mom|standards|can't just pick|don't even know what your dad|adult|custody|guardianship", full)),
        "love_interest_has_independent_income_and_competence": bool(re.search(r"drive a truck|8,?000 a month|own truck|long haul|independent contractor|job|work|earn|scholarship|profession", full)),
        "care_is_shown_through_small_material_objects": bool(re.search(r"shoes|sneakers|orange juice|band-?aid|markers|dinner|breakfast|cookie|bracelet|thermos|thermal container", full)),
        "family_of_origin_economic_extraction_is_named": bool(re.search(r"pay.*bills since|tuition|mortgage|family discount|auctioning|greedy leeches|unpaid maid|owe|buy.*freedom|cutting ties", full)),
        "liberation_includes_more_than_the_romantic_couple": bool(re.search(r"taking mom|mother.*live with me|grandma|children|kids|family of four|little sister|ordinary|home", full)),
        "hidden_identity_reveal_creates_anger_or_epistemic_betrayal": bool(re.search(r"lied to me|starting from nothing|i thought we were|not ready to ask|truth|explain|hate liars", full)),
        "labor_expertise_solves_institutional_or_criminal_problem": bool(re.search(r"bill of lading|weight station|port records|cargo manifest|routing anomaly|offline hard copies|freight.*record|supply chain", full)),
        "powerful_claim_is_public_and_protective": bool(re.search(r"formal introduction|my fiance|mother|answer to me|publicly|legal|testify|lawyers|investigators", ending)),
        "ending_preserves_work_identity_beyond_wealth": bool(re.search(r"truck|work|job|business expense|raise our kids|vocation|foundation|teacher|school", ending)),
        "ending_restores_chosen_family_andordinary_life": bool(re.search(r"wedding|husband and wife|family|breakfast|home|school pickup|kids|mom|dad", ending)),
    }
    labels = {
        "disguise_tests_care_not_only_greed": "the disguise should test care and responsibility, not merely expose greed",
        "deception_has_child_welfare_or_informed_consent_cost": "the poverty performance needs visible child-welfare/consent cost rather than being treated as a harmless trick",
        "child_choice_is_desire_not_final_safeguarding_authority": "a child may choose emotionally, but adults must retain safety, consent, and custody responsibility",
        "love_interest_has_independent_income_and_competence": "the love interest needs independent income, labor skill, or professional competence before romance",
        "care_is_shown_through_small_material_objects": "care should be legible through concrete objects and routines rather than abstract affection",
        "family_of_origin_economic_extraction_is_named": "economic extraction by the family of origin should be named through bills, tuition, mortgage, unpaid labor, or control",
        "liberation_includes_more_than_the_romantic_couple": "the escape should liberate children/mother/family members, not only unite the romantic couple",
        "hidden_identity_reveal_creates_anger_or_epistemic_betrayal": "the hidden-identity reveal must carry anger/epistemic betrayal before repair",
        "labor_expertise_solves_institutional_or_criminal_problem": "the worker's domain expertise should solve the institutional/criminal problem rather than wealth solving everything",
        "powerful_claim_is_public_and_protective": "the ending needs public protective claim of the partner/child/family, not only private affection",
        "ending_preserves_work_identity_beyond_wealth": "the ending should preserve work identity and competence beyond wealth absorption",
        "ending_restores_chosen_family_andordinary_life": "the ending should restore chosen family through ordinary routines and responsibilities",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Disguised family-selection melodrama works when poverty performance tests care but is ethically costly, a child's emotional choice does not replace adult safeguarding, the love interest has independent labor competence, care is proved through small objects and routines, family-of-origin extraction is named and escaped, the identity reveal creates epistemic betrayal, worker domain expertise solves the institutional threat, and the ending publicly protects a chosen family while preserving work identity beyond wealth.",
    }

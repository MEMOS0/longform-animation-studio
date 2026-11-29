"""Creative warnings for creature-civic reciprocity fantasy.

Encodes the 36 Dark Fairy Tales hit/low comparison as transparent craft
heuristics, not performance prediction: a supernatural creature becomes more
meaningful when it is a wronged subject with care history and agency inside a
material civic conflict, rather than a power-up weapon or pet.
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


def evaluate_creature_civic_reciprocity_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    premise_text = _text(premise).lower()
    arch_text = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    full = "\n".join([premise_text, arch_text, scene_text])
    opening = premise_text + "\n" + arch_text[: max(1500, len(arch_text) // 3)] + "\n" + scene_text[: max(1500, len(scene_text) // 3)]
    late = arch_text[-max(1500, len(arch_text) // 3):] + "\n" + scene_text[-max(1500, len(scene_text) // 3):]

    creature = bool(re.search(r"dragon|creature|beast|griffin|phoenix|wolf|serpent|monster|hatchling|egg|spirit animal", full))
    civic = bool(re.search(r"kingdom|village|community|people|public|crown|king|queen|miners?|mines?|prisoners?|rebellion|revolt|council|citizens?", full))
    care_or_power_claim = bool(re.search(r"raise|care|protect|hide|feed|shelter|nurse|comfort|bond|trust|command|weapon|army|power|magic sword|royal", full))
    if not (creature and civic and care_or_power_claim):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "opening_enters_institutional_harm_or_capture_pressure": bool(re.search(r"take it alive|capture|hunt|soldiers?|army|kill|killed|slaughter|chain|cage|raid|attack|pursu", opening)),
        "vulnerable_inheritance_is_transferred_through_material_rescue": bool(re.search(r"egg|hatchling|child|cub|orphan|last of|mother (?:is )?(?:killed|dead)|dying (?:mother|creature)|entrust|rescue|hide|carry|clutch", full)),
        "ordinary_care_labor_precedes_public_power_use": bool(re.search(r"feed|feeding|clean|heal|nurse|shelter|hide|teach|play|forage|carry|comfort|sing|cloth", full[: max(3000, len(full) // 2)])),
        "creature_has_subjectivity_choice_and_legitimate_grievance": bool(re.search(r"afraid|cries|hungry|trust|grief|mother|chooses?|refuses?|voice|looks for|wronged|killed his mother|killed her mother|harmed (?:his|her|their) (?:family|kin|mother)", full)),
        "civic_stakes_are_material_not_abstract": bool(re.search(r"water|food|mine|mines|prisoners?|village|homes?|land|harvest|rent|tax|forced labor|ritual|dark magic destroyed|no water|shelter", full)),
        "collective_organization_or_procedure_replaces_lone_savior_escalation": bool(re.search(r"council|villagers?|community|rebels?|people gather|map|plan|witness|proof|free the prisoners|organize|called the people together|collectively|alliance", full)),
        "creature_power_is_not_used_as_a consentless_weapon_or_pet": bool(re.search(r"chooses? to (?:protect|help|fight)|refuses?|not (?:a )?(?:weapon|pet|property)|belongs to no one|asks? (?:the )?(?:dragon|creature|beast)|bond|trust|permission|consent", full)),
        "climax_mirrors_or_repays_the_opening_captivity_wound": bool(re.search(r"chain|cage|captive|captured|hostage|take it alive|opening|egg-memory|memory of the egg|same threat|mirror|repeats? the opening|again treats?", late)),
        "protagonist_accepts_public_cost_instead_of_hiding_behind_power": bool(re.search(r"it was me|i called the people|i led them|take my crown|take me instead|let (?:him|her|them) go|accepts? blame|publicly confesses|sacrifice", full)),
        "supernatural_power_has_cost_rules_or_relational_limits": bool(re.search(r"price|cost|cannot|will not|only when|bond|trust|choice|refuses?|weakens?|stone dims|consent|permission|rule", full)),
        "institutional_antagonist_has_extraction_or_control_logic": bool(re.search(r"king|merchant|collector|lord|crown|army|ritual|experiment|weapon|owns?|property|take it alive|capture|mines?|forced labor|control", full)),
        "ending_combines_creature_agency_with_civic_restoration": bool(re.search(r"free|release|sanctuary|belongs to no one|coexist|chosen home|village restored|community rebuild|people rebuild|open sky|not property|peace between|shared future", late)),
    }
    labels = {
        "opening_enters_institutional_harm_or_capture_pressure": "opening does not clearly enter institutional harm, capture pressure, or creature exploitation",
        "vulnerable_inheritance_is_transferred_through_material_rescue": "vulnerable creature inheritance is not transferred through concrete rescue, hiding, carrying, or care",
        "ordinary_care_labor_precedes_public_power_use": "creature becomes public power before ordinary care labor establishes the bond",
        "creature_has_subjectivity_choice_and_legitimate_grievance": "creature lacks subjectivity, choice, emotional need, or a legitimate grievance",
        "civic_stakes_are_material_not_abstract": "civic stakes remain abstract rather than material: water, food, mines, homes, prisoners, labor, or public ritual",
        "collective_organization_or_procedure_replaces_lone_savior_escalation": "resolution depends too much on a lone savior rather than collective organization, proof, procedure, or alliance",
        "creature_power_is_not_used_as_a consentless_weapon_or_pet": "creature power risks functioning as a consentless weapon, pet, or owned asset",
        "climax_mirrors_or_repays_the_opening_captivity_wound": "climax does not clearly mirror or repay the opening captivity/exploitation wound",
        "protagonist_accepts_public_cost_instead_of_hiding_behind_power": "protagonist does not accept visible public cost or responsibility instead of hiding behind creature power",
        "supernatural_power_has_cost_rules_or_relational_limits": "supernatural power lacks cost, rules, consent, or relational limits",
        "institutional_antagonist_has_extraction_or_control_logic": "antagonist lacks an institutional extraction/control logic beyond generic evil",
        "ending_combines_creature_agency_with_civic_restoration": "ending does not combine creature agency/freedom with civic restoration or coexistence",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    score = round(sum(checks.values()) / len(checks), 3)
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

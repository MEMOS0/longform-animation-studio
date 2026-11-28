"""Creative warnings for rebirth/chosen-contract creature romances.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def evaluate_rebirth_chosen_contract_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    premise_text = _text(premise).lower()
    arch_text = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    full = "\n".join([premise_text, arch_text, scene_text])
    ending_fields = "\n".join(
        _text(architecture.get(key, ""))
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    final_outline_unit = ""
    expected_units = 0
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(value[-1]).lower()
        elif isinstance(value, dict) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(list(value.values())[-1]).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    outline_end = ending_fields + "\n" + final_outline_unit
    end = (outline_end + "\n" + final_scene).strip() if outline_end else final_scene
    opening_premise = "\n".join(
        _text(source.get(key, ""))
        for source in (premise, architecture)
        for key in ("opening_event", "opening", "hook", "inciting_incident", "first_minute", "first_60_seconds")
    ).lower()
    opening = opening_premise + "\n" + arch_text[: max(1, len(arch_text) * 2 // 5)]
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    contract = bool(re.search(r"contract|pact|mate|blood bond[^\n]{0,40}(?:agree|bound|contract|pact|ritual|vows?|seal(?:ed|s)?|exchange(?:d)?)|(?:agree|bound|contract|pact|ritual|vows?|seal(?:ed|s)?|exchange(?:d)?)[^\n]{0,40}blood bond|blood pact|binding ritual|become bound", full))
    autonomy = bool(re.search(r"reborn|rebirth|last life|choose|choice|consent|coercion|forced contract|right to say no|control my fate", full))
    creature = bool(re.search(r"phoenix|dragon|egg|cub|leopard|beast|creature|guardian|demon|spirit", full))
    if not (contract and autonomy and creature):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "opening_states_prior_betrayal_or_contract_stakes": bool(
            re.search(r"last life|reborn|betray\w*|executed|crime i never|control my fate|forced contract|coercion|burn her alive|zero mana|lowest|insignificant|mocked|one chance|if you fail|failure cost|will kill|kill her|kill him|kill them|(?:if|when)[^.\n]{0,40}refuses?[^.\n]{0,40}(?:kill|die|death|lose|cost|fail|punish|destroy)|(?:kill|die|death|lose|cost|fail|punish|destroy)[^.\n]{0,40}(?:if|when)[^.\n]{0,40}refuses?", opening)
        ),
        "devalued_creature_or_object_has_hidden_intrinsic_worth": bool(
            re.search(r"black egg|useless|lowest|zero mana|insignificant|cursed flower|hidden|ancient|missing|crown prince|forbidden mark|cubs?", full)
        ),
        "contract_rules_are_explicit_and_actionable": bool(
            re.search(r"blood contract|ancient contract|one chance|cannot force|choose it themselves|soul level|contract core|pact|bond|rules?|cost|sacrifice", full)
        ),
        "protagonist_refuses_assigned_status_script": bool(
            re.search(r"ditched|leave the phoenix|no one will control|never their decision|i choose|choose my own path|right to say no|don't get to pull rank|not blindly follow", full)
        ),
        "institutional_or_family_antagonism_is_procedural": bool(
            re.search(r"family betrayed|council|royal council|academy|executed|crime|evidence|forbidden spell|sacrifice|stripped of all titles|guards|king|queen|contract system", full)
        ),
        "creature_or_child_retains_agency_not_owned_as_prize": bool(
            re.search(r"choose it themselves|not because of our bond|right to say no|think and choose for themselves|consent|autonomy|refuse|cannot force|no longer property|not property", full)
        ),
        "competence_or_evidence_drives_reversal": bool(
            re.search(r"evidence|proof|thesis|logged [0-9]+ hours|academy relic|forensic|records|investigat\w+|ancient contract|power level|competence|relic", full)
        ),
        "intimacy_grows_through_care_or_shared_danger": bool(
            re.search(r"care|caretaker|protect|saved|danger|travel|together|sacrifice|help|cub care|children|shared|you two", full)
        ),
        "climax_confronts_control_or_sacrifice_system": bool(
            re.search(r"sacrifice|council|system|forced|forbidden arts|collapses|public|evidence|six clans|working together|saved the world", late)
        ),
        "ending_separates_title_power_or_bond_from_choice": bool(
            re.search(r"not because of our bond|because i want to|choose my own path|(?:choose|love|want) you\b[^.\n]{0,20}not your (?:crown|title)|not for your crown|not because of your crown|not because you are king|if i were only|only titles|right to say no|independent|stay on as caretaker|always have the right", end)
        ),
        "low_status_or_young_characters_gain_collective_agency": bool(
            re.search(r"zero mana maid|lowest nanny|cubs? from all|children|think and choose for themselves|side characters|students|clans working together|caretaker", full)
        ),
        "wish_fulfillment_does_not_erase_consent_cost": bool(
            re.search(r"forced|coercion|sacrifice|executed|death|die|burn|cost|refuse|no other choice|right to say no|never their decision", full)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Rebirth/chosen-contract creature romance risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

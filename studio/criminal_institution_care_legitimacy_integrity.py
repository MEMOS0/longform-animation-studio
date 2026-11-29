"""Criminal-institution care-legitimacy integrity checks.

Derived from Drama Darling's magical-child mafia-family evidence. Creative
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


def evaluate_criminal_institution_care_legitimacy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    criminal = bool(re.search(r"mafia|mob|crime family|underworld|syndicate|gangster|don\b|crime boss|cartel", full))
    vulnerable_child = bool(re.search(r"child|little girl|orphan|abandoned daughter|adopted daughter|5-year-old|five-year-old|kid", full))
    care_power = bool(re.search(r"heal|cure|talk to animals|understand animals|lucky charm|magic|miracle|nerves? repair|animal", full))
    institution = bool(re.search(r"family business|empire|company|casino|auction|port|freighter|customs|mayor|police|territory|operation", full))
    if not (criminal and vulnerable_child and care_power and institution):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    violence_glamorized = bool(re.search(r"feed (?:them|him|them all) to (?:the )?(?:dogs|sharks)|cut off .*hands|fill .*with holes|kill them all|shoot to kill|body bag", full))
    violence_accountability = bool(re.search(r"only be fired to protect|never .*see blood|legitimate|legal|foundation|protect children|arrested|prison|pay dearly|consequence|war.*cost|keep .*out of .*world", full))

    checks = {
        "adoption_answers_concrete_hunger_cold_safety_before_status": bool(re.search(r"hungry|cold|dumpster|drainage ditch|scraps|storage room|warm soup|starving|safe|shelter", full)),
        "grief_substitution_becomes_real care_not_replacement_object": bool(re.search(r"missing daughter|if my little girl|like my daughter|real family|we're a family|daddy|mommy|brother", full)),
        "care_power_is_tactile_relational_and_specific": bool(re.search(r"rub your head|touching my head|heal|cure|nerves? repair|baby.*kick|talk to animals|grandpa turtle|white tiger", full)),
        "animal_network_solves_logistical_resource_problems": bool(re.search(r"bird|turtle|animal|tiger|cat|dog|pet|pond|wine cellar|hidden supplies|knows everything", full)),
        "power_cannot_simply_erase_medical_or_material_scarcity": bool(re.search(r"special .*drug|extremely rare|doesn't exist|supply|medicine|meds|treatment|cost|auction|risk", full)),
        "criminal_power_is_publicly_reputational_and_institutional": bool(re.search(r"underworld|untouchable|princess|territory|businesses|casinos|customs|mayor|police|exclusive business|freighter|port", full)),
        "child_is_shielded_from_normalization_of_violence": bool(re.search(r"keep .*ugliness out|never .*see blood|don't be scared|not scared|protect our family|shield|ordinary mom and dad", full)),
        "violence_has_moral_cost_or_transition_not_only_power_fantasy": (not violence_glamorized) or violence_accountability,
        "hidden_material_truth_exposes_status fraud": bool(re.search(r"radioactive|fake|poisonous|worthless rock|fraud|copy|cheat|evidence|truth|expos", full)),
        "child_contributes_to_legitimate creative_or_business_competence": bool(re.search(r"design|dress|draw|crayon|creative|business|brand|fashion|foundation|creative competence|sold out", full)),
        "ending_converts_power_toward_legitimacy_care_or_protection": bool(re.search(r"legitimate|guns .*only .*protect|foundation|protect children|respect|arrested|family|amusement park|never .*blood|care", ending)),
        "recovered_childhood_is_specific_not_abstract_luxury": bool(re.search(r"carousel|amusement park|candy|ferris wheel|toys|play|laugh|fun|missed .*years|every good thing", full)),
    }
    labels = {
        "adoption_answers_concrete_hunger_cold_safety_before_status": "adoption begins with status/luxury rather than concrete hunger, cold, safety, and shelter needs",
        "grief_substitution_becomes_real care_not_replacement_object": "the child remains a grief substitute/lucky charm instead of becoming a real family member",
        "care_power_is_tactile_relational_and_specific": "healing or animal communication is abstract magic rather than tactile, relational, specific care",
        "animal_network_solves_logistical_resource_problems": "animals are decorative rather than a distributed knowledge network solving logistical resource problems",
        "power_cannot_simply_erase_medical_or_material_scarcity": "magic/luck erases scarcity instead of moving it into rare drugs, treatment, supply, cost, or risk",
        "criminal_power_is_publicly_reputational_and_institutional": "the criminal empire is generic wealth rather than reputation, territory, businesses, customs, ports, police, and public status",
        "child_is_shielded_from_normalization_of_violence": "the child is casually exposed to or used within violence without any shielding protocol or moral framing",
        "violence_has_moral_cost_or_transition_not_only_power_fantasy": "mafia brutality is glamorized as power fantasy without accountability, consequence, or institutional transition",
        "hidden_material_truth_exposes_status fraud": "magical perception never exposes concrete material fraud beneath status objects",
        "child_contributes_to_legitimate creative_or_business_competence": "the child only brings luck while adults retain all competence; she does not contribute creatively or institutionally",
        "ending_converts_power_toward_legitimacy_care_or_protection": "the ending leaves criminal power unchanged instead of converting it toward legitimacy, protection, care, or restitution",
        "recovered_childhood_is_specific_not_abstract_luxury": "the ending offers abstract luxury rather than specific recovered childhood experiences such as play, rides, toys, laughter, and family time",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A magical-child criminal-family story works when adoption first answers hunger/cold/safety, care powers solve specific logistical problems without erasing scarcity, criminal power is institutionally concrete but morally costly, the child is shielded from normalized violence, hidden material fraud is exposed, the child contributes legitimate creative competence, and the ending converts coercive power toward legal protection, restitution, and recovered childhood.",
    }

"""Creature lineage/recognition melodrama integrity.

Derived from exact audiovisual evidence in VNDL's *The Queen's Monster*. This is a
creative warning system for non-romantic creature-family bonds, generational care
transfer, coercive kinship denial, and object-mediated recognition. It does not
predict audience response.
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


def _without_technical_metadata(value: Any) -> Any:
    if isinstance(value, dict):
        skip = {"sound_design", "dialogue_design", "rewrite_directives", "production_lane", "shot_list", "prompt"}
        return {k: _without_technical_metadata(v) for k, v in value.items() if k not in skip}
    if isinstance(value, list):
        return [_without_technical_metadata(v) for v in value]
    return value


def evaluate_creature_lineage_recognition_integrity(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    creature = bool(re.search(r"dragon|creature|monster|beast|hatchling|serpent|wolf|griffin|phoenix", full))
    kinship = bool(re.search(r"mother|son|daughter|child|infant|baby|brother|lineage|bloodline|midwife|delivered", full))
    coercive_threat = bool(re.search(r"drown|kill it|kill the|cull|destroy|execute|bring it down|not my son|not your child", full))
    if not (creature and kinship and coercive_threat):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Creature lineage melodrama requires vulnerable personhood, coercive kinship denial, care-transfer, object/evidence recognition, and non-possessive aftermath."}

    opening = full[: max(1500, len(full) // 3)]
    middle = full[max(1000, len(full) // 4): max(2000, (len(full) * 3) // 4)]
    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act", "future_image"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    checks = {
        "creature_enters_as_vulnerable_body_before_spectacle": bool(re.search(r"birth|born|infant|baby|hatchling|blood|cloth|nest|hide|conceal|feed|care|midwife|delivered", opening)),
        "caregiver_claims_creature_as_person_or_child": bool(re.search(r"he'?s my son|she'?s my child|(?<!not )my son|(?<!not )my child|kept him|kept her|good boy|good girl|little one|not a monster", full)),
        "authority_denies_kinship_or_personhood": bool(re.search(r"not my son|not your child|that is not|it is not|kill it|drown it|destroy it|bring it down|only a beast|just a monster|calls? .*beast|defines? .*beast|says beast", full)),
        "concealment_is_motivated_by_credible_destruction_threat": bool(re.search(r"drown|kill|burn|execute|destroy|exposure|if they find|hide.*(?:because|before)|conceal.*(?:because|before)", full)),
        "care_labor_precedes_large_scale_creature_power": bool(re.search(r"feed|cloth|nest|carry|hold|touch|comfort|hide|protect|clean|heal|watch over", opening)),
        "separation_is_framed_as_protection_not_abandonment": bool(re.search(r"fly|run|find your brother|find your sister|go.*(?:please|now)|escape.*(?:for|to)|save yourself", full)),
        "institutional violence_is_answered_with_bodily_protection": bool(re.search(r"move.*no|stands? between|arms? out|body before|shield|restrain|protect|blocks?|interpose", full)),
        "generational_transfer_carries_the_bond_forward": bool(re.search(r"years? later|generational|grown|adult child|son returns|daughter returns|next generation|twenty winters|after the grave|inherit", full)),
        "paired_object_or_bodily_mark_mediatizes_recognition": bool(re.search(r"medallion|pendant|locket|paired|two of|same as mine|birthmark|scar|token|ring|amulet|she had two", full)),
        "recognition_interrupts_revenge_or_combat": bool(re.search(r"where did you get this|same as mine|she had two|recognition|realizes?|fight me.*(?:then|before)|combat.*(?:object|token|medallion)|revenge.*(?:proof|recognition)", full)),
        "ending_preserves_contact_freedom_or_aftermath_cost_not_ownership": bool(re.search(r"easy|i'?ve got you|contact|rest|grief|grave|cost|free|choose|leave|stay|not own|not a weapon|belonging", ending)),
    }
    labels = {
        "creature_enters_as_vulnerable_body_before_spectacle": "introduce the creature/child through vulnerable care evidence before scale or spectacle",
        "caregiver_claims_creature_as_person_or_child": "the caregiver must claim the creature as a person/child, not merely own or use a monster",
        "authority_denies_kinship_or_personhood": "the coercive authority should explicitly deny kinship/personhood rather than generically dislike the creature",
        "concealment_is_motivated_by_credible_destruction_threat": "hiding the creature needs a credible destruction/exposure threat, not arbitrary secrecy",
        "care_labor_precedes_large_scale_creature_power": "feeding, hiding, carrying, touching, and protection must precede large creature power",
        "separation_is_framed_as_protection_not_abandonment": "separation commands must carry protective purpose and cost rather than disposal",
        "institutional violence_is_answered_with_bodily_protection": "military/institutional violence should collide with bodily protection, not remain abstract action",
        "generational_transfer_carries_the_bond_forward": "the early bond should matter later through generational transfer, inheritance, or adult consequence",
        "paired_object_or_bodily_mark_mediatizes_recognition": "recognition needs a paired object, bodily mark, or material proof rather than sudden explanation",
        "recognition_interrupts_revenge_or_combat": "recognition should interrupt revenge/combat and change the moral plane",
        "ending_preserves_contact_freedom_or_aftermath_cost_not_ownership": "the ending must return to contact, freedom, grief, cost, or chosen belonging rather than ownership/victory alone",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(1 for ok in checks.values() if ok) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Creature lineage melodrama works when the creature enters as a vulnerable child/body, a caregiver claims personhood against coercive kinship denial, care labor precedes spectacle, separation is protective, institutional violence meets bodily protection, generational transfer and material proof produce recognition, and the ending preserves contact/freedom/cost rather than ownership.",
    }

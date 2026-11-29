"""Mutual-protection chosen-family hidden-lethality integrity checks.

Derived from Emotional Story Theater's seven-sisters/hidden-killer comparison.
Creative warnings only; not performance predictions.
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


def evaluate_mutual_protection_hidden_kin_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()

    hidden_power = bool(re.search(r"hidden identity|secretly|true head|deadliest|warden|assassin|mafia|ghost|killer|war god|bodyguard|undercover|no one knows", full))
    chosen_kin = bool(re.search(r"chosen family|not related by blood|non-blood|orphanage|children's home|found family|seven sisters|sibling network|non-blood sisters?|non-blood brothers?|foster sisters?|foster brothers?|foster family", full))
    mutual_protection = bool(re.search(r"protect|protecting|care|take care|defend|save|home|shelter|guard", full))
    return_home = bool(re.search(r"return|comes? home|came home|home at last|back home|reunited|missing .*years?|vanished .*years?", full))
    if not (hidden_power and chosen_kin and mutual_protection and return_home):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    checks = {
        "opening_establishes_extraordinary_competence_before_humiliation": bool(re.search(r"opening|prologue|maximum security|warden|black reef|war won|assassin|mafia boss|legendary|already underway", full)),
        "ordinary_home_or_care_object_makes_protection_material": bool(re.search(r"orphanage|children's home|family home|land|demolish|excavator|hospital|school|workplace|home|shelter", full)),
        "kinship_is_built_from_shared_childhood_or_material_care_not_blood alone": bool(re.search(r"not related by blood|non-blood|grew up|childhood|carried me|took care|children's home|orphanage|real sisters|family", full)),
        "kinship_network_has_differentiated_competencies": bool(re.search(r"ceo|doctor|hospital|streamer|concert|assassin|bodyguard|soldier|engineer|hacker|lawyer|chef|sisters? .*(?:each|seven)|roles?", full)),
        "protection_is_reciprocal_not_one_way_rescue": bool(
            re.search(r"mutual|our turn to take care|protecting you is never an act", full)
            or (
                re.search(r"(?:sisters?|brothers?|family|they)[^.!?]{0,40}(?:protect|protecting|care|take care|defend|save|rescue)[^.!?]{0,25}(?:\bhim\b|\bher\b|\bethan\b|\bprotagonist\b)", full)
                and re.search(r"(?:\bhe\b|\bshe\b|\bprotagonist\b|\bethan\b)[^.!?]{0,40}(?:protect|protecting|care|take care|defend|save|rescue)[^.!?]{0,25}(?:\bthem\b|\bsisters?\b|\bbrothers?\b|\bfamily\b)", full)
            )
        ),
        "protagonist_accepts_care_or_dependence": bool(re.search(r"take care of me|our turn to take care|rest|hospital|care for a few days|not allowed to move|let them help|depend", full)),
        "identity_is_revealed_through_objects_testimony_or_reputation_not_exposition alone": bool(re.search(r"birthmark|black card|vip card|warden|ghost|reputation|orders|payment records|footage|evidence|recognized|secret", full)),
        "violence_has_institutional_cost_rules_or_retaliation": bool(re.search(r"assassin organization|bloodwolf|ghost|mafia|syndicate|contract|rules|client|retaliation|consequence|payment records|federal|police", full)),
        "sibling_or_nonblood_tease_does_not_become_harem_reward": not bool(re.search(r"marry all (?:seven|of) (?:the )?sisters|harem|wives? .*sisters|sexual reward|breed .*sisters", full)) or bool(re.search(r"like my real sisters|never thought .*that way|not romantic|reject|refuse", full)),
        "each_kin_arc_solves_a_concrete threat rather than decorative devotion": bool(re.search(r"contract|smear|scandal|hospital|company crisis|assassin|bloodwolf|orphanage|demolition|blackmail|frame", full)),
        "immediate_family_arc_closes_before_revenge_or_sequel_hook": bool(re.search(r"free|safe|home|never leaving again|in the past|protected|eliminated|ordinary life|together", ending)),
        "revenge_hook_is_tied_to_original_injustice_not_random_escalation": bool(re.search(r"parents .*murdered|family .*murdered|original|15 years ago|truth|paid .*kill|revenge|justice", ending)),
    }
    labels = {
        "opening_establishes_extraordinary_competence_before_humiliation": "hidden competence is only asserted after humiliation instead of established through a mythic institutional opening",
        "ordinary_home_or_care_object_makes_protection_material": "protection remains abstract because no ordinary home, land, school, hospital, workplace, or care object is materially threatened",
        "kinship_is_built_from_shared_childhood_or_material_care_not_blood alone": "kinship rests on labels/blood rather than shared childhood, material care, and chosen-family memory",
        "kinship_network_has_differentiated_competencies": "the family ensemble is decorative rather than differentiated into concrete professional competencies and resources",
        "protection_is_reciprocal_not_one_way_rescue": "the hidden powerhouse rescues everyone while the family never meaningfully protects or cares for him/her in return",
        "protagonist_accepts_care_or_dependence": "the protagonist remains an untouchable lone power fantasy and never accepts care, rest, dependence, or help",
        "identity_is_revealed_through_objects_testimony_or_reputation_not_exposition alone": "hidden identity is revealed by exposition rather than objects, testimony, reputation, records, or procedural proof",
        "violence_has_institutional_cost_rules_or_retaliation": "violence is consequence-free power fantasy without organizations, contracts, rules, retaliation, evidence, or institutional cost",
        "sibling_or_nonblood_tease_does_not_become_harem_reward": "non-blood sibling imagery risks becoming a harem/sexual reward instead of remaining a protected chosen-family bond",
        "each_kin_arc_solves_a_concrete threat rather than decorative devotion": "family members are devoted accessories rather than protagonists of concrete threat arcs involving scandal, contracts, work, care, or coercion",
        "immediate_family_arc_closes_before_revenge_or_sequel_hook": "the ending jumps to a sequel/revenge hook before closing the immediate family-protection arc",
        "revenge_hook_is_tied_to_original_injustice_not_random_escalation": "the revenge/sequel escalation is not tied back to the original injustice and therefore feels like random power escalation",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A hidden-lethality chosen-family story works when extraordinary competence is established before humiliation, an ordinary home/care object is threatened, kinship is built through shared childhood and material care, family members have differentiated competencies, protection is reciprocal, the protagonist accepts care, identity is revealed through proof objects and reputation, violence has institutional cost, non-blood sibling bonds are not turned into harem rewards, each kin arc solves a concrete threat, and the immediate family arc closes before any revenge or sequel hook tied to the original injustice.",
    }

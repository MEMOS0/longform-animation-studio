"""Deprioritized-spouse power-reversal integrity checks.

Derived from Tempting Dramas hit/medium/low evidence. Transparent creative
warnings, not performance predictions. Applies when a spouse/partner repeatedly
prioritizes another woman or family obligation until the devalued partner exits
and builds independent power.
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
    return ""


def evaluate_deprioritized_spouse_power_reversal_integrity(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    spouse = bool(re.search(r"wife|husband|fianc|marriage|married|bride|groom|spouse", full))
    deprioritized = bool(re.search(r"chose|priorit|another woman|mistress|first love|best friend|adopted sister|sister|surrogate|widow|protect(?:ed|ing)? her|left me|divorc\w* (?:me|her|him) for|secret wife|stand-in", full))
    boundary = bool(re.search(r"walk(?:ed|s)? away|leave|left|divorce|cancel(?:ed)? the wedding|disappear|cutting ties|no second chances|done playing|took his empire|power reversal|consigliere|hellcat", full))
    if not (spouse and deprioritized and boundary):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    architecture_text = _text(architecture).lower()
    final_scene_text = _text(scenes[-1]).lower() if scenes else ""
    ending_parts: list[str] = []
    if isinstance(architecture, dict):
        for key, value in architecture.items():
            if re.search(r"ending|final|closing|resolution|epilogue|payoff", str(key).lower()):
                ending_parts.append(_text(value).lower())
    architecture_tail = architecture_text[-max(1, len(architecture_text) // 3):] if architecture_text else ""
    ending_text = "\n".join(ending_parts + [architecture_tail if not ending_parts else "", final_scene_text]) or full[-max(1, len(full) // 4):]
    restoration = bool(re.search(r"took (?:him|her) back|forgave (?:him|her)|reconciled|remarried|accepted (?:him|her) back", ending_text))
    earned_repair = bool(re.search(r"after months|over time|proved|proven|earned|consistent|repair|changed behavior|therapy|made amends", ending_text))
    regret_or_denial = bool(re.search(r"too late|no second chances|maybe|regretted everything|desperate whispers|couldn't be bothered|never meant to last|felt nothing", full))
    new_romance_refusal = bool(re.search(r"not ready for (?:a )?new relationship|refus\w* (?:a )?new relationship|declin\w* (?:a )?new relationship|rejects? (?:the )?(?:new relationship|new partner|suitor|another man)|does not want (?:a )?new relationship", ending_text))
    new_romance_active = bool(re.search(r"accepts? (?:a )?(?:new partner|new love|suitor)|chooses? (?:a )?(?:new partner|new love|another man)|takes? (?:a )?(?:new partner|another man)|new partner|new love", ending_text))
    new_romance = bool(re.search(r"new relationship|new romance|new love|suitor|another man|new partner", ending_text)) and (not new_romance_refusal or new_romance_active)
    checks = {
        "deprioritization_is_repeated_or_materially_costly": bool(re.search(r"seven times|eight times|again|always chose|every time|premature|hospital|ambush|life jacket|wedding|banquet|ring|empire|postponed|ignored|blisters|blood", full)),
        "rival_power_is_personal_or_structural_not_random": bool(re.search(r"adopted sister|best friend|mistress|first love|surrogate|widow|father gave his life|debt|family obligation|looks just like|stand-in|saintess", full)),
        "protagonist_boundary_is_decisive_and_behavioral": bool(re.search(r"walk(?:ed|s)? away|cutting ties|done playing|cook it yourself|canceled|divorce papers|disappeared|threw.*ring|no second chances|never blow backward", full)),
        "power_reversal_comes_through_competence_position_or_alliance": bool(re.search(r"authority|power|consigliere|empire|mafia princess|commission|commercial|alliance|earned the respect|guns|fight back|protect(?:s|ed)? the kids|family business", full)),
        "late_male_regret_does_not_automatically_restore_access": regret_or_denial and (not restoration or earned_repair),
        "consequences_are_material_or_institutional": bool(re.search(r"empire|divorce|cutting ties|half the .* family|authority|commission|war|bankrupt|lost|position|respect|commercial empire|cost him", full)),
        "ending_preserves_self_rule_or_chosen_family_beyond_romance": bool(re.search(r"rule|authority|power|respect|chosen|children|family|real couple|happily together|no longer anyone's wife|own name|independent|safe", ending_text or full[-max(1,len(full)//4):])),
        "deprioritization_includes_acute_bodily_or_irreversible_cost": bool(re.search(r"miscar\w*|surgery|hospital|pregnancy|childbirth|only child|life-threatening|irreversible|emergency|wedding|public humiliation|bleeding|blood loss|bloodied|bloody|blisters?|injur\w*|wound", full)),
        "new_romance_does_not_replace_self_reclamation": (not new_romance) or bool(re.search(r"not ready|no rush|slowly|take (?:her|my) time|own choice|choose freely|career first|life first|self first|does not wait|joins? (?:her|the protagonist) without demanding|no pressure", ending_text)),
    }
    labels = {
        "deprioritization_is_repeated_or_materially_costly": "the spouse's deprioritization is a single vague slight rather than repeated or materially costly choices",
        "rival_power_is_personal_or_structural_not_random": "the rival is a random jealousy object rather than someone with personal history, debt, family obligation, resemblance, or structural leverage",
        "protagonist_boundary_is_decisive_and_behavioral": "the protagonist complains but does not enact a decisive walk-away/divorce/cancellation/no-contact boundary",
        "power_reversal_comes_through_competence_position_or_alliance": "the reversal is unexplained wealth/status rather than competence, institutional position, alliance, protection, or earned authority",
        "late_male_regret_does_not_automatically_restore_access": "the husband's regret magically reopens access instead of arriving too late or remaining uncertain",
        "consequences_are_material_or_institutional": "the fallout stays emotional rather than affecting empire, position, family power, war, money, or institutional authority",
        "ending_preserves_self_rule_or_chosen_family_beyond_romance": "the ending collapses back into romance rather than preserving self-rule, institutional identity, or freely chosen family",
        "deprioritization_includes_acute_bodily_or_irreversible_cost": "the neglect lacks an acute bodily, maternal, medical, ceremonial, or otherwise irreversible cost that makes delayed apology insufficient",
        "new_romance_does_not_replace_self_reclamation": "a new romance replaces self-reclamation or proceeds without the protagonist's explicit readiness, pacing, and freedom to refuse",
    }
    warnings=[label for key,label in labels.items() if not checks[key]]
    return {"applies":True,"score_0_to_1":round(sum(checks.values())/len(checks),3),"warnings":warnings,"checks":checks,"craft_rule":"Deprioritized-spouse power reversal works when the partner repeatedly makes costly choices for a structurally powerful rival, including acute bodily or irreversible costs; the protagonist enacts a decisive boundary, power returns through competence/position/alliance, regret arrives without automatic access, consequences alter institutions/material power, the ending preserves self-rule or chosen family beyond romantic reconciliation, and any new romance remains explicitly deferred, paced, and freely chosen rather than a replacement rescue."}

"""Creature-heir consent guardianship integrity checks.

Derived from Myztra's Dragon Mother comparisons. Creative warnings only; not
performance predictions.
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


def evaluate_creature_heir_consent_guardianship_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    creature = bool(re.search(r"dragon|creature|monster|hatchling|egg|beast|griffin|phoenix|wolf", full))
    heir = bool(re.search(r"heir|child|baby|little one|bloodline|last of|guardian|chosen|destiny|inherit", full))
    power = bool(re.search(r"power|seal|gate|darkness|light|shadow|magic|prophecy|kingdom|ancient", full))
    if not (creature and heir and power):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    creature_names = set(re.findall(r"(?:dragon child|hatchling|creature|baby dragon)(?: named| called) ([a-z][a-z]+)", full[:4000]))
    creature_names.update(re.findall(r"([a-z][a-z]+)(?:,| is)? (?:a|the) (?:dragon child|hatchling|baby dragon)", full[:4000]))
    creature_names.difference_update({"the", "a", "an", "child", "dragon", "creature", "hatchling", "baby"})
    heir_terms = "heir|child|creature|hatchling|little one"
    if creature_names:
        heir_terms += "|" + "|".join(re.escape(name) for name in sorted(creature_names))

    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", full + " " + ending) if part.strip()]
    ritual = r"seal|gate|ritual|prophecy|spell|ceremony|bloodline magic|ancient magic"

    ruled_out_blood_ritual = r"without (?:a )?blood ritual|no blood ritual|not a blood ritual|instead of (?:a )?blood ritual"

    def names_in_blood_reference(sentence: str) -> bool:
        return any(f"{name}'s blood" in sentence or f"{name}’s blood" in sentence for name in creature_names)

    sacrifice_pressure = False
    for sentence in sentences:
        if re.search(r"sacrifice|must die|owe(?:s)? the world|use the child|weapon|tool|key", sentence):
            sacrifice_pressure = True
        ruled_out = bool(re.search(ruled_out_blood_ritual, sentence))
        possessed_blood = bool(re.search(
            r"child'?s blood|(?:his|her|their) blood|heir blood|blood of the (?:heir|child)|(?:with|using) [^.!?]*(?:child'?s|his|her|their|heir) blood|requires?|demands?|needs?|costs?|price|must be spilled",
            sentence,
        )) or names_in_blood_reference(sentence)
        threatened_blood_ritual = bool(re.search(r"blood ritual", sentence) and re.search(r"avoid|threat|demand|required|only way|face", sentence))
        if "blood" in sentence and re.search(ritual, sentence) and (possessed_blood or threatened_blood_ritual) and not ruled_out:
            sacrifice_pressure = True

    non_sacrificial_method = bool(re.search(r"without (?:a )?(?:blood|blood ritual|sacrifice)|bloodless|instead of blood|song instead|voice instead|music instead|freely seals?|seals? the gate without", full + " " + ending))
    anti_sacrifice = bool(
        re.search(r"not a sacrifice|another way|brings everyone home|does not owe|not a weapon|not yours to control|refuse(?:d)? to sacrifice|spare(?:d)? the child", full)
        or non_sacrificial_method
    )

    coercion_words = r"unwillingly|forced|ordered|under orders|coerced|against (?:his|her|their) will|compelled"
    voluntary_override = r"freely|voluntar|of (?:his|her|their) own accord|defying orders"
    negated_choice = r"no free choice|not a free choice|without free choice|no choice|never consents?|does not consent|refuses? to consent"
    heir_free_choice = False
    for sentence in sentences:
        if re.search(negated_choice, sentence):
            continue
        if re.search(coercion_words, sentence) and not re.search(voluntary_override, sentence):
            continue
        if re.search(r"free choice|informed consent|freely consent|choice is yours", sentence):
            heir_free_choice = True
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:[a-z]+ly\s+){0,2}chooses?\b", sentence):
            heir_free_choice = True
        relevant_consent = r"consents?\s+to\s+(?:sing|song|seal|sealing|close|closing|the seal|the ritual|use|using|give|giving|offer|offering)"
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:[a-z]+ly\s+){0,2}" + relevant_consent, sentence):
            heir_free_choice = True
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+freely\s+(?:sing|sings|seal|seals|give|gives|offer|offers|step|steps|act|acts|help|helps)\b", sentence):
            heir_free_choice = True
        if re.search(r"let (?:him|her|them|the child) choose", sentence):
            heir_free_choice = True

    fatal_sacrifice = False
    for sentence in sentences:
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:and\s+(?:his|her|their)\s+[a-z]+\s+)?(?:[a-z]+ly\s+)?(?:die|dies|died)\b", sentence):
            fatal_sacrifice = True
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:chooses?|chose)\s+to\s+die\b", sentence):
            fatal_sacrifice = True
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:is|was|were|are)\s+(?:dead|killed|sacrificed)\b", sentence):
            fatal_sacrifice = True
        if re.search(r"(?:^|\b)(?:the\s+)?(?:" + heir_terms + r")\s+(?:gives?|gave)\s+(?:his|her|their)\s+life\b", sentence):
            fatal_sacrifice = True
        if re.search(r"(?:death of the\s+(?:" + heir_terms + r")|(?:" + heir_terms + r")'?s death)", sentence):
            fatal_sacrifice = True

    checks = {
        "bond_is_established_before_cosmic_exposition": bool(re.search(r"protect|care|hatch|egg|feed|little one|stay with me|bond|mother|raise|found", full[: max(1200, len(full) // 3)])),
        "creature_is_person_or_child_not_only_power_object": bool(re.search(r"heart|afraid|choose|feel|suffer|friend|child|little one|person|not yours|not a weapon|not a tool", full)),
        "caretaker_protects_without_owning_destiny": bool(re.search(r"protect.*choose|let.*choose|not own|forgot to let.*live|not born to carry|choice is yours|you do not own", full)),
        "power_system_distinguishes_control_from_guardianship": bool(re.search(r"power is not|not control|guardian|protect|serve|mercy|shield|balance|restore", full)),
        "inherited_darkness_is_personalized_not_reduced_to_evil": bool(re.search(r"darkness.*(?:suffer|abandoned|afraid|heart|choice|free|once was|not born evil)|not remain in darkness|hunger.*soul", full)),
        "seal_or_solution_requires_free_choice_not_sacrifice": (not sacrifice_pressure) or (anti_sacrifice and heir_free_choice and not fatal_sacrifice),
        "opposing_light_shadow_or_two_worlds_are_integrated": bool(re.search(r"light.*shadow|shadow.*light|both worlds|two worlds|separate.*hunger|work together|balance|neither", full)),
        "violence_is_not_the_only_way_power_is_resolved": bool(re.search(r"mercy|forgive|free|consent|choice|separate|heal|protect|peace|not destroy", ending)),
        "community_or_ecology_benefits_beyond_the_bond_pair": bool(re.search(r"kingdom|people|creatures|world|humans and dragons|every living|future generations|peace", ending)),
        "ending_lets_the_heir_live_a_future_not_only_complete_a_prophecy": bool(re.search(r"future|live|choose|freedom|peace|new chapter|home|write it with your choices|guardian of peace", ending)),
    }
    labels = {
        "bond_is_established_before_cosmic_exposition": "cosmic lore arrives before the audience has bonded to caretaker and creature",
        "creature_is_person_or_child_not_only_power_object": "the creature heir functions as a power object/key rather than a feeling child or person",
        "caretaker_protects_without_owning_destiny": "the caretaker protects by controlling destiny instead of preserving the heir's freedom to choose and live",
        "power_system_distinguishes_control_from_guardianship": "power is framed as domination without a counter-model of guardianship, service, mercy, or balance",
        "inherited_darkness_is_personalized_not_reduced_to_evil": "inherited darkness is treated as pure evil rather than a wounded/hungry/afraid agency with history and possible choice",
        "seal_or_solution_requires_free_choice_not_sacrifice": "the solution depends on sacrificing or using the child rather than consent, free choice, or a non-sacrificial alternative",
        "opposing_light_shadow_or_two_worlds_are_integrated": "light/shadow or two-world conflict is solved by extermination instead of integration, separation of hunger from agency, or balance",
        "violence_is_not_the_only_way_power_is_resolved": "the climax resolves power only through violence and destruction rather than mercy, consent, healing, separation, or peace",
        "community_or_ecology_benefits_beyond_the_bond_pair": "the ending benefits only the central pair while the kingdom, creatures, or ecology gain no durable peace",
        "ending_lets_the_heir_live_a_future_not_only_complete_a_prophecy": "the heir completes the prophecy but receives no future, freedom, ordinary life, or self-authored identity",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A creature-heir fantasy works when the bond precedes lore, the creature remains a feeling child rather than a power object, caretakers protect without owning destiny, guardianship is distinguished from control, darkness is personalized rather than reduced to evil, seals require free choice instead of child sacrifice, opposing powers are integrated, violence is not the only solution, and the ending gives both community peace and the heir a self-authored future.",
    }

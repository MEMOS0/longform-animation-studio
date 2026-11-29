"""Deep-time guardian reciprocity integrity checks.

Derived from Dark Age Datacore's dormant-last-giant fantasy comparison.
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


def evaluate_deep_time_guardian_reciprocity_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    deep_time = bool(re.search(r"\b(?:\d+|hundred|thousand)\s+years?\b|centur(?:y|ies)|ancient|outlived|last of (?:his|her|their) (?:people|kind)|last .*?(?:giant|dragon|guardian|king)", full))
    dormant = bool(re.search(r"asleep|sleep(?:s|ing)?|dormant|stone coffin|preserved|sealed|wake|awaken", full))
    guardian = bool(re.search(r"giant|dragon|guardian|protector|ancient king|last king|beast", full))
    protection = bool(re.search(r"protect|save|help|defend|guard|rescued?|bond|alliance", full))
    if not (deep_time and dormant and guardian and protection):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    coercion_marked = bool(re.search(r"wrong|violation|enslav|curse|suppress|control|collar|chain|forced|against (?:his|her|their) will|must be stopped|free", full))
    coercive_use = bool(re.search(r"tame|enslave|control|use (?:him|her|it|the beast|the giant)|weaponi[sz]e|force", full))

    checks = {
        "dormant_guardian_is_person_with_memory_not_only_weapon": bool(re.search(r"memor(?:y|ies)|remember|grief|his people|her people|their people|name|consciousness|willing", full)),
        "preservation_has_rules_conditions_and_agency": bool(re.search(r"preserv\w+|dragon pearl|stone coffin|formation|until.*willing|wake|awaken|boundary|consciousness|condition|cost", full)),
        "time_displacement_creates_generational_grief": bool(re.search(r"no longer waiting|people.*die|outlived|last (?:of|giant)|300 years|centuries|generation|remember how|my people", full)),
        "guardian_protects_future_generation_not_only_restores_past": bool(re.search(r"this generation|can still be saved|future|children|new generation|still endures|help humanity|protect .*people", full)),
        "cross_species_or_cross_generational_reciprocity_is_explicit": bool(re.search(r"once saved|bond.*endures|in the name of|descendant|entrusted|saved my life|alliance|reciproc|dragon.*human|human.*dragon", full)),
        "coercive_weaponization_is_material_and_morally_marked": (not coercive_use) or coercion_marked,
        "liberation_requires_procedural_material_action": bool(re.search(r"collar|lock|chain|formation|boundary|melt|break|remove|cross|dragon fire|key|ritual", full)),
        "scale_changes_tactics_logistics_and_risk": bool(re.search(r"taller than the walls?|as tall as|wall|gate|bridge|fly|flying|carry|siege|crossbow|sea|land|fortress|formation|artillery", full)),
        "enemy_pressure_has_survival_scarcity_without_excusing_atrocity": bool(re.search(r"no way to survive|survive either|need the fortress|retreat|slaughter civilians|butcher|paid enough|cost", full)),
        "small_large_relational_tableau_grounds_wonder": bool(re.search(r"small|tiny|child|baby|dragon|princess|human|giant|hold on|first time flying|beside|with (?:him|her|them)", full)),
        "guardian_power_has_limits_or_countermeasures": bool(re.search(r"can't|cannot|unless|boundary|formation|collar|suppress|sea|land|target|weakness|cost|need", full)),
        "ending_makes_a_commitment_before_any_sequel_hook": bool(re.search(r"i ask for your help|can still be saved|protect|save|help|leave|return|promise|bond|still endures|choice|not allowed to appear", ending)),
    }
    labels = {
        "dormant_guardian_is_person_with_memory_not_only_weapon": "the dormant guardian is treated as a weapon or spectacle rather than a person with memory, consciousness, grief, and a name",
        "preservation_has_rules_conditions_and_agency": "the centuries-long sleep/preservation lacks rules, cost, agency, or conditions for waking",
        "time_displacement_creates_generational_grief": "time displacement does not emotionally register the lost generation or people the guardian outlived",
        "guardian_protects_future_generation_not_only_restores_past": "the guardian's purpose is nostalgia/past restoration rather than a choice to protect a living future generation",
        "cross_species_or_cross_generational_reciprocity_is_explicit": "the alliance is convenient rather than reciprocal across species, descendants, or generations",
        "coercive_weaponization_is_material_and_morally_marked": "enslavement/control of the guardian or beast is normalized rather than materially shown and morally marked",
        "liberation_requires_procedural_material_action": "liberation happens by declaration rather than a concrete lock/collar/formation/boundary procedure",
        "scale_changes_tactics_logistics_and_risk": "giant scale is visual spectacle but does not alter walls, gates, bridges, transport, siege tactics, or habitat risk",
        "enemy_pressure_has_survival_scarcity_without_excusing_atrocity": "the invading force lacks survival pressure/motivating scarcity, or that pressure is allowed to excuse civilian atrocity",
        "small_large_relational_tableau_grounds_wonder": "the film lacks a relational small/large tableau that makes scale emotionally legible",
        "guardian_power_has_limits_or_countermeasures": "the guardian is limitless; no boundary, countermeasure, environment, dependency, or cost shapes the solution",
        "ending_makes_a_commitment_before_any_sequel_hook": "the ending moves to a sequel hook before the guardian makes a protection/alliance commitment",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A deep-time guardian story works when dormancy has rules and agency, the survivor grieves a lost generation but chooses to protect a living future, cross-species/generational reciprocity is explicit, coercive control has material infrastructure and moral cost, liberation is procedural, scale changes tactics, and wonder is grounded in small/large relationships before any sequel hook.",
    }

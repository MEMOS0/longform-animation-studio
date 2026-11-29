"""Relic-expedition guardian integrity checks.

Derived from KJ Nova Frame's sci-fi-western expedition comparison. Creative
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


def _sequence_text(architecture: Any, indexes: list[int]) -> str:
    if not isinstance(architecture, dict) or not isinstance(architecture.get("sequences"), list):
        return ""
    sequences = architecture["sequences"]
    return _text([sequences[index] for index in indexes if -len(sequences) <= index < len(sequences)])


def _active_destructive_force(text: str) -> bool:
    clauses = [part.strip() for part in re.split(r"[.!?\n]+|\bbut\b|\band then\b|\bthen\b", text) if part.strip()]
    for clause in clauses:
        for action in re.finditer(r"\b(?:destroy\w*|kill\w*)\b|\bdefeat\w*\b", clause):
            prefix = clause[: action.start()]
            if re.search(r"instead of|rather than|refus\w* to|choos\w* not to|not to|avoid\w*|prevent\w*|isn.?t|is not|aren.?t|are not|never", prefix):
                continue
            verb = action.group(0)
            if verb.startswith("defeat") and re.search(r"through communication|by communication|through calming|by calming|through listening|by listening", clause):
                continue
            if re.search(r"threaten\w*|vow\w*|promis\w*|plan\w*|intend\w*|try(?:ing)? to|attempt\w*", prefix):
                continue
            if re.search(r"\b(?:will|would|could|might|may)\b", prefix):
                continue
            remainder = clause[action.end():]
            object_part = re.split(r"\band\b|\bbut\b|\bthen\b|,", remainder, maxsplit=1)[0]
            target_in_object = bool(re.search(r"titan|guardian|machine|ancient power|engine|\bit\b|him|them", object_part))
            passive_target = bool(re.search(r"titan|guardian|machine|ancient power|engine", prefix) and re.search(r"\b(?:is|was|were|are|gets?|got)\b", prefix))
            direct_target_match = bool(re.match(r"\s*(?:the\s+)?(?:titan|guardian|machine|ancient power|engine|it|him|them)\b(?!['’]s)", object_part))
            component_object = bool(re.match(r"\s*(?:the\s+)?(?:titan|guardian|machine|ancient power|engine)(?:['’]s)?\s+(?:control\s+)?(?:collar|circuit|chip|restraint|control device)", object_part))
            direct_fatal = bool(re.search(r"(?:kill\w*|destroy\w*)\s+(?:the\s+)?(?:titan|guardian)\b(?!['’]s|\s+(?:control\s+)?(?:collar|circuit|chip|restraint|control device))|(?:titan|guardian)\s+(?:dies|is dead|was destroyed|falls dead)", clause))
            vital_component_destruction = bool(re.search(r"(?:destroy\w*|rip\w*|burn\w*|crush\w*)[^,.;\n]{0,60}(?:circuit|collar|chip)[^,.;\n]{0,80}vital to (?:the\s+)?(?:titan|guardian)(?:['’]s)?\s+survival|vital to (?:the\s+)?(?:titan|guardian)(?:['’]s)?\s+survival[^,.;\n]{0,80}(?:circuit|collar|chip)[^,.;\n]{0,60}(?:destroy\w*|ripped|burned|crushed)", clause))
            causative_component_death = bool(re.search(r"(?:destroy\w*|rip\w*|burn\w*|crush\w*)[^,.;\n]{0,70}(?:circuit|collar|chip)[^.;\n]{0,90}(?:leav\w*|caus\w*|mak\w*)\s+(?:it\b|(?:the\s+)?(?:ancient\s+)?(?:titan|guardian)\b)(?!['’]s)[^,.;\n]{0,15}(?:dead|dies|lifeless)|(?:it|(?:the\s+)?(?:ancient\s+)?(?:titan|guardian))\s+(?:dead|dies|lifeless)[^.;\n]{0,90}(?:circuit|collar|chip)[^,.;\n]{0,70}(?:destroy\w*|ripped|burned|crushed)", clause))
            fatal_component = direct_fatal or vital_component_destruction or causative_component_death
            liberating_object = bool(re.search(r"(?:titan|guardian|machine|ancient power|engine)['’]s\s+(?:collar|chain|control device|control collar|restraint)", object_part)) or component_object
            if fatal_component:
                return True
            direct_target = direct_target_match and not component_object
            if direct_target or (target_in_object and not liberating_object) or passive_target:
                return True
    return False


def _active_control_seizure(text: str) -> bool:
    control_re = re.compile(r"seize\w* control|takes? control|take control|control of the (?:titan|guardian|machine)|force\w* .*control")
    clauses = [part.strip() for part in re.split(r"[.!?\n]+", text) if part.strip()]
    for clause in clauses:
        restore_match = re.search(r"(?:hand\w*|giv\w*|return\w*|restor\w*)\s+(?:full\s+|complete\s+|back\s+)*control", clause)
        takeover_match = re.search(r"(?:seize\w* control|takes? control|take control)", clause)
        if restore_match and re.search(r"\bback\b", clause) and not (takeover_match and takeover_match.start() < restore_match.start()):
            continue
        for match in control_re.finditer(clause):
            prefix = clause[: match.start()]
            suffix = clause[match.end():]
            if re.search(r"refus\w*|never|not|stop\w*|prevent\w*|undo\w*|undid|break|broke|free\w*|release\w*", prefix[-100:]):
                continue
            if re.search(r"(?:hand\w*|giv\w*|return\w*|restor\w*)\s*$", prefix[-100:]) and re.search(r"\bback\b", suffix[:80]):
                continue
            if re.search(r"undo\w*|stop\w*|prevent\w*|break|broke|free\w*|release\w*", suffix[:120]):
                continue
            return True
    return False


def evaluate_relic_expedition_guardian_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    ancient_system = bool(re.search(r"titan|ancient machine|star engine|skyforge|ancient power|ancient mechanical guardian|buried .*engine", full))
    expedition_object = bool(re.search(r"seal|relic|shard|ruin|glyph|coordinates|forge|map key|access protocol|relic key|ancient key|key to (?:the )?(?:machine|engine|titan|forge)", full)) or (
        bool(re.search(r"\bkey\b", full)) and ancient_system
    )
    coercive_pressure = bool(re.search(r"weaponize|control|harness|raider|bounty|summon", full))
    if not (ancient_system and expedition_object and coercive_pressure):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening_evidence = "\n".join([_sequence_text(architecture, [0]), _text(scenes[:2])]).lower()
    opening = opening_evidence.strip() or _text(premise).lower()
    end = "\n".join([
        _sequence_text(architecture, [-2, -1]),
        _text(scenes[-2:]),
        _text({key: architecture.get(key) for key in ("ending", "ending_payoff", "resolution", "final_image") if isinstance(architecture, dict)}),
    ]).lower()
    if not end.strip():
        end = full[-max(1, len(full) // 4):]
    climax_force = _active_destructive_force(end)
    restraint_text = re.sub(r"(?:stop\w*|cease\w*|abandon\w*|no longer)\s+(?:listening|communication|communicating|calming)[^.\n]*", " ", end)
    climax_control = _active_control_seizure(end)
    climax_restraint = bool(re.search(r"not to control.*calm|calm\w* (?:the|it)|pulse matches|guardian craft|protect|listen|communicat", restraint_text))
    climax_technical = bool(re.search(r"sequence|calibrat|it's working|working", end))
    checks = {
        "opening_starts_inside_active_expedition_not_exposition": bool(re.search(r"signal|tracks|smoke|steady|almost there|route|entrance|pursuit|hold on|move fast", opening)),
        "relic_logic_is_procedural": bool(re.search(r"three seals|map key|coordinates|glyph|access protocol|stabilizer|mine route|sequence|calibrat", full)),
        "crew_competence_is_complementary_and_working_class": bool(re.search(r"pilot|engineer|boss|crew|bounty|help.*cost|keep us steady|aye|craft|salvage|mechanic", full)),
        "antagonist_instrumentalizes_the_system": bool(re.search(r"weaponize|harness.*control|control every|control the|summon.*storm|stole the|stolen|forced awake", full)),
        "ancient_power_has_dual_use_ethics": bool(re.search(r"calm.*or summon|protect or destroy|not to control|calm the|defend|guardian|forced awake", full)),
        "community_stakes_are_logistical_not_abstract": bool(re.search(r"settlement|villagers|evacuate|shelter|town|copper hollow|children|warning|monsoon|homes", full)),
        "climax_prefers_communication_or_calibration_over_conquest": (climax_restraint or climax_technical) and not climax_force and not climax_control,
        "aftermath_preserves_craft_or_guardian_vocation": bool(re.search(r"guardian craft|rebuild|warning beetle|clean record|bounty money|protect|guardian|craft", end)),
        "hybrid_material_worldbuilding_is_specific": bool(re.search(r"skiff|saloon|mine|desert|ridge|goggles|bounty|airship|western|relic|storm warning beetle", full)),
        "ending_leaves_a_serial_horizon_without_undoing_closure": bool(re.search(r"horizon|new page|beyond|monsoon|next|journey|old friends|call me|darkness returns", end)),
    }
    labels = {
        "opening_starts_inside_active_expedition_not_exposition": "the opening explains the world instead of starting inside an active expedition",
        "relic_logic_is_procedural": "the ancient object is a vague MacGuffin rather than a procedural key/seal/coordinate system",
        "crew_competence_is_complementary_and_working_class": "the heroes lack complementary working-adventurer competence",
        "antagonist_instrumentalizes_the_system": "the antagonist is generic evil rather than someone trying to control or weaponize the system",
        "ancient_power_has_dual_use_ethics": "the ancient power lacks dual-use ethics distinguishing protection/calming from forced control",
        "community_stakes_are_logistical_not_abstract": "community stakes remain abstract instead of visible evacuation, shelter, warning, or repair logistics",
        "climax_prefers_communication_or_calibration_over_conquest": "the climax solves the ancient system by force rather than communication, sequence, or calibration",
        "aftermath_preserves_craft_or_guardian_vocation": "the ending discards the crew's craft/vocation instead of converting it into ongoing guardianship",
        "hybrid_material_worldbuilding_is_specific": "the world lacks specific hybrid material culture",
        "ending_leaves_a_serial_horizon_without_undoing_closure": "the ending either closes too flatly or uses a sequel hook that erases the earned closure",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Relic-expedition guardian adventures work when working-class crews discover ancient dual-use systems through procedural relic logic, antagonists try to weaponize control, community stakes become logistical, the climax calms or communicates rather than conquers, and the ending preserves craft while opening a new horizon.",
    }

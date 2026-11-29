"""Sensory-network apocalypse child-interface integrity checks.

Derived from Meem AI Creations' Last Survivor comparison. Transparent
creative warnings, not performance predictions.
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


def _ending_text(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    keys = ("ending_payoff", "ending", "resolution", "final_image", "future_image", "epilogue")
    end = "\n".join(_text(architecture.get(key, "")) for key in keys) + "\n" + _text(scenes[-2:])
    end = (end + "\n" + _sequence_slice(architecture, [-2, -1])).lower()
    return end or full[-max(1, len(full) // 4):]


def _related_within(text: str, left: str, right: str, window: int = 160) -> bool:
    left_re = re.compile(left)
    right_re = re.compile(right)
    return any(right_re.search(text[max(0, match.start() - window): match.end() + window]) for match in left_re.finditer(text))


def _sequence_slice(architecture: Any, indexes: list[int]) -> str:
    if not isinstance(architecture, dict) or not isinstance(architecture.get("sequences"), list):
        return ""
    sequences = architecture["sequences"]
    return _text([sequences[index] for index in indexes if sequences and -len(sequences) <= index < len(sequences)])


def evaluate_networked_apocalypse_child_interface_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    disaster_term = r"infection|apocalypse|outbreak|silent world|civilizational collapse|echoes|creatures|monsters"
    network_term = r"network|neural|signal|communication|frequency|interface|bridge"
    network_apocalypse = _related_within(full, disaster_term, network_term) or bool(
        re.search(disaster_term, full) and re.search(r"neural|signal|frequency|interface|bridge", full)
    )
    child_interface = _related_within(
        full,
        r"child|daughter|girl|boy|orphan",
        r"hear|signal|interface|connect|network|frequency|treatment",
    )
    if not (network_apocalypse and child_interface):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = "\n".join([_text(premise), _sequence_slice(architecture, [0]), _text(scenes[:2])]).lower()
    end = _ending_text(architecture, scenes, full)
    checks = {
        "opening_juxtaposes_mass_collapse_with_intimate_survival_routine": bool(re.search(r"years ago|world went silent|outbreak|infection|collapse|news|warning", opening))
        and bool(re.search(r"breakfast|cooking|home|apartment|dog|pet|routine|hidden shelter", opening)),
        "sensory_rule_is_explicit_and_behavioral": bool(re.search(r"sound travels|keep your voice down|they can hear|silence|quiet|frequency|signal|echo", full)),
        "protagonist_has_causal_competence_or_guilt_not_random_survival": bool(re.search(r"scientist|doctor|researcher|worked on|built|designed|created|approved|experiment|credentials|project", full))
        and bool(re.search(r"guilt|responsible|what you did|never approved|mistake|caused|destroyed", full)),
        "vulnerable_companion_is_a_subject_and_care_anchor": bool(re.search(r"dog|pet|child|daughter|companion", full))
        and bool(re.search(r"protect|care|stay with|save|stretcher|comfort|bond|trust", full)),
        "child_difference_is_capability_not_only_infection": bool(re.search(r"not infected|can hear|hear signals|changed the treatment|unfinished neural interface|unique ability|sensitive", full)),
        "origin_and_progression_are_procedural": bool(re.search(r"research facility|station|project|credentials|recording|log|mother left|emergency signal|evidence|documented", full)),
        "antagonist_instrumentalizes_the_child_or_network": bool(re.search(r"meant to become|use[sd]? her|control the network|heart of the network|join the network|weaponiz|exploit", full)),
        "climax_converts_control_into_liberation_or_communication": bool(re.search(r"set (?:them|everyone) free|free[sd]? everyone|liberat\w+|release[sd]? (?:them|everyone)|refus\w+ control|don't want to control|do not want to control|voluntary communication|consensual communication|communication without control", end)),
        "violence_has_persistent_cost_not_weightless_spectacle": bool(re.search(r"injur|wound|blood|stretcher|scar|dead|died|sacrific|lost|trauma|broken", full)),
        "ending_allows_rebuilding_but_acknowledges_uncertainty": bool(re.search(r"start again|rebuild|where do we go|really over|future|new community|walk\w* together", end)),
        "spectacle_setpieces_are_causally_motivated": bool(re.search(r"because|need to|only chance|way out|if .* then|must reach|station|escape route|rescue plan", full)),
        "repetitive_run_commands_do_not_replace_escalating_information": not bool(re.search(r"(let's go\W*){5,}|run! run! run!", full)),
    }
    labels = {
        "opening_juxtaposes_mass_collapse_with_intimate_survival_routine": "the opening lacks the contrast between civilizational collapse and intimate daily survival",
        "sensory_rule_is_explicit_and_behavioral": "the sensory/network rule is asserted but not behavioral",
        "protagonist_has_causal_competence_or_guilt_not_random_survival": "the protagonist is a random survivor rather than causally competent or guilty",
        "vulnerable_companion_is_a_subject_and_care_anchor": "the child/pet/companion is decorative rather than a subject and care anchor",
        "child_difference_is_capability_not_only_infection": "the child is only endangered/infected rather than distinctly capable",
        "origin_and_progression_are_procedural": "the middle lacks procedural research, credentials, recordings, or station-to-station progression",
        "antagonist_instrumentalizes_the_child_or_network": "the antagonist does not embody instrumentalization of the child/network",
        "climax_converts_control_into_liberation_or_communication": "the climax only destroys the monster instead of transforming control into communication/liberation",
        "violence_has_persistent_cost_not_weightless_spectacle": "violence resets without persistent bodily or relational cost",
        "ending_allows_rebuilding_but_acknowledges_uncertainty": "the ending lacks rebuilding uncertainty rather than a hollow reset",
        "spectacle_setpieces_are_causally_motivated": "spectacle is not causally motivated by escape, rescue, or system progression",
        "repetitive_run_commands_do_not_replace_escalating_information": "repetitive run/go commands substitute for new information and relationship turns",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Sensory-network apocalypse works when spectacle is subordinated to a behavioral sensory rule, the protagonist carries causal competence/guilt, the vulnerable companion is a subject, the child's difference becomes capability, progression is procedural, instrumental control is answered by communication or liberation, and rebuilding keeps visible cost plus uncertainty.",
    }

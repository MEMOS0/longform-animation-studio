"""Creative warnings for compressed visual creature-survival films.

Derived from Zulthra's hit-vs-hit creature-cinema comparison. Contract-specific:
these checks apply only when the project explicitly chooses a visual/wordless or
object-driven creature-survival grammar. They are not performance predictors.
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


def evaluate_wordless_creature_survival_legibility(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    creature = bool(re.search(r"creature|dragon|dinosaur|beast|monster|hatchling|reptile", full))
    survival = bool(re.search(r"surviv|island|jungle|wreck|escape|rescue|sos|shelter|food|fire|map|flare|boat", full))
    visual_contract = bool(re.search(r"wordless|dialogue[- ]free|visual[- ]driven|object[- ]driven|without dialogue|near[- ]wordless|silent cinema|visual survival", full))
    if not (creature and survival and visual_contract):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    final_scene_units = scenes[-max(1, min(2, len(scenes))):] if scenes else []
    resolution_units = []
    for source in (premise, architecture):
        if isinstance(source, dict):
            for key in ("ending", "ending_payoff", "resolution", "final_act", "final_image"):
                if key in source:
                    resolution_units.append(source[key])
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        resolution_units.append(architecture["sequences"][-1])
    ending_units = resolution_units + final_scene_units
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    hook_pattern = r"sequel|to be continued|not yet|mystery remains|what is station \d+ hiding|who runs station \d+|station \d+ (?:mystery|secret)|what is .* hiding|hook"

    def open_hook_match() -> re.Match[str] | None:
        for match in re.finditer(hook_pattern, ending):
            sentence_start = max(ending.rfind(".", 0, match.start()), ending.rfind("!", 0, match.start()), ending.rfind("?", 0, match.start())) + 1
            prefix = ending[sentence_start:match.start()]
            sentence_end = len(ending)
            for mark in (".", "!", "?"):
                pos = ending.find(mark, match.end())
                if pos != -1:
                    sentence_end = min(sentence_end, pos + 1)
            sentence = ending[sentence_start:sentence_end]
            answered = re.search(r"find out|found out|learn(?:t|ed)?|discover|answer|reveal|solve|explain", prefix) and not re.search(r"never|\bnot\b(?!\s+only\b)|no one|nobody|don't|didn't", prefix)
            if not answered:
                return match
        return None

    hook_match = open_hook_match()
    hooks = bool(hook_match)
    closure_pattern = r"\b(?:safe|safely|saved|rescued|free|home|together|protected|bond|trust|released?|escape(?:d)?|sanctuary)\b"

    def affirmative_closure_match() -> re.Match[str] | None:
        for match in re.finditer(closure_pattern, ending):
            prefix = ending[max(0, match.start() - 40):match.start()]
            sentence_start = max(ending.rfind(".", 0, match.start()), ending.rfind("!", 0, match.start()), ending.rfind("?", 0, match.start())) + 1
            sentence_end = len(ending)
            for mark in (".", "!", "?"):
                pos = ending.find(mark, match.end())
                if pos != -1:
                    sentence_end = min(sentence_end, pos + 1)
            sentence = ending[sentence_start:sentence_end]
            route_reference = re.match(r"(?:route|path|way)\b", ending[match.end():].lstrip()) if match.group(0).startswith(("escape", "free", "release")) else None
            observed_perception = re.search(r"(?:can|could)\s+(?:see|watch|witness)\s+(?:\w+\s+){0,5}$", prefix) and not re.search(r"blocked\s*$|blocked\s+(?:the\s+)?escape|escape\s+(?:route|path|way)\s+(?:is\s+)?(?:blocked|closed|cut off|destroyed)|blocked\s+(?:route|path|way)", prefix) and not re.match(r"(?:route|path|way)\b", ending[match.end():].lstrip())
            modal_or_negated = bool(route_reference) or re.search(r"(?:not|never|no longer|without)\s+$", prefix) or (not observed_perception and re.search(r"(?:cannot|can't|couldn't|can|could|may|might|will|would)\s+(?:\w+\s+){0,3}$", prefix))
            if "?" not in sentence and not modal_or_negated:
                return match
        return None

    closure_match = affirmative_closure_match()
    closure = bool(closure_match)

    checks = {
        "opening_uses_object_or_danger_before_exposition": bool(re.search(r"artifact|egg|fossil|track|attack|wreck|map|flare|object|creature sign", full[: max(1200, len(full) // 3)])),
        "spatial_survival_tasks_create_readable_episode_chain": bool(re.search(r"shelter|food|fire|water|map|signal|sos|wreck|escape|rescue|boat|cross|hide", full)),
        "recurring_material_token_marks_relationship_change": bool(re.search(r"cloth|ribbon|bandage|cord|charm|token|flare|journal|map|egg|shell", full) and re.search(r"return|again|later|keeps?|ties?|carries?|wears?", full)),
        "creature_has_reactions_needs_and_subjectivity": bool(re.search(r"afraid|hungry|trust|cries|looks|watches|plays|sleep|injured|protects|chooses|responds|curls|follows", full)),
        "relationship_progresses_through_action_not_exposition": bool(re.search(r"feeds|heals|carries|hides|shares|comforts|defends|returns|saves|protects|touches|tends", full)),
        "institutional_or_predator_pressure_is_procedure_not_noise": bool(re.search(r"soldier|hunter|capture|drone|uniform|station|search|net|cage|tranquilizer|experiment|tracker|law", full)),
        "environment_alters_tactics_and_risk": bool(re.search(r"jungle|island|beach|river|wreck|plane|temple|waterfall|storm|fire|flood|cave|ocean", full) and re.search(r"hide|cross|climb|swim|signal|trap|escape|shelter|ambush|fall", full)),
        "sound_or_action_punctuation_replaces_expository_dialogue": bool(re.search(r"roar|cry|rumble|footstep|flare|explosion|silence|music|heartbeat|onset|percussion|sound cue|nonverbal|gesture", full)),
        "ordinary_care_labor_grounds_wonder": bool(re.search(r"feed|cook|clean|bandage|carry|build|repair|sleep|warm|comfort|pack|water|shelter", full)),
        "ending_answers_protection_arc_before_franchise_hook": bool(closure and (not hooks or (closure_match and hook_match and closure_match.start() < hook_match.start()))),
        "creature_is_not_reduced_to_owned_property": not bool(re.search(r"keeps? (?:it|him|her) as (?:a )?(?:pet|weapon|property)|owns? the creature|belongs to (?:the )?(?:king|hunter|company|station)", ending) and not re.search(r"normalized|as a reward", ending)),
    }
    labels = {
        "opening_uses_object_or_danger_before_exposition": "open through a concrete artifact, track, attack, or hazard before explanation",
        "spatial_survival_tasks_create_readable_episode_chain": "build the middle from spatial survival tasks rather than undifferentiated wandering",
        "recurring_material_token_marks_relationship_change": "use a recurring material token whose handling changes as trust changes",
        "creature_has_reactions_needs_and_subjectivity": "give the creature visible needs, reactions, fear, trust, and choice rather than using it as a prop",
        "relationship_progresses_through_action_not_exposition": "make care/trust progress through feeding, carrying, hiding, healing, defending, or returning rather than speeches",
        "institutional_or_predator_pressure_is_procedure_not_noise": "make capture/research/predator pressure procedural and legible",
        "environment_alters_tactics_and_risk": "let island/jungle/wreck/water/fire alter decisions and tactics",
        "sound_or_action_punctuation_replaces_expository_dialogue": "design sound, gesture, and action punctuation to carry orientation when dialogue is absent",
        "ordinary_care_labor_grounds_wonder": "ground spectacle in feeding, shelter, repair, packing, warmth, sleep, or bandaging",
        "ending_answers_protection_arc_before_franchise_hook": "answer the protection arc before any station/sequel mystery hook",
        "creature_is_not_reduced_to_owned_property": "avoid ending with the creature as pet, weapon, or owned property",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "In a visual creature-survival film, objects and hazards must carry orientation: open with artifact/danger, chain concrete spatial tasks, mark trust through recurring tokens and action, give the creature needs and subjectivity, let environment and institutional procedure shape tactics, use sound/action as punctuation, ground wonder in care labor, and resolve protection before any franchise hook.",
    }

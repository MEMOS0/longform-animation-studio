"""Public-humiliation repair and autonomy integrity checks.

Derived from Fated Queen Drama school-drama evidence. Creative warnings, not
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


def evaluate_public_humiliation_repair_autonomy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    humiliation = bool(re.search(r"humiliat\w*|mock\w*|viral|publicly shamed|laughed at|prank|video of|private letter|shared .*letter", full))
    public_school = bool(re.search(r"school|homecoming|\bprom\b|showcase|teacher|student|college|dance", full))
    romance = bool(re.search(r"crush|boyfriend|girlfriend|love|romance|\bdating\b|\bdates?\s+(?:the|him|her|a|an)|(?:first|real|romantic) date\b|go(?:es)? on a date\b|kiss|bad boy|protector", full))
    if not (humiliation and public_school and romance):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    first_sequences = architecture.get("sequences", [])[:2] if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) else []
    opening = "\n".join([_text(premise), _text(first_sequences), _text(scenes[:2])]).lower()
    ending_parts: list[str] = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_image", "final_act"):
            if key in architecture:
                ending_parts.append(_text(architecture[key]))
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_parts.append(_text(architecture["sequences"][-2:]))
    ending_parts.append(_text(scenes[-2:]))
    ending = "\n".join(ending_parts).lower() or full[-max(1, len(full) // 4):]
    late_story = ending + "\n" + full[max(0, len(full) // 2):]
    def unnegated_match(pattern: str, text: str):
        for match in re.finditer(pattern, text):
            prefix = text[max(0, match.start() - 18):match.start()]
            if not re.search(r"\b(?:no|without|lost|lacks?|never)\s+(?:all\s+|of\s+|her\s+|his\s+|their\s+)*$", prefix):
                return match
        return None

    support_match = unnegated_match(r"won't be the only person|other support|care team|teacher|\bfriends?\b|family|someone else|not the only ones", full)
    distributed_support = bool(support_match)
    isolation_match = re.search(r"no friends|without friends|lost (?:all )?(?:of )?(?:her|his|their) friends|entirely on (?:her|his|their) partner|only source of support", full)
    explicit_isolation = bool(isolation_match)
    independent_match = unnegated_match(r"teacher|family|care team|\bfriends?\b|someone else|other support|not the only ones", full)
    independent_support_after_isolation = bool(independent_match and isolation_match and independent_match.start() > isolation_match.start())

    def positive_late(pattern: str) -> bool:
        for match in re.finditer(pattern, late_story):
            prefix = late_story[max(0, match.start() - 50):match.start()]
            if not re.search(r"abandon\w*|giv\w+ up|never|no longer|rules? out|refus\w*|does not|did not|instead of", prefix):
                return True
        return False

    checks = {
        "opening_humiliation_has_concrete_public_mechanism": bool(re.search(r"homecoming|prom|stage|screen|video|letter|filming|music|dance|microphone|posted|shared", opening)),
        "shame_intersects_with_material_life_stakes": bool(re.search(r"cancer|hospital|medical|college fund|financial aid|tuition|debt|rent|records?|recommendation", full)),
        "rescue_is_not_solved_by_status_or_violence_alone": bool(re.search(r"teacher|verify|verified facts|disciplinary|record|confess|correct the record|evidence|materials", full)),
        "victim_controls_disclosure_and_evidence": bool(re.search(r"decide how much to share|(?:video|letter|evidence|records?|materials?)[\s\S]{0,180}(?:your call|you can decide|it's yours)|(?:your call|you can decide|it's yours)[\s\S]{0,180}(?:video|letter|evidence|records?|materials?)|tell people .*(?:myself|herself)|tells? people .*herself|don't include|ask .* permission", full)),
        "apology_does_not_demand_forgiveness_as_payment": bool(re.search(r"don't get to demand .* forgiveness|refus\w* demanded forgiveness|not owed|earn back trust|apolog\w+ without|no forgiveness required", full)),
        "protector_has_independent_trauma_and_accountability": bool(re.search(r"nightmares|therapy|counsel\w*|someone to talk to|correct .* record|my mistake|temper|leadership camp|trauma", full)),
        "dependency_is_distributed_not_romantic_monopoly": distributed_support and (not explicit_isolation or independent_support_after_isolation),
        "protagonist_ambition_survives_independent_of_romance": positive_late(r"college|financial aid|graduation|career|lab|scholarship|dance|stage|showcase"),
        "public_reversal_replays_original_stage_with_reversed_agency": positive_late(r"prom queen|homecoming|stage|showcase|speak|walked on stage|asked you up|front row|same stage"),
        "intimacy_is_explicit_choice_not_ownership": bool(re.search(r"my choice|wear it if you want|put it away if you don't|both are my choice|not yours|you can want|own choice", ending)),
        "care_uses_boundaries_rather_than_surveillance_or_capture": bool(re.search(r"leave the door unlocked if you want|set a reminder|let you know|you don't have to|take your time|not rushing|ask first", full)),
    }
    labels = {
        "opening_humiliation_has_concrete_public_mechanism": "the opening humiliation is vague gossip rather than a concrete public stage/video/letter mechanism",
        "shame_intersects_with_material_life_stakes": "humiliation remains social only and never intersects with medical, educational, financial, or family stakes",
        "rescue_is_not_solved_by_status_or_violence_alone": "the protector fixes shame through status/violence rather than verified institutional correction",
        "victim_controls_disclosure_and_evidence": "the victim does not control what evidence is shared or how much of the story is disclosed",
        "apology_does_not_demand_forgiveness_as_payment": "confession/apology is treated as purchasing forgiveness rather than truth-telling without demanded absolution",
        "protector_has_independent_trauma_and_accountability": "the feared protector is a fantasy shield without independent trauma, accountability, or help-seeking",
        "dependency_is_distributed_not_romantic_monopoly": "the romance becomes the only support channel instead of one part of a distributed care network",
        "protagonist_ambition_survives_independent_of_romance": "the protagonist's education/craft/ambition disappears once romance begins",
        "public_reversal_replays_original_stage_with_reversed_agency": "the ending does not replay the original public stage with reversed agency",
        "intimacy_is_explicit_choice_not_ownership": "the ending frames intimacy as ownership/rescue rather than explicit choice",
        "care_uses_boundaries_rather_than_surveillance_or_capture": "protective care lacks boundaries, permission, reminders, or the right to refuse",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {"applies": True, "score_0_to_1": round(sum(checks.values()) / len(checks), 3), "warnings": warnings, "checks": checks, "craft_rule": "Public-humiliation school romance works when the opening shame has a concrete public mechanism, shame intersects with material life stakes, repair uses verified institutional correction rather than savior violence, the victim controls disclosure, apology does not purchase forgiveness, the protector has trauma and accountability, support is distributed, ambition survives romance, the original stage is replayed with reversed agency, and intimacy becomes explicit choice under boundaries."}

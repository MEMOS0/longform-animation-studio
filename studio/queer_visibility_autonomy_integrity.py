"""Creative warnings for queer visibility, consent, and public-claiming romances.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def evaluate_queer_visibility_autonomy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    premise_text = _text(premise).lower()
    arch_text = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    full = "\n".join([premise_text, arch_text, scene_text])
    ending_fields = "\n".join(
        _text(architecture.get(key, ""))
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    final_outline_unit = ""
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            final_outline_unit += "\n" + _text(value[-1]).lower()
        elif isinstance(value, dict) and value:
            final_outline_unit += "\n" + _text(list(value.values())[-1]).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    end = final_scene if scenes else (ending_fields + "\n" + final_outline_unit).strip()
    opening_premise = "\n".join(
        _text(premise.get(key, ""))
        for key in ("opening_event", "opening", "hook", "inciting_incident", "first_minute", "first_60_seconds")
    ).lower()
    opening = opening_premise + "\n" + arch_text[: max(1, len(arch_text) * 2 // 5)]
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    queer = bool(re.search(r"\bbl\b|gay|queer|lesbian|sapphic|two men|two women|teammate|quarterback|racing rival|enemy's son|male lead|prince consort", full))
    pressure = bool(re.search(r"hide|hidden|secret|public|claim|coerc\w+|forced|obedience|blackmail|career|draft|sponsors|rival|enemy", full))
    intimacy = bool(re.search(r"kiss|love|romance|partner|boyfriend|intimacy|claim", full))
    if not (queer and pressure and intimacy):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "opening_establishes_hiding_or_institutional_coercion": bool(
            re.search(r"hide|sneak|side door|equipment room|ashamed|total obedience|cut off|oxygen|locked|stewards|blackmail|forced|coerc\w+|career|draft|sponsors", opening)
        ),
        "queer_relationship_has_public_career_or_family_stakes": bool(
            re.search(r"public|draft|sponsors|coach|campus paper|school|career|family|enemy|rival|stewards|media|scandal|legally", full)
        ),
        "claiming_means_visibility_not_possession": bool(
            re.search(r"too cowardly to claim you|deserve to be in the spotlight|go public|real love|doesn't require anyone to hide|standing right in the light|partner|public recognition", full)
        ),
        "coercion_or_forced_choice_is_named_and_resisted": bool(
            re.search(r"there's always a choice|forced|coercion|(?:refuse|resist|reject|challenge|fight)[^\.\n]{0,30}(?:total obedience|obedience|blackmail)|(?:total obedience|obedience|blackmail)[^\.\n]{0,30}(?:refuse|resist|reject|challenge|fight)|make the choice for|rather bleed|no asking|i didn't have a choice|cut off", full)
        ),
        "direct_consent_is_asked_and_refusal_is_possible": bool(
            re.search(r"can i kiss you|do you want to choose|your choice|it's up to you|you can choose|right to say no|permission|(?<!without\s)(?<!no\s)consent", full)
        ),
        "care_in_vulnerability_precedes_romantic_choice": bool(
            re.search(r"at my lowest|painful moments|are you hurt|bear it|standing by me|comforting|protect|care|life support|brought him back", full)
        ),
        "public_exposure_has_procedural_consequences": bool(
            re.search(r"campus paper|public statement|rumors|media|draft|sponsors|stewards|footage|internet|scandal|legally|press", full)
        ),
        "love_is_not_only_revenge_rebound_or_substitution": bool(
            re.search(r"not because ryan failed|didn't choose you because|not a substitute|at my lowest|only person i was thinking|because i want|choose yourself|i chose you", full)
        ),
        "climax_confronts_public_system_or_coercive_controller": bool(
            re.search(r"public statement|campus|school|media|stewards|fia|sponsors|coach|enemy|master|neural|calamity|race|championship", late)
        ),
        "ending_builds_chosen_visibility_family_or_domestic_future": bool(
            re.search(r"light|walk out|permission|partner|family|legally|daddy|our house|move in|championship ring|standing by me|choose whatever", end)
        ),
        "queer_intimacy_includes_everyday_life_not_only_spectacle": bool(
            re.search(r"cake|dinner|painting|plates|our house|summer break|training|family|child|ring|travel|home", full)
        ),
        "career_or_institutional_stakes_survive_after_romance": bool(
            re.search(r"draft|championship|race|career|mission|legally|public|sponsors|program|contract", late)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Queer visibility/autonomy romance risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

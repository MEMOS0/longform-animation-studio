"""Creative warnings for supernatural coercive-consent rule stories.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any, include_keys: bool = True) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if include_keys:
            return "\n".join(str(k) + " " + _text(v, include_keys) for k, v in value.items())
        return "\n".join(_text(v, include_keys) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v, include_keys) for v in value)
    return "" if value is None else str(value)


def evaluate_supernatural_consent_rules_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise, False), _text(architecture, False), _text(scenes, False)]).lower()
    final_scene = _text(scenes[-1], False).lower() if scenes else ""
    final_outline_unit = ""
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            final_outline_unit += "\n" + _text(value[-1], False)
        elif isinstance(value, dict) and value:
            final_outline_unit += "\n" + _text(list(value.values())[-1], False)
    ending_fields = "\n".join(
        _text(architecture.get(key, ""), False)
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    outline_end = ending_fields + "\n" + final_outline_unit.lower()
    expected_units = 0
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, (list, dict)) and value:
            expected_units = max(expected_units, len(value))
    scenes_are_partial_draft = bool(scenes) and expected_units and len(scenes) < expected_units
    end = outline_end if (not scenes or scenes_are_partial_draft) else final_scene

    supernatural = bool(re.search(r"\bdemons?\b|\bspirits?\b|\bmonsters?\b|\bghosts?\b|\bshamans?\b|\bfae\b|\bcreatures?\b|supernatural|\bgods?\b|cursed", full))
    courtship = bool(
        re.search(
            r"\bbrides?\b|\bgrooms?\b|\bweddings?\b|\bmarry\b|\bmarriages?\b|\bprincesses?\b|betroth\w*|\bconsent\b|ask\w*[^.\n]{0,20}(?:her|bride|woman)",
            full,
        )
    )
    coercion = bool(
        re.search(
            r"\bforced\b|arranged|silence counts|can't say no|cannot say no|never[^.\n]{0,30}said no|takes brides|coerc\w*|has to leave|if she says yes",
            full,
        )
    )
    if not (supernatural and courtship and coercion):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "supernatural_rules_are_specific_and_actionable": bool(
            re.search(r"three asks|gets three|can't touch|cannot touch|silence counts|if she says no|if she says yes|say it out loud|has to leave", full)
        ),
        "rules_generate_scenes_not_only_exposition": bool(
            re.search(r"first ask|second ask|third ask|it asked|asked|spears are useless|say the word|silence|wedding", full)
        ),
        "coercive_consent_is_named_as_false_choice": bool(
            re.search(r"look like a choice|it isn't one|hungry thing wearing a wedding|can't say no|never[^.\n]{0,30}said no|silence counts as yes|forced marriage", full)
        ),
        "victim_psychology_explains_why_being_asked_feels_seductive": bool(
            re.search(r"never in my life said no|at least this one asked|no one's ever asked|always sent me|father|ministers|expected|polite|scared", full)
        ),
        "human_coercion_mirrors_the_supernatural_predator": bool(
            re.search(r"arranged|betrothed|western border|father|ministers|marry in|buried two wives|sending west|political marriage|forced", full)
        ),
        "protector_respects_autonomy_instead_of_claiming_the_victim": bool(
            re.search(r"that's yours|your choice|not mine|i'm not asking|say it out loud|where do you want to go|protector[^.\n]{0,30}choice|respect", full)
        ),
        "rescue_creates_capacity_for_self_direction": bool(
            re.search(r"i'm going east|where do you want to go|choose|chose|freedom|her own|self-directed|decides? for herself", full + "\n" + end)
        ),
        "community_or_witnesses_protect_the_choice_afterward": bool(
            re.search(r"i saw it|we saw|witnesses?[^.\n]{0,40}protect|lie for 60 years|tell his majesty|protect\w*[^.\n]{0,30}(?:her|choice)|community[^.\n]{0,30}protect", end + "\n" + full)
        ),
        "ending_preserves_memory_or_continuing_agency": bool(
            re.search(r"seashells|shrine|every single year|came back|going east|some things never change|memory|remember|continues? to choose|ongoing freedom", end)
        ),
        "supernatural_entity_is_not_reduced_to_a_generic_monster": bool(
            re.search(r"thinks it's a groom|wedding that never stopped|rules|ask|manners|lanterns|hungry thing wearing a wedding|ritual", full)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Supernatural consent-rules story risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

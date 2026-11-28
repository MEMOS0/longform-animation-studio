"""Creative warnings for magical-child communal restoration melodrama.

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


def evaluate_magical_child_communal_restoration_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    arch = _text(architecture).lower()
    end = arch[-max(1, len(arch) // 3):] + "\n" + (_text(scenes[-1]).lower() if scenes else "")

    magical_child = bool(re.search(r"magic\w*|witch|fairy|angel|dragon|wolf|sprout|wings|prophecy|curse|supernatural", full)) and bool(
        re.search(r"\b(?:child|girl|boy|daughter|son|kid|cub|toddler|little girl|little boy)\b", full)
    )
    family_placement = bool(re.search(r"adopt\w*|orphan|abandoned|no family|foster|chosen family|new home|daddy|mommy|brother", full))
    powerful_institution = bool(re.search(r"mafia|boss|crime family|billionaire|royal|alpha|empire|syndicate|don\b|hotel|company", full))
    communal_material = bool(re.search(r"curse|forest|tree|water|port|ship|cargo|hotel|fruit|farm|village|family business|supply|ecosystem|magic source", full))
    if not (magical_child and family_placement and powerful_institution and communal_material):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = _text(premise).lower() + "\n" + arch[:max(1, len(arch) // 3)] + "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    checks = {
        "child_first_appears_as_vulnerable_person_not_power_solution": bool(
            re.search(r"alone|snow|abandoned|orphan|no family|lost|cry|hungry|cold|monster|freak|afraid", opening)
        ),
        "family_acceptance_precedes_or_exceeds exploitation": bool(
            re.search(r"i'll be your family|this is your home|adopt|daughter|daddy|mommy|brother|chosen family|protect", full)
        ),
        "magical_difference_is_visible_and_objectionable_to_someone": bool(
            re.search(r"wings|sprout|scales|tail|freak|monster|strange|prophecy|curse|glowing|magic", full)
        ),
        "child_has_agency_and_communicates_with_nonhuman_network": bool(
            re.search(r"bird says|deer says|tree says|squirrel|ducky|talks? to|understands? animals|plants|forest|vines|voices", full)
        ),
        "power_solves_concrete_communal_or_business_infrastructure_problem": bool(
            re.search(r"fruit|hotel|cargo|ship|port|water|forest|farm|supply|family business|curse|fire|greenhouse|ecosystem", full)
        ),
        "power_has_cost_limit_or_protection_protocol": bool(
            re.search(r"danger|risk|don't go near|tell .*first|safe area|backlash|cost|weak|faint|protect|cannot use|limit", full)
        ),
        "powerful_family_learns_care_restraint_not_only_possession": bool(
            re.search(r"thank|sorry|listen|ask|protect|careful|don't be scared|not yours|choice|stay because|keep .*safe", full)
        ),
        "extraction_villainy_targets_magic_source_or_family_infrastructure": bool(
            re.search(r"steal|destroy|capture|cage|take .*magic|magic source|curse|formation|challenge|enemy|burn|poison", full)
        ),
        "ending_restores_ecological_family_continuity": bool(
            re.search(r"forest|tree|flowers|party|family|home|together|come back|wish|fruit|spring|dance|community", end)
        ),
        "child_is_not_reduced_to_pet_mascot_or_weapon": not bool(
            re.search(r"weaponize|use the child as a weapon|pet only|mascot|owned asset|sold the child|auction", full + "\n" + end)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Magical-child communal restoration risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

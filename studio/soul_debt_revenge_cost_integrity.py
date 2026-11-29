"""Creative warnings for soul-debt revenge fantasy.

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


def evaluate_soul_debt_revenge_cost_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    arch = _text(architecture).lower()
    opening = _text(premise.get("opening_event")).lower() + "\n" + arch[: max(1, len(arch) // 3)] + "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch[-max(1, len(arch) // 2):] + "\n" + _text(scenes[-max(1, len(scenes) // 3):]).lower()

    bargain = bool(re.search(r"soul|deal with|bargain|pact|contract|sold his soul|sold her soul|demon|devil|underworld|what lives beneath", full))
    revenge = bool(re.search(r"revenge|avenge|vengeance|hunt\w*|kill\w*|payback|debt", full))
    if not (bargain and revenge):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "personal_wound_precedes_supernatural_bargain": bool(
            re.search(r"family|wife|daughter|son|brother|mother|father|village|home|massacre|murder|killed|attacked|loss", opening)
        ),
        "bargain_terms_price_and_deadline_are_explicit": bool(
            re.search(r"price|cost|soul|deadline|one soul|every year|in exchange|terms|payment|debt|owed|forfeit", full)
        ),
        "protagonist_retains_relational_or_moral_tether": bool(
            re.search(r"child|boy|girl|sister|brother|mentor|mother|father|wife|daughter|son|friend|protect|promise", full)
        ),
        "revenge_power_erodes_body_memory_identity_or_choice": bool(
            re.search(r"memory|forget|forgot|remember|body|scar|mark|burn|corrupt|lose himself|lose herself|no longer human|identity|cannot stop|controlled", full)
        ),
        "violence_has_moral_boundary_not_indiscriminate_payback": bool(
            re.search(r"innocent|spare|refuse|protect|mercy|boundary|only the guilty|cannot kill|won't kill", full)
        ),
        "supernatural_creditor_has agency_and_collection_logic": bool(
            re.search(r"collect\w*|claim\w*|beneath|devil|demon|debt collector|comes for|demands?|bargain|pact|soul", full)
        ),
        "protagonist_makes_final_costly_choice_about_the_debt": bool(
            re.search(r"choose|choice|refuse|break|sacrifice|pay|paying|give up|release|remember|forgive|spare", late)
        ),
        "ending_shows_reckoning_and_relational_or_moral_remainder": bool(
            re.search(r"grave|home|family|remember|memory|free|forgive|apolog\w*|peace|dawn|light|child|survivor|confession|justice", late)
        ),
        "revenge_is_not_consequence_free_power": not bool(
            re.search(r"without cost|no consequences|consequence-free|unlimited power|invincible forever", late)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Soul-debt revenge integrity risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

"""Creative warnings for cross-dressing identity-survival stories.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any, include_keys: bool = False) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if include_keys:
            return "\n".join(str(k) + " " + _text(v, include_keys) for k, v in value.items())
        return "\n".join(_text(v, include_keys) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v, include_keys) for v in value)
    return "" if value is None else str(value)


def evaluate_crossdress_identity_survival_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    ending_fields = "\n".join(
        _text(architecture.get(key, ""))
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    end = final_scene if final_scene else ending_fields

    disguise = bool(re.search(r"cross-?dress|disguis\w*[^.\n]{0,30}(?:boy|girl|man|woman|cinderella)|passing as|pretend\w*[^.\n]{0,30}(?:boy|girl|man|woman)", full))
    gender = bool(re.search(r"\bboys?\b|\bgirls?\b|\bman\b|\bmen\b|\bwoman\b|\bwomen\b|gender|cinderella|princess|prince", full))
    stakes = bool(re.search(r"academy|dorm|roommate|tribe|royal|estate|inherit|reputation|expelled|dead meat|honor|survive|cover", full))
    if not (disguise and gender and stakes):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "opening_states_disguise_necessity_and_concrete_consequences": bool(
            re.search(r"cover\w*[^.\n]{0,30}(?:blown|exposed)|reputations?[^.\n]{0,30}trashed|dead meat|tribe's honor|hungry|estate|title|inherit|expelled", full)
        ),
        "disguise_is_systemic_survival_not_a_prank": bool(
            re.search(r"survive|forced|honor|hungr\w+|less and less game|novel[^.\n]{0,40}(?:death|dead|reputation)|ungrateful|estate|royal family", full)
        ),
        "proximity_creates_intimacy_through_daily_life": bool(
            re.search(r"roommate|dorm|academy|classroom|desk|uniform|carriage|palace|ball|meals?|stew|potatoes|truffle|workshop", full)
        ),
        "exposure_risk_is_procedural_not_only_accidental": bool(
            re.search(r"medical exam|physical exam|proof|evidence|investigat\w+|law|bloodline|royal family|identity|birthmark|records|doctor", full)
        ),
        "secret_keepers_learn_at_different_times_and_choose_protection": bool(
            re.search(r"know\w*[^.\n]{0,30}(?:secret|real identities)|only ones who know|protect you|cover\w*[^.\n]{0,30}(?:for|them)|keep this secret|won't blame", full)
        ),
        "romance_confronts_gendered_assumptions_and_truth": bool(
            re.search(r"love doesn't care about gender|both men|like men|secret i need to tell|truth|real identities|identity|not a woman|never said he was a woman", full)
        ),
        "deception_has_trust_cost_or_repair": bool(
            re.search(r"lying|lied|secret|truth|evidence|confess|believe|trust|apolog|forgive|unfit|step down", full)
        ),
        "side_characters_or_low_status_people_gain_agency": bool(
            re.search(r"side characters|throwaway|cheap|hunter|tribe|peasant|wild girl|main girl|plot|novel|crown|throne|empress", full)
        ),
        "economic_or_institutional_stakes_survive_after_romance": bool(
            re.search(r"tribe|food|meat|truffle|estate|throne|royal bloodline|academy|expelled|parents kick us out|reputation", full + "\n" + end)
        ),
        "climax_uses_evidence_or_public_institutional_consequences": bool(
            re.search(r"evidence|proof|coronation|throne|prison|rebellion|public|exam|expelled|expose", full)
        ),
        "ending_redefines_role_or_identity_beyond_binary_restoration": bool(
            re.search(r"empress|prince consort|love doesn't care about gender|step down|worthy|open|good friends|identity|truth|freedom|home", end)
        ),
        "comedy_does_not_erase_danger_or_consent": bool(
            re.search(r"hungry|dead meat|ungrateful|evidence|prison|expelled|reputation|punishment|danger|afraid|consent|don't want", full)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Cross-dressing identity-survival story risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

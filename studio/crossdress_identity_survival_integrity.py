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
    premise_text = _text(premise).lower()
    arch_text = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    full = "\n".join([premise_text, arch_text, scene_text])
    opening_arch = arch_text[: max(1, len(arch_text) * 2 // 5)]
    late_arch = arch_text[-max(1, len(arch_text) // 3) :]
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and len(value) > 1:
            opening_arch = _text(value[: max(1, len(value) // 2)]).lower()
            late_arch = _text(value[len(value) // 2 :]).lower()
            break
    opening = (
        premise_text
        + "\n"
        + opening_arch
        + "\n"
        + (_text(scenes[: max(1, len(scenes) // 3)]).lower() if scenes else scene_text)
    )
    late = late_arch + "\n" + scene_text[-max(1, len(scene_text) // 3) :]
    ending_fields = "\n".join(
        _text(architecture.get(key, ""))
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    final_outline_unit = ""
    expected_units = 0
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(value[-1]).lower()
        elif isinstance(value, dict) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(list(value.values())[-1]).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    outline_end = ending_fields + "\n" + final_outline_unit
    scenes_are_partial_draft = bool(scenes) and expected_units and len(scenes) < expected_units
    end = outline_end if (not scenes or scenes_are_partial_draft) else final_scene

    disguise = bool(
        re.search(
            r"cross-?dress|disguised as a boy|disguised as a girl|disguised as boys|disguised as girls|disguised as a man|disguised as a woman|disguised as cinderella|posing as a boy|posing as a girl|posing as boys|posing as girls|passing as a boy|passing as a girl|pretending to be a boy|pretending to be a girl|pretending to be boys|male hunter.*cinderella",
            full,
        )
    )
    gender = bool(re.search(r"\bboys?\b|\bgirls?\b|\bman\b|\bmen\b|\bwoman\b|\bwomen\b|gender|cinderella|princess|prince", full))
    stakes = bool(re.search(r"academy|dorm|roommate|tribe|royal|estate|inherit|reputation|expelled|expulsion|dead meat|honor|survive|cover|\barmy\b|\bwar\b|father's place|take her father's place", full))
    if not (disguise and gender and stakes):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "opening_states_disguise_necessity_and_concrete_consequences": bool(
            re.search(r"cover\w*[^.\n]{0,30}(?:blown|exposed)|reputations?[^.\n]{0,30}trashed|dead meat|tribe's honor|hungry|estate|title|inherit|expelled|expulsion|\barmy\b|\bwar\b|father's place", opening)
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
            re.search(r"tribe|food|meat|truffle|estate|throne|royal bloodline|academy|expelled|expulsion|parents kick us out|reputation|army|war", late + "\n" + end)
        ),
        "climax_uses_evidence_or_public_institutional_consequences": bool(
            re.search(r"evidence|proof|coronation|throne|prison|rebellion|public|exam|expelled|expulsion|expose", late + "\n" + end)
        ),
        "ending_redefines_role_or_identity_beyond_binary_restoration": bool(
            re.search(r"empress|prince consort|love doesn't care about gender|step down|worthy|open|good friends|identity|truth|freedom|home", end)
        ),
        "comedy_does_not_erase_danger_or_consent": bool(
            re.search(r"hungry|dead meat|ungrateful|evidence|prison|expelled|expulsion|reputation|punishment|danger|afraid|consent|don't want", full)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Cross-dressing identity-survival story risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

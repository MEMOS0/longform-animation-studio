"""Creative warnings for fake-death funeral reversal stories.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(str(k) + " " + _text(v) for k, v in value.items())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def evaluate_funeral_fake_death_reversal_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    arch = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    opening = (
        _text(premise)
        + "\n"
        + arch[: max(1, len(arch) * 2 // 5)]
        + "\n"
        + scene_text[: max(1, len(scene_text) // 5)]
    ).lower()
    end = arch[-max(1, len(arch) // 3) :] + "\n" + (_text(scenes[-1]).lower() if scenes else "")

    death = bool(re.search(r"\bdeath\b|\bdead\b|\bdied\b|funeral|memorial|coffin|casket|fatal accident", full))
    fake = bool(
        re.search(
            r"fake\w*[^.\n]{0,30}death|stag\w*[^.\n]{0,30}(?:death|accident)|pretend\w*[^.\n]{0,30}(?:dead|death|died)|forged death certificate|hide inside a coffin|not dead|still alive",
            full,
        )
    )
    betrayal = bool(re.search(r"mistress|affair|\bdebt\w*|wife|husband|spouse|widow|inheritance|estate|assets|will\b|fraud", full))
    if not (death and fake and betrayal):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    lethal_unexamined = bool(
        re.search(r"seal\w*[^.\n]{0,40}air holes|block\w*[^.\n]{0,40}air holes|suffocat\w*|kill\w*[^.\n]{0,30}(?:him|her)", full)
    ) and not bool(re.search(r"murder charge|arrest|police|law|court|guilt|innocent|consequence|confess", full))

    opening_scheme = bool(
        re.search(
            r"anonymous letter|stag\w*[^.\n]{0,30}(?:death|accident)|fake\w*[^.\n]{0,30}death|hide inside a coffin|not dead|still alive",
            opening,
        )
    )
    opening_stakes = bool(re.search(r"debt|fraud|mistress|assets|inheritance|family[^.\n]{0,40}scheme|leave\w*[^.\n]{0,30}(?:wife|her)", opening))

    checks = {
        "opening_reveals_fake_death_scheme_and_material_stakes_immediately": opening_scheme and opening_stakes,
        "betrayal_is_material_and_procedural_not_only_romantic": bool(
            re.search(r"debt|forged? death certificate|fixer|fraud|family.*scheme|mistress|hospital|document|money|assets", full)
        ),
        "funeral_or_memorial_is_a contested_public_truth_arena": bool(
            re.search(r"funeral|memorial|coffin|casket|priest|mourners|family and friends|everyone|public", full)
        ),
        "ritual_rules_and_objects_drive_the_plot": bool(
            re.search(r"coffin|air holes|crowbar|final prayers|unanimous consent|funeral director|view the body|death certificate|memorial service", full)
        ),
        "protagonist_uses_counterperformance_not_only_direct_accusation": bool(
            re.search(r"play\w*[^.\n]{0,30}game|i know what you.re planning|counter|pretend|let them|invite|memorial|expose|show everyone|media partners", full)
        ),
        "evidence_chain_includes_independent_records_forensics_or_witnesses": bool(
            re.search(r"evidence|forensic report|medical examiner|strangulation marks|scratch marks|account flows|records|witness|police|fixer|death certificate", full)
        ),
        "public_belief_shifts_in_stages_through_testimony_and_objects": bool(
            re.search(r"everyone|look at it closely|written statement|police|chief|friends and family|public|media|confess in person|judge for itself", full)
        ),
        "antagonist_self_inciminates_under_pressure": bool(
            re.search(r"confess|you said|still arguing|pin the murder|admits?|i loved|i didn't|you poisoned|you killed", full)
        ),
        "legal_material_and_reputational_consequences_are_specific": bool(
            re.search(r"under arrest|sentenced|fraud|forging documents|murder|illegal|bribery|seized|bankrupt|debts?|ruined|reviled", full + end)
        ),
        "protagonist_owns_the_reversal_strategy": bool(
            re.search(r"i need three things|contact all|i want|i'll handle this myself|you only provide intel|my rules|owner|chairwoman|largest shareholder|take down", full)
        ),
        "allied_power_supports_without_replacing_protagonist_choice": bool(
            re.search(r"help\w*[^.\n]{0,40}(?:but|only)|provide intel|you can't interfere|i'll handle|she agreed|give you a chance|prove it|support", full)
        ),
        "ending_restores_autonomy_before_replacement_romance": bool(
            re.search(r"single|choice|chance|prove|work to win|career|company|chairwoman|owner|freedom|independent|her own|sign my own name", end)
        ),
        "funeral_inversion_turns_mourning_ritual_into_evidence_tribunal": bool(
            re.search(r"funeral.*revenge|memorial.*confess|show everyone|expose.*public|today's memorial.*deception|truth will judge|final prayers", full)
        ),
        "lethal_counterperformance_has_acknowledged_moral_or_legal_cost": not lethal_unexamined,
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Fake-death funeral reversal risks weakening: " + ", ".join(missing[:6]))
    if lethal_unexamined:
        warnings.append(
            "If the protagonist uses lethal counterperformance, the story must confront its legal/moral cost rather than treat it as consequence-free spectacle."
        )
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

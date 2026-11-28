"""Creative warnings for care-debt fake-relationship serial melodrama.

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


def evaluate_care_debt_fake_relationship_integrity(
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
    expected_units = 0
    opening_outline = ""
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            expected_units = max(expected_units, len(value))
            opening_outline += "\n" + _text(value[0]).lower()
            final_outline_unit += "\n" + _text(value[-1]).lower()
        elif isinstance(value, dict) and value:
            expected_units = max(expected_units, len(value))
            opening_outline += "\n" + _text(list(value.values())[0]).lower()
            final_outline_unit += "\n" + _text(list(value.values())[-1]).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    outline_end = ending_fields + "\n" + final_outline_unit
    partial_draft = bool(scenes and expected_units and len(scenes) < expected_units)
    end = (outline_end + "\n" + final_scene).strip() if (not scenes or partial_draft) else final_scene
    opening = "\n".join(
        _text(source.get(key, ""))
        for source in (premise, architecture)
        for key in ("opening_event", "opening", "hook", "inciting_incident", "first_minute", "first_60_seconds")
    ).lower() + "\n" + opening_outline
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    relationship_transaction = bool(re.search(
        r"fake (?:fiancé|fiancée|fiance|fiancee|girlfriend|boyfriend|wife|husband|relationship|engagement|marriage|dating)|contract (?:engagement|marriage|relationship|dating)|engagement of convenience|marriage of convenience|pretend\w* (?:to be )?(?:a )?(?:couple|fiancé|fiancée|fiance|fiancee|girlfriend|boyfriend|wife|husband)|fake[- ]dating",
        full,
    ))
    dependent = r"(?:\bmother\b|\bfather\b|\bparent\b|\bparents\b|\bchild\b|\bson\b|\bdaughter\b|\bfamily\b|\bdependent\b|\bgrandmother\b|\bgrandfather\b)"
    care_need = r"(?:surgery|hospital|medical|medicine|medication|treatment|operation|healthcare (?:bills?|costs?|expenses?|debt)|hospital bills?|medical bills?|care debt|dependent care)"
    care_stakes = bool(re.search(dependent + r"[^\n]{0,60}" + care_need + "|" + care_need + r"[^\n]{0,60}" + dependent, full))
    institutional_pressure = bool(re.search(
        r"company|board|bylaws?|investor|inheritance|executive|ceo|gala|succession|public image|press|school|custody|visa|residency|family council|shareholder",
        full,
    ))
    if not (relationship_transaction and care_stakes and institutional_pressure):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    public_exposure = bool(re.search(r"gala|public(?:ly)?|crowd|press|party|stage|microphone|announcement|before guests|in front of", full))
    shame_reframe = bool(re.search(r"contract|hospital bills?|medical bills?|paid|buy|bought|purchase|for money|transaction", full))
    rule_object = r"rule|manual|contract|ring|pillow wall|one bed|hospital bill|agreement"
    transformation = r"break|rewrite|write|never planned|no longer|transform|callback|fall for|choose|chosen|real"
    serial_marker = bool(re.search(r"complete series|compilation|episodes?|season", full))
    checks = {
        "opening_establishes_invisible_competence_before_romantic_desirability": bool(
            re.search(r"years|assistant|worked|works|labor|schedule\w*|coffee|manage\w*|built|competent|invisible|overwork|weekend|contribution", opening)
        ),
        "care_debt_is_concrete_urgent_and_dependent": bool(
            re.search(r"deadline|cannot wait|can't wait|urgent|due|cost|how much|bills?|debt|surgery|operation|treatment", full)
            and re.search(dependent, full)
        ),
        "institution_requires_or_weaponizes_the_relationship": bool(
            re.search(r"bylaws?|board|must (?:bring|be married|be engaged)|inheritance|succession|ceo|vote|custody|visa|public image|company requirement|family council", full)
        ),
        "relationship_terms_rules_exit_and_consent_are_explicit": bool(
            sum(bool(re.search(pattern, full)) for pattern in (r"rule|manual|terms?|forbids?|no kissing|no touching|boundar", r"\b\d+ days\b|expires?|end date|walk away|right to leave|can leave|exit", r"consent|choice|willingly|signing willingly|both partners sign")) >= 2
        ),
        "power_asymmetry_and_coercive_pressure_are_acknowledged": bool(
            re.search(r"pays? (?:for )?(?:the )?(?:hospital|medical|surgery|bills?)|covers? (?:all )?(?:medical|hospital)|buy|bought|purchase|power imbalance|control|pressure|coerc\w+|no real choice", full)
        ),
        "protagonist_keeps_boundaries_and_agency_inside_performance": bool(
            re.search(r"consent|choice|choose|refus\w+|boundar|private|separate room|no touching|own terms|not property|right to leave|can leave", full)
        ),
        "episodic_rules_escalate_or_change_meaning": bool(
            re.search(rule_object, full) and re.search(r"rule (?:one|two|three|four|1|2|3|4)|section|breaks? the rule|rewrite|reinterpret|no longer|never planned|first time|starts? feeling real", full)
        ),
        "public_exposure_reinterprets_care_as_purchase_or_shame": public_exposure and shame_reframe,
        "antagonist_exploits_institutional_access_not_only_jealousy": bool(
            re.search(r"blackmail|sabotage|leak\w*|publicly exposes?|weaponiz\w+|succession|hostile vote|threaten\w+|steal\w*|forge\w*|frame\w*|manipulat\w+|\babuses?\b (?:the )?(?:board|bylaws?|press|company)|\buses?\b (?:the )?(?:board|bylaws?|press|company|contract)", full)
        ),
        "reversal_requires_documents_records_witnesses_or_procedure": bool(
            re.search(r"documents?|records?|video|phone|witness|security|police|evidence|accounts?|investigation|testimony|proof|verify", late)
        ),
        "ending_transforms_rule_objects_into_chosen_meaning": bool(
            re.search(rule_object, end) and re.search(transformation, end)
        ),
        "ending_preserves_care_autonomy_and_noncoercive_choice": bool(
            re.search(r"care|mother|family|choice|choose|chosen|own terms|support|home|future|real", end)
            and not re.search(r"forced reconciliation|no choice but to return|as property|owned by", end)
        ),
    }
    if serial_marker:
        checks["serial_compilation_is_structurally_explicit"] = bool(
            re.search(r"compilation|complete series|episodes?|season|part \d+|episode \d+", full)
            and (expected_units > 1 or re.search(r"episode \d+|part \d+|sequel hook|continuation", full))
        )
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Care-debt fake-relationship integrity risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

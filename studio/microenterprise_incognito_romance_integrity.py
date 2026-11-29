"""Microenterprise incognito-romance integrity checks.

Derived from SPF Drama's street-food hidden-CEO breakout. Transparent
creative warnings, not performance predictions.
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


def _sequence_text(architecture: Any, indexes: list[int]) -> str:
    if not isinstance(architecture, dict) or not isinstance(architecture.get("sequences"), list):
        return ""
    sequences = architecture["sequences"]
    return _text([sequences[index] for index in indexes if -len(sequences) <= index < len(sequences)])


def evaluate_microenterprise_incognito_romance_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    incognito_power = bool(re.search(r"ceo|billionaire|heir|owner|rich man|powerful", full)) and bool(
        re.search(r"pretend|disguis|incognito|assistant|secretly|hidden identity|pos\w+ as", full)
    )
    microenterprise = bool(re.search(r"street food|food stall|noodles|dumplings|small business|start\w* a business|market stall|vendor|(?:food|coffee|repair|craft|produce|flower|bakery|tailor(?:ing)?|dress|seamstress) shop", full))
    family_or_class_exclusion = bool(re.search(r"sister|parents|family|humiliat|embarrass|thrown out|escorted out|luxury|boutique|poor|unemployed", full))
    if not (incognito_power and microenterprise and family_or_class_exclusion):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = "\n".join([_text(premise), _sequence_text(architecture, [0, 1]), _text(scenes[:2])]).lower()
    end = "\n".join([
        _sequence_text(architecture, [-2, -1]),
        _text(scenes[-2:]),
        _text({key: architecture.get(key) for key in ("ending", "ending_payoff", "resolution", "final_image") if isinstance(architecture, dict)}),
    ]).lower() or full[-max(1, len(full) // 4):]
    enterprise_closure = bool(re.search(r"close[sd]? the stall|shutter\w* (?:the )?(?:stall|business)|abandon\w* (?:the )?(?:stall|business)|gave up (?:the )?(?:stall|business)", end))
    enterprise_upgrade = bool(re.search(r"reopen\w*|restaurant|expand\w*|new location|franchise|owned by|she owns|he owns|they own", end))
    enterprise_continues = bool(re.search(r"turn\w* .* into|sold|stubborn|career|built|our first|continue|expand|reopen|preserve|still run|ownership|noodles|keep\w*[^.\n]{0,30}(?:stall|business|shop)", end))
    checks = {
        "opening_exclusion_is_material_labor_not_generic_rudeness": bool(re.search(r"clean|housekeeper|scrub|stain|serve|servant|staying home|not allowed|work", opening)),
        "family_favoritism_is_tied_to_economic_rescue_or_marriage_market": bool(re.search(r"company.*struggling|investor|marry|wife|husband|party|choose|heir|rich|billionaire|connection", opening)),
        "public_blame_inversion_exposes_family_epistemology": bool(re.search(r"pushed me|wasn't blaming|accident|tray|glasses|embarrassing|can't even stand beside|not what happened|blam", full)),
        "incognito_ally_pays_cost_before_any_reward": bool(re.search(r"take the blame|lost your job|fired|dismissed|unemployed|risk|sacrific|defend", full)),
        "enterprise_starts_from_constrained_capital_and_competence": bool(re.search(r"\$\d+|savings|sale|camping stove|ingredients|cook|recipe|love making|skill", full)),
        "market_feedback_is_procedural_not_instant_success": bool(re.search(r"zero bowls|sold exactly zero|afraid to try|sample|customer hesitat|nobody (?:buys|bought)|customers? (?:ignore|walk)|sales|made \$|profit|counting cash|sold out|feedback", full)),
        "relationship_is_built_through_joint_labor_not_luxury_dates": bool(re.search(r"cook together|chop|onions|leeks|ingredients|sold|serving|work together|our future|counting cash|joint labor|shared labor", full)),
        "hidden_wealth_motivation_is_epistemic_not_random_deception": bool(re.search(r"interested in what i owned|who i was|love me when|had nothing|didn't know i was rich|whether.*love|love.*money|test whether", full)),
        "luxury_confrontation_exposes_hypocritical_status_sorting": bool(re.search(r"boutique|luxury|what money|not here to purchase|actual customers|thrown out|escorted|disturbing|costs more", full)),
        "identity_reveal_creates_informed_consent_conflict": bool(
            re.search(r"pretend(?:ing|ed)?[\s\S]{0,90}(?:impossible|whole time|why|trust|lied|deceiv)|(?:impossible|whole time|why|trust|lied|deceiv)[\s\S]{0,90}pretend", full)
            or re.search(r"need to tell you|didn't tell|you lied|can't trust|deception", full)
        ),
        "protagonist_rejects_wealth_contingent_family_love": bool(
            re.search(r"just because.*rich man|love me when i was just me|treated.*whole life|escorted out|not.*standing next", full)
            or (re.search(r"wanted", full) and re.search(r"love (?:me|her|him|them)", full) and re.search(r"just me", full))
        ),
        "ending_preserves_enterprise_or_competence_inside_romance": enterprise_continues and (not enterprise_closure or enterprise_upgrade),
    }
    labels = {
        "opening_exclusion_is_material_labor_not_generic_rudeness": "family exclusion is generic cruelty rather than material service labor/status exclusion",
        "family_favoritism_is_tied_to_economic_rescue_or_marriage_market": "family favoritism lacks economic rescue or marriage-market stakes",
        "public_blame_inversion_exposes_family_epistemology": "public humiliation does not expose how the family chooses whose account to believe",
        "incognito_ally_pays_cost_before_any_reward": "the hidden-power ally does not pay a cost before wealth/reward becomes visible",
        "enterprise_starts_from_constrained_capital_and_competence": "the microbusiness lacks constrained capital and protagonist competence",
        "market_feedback_is_procedural_not_instant_success": "the business succeeds instantly instead of learning from customers, samples, sales, or failure",
        "relationship_is_built_through_joint_labor_not_luxury_dates": "romance develops through luxury display rather than joint labor",
        "hidden_wealth_motivation_is_epistemic_not_random_deception": "hidden wealth is random deception rather than an epistemic attempt to know love without money",
        "luxury_confrontation_exposes_hypocritical_status_sorting": "the luxury confrontation does not expose hypocritical status sorting",
        "identity_reveal_creates_informed_consent_conflict": "the reveal skips the informed-consent conflict created by deception",
        "protagonist_rejects_wealth_contingent_family_love": "the protagonist does not reject love that appears only after wealth/status is visible",
        "ending_preserves_enterprise_or_competence_inside_romance": "the ending erases the enterprise/competence that made the romance credible",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Microenterprise incognito romance works when exclusion is material, the hidden-power ally pays cost before reward, the couple builds value through constrained capital and procedural market feedback, wealth concealment is an epistemic love problem, the reveal creates informed-consent conflict, and the ending preserves enterprise rather than replacing competence with luxury.",
    }

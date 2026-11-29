"""Systemic venture/progression integrity checks.

Derived from Legendary Story House vertical system-drama hit/medium/low evidence.
Creative warnings only; they do not predict performance.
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


def _opening_evidence(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_opening_evidence(v) for k, v in value.items() if "question" not in str(k).lower())
    if isinstance(value, list):
        return "\n".join(_opening_evidence(v) for v in value)
    return "" if value is None else str(value)


def evaluate_systemic_venture_progression_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    system = bool(
        re.search(
            r"\b(?:billionaire|dream girl|youth reboot|life reversal|reboot|buffet|cultivation|venture|upgrade)\s+system\b|\bsystem\s+(?:activated|host|linked|reward|rule|detected)\b|cashback received|system multiplies",
            full,
        )
        or any(
            re.search(r"activat|host|linked|reward|mission|cashback|multiplies|unlock|cheat", full[max(0, match.start() - 80): match.end() + 80])
            for match in re.finditer(r"\bsystem\b", full)
        )
    )
    venture = bool(re.search(r"billionaire|millionaire|empire|company|startup|business|venture|investor|wealth|rich|cashback|luxury|bugatti|asset", full))
    progression = bool(re.search(r"upgrade|level|unlock|reward|mission|system|progression|reboot|skill", full))
    if not (system and venture and progression):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening_units = scenes[: max(1, min(3, len(scenes)))] if scenes else []
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        opening_units.extend(architecture["sequences"][:2])
    premise_opening = ""
    if isinstance(premise, dict):
        premise_opening = "\n".join(
            _opening_evidence(premise[key])
            for key in ("opening_event", "opening", "first_10_seconds", "first_60_seconds", "first_5_minutes")
            if key in premise
        )
    opening = ("\n".join(part for part in [_text(opening_units), premise_opening] if part) or full[: max(1, len(full) // 4)]).lower()
    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    objectification = bool(re.search(r"spend .*(?:money|dollar).*beautiful women|dream girl system|win her heart|affection score|take your pick of .*women|women .*reward", full))
    objectification_problematic = bool(re.search(r"objectif|transactional|cannot buy|can't buy|coerci|consent|wrong|problematic|not love|personhood", full))

    checks = {
        "opening_establishes_exclusion_before_system_reward": bool(re.search(r"dumped|broke|betray|divorce|poor|debt|humiliat|mock|excluded|fired|rejected|killed", opening)),
        "system_rule_is_explicit_and_constrained": bool(re.search(r"mission|reward|rule|cost|risk|time left|limited|condition|only|choice|consequence", full)),
        "first_reward_is_visible_concrete_and_fast": bool(re.search(r"bugatti|motorcycle|car|apartment|cash|balance|skill|fitness|youth|physical condition|delivery|unlocked", opening)),
        "progression_escalates_assets_capabilities_or_institutions": bool(re.search(r"company|hotel|restaurant|startup|investor|academy|research team|coach|employees|shares|business|empire|training|certification", full)),
        "protagonist_makes_venture_choices_not_only_consumption": bool(re.search(r"invest|hire|bonus|employees|management|company|negotiat|decline|offer|control|ownership|build|project|research|mentor|coach", full)),
        "competence_or_care_complements_power": bool(re.search(r"professional recognition|own ability|skill|research|translation|training|protect|care|help|save|teach|mentor|employees|family|children", full)),
        "system_power_has_social_cost_or_accountability": bool(re.search(r"jealous|envy|accus|extort|fraud|scam|police|debt|risk|time left|backlash|public|rival|enemy|responsib", full)),
        "gendered_transaction_is_not_unexamined_romance_reward": (not objectification) or objectification_problematic,
        "resolution_answers_self_worth_beyond_money": bool(re.search(r"live for yourself|own ability|employees|family|children|self[- ]worth|not.*money|happy the way|choose|independent|stable|permanent", ending)),
        "system_arc_reaches_closure_or_meaningful_choice": bool(re.search(r"dormant|permanent|milestone complete|reward saved|choose|decline|turn.*down|no longer need|stable|complete|independent", ending)),
    }
    labels = {
        "opening_establishes_exclusion_before_system_reward": "the system starts before a concrete exclusion, humiliation, debt, betrayal, or social misreading gives the reward meaning",
        "system_rule_is_explicit_and_constrained": "the system is a vague benevolent cheat rather than a rule-bound engine with missions, costs, risks, choices, or consequences",
        "first_reward_is_visible_concrete_and_fast": "the first reward is abstract or delayed instead of a visible object, asset, skill, or body/capability change the audience can read immediately",
        "progression_escalates_assets_capabilities_or_institutions": "progression remains one reward instead of escalating through assets, capabilities, institutions, training, or social position",
        "protagonist_makes_venture_choices_not_only_consumption": "the protagonist merely receives/spends wealth rather than making ownership, hiring, investment, negotiation, or management choices",
        "competence_or_care_complements_power": "power is only money/spectacle rather than complemented by competence, care, protection, professional ability, or responsibility",
        "system_power_has_social_cost_or_accountability": "the system produces no social backlash, rival response, fraud/extortion risk, debt, deadline, or accountability",
        "gendered_transaction_is_not_unexamined_romance_reward": "women/affection are treated as purchasable reward multipliers without the story naming transactional coercion or separating genuine consent from system incentives",
        "resolution_answers_self_worth_beyond_money": "the ending proves wealth but not self-worth, mutual affection, family repair, professional agency, or responsibility beyond money",
        "system_arc_reaches_closure_or_meaningful_choice": "the system simply keeps dispensing rewards instead of reaching dormancy, permanent stakes, a saved reward, refusal, or meaningful final choice",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Systemic venture progression works when exclusion gives the first concrete reward meaning, the system has explicit constrained rules, escalation turns into ownership/capability/institutional choices, competence or care complements power, social consequences answer success, gendered transaction is not unexamined romance reward, and resolution closes the system arc through self-worth or meaningful choice rather than endless consumption.",
    }

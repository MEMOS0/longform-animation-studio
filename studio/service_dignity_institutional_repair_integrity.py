"""Service-dignity institutional-repair integrity checks.

Derived from Nightfall Drama's payment-humiliation hit/medium/low evidence.
Creative warnings, not performance predictions.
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


def _ending_text(architecture: Any, scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[str] = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_image", "final_act"):
            if key in architecture:
                parts.append(_text(architecture[key]))
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            parts.append(_text(architecture["sequences"][-2:]))
    parts.append(_text(scenes[-2:]))
    return "\n".join(parts).lower() or full[-max(1, len(full) // 4):]


def evaluate_service_dignity_institutional_repair_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    raw_full = "\n".join([_text(premise), _text(architecture), _text(scenes)])
    full = raw_full.lower()
    service_worker = bool(re.search(r"\b(?:waitress(?:es)?|servers?|dishwashers?|cashiers?|maids?|cleaners?|workers?|clerks?|nurses?|staff)\b", full))
    hidden_power = bool(re.search(r"\b(?:billionaire|millionaire|ceo|owner|boss|rich|wealthy)\b", full)) and bool(re.search(r"\bpretend\w*\b|hidden identity|\bsecretly\b|dead card|card bounced|\bincognito\b|doesn.?t know|without the money", full))
    payment_dignity = bool(re.search(r"\b(?:cards?|checks?|bills?|tips?|wages?|paychecks?|payments?|money|debts?|rent|rice|credit)\b", full)) and bool(re.search(r"\b(?:laugh\w*|humiliat\w*|embarrass\w*|shame\w*|mock\w*|filmed|video|camera|public)\b", full))
    if not (service_worker and hidden_power and payment_dignity):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    first_sequences = architecture.get("sequences", [])[:2] if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) else []
    opening = "\n".join([_text(premise), _text(first_sequences), _text(scenes[:2])]).lower()
    worker_names: list[str] = []
    name_patterns = [
        r"\b([A-Z][a-z]+)\s+as\s+(?:the\s+)?(?:waitress|server|cashier|maid|cleaner|worker|clerk|nurse)\b",
        r"\b([A-Z][a-z]+)\s+is\s+(?:a|the)\s+(?:waitress|server|cashier|maid|cleaner|worker|clerk|nurse)\b",
        r"\b([A-Z][a-z]+),\s+(?:a|the)\s+(?:waitress|server|cashier|maid|cleaner|worker|clerk|nurse)\b",
    ]
    for pattern in name_patterns:
        worker_names.extend(match.group(1).lower() for match in re.finditer(pattern, raw_full))
    worker_subjects = "waitress|server|worker|cashier|maid|cleaner|she|her|woman"
    if worker_names:
        worker_subjects += "|" + "|".join(re.escape(name) for name in sorted(set(worker_names)))
    worker_cost_re = rf"\b(?:{worker_subjects})\b\s+(?:paid|pays|paying|covered|covers)\s+(?:the |his |her )?(?:check|bill)"
    proposal_targets = "her|him"
    if worker_names:
        proposal_targets += "|" + "|".join(re.escape(name) for name in sorted(set(worker_names)))
    reward_re = rf"\breward(?:ed|s)?\b|promot\w*|rais\w+ (?:her|his)|offers? (?:her|him) (?:a )?(?:job|promotion)|makes? (?:her|him) (?:partner|manager)|gives? (?:her|him) (?:the )?(?:restaurant|job|shop)|proposes? (?:to (?:{proposal_targets})\b(?!\s+(?:that|if|how)\b)|marriage)|marriage proposal|accepts? (?:his|her) proposal|marri\w+"
    payment_match = re.search(worker_cost_re, full)
    other_cost_before_reward = bool(re.search(r"own money|medicine money|fired|lost (?:her |his )?job|rent money|savings|risk\w* (?:her |his )?job", full))
    scene_texts = [_text(scene).lower() for scene in scenes]
    payment_before_reward = False
    scene_payment: tuple[int, re.Match[str]] | None = None
    scene_reward: tuple[int, re.Match[str]] | None = None
    for index, scene_text in enumerate(scene_texts):
        pay = re.search(worker_cost_re, scene_text)
        reward = re.search(reward_re, scene_text)
        if pay and scene_payment is None:
            scene_payment = (index, pay)
        if reward and scene_reward is None:
            scene_reward = (index, reward)
    if scene_payment:
        payment_before_reward = True
        if scene_reward:
            pay_index, pay_match = scene_payment
            reward_index, reward_scene_match = scene_reward
            payment_before_reward = reward_index > pay_index or (reward_index == pay_index and reward_scene_match.start() > pay_match.start())
    elif payment_match:
        reward_match = re.search(reward_re, full)
        payment_before_reward = not (reward_match and reward_match.start() < payment_match.start())
    ending = _ending_text(architecture, scenes, full)
    checks = {
        "opening_humiliation_is_object_specific_and_public": bool(re.search(r"card|check|bill|billfold|register|receipt|payment|lobster|grocer", opening)) and bool(re.search(r"laugh|camera|video|filmed|public|embarrass|humiliat|mock", opening)),
        "kindness_costs_the_worker_before_any_reward": other_cost_before_reward or payment_before_reward,
        "covert_testing_is_ethically_contested_not_romanticized": bool(re.search(r"test|keeping score|deciding for me|you ask me|without telling me|manipulat|not a test|i'm scared of you deciding", full)),
        "worker_competence_is_procedural_not decorative": bool(re.search(r"notebook|stub|payroll|ledger|records?|receipts?|bank|numbers on paper|shift|tables|work|labor|schedule", full)),
        "institutional_exploitation_has_a_named_mechanism": bool(re.search(r"house share|tips? .*never reached|unpaid wages?|wage theft|payroll|skim\w*|fifteen percent|took .*tips|stolen wages", full)),
        "proof_uses_records_witnesses_or_traceable_procedure": bool(re.search(r"bank records?|receipts?|stub|ledger|paper trail|subpoena|fair labor|witness|records?|timecode|archive logs?|invoice|payroll", full)),
        "powerful_person_pays_cost_or_performs_labor_before_romantic_reward": bool(re.search(r"dishwasher|washes? dishes|work\w* beside|morning shift|pay\w* .*back|out of (?:his|her) pocket|takes? responsibility|apolog", full)),
        "restoration_returns_stolen_labor_value_independent_of_romance": bool(re.search(r"tips? .*back|wages? .*back|with interest|job back|always yours|repaid|restitution|back pay|workers? .*paid", full)),
        "consent_boundary_is_explicit_after_hidden_identity": bool(re.search(r"you ask me|ask me first|don.?t decide for me|without telling me|informed|not a test|you say no|choice|consent", full)),
        "public_reframing_preserves_worker_name_and_agency": bool(re.search(r"use her name|has a name|laugh at me|leave her out|not a gold digger|worker.?s? side|tell .* herself|her name is", full)),
        "ending_replays_the_payment_object_with_reversed_agency": bool(re.search(r"it went through|card works|machine|check|bill|paid|receipt|debt.*paid|nobody gets laughed at", ending)),
        "romance_is_not_payment_for_service_or_revenge": bool(re.search(r"not a test|you say no|choice|freely|because i love|not because|still coming|earned it", ending)),
    }
    labels = {
        "opening_humiliation_is_object_specific_and_public": "the opening shame is generic rather than tied to a concrete payment object in public view",
        "kindness_costs_the_worker_before_any_reward": "the worker's kindness is costless or immediately rewarded rather than risking money, medicine, employment, or survival",
        "covert_testing_is_ethically_contested_not_romanticized": "covert testing is romanticized instead of challenged as scorekeeping, manipulation, or decision-making without consent",
        "worker_competence_is_procedural_not decorative": "the worker is virtuous but not procedurally competent with labor, records, schedules, payroll, or evidence",
        "institutional_exploitation_has_a_named_mechanism": "the story lacks a concrete wage/tip/credit exploitation mechanism beyond a rude manager",
        "proof_uses_records_witnesses_or_traceable_procedure": "exposure depends on wealth or accusation rather than traceable records, witnesses, payroll, ledgers, or procedure",
        "powerful_person_pays_cost_or_performs_labor_before_romantic_reward": "the powerful person does not pay a cost or perform labor before receiving intimacy/trust",
        "restoration_returns_stolen_labor_value_independent_of_romance": "the ending offers romance while leaving wages, tips, jobs, or worker restitution unresolved",
        "consent_boundary_is_explicit_after_hidden_identity": "hidden identity/testing is not followed by an explicit ask-first or no-unilateral-decisions boundary",
        "public_reframing_preserves_worker_name_and_agency": "public reframing uses the worker as a symbol instead of preserving name, voice, and agency",
        "ending_replays_the_payment_object_with_reversed_agency": "the ending does not replay the original payment object with reversed agency or changed house rules",
        "romance_is_not_payment_for_service_or_revenge": "romance reads as payment for service/revenge rather than a freely chosen continuation after boundaries",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Service-dignity payment drama works when public humiliation centers on a concrete payment object, kindness costs the worker before reward, covert testing is ethically contested, worker competence and institutional wage exploitation are procedural, proof uses records, the powerful person pays cost or labors before intimacy, restitution is independent of romance, consent boundaries are explicit, public reframing preserves worker agency, and the ending replays the payment object with reversed agency.",
    }

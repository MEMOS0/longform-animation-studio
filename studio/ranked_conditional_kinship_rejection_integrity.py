"""Ranked conditional-kinship rejection integrity checks.

Derived from Sudo Film Drama's S-rank/F-rank comparison. Creative warnings,
not performance predictions.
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
        sequences = architecture.get("sequences")
        if isinstance(sequences, list) and sequences:
            parts.append(_text(sequences[-2:]))
    parts.append(_text(scenes[-2:]))
    return "\n".join(parts).lower() or full[-max(1, len(full) // 4):]


def evaluate_ranked_conditional_kinship_rejection_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    ranked_power = bool(re.search(r"\b[fdcbas]{1,3}[- ]?rank\b|s[- ]?class|f[- ]?class|esper|awaken\w*|ability bureau|power test|combat power|god legacy|legacy awakening", full))
    kinship = bool(re.search(r"father|mother|son|daughter|family|grandfather|uncle|brother|parent", full))
    conditional_devaluation = bool(re.search(r"powerless|no powers?|useless|dud|abandon\w*|treat\w* .*like dirt|rot in the attic|ashamed|shaman|ordinary kid|love.*only.*(?:rank|power|class)|only.*love.*(?:rank|power|class)|powers? .*love", full))
    if not (ranked_power and kinship and conditional_devaluation):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending = _ending_text(architecture, scenes, full)
    opening = "\n".join([_text(premise), _text(scenes[:2])]).lower()
    refusal_text = ending or full
    boundary_refusal = bool(re.search(r"never forgive|done carrying|never share|cut ties|throw (?:him|her|them|the father) out|lost that right|reject\w* (?:his |her |their |an |the )?(?:reconciliation|apology|claim)|reject\w* (?:his |her |their )?father.?s? offer|reject\w* .*offer to (?:come|return|move)|refus\w* to share|refus\w* (?:his |her )?(?:apology|reconciliation|forgiveness)|not coming home|refus\w* to let .*return|never let .*return", refusal_text))
    reunion_scan = re.sub(r"never forgiv\w*|refus\w* to forgiv\w*|will not forgiv\w*|won.?t forgiv\w*|refus\w* to (?:let|invite) (?:(?!\b(?:but|however)\b).){0,100}?(?:return home|move back in)", " ", ending)
    reunion_reversal = bool(re.search(r"welcom\w* (?:him|her|them|father|dad) home|forgiv\w* (?:his |her |the )?father|reconcil\w* with (?:his |her )?father|brings? (?:his |her )?father home|lets? (?:him|her|the father|dad|his father|her father|their father) (?:move back in|return home)|(?:father|dad|him|her|them)\s+(?:move|moves|moved) back in|(?:father|dad|him|her|them)\s+returns home|invites? (?:his |her |their |the )?(?:father|dad|him|her|them) to (?:move back in|return home)", reunion_scan))
    checks = {
        "rank_system_is_institutional_and_testable": bool(re.search(r"testing center|ability bureau|awakening ceremony|crystal|registration|retest|score|combat power|public test|test records|legacy awakening", full)),
        "devaluation_is_tied_to_conditional_family_love": bool(re.search(r"do i need powers? .*love|all you care about is powers?|powerless .*never measure|ashamed .*seen with you|never wanted you born|treat\w* .*like dirt|love.*power", full)),
        "caregiver_sacrifice_is_material_not_generic_devotion": bool(re.search(r"pay\w* (?:the )?(?:bills|mortgage)|worked herself sick|worked .*bone|hid(?:e|den)? .*name|10 years|ten years|savings|medicine|pass|cleaned .*pipes|begged .*for you", full)),
        "abandonment_carries_irreversible_cost": bool(re.search(r"left (?:his |her |their )?(?:mother|mom|wife|him|her|them)? ?to die|mother.*dead|mom.*dead|funeral|hospital|passed away|dying|irreversible|too late", full)),
        "false_or_favored_claimant_is_procedurally_exposed": bool(re.search(r"fraud|misconduct|imposter|cheat|testify|records?|retest|crystal.*accurate|screen|public test|verified", full)),
        "power_reveal_does_not_retroactively_create_love": bool(re.search(r"never forgive|not falling|too late|now i.?m your son|where was (?:my|his|her) father|love me when|power.*not.*love|doesn.?t change", full)),
        "late_kinship_claim_is_exposed_as_instrumental": bool(re.search(r"steward|assistant|start over|share in my power|share .*success|use .*son|get back on top|resources|estates|flesh and blood", full)),
        "protagonist_refuses_reconciliation_or_access": boundary_refusal and not reunion_reversal,
        "betrayer_consequences_are_institutional_and_measurable": bool(re.search(r"revoked|frozen|prison|tribunal|treason|barred|struck from|assets|bankrupt|privileges|registration|abuse of power", full)),
        "caregiver_lineage_or_labor_is_restored_in_identity": bool(re.search(r"mother.*name|ven family|honor this name|everything mom gave|grandfather|uncle|family is in your hands|father.*sacrifice|medical coverage|sky city", ending or full)),
        "ending_turns_power_toward_communal_defense_not_only_revenge": bool(re.search(r"defense of|protect humanity|legion|settlement|swarm|monsters|command|safe zones|residents|emperor.*dead|protect", ending)),
    }
    labels = {
        "rank_system_is_institutional_and_testable": "rank power is asserted rather than institutionally tested, registered, scored, retested, or verified",
        "devaluation_is_tied_to_conditional_family_love": "family rejection is generic cruelty rather than love explicitly conditioned on power, rank, talent, or utility",
        "caregiver_sacrifice_is_material_not_generic_devotion": "the caregiver's sacrifice lacks concrete labor, money, medicine, time, hidden identity, or risk",
        "abandonment_carries_irreversible_cost": "the abandonment remains socially embarrassing rather than irreversibly costly",
        "false_or_favored_claimant_is_procedurally_exposed": "the favored/false claimant is defeated by assertion rather than test records, testimony, retesting, fraud exposure, or public verification",
        "power_reveal_does_not_retroactively_create_love": "the story treats the power reveal as proof that love existed all along instead of exposing conditional access",
        "late_kinship_claim_is_exposed_as_instrumental": "the betrayer's late return is sincere by declaration rather than exposed as a bid for resources, office, status, or access",
        "protagonist_refuses_reconciliation_or_access": "the protagonist accepts the betrayer too easily instead of enforcing a durable boundary",
        "betrayer_consequences_are_institutional_and_measurable": "consequences remain emotional rather than revoked privileges, frozen assets, tribunal, prison, registration loss, or measurable restitution",
        "caregiver_lineage_or_labor_is_restored_in_identity": "the ending does not restore the sacrificed caregiver's labor, name, lineage, medical security, or material contribution inside the protagonist's identity",
        "ending_turns_power_toward_communal_defense_not_only_revenge": "the ending uses new power only for revenge instead of defense, protection, command responsibility, or communal obligation",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Ranked conditional-kinship rejection works when love is explicitly conditioned on rank or utility, caregiver sacrifice is material, abandonment has irreversible cost, tests and records expose false claims, late kinship is revealed as instrumental access-seeking, consequences are institutional, the protagonist refuses retroactive love, and the ending converts power into caregiver-honoring communal responsibility.",
    }

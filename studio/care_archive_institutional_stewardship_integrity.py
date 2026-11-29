"""Care-archive institutional-stewardship integrity checks.

Derived from Ember Rising Stories' foster-home/foundation fraud evidence.
Creative warnings only, not performance predictions.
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


def _ending(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[Any] = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act", "final_image"):
            if key in architecture:
                parts.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            parts.extend(architecture["sequences"][-2:])
    parts.extend(scenes[-max(1, min(3, len(scenes))):])
    return (_text(parts) or full[-max(1, len(full) // 3):]).lower()


def evaluate_care_archive_institutional_stewardship_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    care_home = bool(re.search(r"foster|children.?s home|care home|orphan|group home|guardian|adopt|kinship|county care", full))
    institution = bool(re.search(r"foundation|charity|nonprofit|grant|fund|trust|board|auditor|director|county", full))
    archive = bool(re.search(r"wall|ledger|records?|files?|receipts?|names?|sizes?|archives?|signature|paper trail|photograph", full))
    fraud = bool(re.search(r"fraud|steal|stolen|embezzl|fake|paper children|phantom|scandal|false report|accus", full))
    if not (care_home and institution and archive and fraud):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "opening_care_act_is_material_public_and_costly": bool(re.search(r"shoes?|foot|food|medicine|blanket|coat|hot|cold|fired|lost .*job|tips?|wages?|rent|bill", full)),
        "care_archive_records_names_and concrete_needs": bool(re.search(r"names? and (?:sizes?|needs?)|sizes?|wall|ledger|file|medical record|school record|traced|every child", full)),
        "funding_claim_contradicts_visible_material_neglect": bool(re.search(r"\$[\d,]+|grant|funding|current|paid in full|books say|supposed to receive|meant for|church bin|no shoes|no medicine|overdue", full)),
        "investigator_concealment_has_consent_cost": bool(re.search(r"follow|disguis|pretend|hidden identity|lied|no more tests|ask me|front door|consent|without telling", full)),
        "fraud_exploits_real_histories_or_ghost_beneficiaries": bool(re.search(r"paper children|ghost|phantom|names? of real|copied|weed lot|doesn.?t exist|fake addresses?|grown|no longer live", full)),
        "proof_converges_across_places_records_and_witnesses": bool(re.search(r"addresses?|bank|phone|receipt|ledger|photograph|witness|testimony|records?|signature|site|visit", full)),
        "community_members_testify_as_living_counterproof": bool(re.search(r"i am not made of paper|grown|community|former residents?|witnesses?|testif|stand up|come forward|lived there", full)),
        "accused_refuses_personal bailout_or_absorption": bool(re.search(r"pay the house|not me|don.?t take favors|own feet|independent|refus|no charity|salary|in writing", full)),
        "restoration_is_institutional_not_only_romantic": bool(re.search(r"director|audit|visits?|policy|salary|office|restitution|reforms?|in writing|foundation owes|accountability", ending)),
        "care_practice_becomes_recurring_safeguard": bool(re.search(r"every (?:year|august|month|quarter)|in person|visit|audit|inspection|check on|count|names?|sizes?", ending)),
        "original_care_object_is_replayed_with_reversed_agency": bool(re.search(r"shoes?|foot|wall|ledger|breakfast|door|pancakes|counted|right pair|front door", ending)),
        "ending_restores_ordinary_home_and_chosen_staying": bool(re.search(r"home|children|family|breakfast|pancakes|stay|kept|kitchen|beds|school", ending)),
    }
    labels = {
        "opening_care_act_is_material_public_and_costly": "the opening care act should be concrete, public, and materially costly rather than abstract kindness",
        "care_archive_records_names_and concrete_needs": "the care system needs an archive of names, sizes, needs, records, or histories rather than sentimental memory alone",
        "funding_claim_contradicts_visible_material_neglect": "fraud should begin as a contradiction between exact funding claims and visible material neglect",
        "investigator_concealment_has_consent_cost": "undercover investigation or following must carry consent/deception cost and explicit future boundaries",
        "fraud_exploits_real_histories_or_ghost_beneficiaries": "the fraud should exploit real names/histories or ghost beneficiaries rather than remain generic embezzlement",
        "proof_converges_across_places_records_and_witnesses": "proof should converge through physical sites, ledgers, bank/phone records, photographs, and witnesses",
        "community_members_testify_as_living_counterproof": "the archive should become living community testimony, not just documents",
        "accused_refuses_personal bailout_or_absorption": "the accused should refuse rescue that converts institutional repair into personal dependency",
        "restoration_is_institutional_not_only_romantic": "the ending needs institutional restitution, accountability, role change, or policy rather than romance alone",
        "care_practice_becomes_recurring_safeguard": "care must become recurring audit/visitation/counting practice, not a one-time victory",
        "original_care_object_is_replayed_with_reversed_agency": "the original object or act should return with reversed agency and transformed power relations",
        "ending_restores_ordinary_home_and_chosen_staying": "the ending should restore ordinary home, children, routines, and chosen staying rather than only punishment",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Care-archive stewardship drama works when a costly public care act reveals an exact funding/neglect contradiction, a concrete archive of names and needs becomes the fraud surface, ghost beneficiaries exploit real histories, proof converges across places/records/witnesses, the community embodies the archive, concealment carries consent cost, the accused refuses dependency, and the ending converts vindication into recurring in-person institutional care plus ordinary home life.",
    }

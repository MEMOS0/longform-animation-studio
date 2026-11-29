"""Hidden-company institutional reversal integrity checks.

Distinct from generic hidden-identity melodrama: this validator applies when
hidden corporate status intersects with workplace procedure, audit/evidence,
employee dignity, conflict of interest, or institutional abuse. Creative warning
heuristics only, not performance predictions.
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
    return ""


def _near(text: str, anchor: str, nearby: str, radius: int = 180) -> bool:
    for match in re.finditer(anchor, text):
        window = text[max(0, match.start() - radius): match.end() + radius]
        if re.search(nearby, window):
            return True
    return False


def evaluate_hidden_company_institutional_reversal_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    hidden_corporate_power = bool(
        re.search(
            r"hidden (?:owner|ceo|chairman|founder|investor)|secret(?:ly)? (?:the )?(?:owner|ceo|chairman|founder|investor)|"
            r"controlling shares|majority shareholder|owns? the (?:company|restaurant|hotel|hospital)",
            full,
        )
    )
    workplace_institution = bool(
        re.search(r"company|workplace|employee|staff|interview|vendor|contractor|payroll|audit|board|shareholder|restaurant|hotel", full)
    )
    institutional_stakes = bool(
        re.search(
            r"conflict of interest|duplicate invoices?|vendor fraud|false contractors?|retaliation|blacklist|fired unjustly|"
            r"abuse of process|independent review|employee dignity|procedural fairness|whistleblow|misconduct",
            full,
        )
    )
    if not (hidden_corporate_power and workplace_institution and institutional_stakes):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    end_source = "\n".join([
        _text(architecture.get("ending")) if isinstance(architecture, dict) else "",
        _text(architecture.get("resolution")) if isinstance(architecture, dict) else "",
        _text(architecture.get("sequences", [])[-1]) if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture.get("sequences") else "",
        _text(scenes[-2:]),
    ]).strip().lower() or full[-max(1200, len(full) // 3):]

    checks = {
        "competence_or_principle_proven_before_status": bool(
            re.search(r"judge my work|competence|work first|merit|corrects? (?:the )?(?:valuation|invoice|process)|repairs?|solves?|proves? (?:himself|herself|themselves)", full)
        ),
        "status_independent_ally_or_process_defender": bool(
            re.search(r"before (?:learning|knowing|the reveal|ownership is revealed)|without knowing .{0,60}(?:owner|ceo|chairman)|defends? (?:the )?process|independent review|procedural integrity", full)
            or _near(full, r"ally|defender|manager|diana|mentor", r"not because .{0,80}(?:owner|ceo|chairman)|before .{0,80}(?:reveal|ownership)|independent", 160)
        ),
        "misconduct_is_institutional_not_only_personal": bool(
            re.search(r"conflict of interest|duplicate invoices?|vendor fraud|false contractors?|blacklist|retaliation|abuse of process|rigged hiring|payroll theft|unsafe labor", full)
        ),
        "reveal_does_not_erase_prior_misconduct": bool(
            re.search(r"reveal .{0,80}not .{0,80}(?:erase|excuse|undo)|no automatic forgiveness|misconduct remains|still answer|accountable even after|revelation does not erase", full)
            or _near(full, r"reveal|ownership|controlling shares", r"not erased|still investigate|still accountable|no automatic forgiveness|does not excuse", 200)
        ),
        "independent_review_or_audit_drives_truth": bool(
            re.search(r"independent review|independent audit|third[- ]party audit|forensic audit|evidence packet|document trail|vendor records|invoice chain|payroll review|camera footage", full)
        ),
        "consequences_use_evidence_systems_not_revenge": bool(
            re.search(r"termination hearing|board referral|regulator|legal consequences|restitution|repay|corrected invoice|process consequences|evidence .{0,60}(?:firing|removal|termination)", full)
        ),
        "romance_or_trust_repaired_after_consent_violation": bool(
            re.search(r"no favors|no special treatment|trust must be rebuilt|informed consent|boundary|apolog|truth before romance|date only after|repair .*deception", full)
            or not re.search(r"romance|love|date|marriage|relationship", full)
        ),
        "power_final_use_protects_employee_dignity_and_fair_process": bool(
            re.search(r"fair process|employee dignity|worker protections?|transparent hiring|independent review|appeal process|whistleblower protections?|restored job|back pay|no retaliation|procedural fairness", end_source)
        ),
    }
    labels = {
        "competence_or_principle_proven_before_status": "hidden-company inversion lacks proof that the hidden powerholder or protagonist is valued for competence/principle before corporate status",
        "status_independent_ally_or_process_defender": "no ally or defender protects procedure independently of knowing the hidden status",
        "misconduct_is_institutional_not_only_personal": "central wrongdoing is not framed as institutional/procedural abuse rather than merely personal rudeness",
        "reveal_does_not_erase_prior_misconduct": "the ownership reveal appears to erase or excuse prior misconduct instead of preserving accountability",
        "independent_review_or_audit_drives_truth": "truth does not emerge through independent review, audit, records, or comparable evidence systems",
        "consequences_use_evidence_systems_not_revenge": "consequences are not evidence-driven procedural outcomes and risk reading as personal revenge",
        "romance_or_trust_repaired_after_consent_violation": "romance/trust is not explicitly postponed or repaired where hidden status created deception, leverage, or consent distortion",
        "power_final_use_protects_employee_dignity_and_fair_process": "ending does not use revealed power to institutionalize employee dignity, fair process, or protection from retaliation",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
    }

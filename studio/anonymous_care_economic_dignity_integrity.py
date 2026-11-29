"""Anonymous-care economic-dignity integrity checks.

Derived from Prime Movie Studio's hospital Angel Tree and candle-shop evidence.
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


def evaluate_anonymous_care_economic_dignity_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    care_domain = bool(re.search(r"anonymous|unsigned|no card|gift|charity|shelter|soup line|angel tree|care table|meal|robe|candle|pie|hospital|kindness", full))
    economic_precarity = bool(re.search(r"rent|debt|loan|bank|wage|salary|price|customer|shop|job|badge|shift|bill|invoice|receipt|labor|worker|ownership", full))
    if not (care_domain and economic_precarity):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = "\n".join([
        _text(premise),
        _text(architecture.get("sequences", [])[:2]) if isinstance(architecture, dict) else "",
        _text(scenes[:2]),
    ]).lower()
    ending = _ending_text(architecture, scenes, full)
    romance_present = bool(re.search(r"romance|love|dinner|proposal|kiss|marry|relationship", full))

    checks = {
        "protagonist_has_concrete_labor_and_material_deadline": bool(re.search(r"cook|waitress|server|nurse|maker|shop owner|kitchen|night shift|candle|pie|labor", full)) and bool(re.search(r"deadline|due|rent|loan|debt|by noon|before christmas|evict|suspension|badge", full)),
        "anonymous_care_is_inherited_through_object_or_procedure": bool(re.search(r"no card|no name|unsigned|anonymous|pink robe|cornbread|candle tin|red bow|extra plate|recipe|hand.?knit|green ink|night cook", full)),
        "kindness_costs_the_giver_before_reward": bool(re.search(r"rent money|own money|savings|sold .*machine|lost .*job|suspended|debt|price|risk|cost|sacrific", full)),
        "kindness_creates_procedural_institutional_conflict": bool(re.search(r"fraud|invoice|receipt|edited (?:camera )?tape|missing gifts?|misattribut|credit|public relations|photo credit|exclusive rights?|underpricing|canceled order|wage theft|suspension", full)),
        "rescue_preserves_economic_agency_not_dependency": bool(re.search(r"customers? not (?:a )?collection|fair price|corrected price|salary|salaried|job|badge|shift|ownership|retains? control|not a favor|penny .*didn.?t (?:pour|earn)|buy what .*makes|market proof", full)),
        "proof_uses_records_objects_or_witness_procedure": bool(re.search(r"receipts?|invoices?|camera footage|witness|handwriting|green ink|bank|loan number|price comparison|gift count|bed count|audit|records?|exact (?:size|number|price)", full)),
        "concealment_or_hidden_identity_is_ethically_contested": bool(re.search(r"last one to know|tell .* truth|don.?t lie|without telling|ask first|not a test|secret|hidden identity|conceal\w*|trust", full)),
        "romance_waits_for_truth_or_epistemic_repair": (not romance_present) or bool(re.search(r"after the report|unfounded|truth before|once .*knows|when .*truth|believe|apolog|read every line|i want it from you", full)),
        "scaling_care_keeps_accountability_without_donor_narcissism": bool(re.search(r"monthly receipts?|audit|salary|salaried|not a favor|customers?|ownership|no plaque|not a donation|accountability|transparent", full)),
        "ending_expands_the_care_system_beyond_the_couple": bool(re.search(r"every hospital|table|shelter beds?|extra plate|customers?|community|workers?|families|tonight|job|ownership|house.*kept|care system", ending)),
        "care_object_returns_transformed_in_the_ending": bool(re.search(r"robe|peppermint|candle|pie|scarf|machine|green ink|gift|plate|badge|tin|bow", ending)),
    }
    labels = {
        "protagonist_has_concrete_labor_and_material_deadline": "the protagonist lacks a concrete labor role or material deadline, so kindness has no economic pressure",
        "anonymous_care_is_inherited_through_object_or_procedure": "anonymous care is asserted rather than inherited through a recurring object, procedure, or hidden kindness lineage",
        "kindness_costs_the_giver_before_reward": "kindness is costless or immediately rewarded instead of risking rent, savings, work, debt, ownership, or survival",
        "kindness_creates_procedural_institutional_conflict": "kindness does not create a procedural conflict such as fraud, misattribution, underpricing, evidence manipulation, or ownership pressure",
        "rescue_preserves_economic_agency_not_dependency": "rescue reads as miracle charity rather than fair customers, corrected pricing, salary, restored work, or retained ownership",
        "proof_uses_records_objects_or_witness_procedure": "resolution depends on assertion instead of receipts, records, witnesses, exact objects, prices, or institutional procedure",
        "concealment_or_hidden_identity_is_ethically_contested": "concealment/hidden identity is not ethically contested through truth, consent, or the cost of being last to know",
        "romance_waits_for_truth_or_epistemic_repair": "romance begins before the false accusation, concealment, or epistemic injury is repaired",
        "scaling_care_keeps_accountability_without_donor_narcissism": "scaling care lacks accountability or turns the receiver into a plaque/donor-credit object",
        "ending_expands_the_care_system_beyond_the_couple": "the ending couples the leads without expanding the care table, institution, customer base, or community capacity",
        "care_object_returns_transformed_in_the_ending": "the ending does not return the care object or procedure in transformed form",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Anonymous-care economic melodrama works when care is inherited through concrete objects/procedures, kindness costs the giver, institutions exploit or misread that kindness, rescue preserves economic agency rather than dependency, proof is procedural, concealment is ethically contested, romance waits for truth, scaling keeps accountability without donor narcissism, and the ending expands the care system beyond the couple.",
    }

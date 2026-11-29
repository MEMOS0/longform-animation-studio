"""Undervalued-craft leverage and restoration integrity checks.

Derived from compressed Story Vault craft/inheritance evidence. Creative warnings
only, not performance predictions.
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


def evaluate_undervalued_craft_leverage_restoration_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    craft = bool(re.search(r"sew|seam|gown|dress|couture|tailor|carpent|wood|toolbox|hammer|clamp|craft|artisan|workbench|hardware|letters?|lettering", full))
    undervalued = bool(re.search(r"trash|junk|thrift|rusty|poor|mock|laugh|humiliat|staff entrance|back way|disappointment|worthless|inferior|class|racis|black", full))
    leverage = bool(re.search(r"deed|land|lease|patent|license|contract|signature|label|shop|company|shares?|foundation|ownership|copyright|trademark|estate|inherit", full))
    if not (craft and undervalued and leverage):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "craft_labor_is_visible_before_reveal": bool(re.search(r"every stitch|sew|seam|hammer|measure twice|workbench|made it|tailor|clamp|handmade|craft|label", full)),
        "humiliation_targets_class_or_gatekeeping_not_only_villainy": bool(re.search(r"thrift|junk|trash|rusty|poor|staff entrance|back way|laugh|mock|class|church rummage|disappointment|real couture", full)),
        "craft_lineage_or_work_identity_independent_of_power": bool(re.search(r"grandmother|grandpa|mother|father|lineage|apprentice|work|business|shop|carpenter|designer|independent|my living", full)),
        "hidden_leverage_is_material_and_title-bearing": bool(re.search(r"deed|lease|patent|license|contract|shares?|land|ownership|signature|label|trademark|copyright|22 acres|70%", full)),
        "proof_uses_microfeatures_or_documents_not_claims": bool(re.search(r"petals?|stitches?|signature|false bottom|recorded|warranty deed|letters?|witness|video|capacity|contracts?|email|journal|safe|copies", full)),
        "coercion_or_undervaluation_is_named": bool(re.search(r"bribe|money|threaten|bury you in lawyers|steal|contest|undue influence|go back|let him go|sentimental value|misrepresent", full)),
        "powerholder_must_stand_up_or_face_consequence": bool(re.search(r"stand up|apolog|fired|finished|withdraw|consequence|staff entrance|out loud|walked into|confront", full)),
        "resolution_conditions_power_to_protect_workers_or_institution": bool(re.search(r"no layoffs|no sale|workers|employees?|staff|contract|license|condition|board|seat|salary|in writing|policy|everyone", ending)),
        "repair_includes_craft_transmission_or_public_recognition": bool(re.search(r"class|teach|window|label|carry|national|public|recogniz|contract|signature|shop|work|applause|learn", ending)),
        "ending_restores_foundation_rather_than_only_revenge": bool(re.search(r"foundation|store|shop|workers|employees?|community|family|home|wedding|contract|license|stays|fixed|repair", ending)),
    }
    labels = {
        "craft_labor_is_visible_before_reveal": "craft labor should be visible as process/object quality before the hidden leverage reveal",
        "humiliation_targets_class_or_gatekeeping_not_only_villainy": "humiliation should target class, race, service, craft, or institutional gatekeeping rather than be generic cruelty",
        "craft_lineage_or_work_identity_independent_of_power": "the protagonist needs a craft lineage or independent work identity not granted by the powerful antagonist",
        "hidden_leverage_is_material_and_title-bearing": "the reversal should rest on material title-bearing leverage such as deed, lease, license, contract, patent, or authorship",
        "proof_uses_microfeatures_or_documents_not_claims": "proof should use microfeatures, signatures, documents, recordings, witnesses, or concealed objects rather than assertion",
        "coercion_or_undervaluation_is_named": "bribery, theft, legal threats, or strategic undervaluation must be named as coercion rather than clever negotiation",
        "powerholder_must_stand_up_or_face_consequence": "complicit powerholders must stand up, apologize, or face concrete consequence",
        "resolution_conditions_power_to_protect_workers_or_institution": "the ending should condition leverage to protect workers, staff, institution, or community rather than merely punish the villain",
        "repair_includes_craft_transmission_or_public_recognition": "repair should include craft transmission, public recognition, fair contract, or durable work status",
        "ending_restores_foundation_rather_than_only_revenge": "the ending should restore the foundation/shop/community/family rather than end at humiliation reversed",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Undervalued-craft reversal works when labor is visible before the reveal, humiliation targets class/gatekeeping, the protagonist has independent craft lineage, hidden leverage is material and title-bearing, proof uses microfeatures/documents/witnesses, coercion is named, complicit powerholders stand up or pay, and the ending conditions power to protect workers/institutions while transmitting craft rather than merely reversing humiliation.",
    }

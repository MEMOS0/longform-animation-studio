"""Vampire visibility, oath, and coexistence integrity checks.

Derived from the Bibi AI Drama vampire-format comparison. Transparent creative
warnings, not performance predictions.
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


def _ending_text(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[str] = []

    def walk(value: Any, key: str = "") -> None:
        if re.search(r"ending|finale|final|resolution|epilogue|closing", key.lower()):
            parts.append(_text(value))
        if isinstance(value, dict):
            for child_key, child in value.items():
                walk(child, str(child_key))

    walk(architecture)
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        parts.append(_text(architecture["sequences"][-1]))
    parts.append(_text(scenes[-2:]))
    joined = "\n".join(parts).lower()
    return joined or full[-max(1, len(full) // 4):]


def evaluate_vampire_visibility_oath_coexistence_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    vampire = bool(re.search(r"\bvampires?\b|blood oath|bloodline|fang|coven", full))
    visibility_or_oath = bool(
        re.search(r"visibility|visible|invisible|see(?:ing|n)? (?:them|us|vampires?)|only .* can see|glamou?r|public exposure|registry|coexistence|blood oath", full)
    )
    if not (vampire and visibility_or_oath):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = "\n".join([
        _text(premise),
        _text(architecture.get("sequences", [])[:2]) if isinstance(architecture, dict) else "",
        _text(scenes[:2]),
    ]).lower()
    end = _ending_text(architecture, scenes, full)

    checks = {
        "opening_uses_perception_anomaly_before_lore_dump": bool(
            re.search(r"only .* can see|can't see|cannot see|invisible|visible|no witnesses|police find nothing|not reacting|why .* no one|sees? (?:them|him|her|us)", opening)
        ) and not opening.strip().startswith(("centuries ago", "in the beginning", "long ago")),
        "visibility_rules_have_social_and_predatory_consequences": bool(
            re.search(r"glamou?r|vanish|secrecy|humans .* (?:fear|hunt|cage|worship)|visibility|see every|public registry|cannot be detected|if humans could see", full)
        ),
        "supernatural_law_has_material_cost": bool(
            re.search(r"blood oath|blood .*leav|silver|dissolve|beyond resurrection|failed conversion|turning .* low|cannot handle|sunlight|one fang|power .* restrain", full)
        ),
        "oath_or_bond_creates_irreversible_coercive_choice": bool(
            re.search(r"swear .*blood oath|obey every|never .*hurt|betray .*dissolve|forced .*oath|blood pact|cannot be separated|if .*can't be controlled.*kill", full)
        ),
        "care_is_procedural_and_bounded_not_only_declared": bool(
            re.search(r"prepare[sd]? .*clothes|toiletries|food|breakfast|shelter|safest place|drive .*school|keeps? eyes closed|restraint|protected .*when|stay .*safe", full)
        ),
        "protection_is_interrogated_as_possible_bodily_control": bool(
            re.search(r"gambled with .*life|never checked .*body|teleport .*human body|protection .*control|don't touch|consent|your choice|not yours to decide|control you", full)
        ),
        "antagonist_grievance_is_institutional_without_absolution": bool(
            re.search(r"mother .*sinner|father .*blood oath|elders? .* rumor|council .*forced|institutional| injustice|wronged", full)
        ) and bool(
            re.search(r"never only .*real enemies|hurt .*innocent|cannot be waved away|sin can't be erased|does not equal forgiveness|revenge .*innocent|accountab", full)
        ),
        "public_exposure_becomes_civic_evidence_problem": bool(
            re.search(r"leak|breaking news|classified|registry|public panic|manufactured public panic|security act|witness testimony|audit|council vote|open coexistence", full)
        ),
        "social_proof_complicates_mass_panic": bool(
            re.search(r"best boss|professor|never heard .*hurt|not all .*dangerous|lived alongside|friends|reasonable|concrete experience|coexisted peacefully", full)
        ),
        "ending_converts_romance_into_institutional_repair": bool(
            re.search(r"foundation|audit|transparent|external oversight|new .*convention|coexistence|repair|make amends|second chance|public infrastructure|helps? every", end)
        ),
        "ending_includes_domestic_or_public_integration_not_only_coupling": bool(
            re.search(r"family|parents?|boyfriend|public|open coexistence|holiday|community|foundation|domestic|integration|meet", end)
        ),
        "sound_plan_reserves_quiet_jurisprudence_and_aftermath": bool(
            re.search(r"quiet|silence|dialogue-forward|sound|sonic|music .*oath|aftermath|testimony|jurisprudence", full)
        ),
    }
    labels = {
        "opening_uses_perception_anomaly_before_lore_dump": "the opening explains vampire lore before creating a perception/visibility anomaly",
        "visibility_rules_have_social_and_predatory_consequences": "visibility/glamour rules lack consequences for both humans and vampires",
        "supernatural_law_has_material_cost": "blood, conversion, oath, or embodiment rules are decorative rather than materially costly",
        "oath_or_bond_creates_irreversible_coercive_choice": "the oath/bond never creates an irreversible coercive choice",
        "care_is_procedural_and_bounded_not_only_declared": "care is declared romantically instead of shown through bounded practical procedures",
        "protection_is_interrogated_as_possible_bodily_control": "protective power is not interrogated as potential bodily control or consent violation",
        "antagonist_grievance_is_institutional_without_absolution": "the antagonist lacks institutional grievance, or grievance is treated as absolution for harming innocents",
        "public_exposure_becomes_civic_evidence_problem": "public exposure remains spectacle instead of becoming evidence, registry, audit, panic, or civic negotiation",
        "social_proof_complicates_mass_panic": "mass panic is not complicated by concrete human-vampire social proof",
        "ending_converts_romance_into_institutional_repair": "the ending resolves romance without institutional repair or reparative infrastructure",
        "ending_includes_domestic_or_public_integration_not_only_coupling": "the ending lacks domestic/public integration after secrecy collapses",
        "sound_plan_reserves_quiet_jurisprudence_and_aftermath": "the sound plan does not reserve quieter space for oath law, testimony, consent, or aftermath",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Long-form vampire coexistence drama works when perception anomaly precedes lore, blood/oath rules carry material cost, care is procedural and bounded, protection is interrogated as bodily control, antagonist grievance is institutionally valid but not absolution, public exposure becomes civic evidence conflict, and romance resolution expands into legal/social repair plus domestic integration.",
    }

"""Civic-procedure reciprocity integrity checks.

Derived from Nightfall compressed HOA/ordinance evidence. Creative warnings only,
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


def evaluate_civic_procedure_reciprocity_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    civic = bool(re.search(r"hoa|homeowners|ordinance|zoning|permit|municipal|county|sheriff|board|association|bylaw|code|fine|hearing|neighborhood|property|lot", full))
    violation = bool(re.search(r"dump|litter|trash|debris|noise|fence|yard|pollution|trespass|violation|illegal", full))
    procedure = bool(re.search(r"notice|proof|evidence|camera|timestamp|invoice|receipt|record|report|meeting|minutes?|hearing|vote|settlement|attorney", full))
    if not (civic and violation and procedure):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "rule_text_is_exact_and_contestable": bool(re.search(r"section|\d+\.\d+|seventy-two hours|\$\d+|per bag|per day|visible from|standard|rule|bylaw|ordinance", full)),
        "antagonist_weaponizes_procedure_or_public_shame": bool(re.search(r"fine|wall of shame|community standards|board|selective enforcement|sit down|notice|violation|power", full)),
        "protagonist_competence_is_procedural_not_violent": bool(re.search(r"wrote half|know the rules|read|measure|photograph|camera|notice|proof of delivery|case number|records?|meeting", full)),
        "evidence_converges_across_independent_systems": bool(re.search(r"camera|timestamp|invoice|receipt|minutes?|recording|report|plate|registry|website|witness|statement|checks?", full)),
        "retaliation_is_symmetrical_lawful_and_notice_based": bool(re.search(r"returned|return to sender|registered office|notice|bagged|labeled|proof of delivery|lawful|civil|no crime|permitted", full)),
        "public_forum_tests_the_proof": bool(re.search(r"board meeting|hearing|vote|sheriff|attorney|court|public|room|members|deputy", full)),
        "restitution_is_exactly_accounted": bool(re.search(r"\$[\d,]+|thirteen hundred|three thousand|repay|settlement|fine|per bag|reimburse|pay|sod|contract", full)),
        "abusive_system_itself_is_reformed": bool(re.search(r"wall (?:came|comes) down|removed|recall|resign|new board|policy|no longer|committee|reform|election", ending)),
        "ending_restores_neighborhood_relations_or_shared_space": bool(re.search(r"apolog|grass|sod|yard|garden|neighbors?|community|repair|help|shared|street|finish", ending)),
    }
    labels = {
        "rule_text_is_exact_and_contestable": "the governing rule should be exact enough to contest, with thresholds, costs, timing, or jurisdiction",
        "antagonist_weaponizes_procedure_or_public_shame": "the antagonist should weaponize procedure, selective enforcement, or public shame rather than merely insult the protagonist",
        "protagonist_competence_is_procedural_not_violent": "the protagonist should win through procedural literacy, documentation, notice, and measurement rather than violence",
        "evidence_converges_across_independent_systems": "evidence should converge across camera, timestamps, invoices, minutes, recordings, reports, registries, or witnesses",
        "retaliation_is_symmetrical_lawful_and_notice_based": "retaliation should be symmetrical, lawful, labeled, and notice-based rather than escalating harm",
        "public_forum_tests_the_proof": "a public institutional forum should test the proof rather than private exposition settling everything",
        "restitution_is_exactly_accounted": "restitution should be exact and auditable rather than vague punishment",
        "abusive_system_itself_is_reformed": "the abusive governance or shame system itself should be reformed, recalled, removed, or constrained",
        "ending_restores_neighborhood_relations_or_shared_space": "the ending should restore neighborhood relations, shared space, or material damage rather than stop at legal victory",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Civic-procedure revenge works when exact rules are contestable, the antagonist weaponizes procedure or public shame, the protagonist answers through procedural literacy rather than violence, evidence converges across independent systems, retaliation is symmetrical/lawful/notice-based, a public forum tests proof, restitution is exactly accounted, abusive governance is reformed, and the ending materially restores shared neighborhood life.",
    }

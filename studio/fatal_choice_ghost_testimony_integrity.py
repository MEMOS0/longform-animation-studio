"""Fatal-choice ghost testimony integrity checks.

Derived from Drama Spotlight's balloon-abandonment analysis. Transparent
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


def evaluate_fatal_choice_ghost_testimony_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    fatal_choice = bool(re.search(r"abandon\w*|chooses?|left behind|sacrific\w*|prioritiz\w*", full)) and bool(
        re.search(r"1000 meters|height|balloon|parachute|cliff|fire|storm|surgery|hazard|life-threatening|fatal|dies|death|killed", full)
    )
    triangle_or_betrayal = bool(re.search(r"first love|ex-girlfriend|ex\b|fiancé|fiance|husband|wife|partner|lover|betray", full))
    afterlife = bool(re.search(r"ghost|spirit|afterlife|dead narrator|posthumous|morgue|mortuary|funeral|no longer love", full))
    if not (fatal_choice and triangle_or_betrayal and afterlife):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening = full[: max(1, len(full) // 4)]
    end = full[-max(1, len(full) // 4) :]
    checks = {
        "opening_choice_has_irreversible_physical_stakes": bool(re.search(r"pregnant|child|injury|fire|height|parachute|medical|storm", opening))
        and bool(re.search(r"leak|damage|broken|sabotage|no escape|cliff|risk", opening)),
        "victim_competence_is_used_against_them": bool(re.search(r"learned|trained|knows? how|competent|skilled|experienced", full))
        and bool(re.search(r"excuse|rationaliz|dramatic|pretend|fake|you can handle|just jump", full)),
        "rescue_constraints_are_procedural_not_convenient": bool(
            re.search(r"no pilot|fully booked|rescue|operator|emergency|hospital|unavailable|too late|procedure|protocol", full)
        ),
        "relational_extraction_has_prior_history": bool(
            re.search(r"years|nursed|cared|sacrificed|one-sided|anniversary|gratitude|abandoned him|care history", full)
        ),
        "loss_remains_irreversible": not bool(re.search(r"secretly survived|was alive all along|reborn and prevents the death|miraculously resurrected", full)),
        "victim_preserves_evidence_or_agency_while_dying": bool(
            re.search(r"clung|preserv\w+|evidence|recording|message|sample|proof|fingerprints|testimony", full)
        ),
        "antagonist_materially_sabotages_system": bool(
            re.search(r"slashed|damaged|sabotage|stole|occupied|blocked|chose zone|fingerprints|homicide|fire", full)
        ),
        "legal_and_moral_guilt_are_distinguished": bool(
            re.search(r"avoid\w* prison|no part in the crime|unaware|negligen|morally|ashamed|suspended|fired|conscience|culpab", full)
        ),
        "betrayer_loses_access_identity_or_right_to_grieve": bool(
            re.search(r"not worthy|don't touch|fired|lost|ashamed|could no longer|resign|homeless|broken|collaps", end)
        ),
        "ending_refuses_reconciliation_and_restores_victim_boundary": bool(
            re.search(r"no longer love|refus\w*|do not forgive|leav\w* behind|turned away|never want to see|release|free", end)
        ),
    }
    labels = {
        "opening_choice_has_irreversible_physical_stakes": "the opening choice lacks bounded irreversible physical stakes",
        "victim_competence_is_used_against_them": "victim competence is not established and weaponized as an excuse for abandonment",
        "rescue_constraints_are_procedural_not_convenient": "rescue is convenient rather than institutionally/procedurally constrained",
        "relational_extraction_has_prior_history": "the fatal choice lacks a prior history of care extraction",
        "loss_remains_irreversible": "the story undoes irreversible loss with secret survival/rebirth comfort",
        "victim_preserves_evidence_or_agency_while_dying": "the victim lacks a final material act preserving evidence or agency",
        "antagonist_materially_sabotages_system": "antagonism is emotional rather than material system sabotage",
        "legal_and_moral_guilt_are_distinguished": "legal guilt and moral negligence are collapsed into one punishment",
        "betrayer_loses_access_identity_or_right_to_grieve": "the betrayer keeps access, identity, or grief ownership without loss",
        "ending_refuses_reconciliation_and_restores_victim_boundary": "the ending rewards coercive reconciliation instead of the victim's final boundary",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Fatal-choice ghost testimony works when an irreversible physical choice exposes relational extraction, the victim remains agentic through evidence or boundary-setting, legal and moral guilt are separated, and the ending refuses reconciliation after consent-erasing betrayal.",
    }

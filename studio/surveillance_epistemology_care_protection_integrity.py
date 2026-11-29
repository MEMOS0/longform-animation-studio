"""Creative warnings for surveillance-epistemology care/protection stories.

Derived from Story Secrets' nursery-camera hit/medium/low comparison. These are
transparent craft checks, not performance predictions.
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


def evaluate_surveillance_epistemology_care_protection_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    surveillance = bool(re.search(r"camera|cctv|nursery cam|security system|tablet|footage|feed|recording|speaker|monitor", full))
    care = bool(re.search(r"nanny|baby|child|caretaker|nurse|care log|diaper|bottle|crib|school|patient", full))
    accusation = bool(re.search(r"accus|false report|framed|blame|fired|arrest|theft charge|abuse|scandal|evidence|investigation", full))
    if not (surveillance and care and accusation):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "partial_footage_creates_a_plausible_but_incomplete_first_reading": bool(re.search(r"switched off|camera.*off|dark|missing|one phone call|check the cameras|first read|partial|deleted|edited", full)),
        "backup_or_independent_system_reverses_the interpretation": bool(re.search(r"teddy bear|kitchen camera|staff security|other one|backup|independent|second camera|speaker|log|notebook", full)),
        "the_accused_protector_is_seen_performing_costly_care": bool(re.search(r"steps? in front|better my face|shield|protect|paid.*vase|slept.*chair|care log|every feed|diaper|fever|took.*hand", full)),
        "time_and_repetition_make_the_pattern_evidentiary": bool(re.search(r"11:40|same hour|every night|nine nights|ten nights|11 nights|3 minutes|same robe|same tablet|every feed", full)),
        "institutional_actor_needs_admissible_proof_not_only_certainty": bool(re.search(r"judge|court|police|something.*hold|evidence|false report|arrest|charge|dean|board|investigation", full)),
        "proof_is_multi_modal_not_a_single convenient_recording": bool(re.search(r"camera|speaker|audio|kitchen camera|thread|ring|witness|care log|notebook|paper|signature|record", full)),
        "objects_carry_forensic_mismatch_or_material_memory": bool(re.search(r"white thread|black thread|teddy bear|ring|vase|notebook|uniform|stitch|tablet|broken", full)),
        "witnesses_have_independent_costs_and_coercion_pressure": bool(re.search(r"club again|parks cars|lose.*job|signed a paper|made me sign|costs? her|truth when it costs|brother.*semester|school", full)),
        "strategic_concealment_has_moral_cost": bool(re.search(r"let you think|cost you|watching from.*screen|come home|stand in it|i'm sorry|forgive me|failed to examine|paid it", full)),
        "resolution_repairs_work_school_care_or_community_status": bool(re.search(r"wages|spring semester|nursing school|dean|job|head of the house|compensation|shop|work here|promotion|school", ending)),
        "romance_or_intimacy_waits_for_truth_and_embodied_accountability": bool(re.search(r"dinner|forgive|sorry|stand in it|come home|truth|facts|apolog", ending)) or not re.search(r"romance|dinner|love|marry|wife|husband", ending),
        "ending_restores_watchful_care_as_shared_presence_not_remote_control": bool(re.search(r"somebody's watching|sitting in it|stand in it|not a camera|not a phone|you\. deal|sleep baby|family|room upstairs", ending)),
    }
    labels = {
        "partial_footage_creates_a_plausible_but_incomplete_first_reading": "the first surveillance reading is too complete; create a plausible partial/missing-feed interpretation before reversal",
        "backup_or_independent_system_reverses_the interpretation": "the reversal lacks an independent camera, log, speaker, object, or backup evidentiary system",
        "the_accused_protector_is_seen_performing_costly_care": "the accused protector is not shown performing concrete costly care",
        "time_and_repetition_make_the_pattern_evidentiary": "the abuse/care pattern lacks exact repeated times, counts, and recurrence",
        "institutional_actor_needs_admissible_proof_not_only_certainty": "authority acts on certainty alone rather than needing judge/police/board/dean-admissible proof",
        "proof_is_multi_modal_not_a_single convenient_recording": "proof depends on one convenient recording instead of multi-modal records, witnesses, objects, and logs",
        "objects_carry_forensic_mismatch_or_material_memory": "objects do not carry forensic mismatch or material memory such as thread, ring, uniform, notebook, or vase",
        "witnesses_have_independent_costs_and_coercion_pressure": "witnesses lack independent livelihood/social costs and coercion pressure",
        "strategic_concealment_has_moral_cost": "strategic concealment is treated as clever rather than as a cost imposed on the person left unbelieved",
        "resolution_repairs_work_school_care_or_community_status": "resolution does not repair wages, school, work, professional status, or community care",
        "romance_or_intimacy_waits_for_truth_and_embodied_accountability": "romance/intimacy begins before truth, apology, and embodied accountability",
        "ending_restores_watchful_care_as_shared_presence_not_remote_control": "the ending does not transform surveillance into shared presence and responsible care",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A surveillance-care story works when partial footage first creates a plausible false reading, independent systems reverse it, the accused protector is shown performing repeated costly care, exact times and material objects make proof multi-modal, authority needs admissible evidence, witnesses pay real costs, strategic concealment is morally accounted for, and the ending converts remote watching into embodied presence plus repaired work, school, or community status.",
    }

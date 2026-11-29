"""Music-mediated testimony and post-stroke care integrity checks.

Derived from Ember Rising Stories' singing/nonverbal-care evidence. Creative
warnings only, not performance predictions.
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


def evaluate_music_mediated_testimony_care_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    music = bool(re.search(r"sing|song|music|piano|melody|tune|choir|instrument", full))
    impaired_voice = bool(re.search(r"stroke|aphasia|can.?t speak|nonverbal|silent|no words|lost .*voice|mute|hasn.?t said a word", full))
    care = bool(re.search(r"caregiver|nurse|care|patient|mother|elder|hospital|wheelchair|aide", full))
    conflict = bool(re.search(r"theft|fraud|accus|crime|forgery|evidence|secret|estate|jewel|letter|arrest", full))
    if not (music and impaired_voice and care and conflict):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    ending = _ending(architecture, scenes, full)

    checks = {
        "caregiver_listens_before_fixing": bool(re.search(r"listen longer|don.?t fix it yet|waits? for the answer|asked .*hungry|listen|watch|patience", full)),
        "music_access_is_consensual_not_forced_stimulation": bool(re.search(r"agitates|doctor.?s orders|locked|key|asks?|help me|nobody.?s grading|you can leave it empty|consent|choice", full)),
        "alternative_communication_is_repeatedly_validated": bool(re.search(r"tapped|on the beat|sang|sing words|doctor|judge|court|heard it right|asked in a tune|real words", full)),
        "patient_preferences_drive_decisions": bool(re.search(r"wants?|bring .*home|coffee|no contact condition|choose|ask her|answer|not furniture", full)),
        "instrument_or_music_object_contains_independent_evidence": bool(re.search(r"piano|inside .*instrument|letter|envelope|low f|strings|watch|recording|photograph|frame|log", full)),
        "exact_times_and_witness_memory_create_suspicion": bool(re.search(r"\b\d{1,2}:\d{2}\b|\b\d+ minutes\b|emergency log|witness|saw|counted|call came|watch stopped", full)),
        "nonverbal_testimony_is_corroborated_not sole_proof": bool(re.search(r"corroborat|witness|letter|photograph|log|record|evidence|proof|doctor|judge|police|bank|signature", full)),
        "caregiver_refuses_to_be_bought_or_owned": bool(re.search(r"won.?t be bought|sold me|no more buying people|paid for me|not a tip|don.?t take favors|own roof|refus", full)),
        "coercive_care_or_marriage_is_named_and_consent_reset": bool(re.search(r"ask|let them say no|not because .*check|contract|paid for|sold|no more buying|choose|want to be", full)),
        "family_member_moves_from_payment_to_presence": bool(re.search(r"come home|presence|sing it myself|stood there|answer her now|phone|show up|sit with|ask", full)),
        "ending_builds_shared_care_practice_or_community": bool(re.search(r"singing hour|families|community|patients|workshop|school|music therapy|bring them all|weekly|tuesday", ending)),
        "romance_or_reunion_requires_rechosen_consent": bool(re.search(r"ask me again|nobody paid|want to be|choice|i do|rechosen|properly|let them say no", ending)),
    }
    labels = {
        "caregiver_listens_before_fixing": "care should begin with listening/waiting rather than instantly fixing the patient",
        "music_access_is_consensual_not_forced_stimulation": "music must be unlocked/offered with consent rather than imposed as treatment",
        "alternative_communication_is_repeatedly_validated": "taps, singing, or alternative communication need repeated behavioral and professional validation",
        "patient_preferences_drive_decisions": "the patient's expressed preferences must drive contact, care, and home decisions",
        "instrument_or_music_object_contains_independent_evidence": "the instrument/music object should carry independent evidence rather than remain decoration",
        "exact_times_and_witness_memory_create_suspicion": "the mystery needs exact times, logs, or witness memory rather than vague suspicion",
        "nonverbal_testimony_is_corroborated_not sole_proof": "nonverbal testimony cannot be the sole legal proof; it needs corroborating documents/witnesses/records",
        "caregiver_refuses_to_be_bought_or_owned": "the caregiver should resist being purchased, tipped, owned, or absorbed",
        "coercive_care_or_marriage_is_named_and_consent_reset": "any purchased care/marriage arrangement must be named as coercion and reset through explicit consent",
        "family_member_moves_from_payment_to_presence": "the absent family member must move from paying for care to being present and learning the care practice",
        "ending_builds_shared_care_practice_or_community": "the ending should expand the music-care practice into family/community care rather than only romance",
        "romance_or_reunion_requires_rechosen_consent": "romance/reunion must be explicitly rechosen after coercive origins are acknowledged",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Music-mediated care testimony works when listening precedes fixing, music access is consensual, alternative communication is behaviorally and professionally validated, patient preference drives decisions, instruments carry independent evidence, exact times/witnesses corroborate nonverbal testimony, purchased care is named as coercion, family moves from payment to presence, and the ending expands into shared care plus explicitly rechosen consent.",
    }

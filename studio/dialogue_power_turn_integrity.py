"""Dialogue power-turn and listening-quality integrity.

These checks inspect whether written exchanges are structured as action under
pressure: differentiated voices, concrete objections, behavioral decisions,
listening rather than speechifying, and proof that escapes verbal control.
They are transparent creative warnings, not measures of acting or final audio.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

REQUIRED_BEATS = ["external_pressure", "witness_objection", "protagonist_decision", "evidence_or_cost"]
REQUIRED_FIELDS = ["line", "action", "subtext", "voice_signature", "withheld_need", "power_move", "listening_response", "delivery", "status_shift", "room_sound"]
BEHAVIOR_VERBS = re.compile(r"\b(?:hide|cover|kneel|protect|feed|open|close|carry|hold|take|give|pay|leave|stay|refuse|accept|work|touch|show|place|turn|cross|run|wait|look|listen|free|cut|light|build|repair|share|return)\w*\b", re.I)
COST_TERMS = re.compile(r"\b(?:hand|body|blood|pain|fire|heat|cold|food|shelter|rent|debt|wage|job|license|crowd|shame|exposure|capture|bolt|panic|bleed|cost|risk|danger|roof|bread|bowl|oven|gate|pump|proof|papers|consent|coercion|revenge|community|standing|destroy|guilt|harm|consequence|support|apology|control|erase|choice|trust|failed|waste|mechanism)\w*", re.I)
SENSORY_TERMS = re.compile(r"\b(?:look|see|mark|trace|sound|smell|heat|light|ash|breath|cry|trembl|move|bend|glow|echo|resonance|texture|color|proof|body|feather|chain|distress|object|mechanism|sign|signal|visible|scar|wound|alive|living)\w*", re.I)
EXPLICIT_EMOTION = re.compile(r"\b(?:i am|i'm|i feel|she is|he is|they are)\s+(?:so\s+)?(?:afraid|angry|sad|happy|in love|hurt|ashamed|brave|strong)\b", re.I)
THEME_THESIS = re.compile(r"\b(?:love|family|dignity|truth|freedom|power|courage)\s+(?:is|means|matters because)\b", re.I)
STOPWORDS = {"the", "and", "for", "with", "that", "this", "from", "into", "without", "before", "after", "when", "while", "what", "will", "would", "could", "can", "how", "why", "which", "does", "did", "is", "are", "was", "were", "she", "he", "they", "her", "his", "their", "them", "not", "you", "your", "mine", "our", "because"}


def _words(text: str) -> set[str]:
    return {w.strip("'-") for w in re.findall(r"[a-z][a-z'-]{2,}", text.lower()) if w.strip("'-") not in STOPWORDS}


def _similarity(a: str, b: str) -> float:
    aw = _words(a)
    bw = _words(b)
    overlap = aw & bw
    if len(overlap) < 2:
        return 0.0
    return len(overlap) / max(1, min(len(aw), len(bw)))


def evaluate_dialogue_power_turns(scenes: list[dict[str, Any]], premise: dict[str, Any] | None = None) -> dict[str, Any]:
    rows = []
    contract = str((premise or {}).get("channel_contract") or "")
    visual_first_project = contract in {"compressed_creature_survival", "transformation_romance"}
    project_warnings: list[str] = []
    for scene in scenes:
        scene_id = scene.get("scene_id", "<missing>")
        design = scene.get("dialogue_design") or {}
        exchange = [turn for turn in (design.get("spoken_exchange") or []) if isinstance(turn, dict)]
        warnings: list[str] = []
        by_beat = {str(turn.get("beat") or ""): turn for turn in exchange}
        opposition = [beat for beat in (design.get("opposition_beats") or []) if isinstance(beat, dict)]
        opposition_by_beat = {str(beat.get("beat") or ""): beat for beat in opposition}
        missing_spoken_beats = [beat for beat in REQUIRED_BEATS if beat not in by_beat]
        missing_opposition_beats = [beat for beat in REQUIRED_BEATS if beat not in opposition_by_beat]
        mode_intent = str((scene.get("sound_design") or {}).get("mode_intent") or "")
        visual_first_scene = visual_first_project or mode_intent in {"action_or_event_dense", "sparse_reconsolidation"} or len(exchange) <= 2
        missing_beats = missing_opposition_beats if visual_first_scene else missing_spoken_beats
        if missing_beats:
            warnings.append("missing power-turn beats: " + ", ".join(missing_beats))
        power_start = str(scene.get("power_position_start") or "").strip().lower()
        power_end = str(scene.get("power_position_end") or "").strip().lower()
        if not exchange:
            visual_action = scene.get("visual_action") or {}
            sparse_checks = {
                "required_power_turn_beats_present": not missing_beats,
                "sparse_dialogue_subordinate_to_visual_action": visual_first_scene and bool(visual_action.get("first_image") and visual_action.get("final_image")),
                "scene_power_position_changes": bool(power_start and power_end and power_start != power_end),
            }
            if visual_first_scene and all(sparse_checks.values()):
                rows.append({"scene_id": scene_id, "warnings": warnings, "checks": sparse_checks, "speaker_count": 0, "voice_signature_count": 0})
            else:
                rows.append({"scene_id": scene_id, "warnings": warnings or ["no spoken exchange in a dialogue-dependent scene"], "checks": sparse_checks})
            continue

        missing_field_turns = []
        long_turns = []
        explicit_emotion_turns = []
        thesis_turns = []
        thin_listening_turns = []
        high_line_subtext_overlap = []
        speakers = []
        signatures = []
        for idx, turn in enumerate(exchange, 1):
            missing = [field for field in REQUIRED_FIELDS if not str(turn.get(field) or "").strip()]
            if missing:
                missing_field_turns.append((idx, missing))
            line = str(turn.get("line") or "")
            if len(re.findall(r"[\w']+", line)) > 16:
                long_turns.append(idx)
            if EXPLICIT_EMOTION.search(line):
                explicit_emotion_turns.append(idx)
            if THEME_THESIS.search(line):
                thesis_turns.append(idx)
            listening = str(turn.get("listening_response") or "")
            if len(_words(listening)) < 4:
                thin_listening_turns.append(idx)
            if _similarity(line, str(turn.get("subtext") or "")) > 0.55:
                high_line_subtext_overlap.append(idx)
            speakers.append(str(turn.get("speaker") or ""))
            signatures.append(str(turn.get("voice_signature") or ""))

        pressure = by_beat.get("external_pressure") or {}
        objection = by_beat.get("witness_objection") or {}
        decision = by_beat.get("protagonist_decision") or {}
        evidence = by_beat.get("evidence_or_cost") or {}
        objection_text = " ".join(str(objection.get(key) or "") for key in ["line", "action", "subtext", "power_move"])
        decision_text = " ".join(str(decision.get(key) or "") for key in ["line", "action", "power_move"])
        evidence_text = " ".join(str(evidence.get(key) or "") for key in ["line", "action", "subtext", "power_move", "room_sound"])
        def opposition_text(beat: str) -> str:
            row = opposition_by_beat.get(beat) or {}
            return " ".join(str(row.get(key) or "") for key in ["dramatic_job", "voice"])

        if visual_first_scene:
            objection_text = opposition_text("witness_objection") + " " + objection_text
            decision_text = opposition_text("protagonist_decision") + " " + decision_text
            evidence_text = opposition_text("evidence_or_cost") + " " + evidence_text

        checks = {
            "required_power_turn_beats_present": not missing_beats,
            "turns_carry_powercraft_metadata": not missing_field_turns,
            "speakers_have_distinct_voice_signatures": True if len(exchange) < 2 else len(set(signatures)) >= 2,
            "lines_are_power_turn_length": len(long_turns) <= max(0, len(exchange) // 4),
            "spoken_lines_do_not_name_emotion_as_exposition": not explicit_emotion_turns,
            "spoken_lines_do_not_state_theme_thesis": not thesis_turns,
            "listening_responses_are_specific": not thin_listening_turns,
            "subtext_is_not_redundant_with_spoken_line": not high_line_subtext_overlap,
            "sparse_dialogue_subordinate_to_visual_action": (not visual_first_scene) or len(exchange) <= 2 or not long_turns,
            "witness_objection_has_concrete_cost": bool(COST_TERMS.search(objection_text)),
            "protagonist_decision_is_behavioral": bool(BEHAVIOR_VERBS.search(decision_text)),
            "proof_or_cost_is_sensory_and_escapes_verbal_control": bool(SENSORY_TERMS.search(evidence_text)) and bool(re.search(r"proof|cost|irreversible|undeniable|visible|escapes|witness|object|response|sign|signal|mechanism|access|behavior" if visual_first_scene else r"proof|cost|irreversible|undeniable|visible|escapes|witness|object|response", evidence_text, re.I)),
            "scene_power_position_changes": bool(power_start and power_end and power_start != power_end),
        }
        labels = {
            "required_power_turn_beats_present": "missing power-turn beats: " + ", ".join(missing_beats),
            "turns_carry_powercraft_metadata": "some turns lack voice signature, withheld need, power move, listening response, delivery, status shift, or room sound",
            "speakers_have_distinct_voice_signatures": "voices are not sufficiently differentiated by status, sensory knowledge, and objective",
            "lines_are_power_turn_length": "too many spoken lines are long enough to blunt interruption and reaction",
            "spoken_lines_do_not_name_emotion_as_exposition": "spoken lines name emotions instead of letting action/subtext carry them",
            "spoken_lines_do_not_state_theme_thesis": "spoken lines state theme thesis instead of negotiating action, cost, or proof",
            "listening_responses_are_specific": "listening responses are missing or generic; characters must answer the previous pressure, not merely speak next",
            "subtext_is_not_redundant_with_spoken_line": "subtext duplicates the spoken line instead of revealing withheld need or power strategy",
            "sparse_dialogue_subordinate_to_visual_action": "visual-first scene uses too much dialogue or lacks a clear visual objective/final image",
            "witness_objection_has_concrete_cost": "witness objection lacks a concrete bodily/material/social/relational cost that makes the safe choice reasonable",
            "protagonist_decision_is_behavioral": "protagonist decision is abstract rather than a visible behavioral choice",
            "proof_or_cost_is_sensory_and_escapes_verbal_control": "proof/cost turn is not sensory enough or does not escape verbal control",
            "scene_power_position_changes": "scene power position does not visibly change",
        }
        warnings.extend(label for key, label in labels.items() if not checks[key] and label)
        rows.append({
            "scene_id": scene_id,
            "checks": checks,
            "warnings": warnings,
            "speaker_count": len(set(speakers)),
            "voice_signature_count": len(set(signatures)),
        })

    by_beat_listening: dict[str, list[str]] = {}
    by_beat_power_move: dict[str, list[str]] = {}
    by_beat_status: dict[str, list[str]] = {}
    for scene in scenes:
        for turn in (scene.get("dialogue_design") or {}).get("spoken_exchange") or []:
            if not isinstance(turn, dict):
                continue
            beat = str(turn.get("beat") or "")
            if not beat:
                continue
            for target, field in [(by_beat_listening, "listening_response"), (by_beat_power_move, "power_move"), (by_beat_status, "status_shift")]:
                value = str(turn.get(field) or "").strip().lower()
                if value:
                    target.setdefault(beat, []).append(value)
    for field_name, target in [("listening response", by_beat_listening), ("power move", by_beat_power_move), ("status shift", by_beat_status)]:
        for beat, values in target.items():
            if len(values) >= 4:
                value, count = Counter(values).most_common(1)[0]
                if count / len(values) >= 0.75:
                    project_warnings.append(f"{field_name} template repeats for {beat}; vary how the turn listens and shifts power by scene")
                    break

    scene_count = max(1, len(rows))
    check_names = sorted({key for row in rows for key in row["checks"]})
    check_pass_ratios = {
        key: sum(1 for row in rows if row["checks"].get(key)) / max(1, sum(1 for row in rows if key in row["checks"]))
        for key in check_names
    }
    all_scene_warnings = {row["scene_id"]: row["warnings"] for row in rows if row["warnings"]}
    mean_pass_ratio = sum(check_pass_ratios.values()) / max(1, len(check_pass_ratios))
    score = max(0.0, min(1.0, mean_pass_ratio - 0.04 * len(project_warnings) - 0.015 * len(all_scene_warnings)))
    return {
        "applies": bool(scenes),
        "score_0_to_1": round(score, 3),
        "scene_rows": rows,
        "warnings_by_scene": all_scene_warnings,
        "project_warnings": project_warnings,
        "check_pass_ratios": {k: round(v, 3) for k, v in check_pass_ratios.items()},
        "warnings": project_warnings + [warning for warnings in all_scene_warnings.values() for warning in warnings],
        "craft_rule": "A strong dialogue power turn is not a clever line. External pressure must coerce, the witness objection must make the safe choice materially reasonable, the protagonist decision must be behavioral, and proof/cost must escape verbal control. Each speaker needs a distinct voice, withheld need, listening response, delivery, and status consequence.",
    }

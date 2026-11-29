"""Dialogue craft heuristics derived from cohort evidence.

Transparent writing-quality checks, not acting/subtext measurement. The goal is
to flag exposition-heavy or powerless lines before production.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

EXPOSITION_MARKERS = [
    "as you know", "remember when", "years ago", "long ago", "the prophecy", "our world", "the kingdom", "let me explain", "you see", "i have to tell you", "it is written", "legend says",
]
POWER_ACTION_MARKERS = [
    "choose", "refuse", "promise", "hide", "protect", "expose", "leave", "stay", "trust", "prove", "save", "saved", "work", "carry", "shield", "steal", "give", "take", "stop", "help", "fight", "let", "won't", "can't", "eat", "sit", "pay", "test", "watch", "open", "return", "hear", "build", "ask", "show", "cross",
]
CARE_PRESSURE_MARKERS = [
    "afraid", "hurt", "safe", "sorry", "hate", "love", "child", "mother", "father", "kill", "threat", "protect", "save", "shame", "mock", "trust",
]


def critique_lines(lines: list[str], max_exposition_sentences: int | None = None) -> dict[str, Any]:
    rows = []
    exposition_count = 0
    action_count = 0
    long_count = 0
    for line in lines:
        low = line.lower()
        words = re.findall(r"[\w']+", low)
        exposition_hits = [m for m in EXPOSITION_MARKERS if m in low]
        action_hits = [m for m in POWER_ACTION_MARKERS if re.search(r"\b" + re.escape(m) + r"\b", low)]
        care_hits = [m for m in CARE_PRESSURE_MARKERS if m in low]
        long = len(words) > 18
        exposition_count += bool(exposition_hits)
        action_count += bool(action_hits)
        long_count += long
        rows.append({
            "line": line,
            "word_count": len(words),
            "exposition_markers": exposition_hits,
            "power_action_markers": action_hits,
            "care_pressure_markers": care_hits,
            "risks": (["long line may reduce microdrama/mobile clarity"] if long else []) + (["explicit exposition marker"] if exposition_hits else []),
        })
    warnings: list[str] = []
    if lines and action_count == 0:
        warnings.append("sampled key lines contain no clear power/action verb")
    if lines and exposition_count >= max(2, len(lines) // 2):
        warnings.append("sampled key lines are exposition-heavy")
    if max_exposition_sentences is not None and exposition_count > max_exposition_sentences:
        warnings.append("explicit exposition count exceeds scene allowance")
    if lines and long_count == len(lines) and len(lines) > 1:
        warnings.append("all sampled key lines are long; add short power-turn lines")
    return {
        "line_count": len(lines),
        "exposition_line_count": exposition_count,
        "power_action_line_count": action_count,
        "long_line_count": long_count,
        "lines": rows,
        "warnings": warnings,
        "evidence_boundary": "These are sentence-shape heuristics; they cannot measure performance, subtext, acting, or visual emotion.",
    }


def evaluate_scenes_dialogue(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    scene_rows = []
    all_warnings: dict[str, list[str]] = {}
    for scene in scenes:
        design = scene.get("dialogue_design", {})
        result = critique_lines(design.get("key_lines", []), design.get("max_exposition_sentences"))
        beats = design.get("opposition_beats") or []
        beat_names = {beat.get("beat") for beat in beats if isinstance(beat, dict)}
        missing_beats = [name for name in ("external_pressure", "witness_objection", "protagonist_decision", "evidence_or_cost") if name not in beat_names]
        if missing_beats:
            result["warnings"] = list(result["warnings"]) + ["dialogue opposition scaffold missing beats: " + ", ".join(missing_beats)]
        exchange = design.get("spoken_exchange") or []
        exchange_warnings = []
        for turn_no, turn in enumerate(exchange, 1):
            if not isinstance(turn, dict):
                exchange_warnings.append(f"spoken exchange turn {turn_no} is malformed")
                continue
            required_turn_fields = ("beat", "speaker", "line", "action")
            malformed_turn = any(not isinstance(turn.get(key), str) or not turn.get(key, "").strip() for key in required_turn_fields)
            if malformed_turn:
                exchange_warnings.append(f"spoken exchange turn {turn_no} missing or malformed beat/speaker/line/action")
                continue
            subtext = str(turn.get("subtext") or "").strip()
            if exchange and not subtext:
                exchange_warnings.append(f"spoken exchange turn {turn_no} lacks psychological subtext")
            elif subtext and subtext.lower() == str(turn.get("line", "")).strip().lower():
                exchange_warnings.append(f"spoken exchange turn {turn_no} repeats the spoken line as subtext")
            words = re.findall(r"[\w']+", str(turn.get("line", "")).lower())
            if len(words) > 18:
                exchange_warnings.append(f"spoken exchange turn {turn_no} is too long for a power-turn line")
        if len(exchange) > 1 and len({turn.get("speaker") for turn in exchange if isinstance(turn, dict)}) < 2:
            exchange_warnings.append("spoken exchange lacks differentiated speakers")
        by_beat = {turn.get("beat"): turn for turn in exchange if isinstance(turn, dict) and isinstance(turn.get("beat"), str)}
        decision_turn = by_beat.get("protagonist_decision") or {}
        evidence_turn = by_beat.get("evidence_or_cost") or {}
        if decision_turn and evidence_turn and decision_turn.get("speaker") == evidence_turn.get("speaker"):
            exchange_warnings.append("proof/cost should be confirmed by a witness, object, opponent, or environment rather than protagonist self-explanation")
        result["warnings"] = list(result["warnings"]) + exchange_warnings
        scene_rows.append({"scene_id": scene.get("scene_id"), "opposition_beat_count": len(beats), "spoken_exchange_turn_count": len(exchange), **{k: result[k] for k in ("line_count", "exposition_line_count", "power_action_line_count", "long_line_count", "warnings")}})
        if result["warnings"]:
            all_warnings[scene.get("scene_id", "<missing>")] = result["warnings"]
    project_warnings: list[str] = []
    rhythms = [str((scene.get("dialogue_design") or {}).get("scene_rhythm") or "").strip().lower() for scene in scenes]
    rhythms = [rhythm for rhythm in rhythms if rhythm]
    if len(rhythms) >= 4:
        rhythm, count = Counter(rhythms).most_common(1)[0]
        if count / len(rhythms) >= 0.75:
            project_warnings.append("scene rhythm template repeats across most scenes; vary pressure/turn/proof rhythm instead of copying one scaffold")
    room_sounds: list[str] = []
    deliveries: list[str] = []
    for scene in scenes:
        for turn in (scene.get("dialogue_design") or {}).get("spoken_exchange") or []:
            if not isinstance(turn, dict):
                continue
            room = str(turn.get("room_sound") or "").strip().lower()
            delivery = str(turn.get("delivery") or "").strip().lower()
            if room:
                room_sounds.append(room)
            if delivery:
                deliveries.append(delivery)
    if len(room_sounds) >= 4:
        room, count = Counter(room_sounds).most_common(1)[0]
        if count >= max(3, int(len(room_sounds) * 0.5)):
            project_warnings.append("room-sound description repeats as a template; give each scene a distinct acoustic job tied to its proof/pressure turn")
    if len(deliveries) >= 4:
        delivery, count = Counter(deliveries).most_common(1)[0]
        if count >= max(3, int(len(deliveries) * 0.5)):
            project_warnings.append("delivery/parenthetical pattern repeats as a template; differentiate voice, status, and listening pressure by scene")
    by_beat_room: dict[str, list[str]] = {}
    by_beat_delivery: dict[str, list[str]] = {}
    for scene in scenes:
        for turn in (scene.get("dialogue_design") or {}).get("spoken_exchange") or []:
            if not isinstance(turn, dict):
                continue
            beat = str(turn.get("beat") or "")
            if not beat:
                continue
            room = str(turn.get("room_sound") or "").strip().lower()
            delivery = str(turn.get("delivery") or "").strip().lower()
            if room:
                by_beat_room.setdefault(beat, []).append(room)
            if delivery:
                by_beat_delivery.setdefault(beat, []).append(delivery)
    for beat, values in by_beat_room.items():
        if len(values) >= 4:
            value, count = Counter(values).most_common(1)[0]
            if count / len(values) >= 0.75:
                project_warnings.append(f"room-sound template repeats for {beat}; vary the acoustic job as pressure/proof changes")
                break
    for beat, values in by_beat_delivery.items():
        if len(values) >= 4:
            value, count = Counter(values).most_common(1)[0]
            if count / len(values) >= 0.75:
                project_warnings.append(f"delivery template repeats for {beat}; differentiate status/listening pressure scene by scene")
                break
    return {"scenes": scene_rows, "warnings_by_scene": all_warnings, "project_warnings": project_warnings}

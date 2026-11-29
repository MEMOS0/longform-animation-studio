"""Generate non-uniform exact-format director-seed storyboards from scene units.

These boards are pre-director scaffolds, not production-final boards. Their value
is exact continuity: every second is allocated, every beat has sound/camera/lane
intent, and pacing is deliberately varied before a human/agent director refines
staging and dialogue shot by shot.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

BEATS = [
    ("wide establishing", "slow push", "first_image", "", "negative_space", "hero", 1.20, "open on the scene image"),
    ("environment detail", "insert drift", "first_image", "", "object/room texture", "draft", 0.54, "establish labor, class, weather, or institutional texture before explanation"),
    ("intimate closeup", "settle", "face_reaction", "", "breath/room tone", "mid", 0.72, "read emotion before exposition"),
    ("action wide", "lateral track", "objective", "", "environmental action foley", "draft", 0.95, "objective as visible movement"),
    ("witness reaction", "reaction insert", "face_reaction", "", "crowd/room response", "draft", 0.48, "let the room register pressure without dialogue"),
    ("power two-shot", "slow tightening", "conflict", "exchange:external_pressure", "dialogue first", "mid", 1.12, "conflict through voices and positions"),
    ("pressure insert", "macro", "conflict", "", "object/room texture", "draft", 0.62, "insert pressure detail"),
    ("vertical composition", "high or low angle", "vertical_composition", "", "negative space", "draft", 0.78, "spatial power relationship"),
    ("subtext two-shot", "slow lateral drift", "subtext", "exchange:witness_objection", "sparse motif", "mid", 1.05, "subtext not explanation"),
    ("objection detail", "insert or handheld detail", "conflict", "", "breath/object texture", "draft", 0.58, "make the safe betrayal physically reasonable"),
    ("decision closeup", "static intimate", "protagonist_decision", "exchange:protagonist_decision", "music drops before decision", "mid", 0.82, "decision must be visible"),
    ("decision gesture insert", "macro", "protagonist_decision", "", "contact/object sound", "draft", 0.54, "hands and objects carry agency"),
    ("turn wide", "reframe", "turn", "", "sound motif shifts", "hero", 1.34, "power turn in space"),
    ("turn wide", "witness/relationship reaction", "turn", "", "breath/room tone shift", "mid", 0.58, "show who understands the power shift first"),
    ("consequence wide", "backward track", "consequence", "", "consequence foley", "draft", 0.92, "cost becomes physical"),
    ("cost detail", "macro insert", "consequence", "", "material consequence texture", "draft", 0.55, "show what the choice damaged, opened, or spent"),
    ("proof insert", "macro evidence detail", "final_image", "", "object/motif texture", "draft", 0.58, "proof/object detail before resolution"),
    ("sensory bridge", "insert or detail", "final_image", "", "object/motif texture", "draft", 0.58, "sensory transition"),
    ("evidence reaction", "slow push", "subtext", "", "dialogue first", "mid", 0.84, "confirmation by witness, object, opponent, or environment"),
    ("final image", "slow pull-back", "final_image", "exchange:evidence_or_cost", "motif unresolved", "hero", 1.46, "exit on changed power"),
]

def minutes_range(value: str) -> tuple[float, float]:
    match = re.search(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", value or "")
    return (float(match.group(1)), float(match.group(2))) if match else (0.0, 5.0)


def distribute_duration(weights: list[float], total: float, minimum: float = 4.0, maximum: float = 32.0) -> list[float]:
    raw = [total * weight / sum(weights) for weight in weights]
    durations = [min(max(v, minimum), maximum) for v in raw]
    for _ in range(50):
        diff = total - sum(durations)
        if abs(diff) < 0.01:
            break
        adjustable = [i for i, v in enumerate(durations) if (v < maximum if diff > 0 else v > minimum)]
        if not adjustable:
            break
        step = diff / len(adjustable)
        for i in adjustable:
            durations[i] = min(max(durations[i] + step, minimum), maximum)
    correction = total - sum(durations)
    durations[-1] += correction
    return durations




def alternate_coverage(source: str, visual_action: str, occurrence: int) -> str:
    if occurrence == 0 or not visual_action:
        return visual_action
    labels = {
        "turn": "reaction coverage: show witnesses, threshold position, and power shift instead of repeating the same crossing staging",
        "conflict": "pressure-detail coverage: hands, objects, crowd position, or institutional obstruction carries the conflict",
        "final_image": "object-detail coverage before or after the wider relational-resolution framing",
        "first_image": "environmental coverage emphasizing a different spatial layer of the opening image",
        "face_reaction": "witness or micro-expression coverage rather than the same facial staging",
        "consequence": "cost-detail coverage showing what materially changed",
        "protagonist_decision": "gesture/consequence-facing coverage of the same decision",
        "objective": "movement/detail coverage of the objective",
    }
    label = labels.get(source, "alternate angle and detail coverage")
    return visual_action + "; alternate coverage: " + label


def infer_continuity_dependencies(scene: dict[str, Any], size: str, visual_action: str, dialogue: str, sound_text: str) -> list[str]:
    text = " ".join([size, visual_action, dialogue, sound_text]).lower()
    object_name = str((scene.get("meaning_carrier") or {}).get("object_or_space") or "")
    if not object_name:
        object_name = "meaning-carrier object/space"
    deps = ["protagonist_identity_costume_body_state"]
    if re.search(r"wide|environment|action|vertical|consequence|final image", size):
        deps.append("location_geography_power_map")
    if re.search(r"two-shot|reaction|witness|relationship|subtext", size) or dialogue:
        deps.append("relationship_distance_and_eyeline_continuity")
    if re.search(r"closeup|reaction|decision|evidence reaction", size) or dialogue:
        deps.append("face_microexpression_performance_continuity")
    if re.search(r"object|proof|evidence|ledger|record|key|cup|vial|form|paper|tool|insert|macro|final_image|meaning", text):
        deps.append("meaning_carrier:" + object_name)
        deps.append("proof_object_surface_state_continuity")
    if re.search(r"cost|consequence|damage|wound|blood|burn|scar|fatigue|trembl", text):
        deps.append("body_cost_damage_continuity")
    if re.search(r"creature|child|caregiver|witness|son|animal|dragon|moth|turtle", text):
        deps.append("vulnerable_anchor_identity_behavior_continuity")
    if re.search(r"motif|music|sound|silence|breath|room tone", text):
        deps.append("sound_motif_and_room_tone_continuity")
    if (scene.get("visual_action") or {}).get("lighting_color_design"):
        deps.append("lighting_color_arc_continuity")
    if re.search(r"vertical|power|status|threshold|height|audience|crowd", text):
        deps.append("spatial_status_power_position_continuity")
    return list(dict.fromkeys(deps))


def scene_value(scene: dict[str, Any], key: str) -> str:
    visual = scene.get("visual_action", {})
    if key in visual:
        return str(visual.get(key) or "")
    if key == "consequence":
        return "visible consequence of " + str(scene.get("protagonist_decision") or "the decision")
    return str(scene.get(key) or "")


def build_seed_board(scene: dict[str, Any], continuity_dependencies: list[str] | None = None) -> dict[str, Any]:
    start, end = minutes_range(str(scene.get("time_range", "")))
    duration = round((end - start) * 60.0, 2)
    explicit_mode_intent = str((scene.get("sound_design") or {}).get("mode_intent") or "")
    if explicit_mode_intent in {"action_or_event_dense", "mixed", "dialogue_forward", "sparse_reconsolidation"}:
        mode_intent = explicit_mode_intent
    else:
        try:
            from .sound_envelope_planning import classify_scene_sound_mode
            mode_intent = classify_scene_sound_mode(scene)
        except Exception:
            mode_intent = "mixed"
    average_shot_seconds = {
        "action_or_event_dense": 8.5,
        "mixed": 11.0,
        "dialogue_forward": 12.5,
        "sparse_reconsolidation": 15.0,
    }.get(mode_intent, 12.0)
    shot_count = max(14, min(32, round(duration / average_shot_seconds)))
    dialogue_design = scene.get("dialogue_design") or {}
    keys = list(dialogue_design.get("key_lines") or []) + ["", "", ""]
    exchange_turns = {turn.get("beat"): turn for turn in (dialogue_design.get("spoken_exchange") or []) if isinstance(turn, dict)}
    selected = [BEATS[round(i * (len(BEATS) - 1) / max(1, shot_count - 1))] for i in range(shot_count)]
    durations = distribute_duration([beat[6] for beat in selected], duration)
    sound = scene.get("sound_design") or {}
    shots: list[dict[str, Any]] = []
    used_dialogue_keys: set[str] = set()
    used_dialogue_lines: set[str] = set()
    visual_occurrences: dict[tuple[str, str], int] = {}
    cursor = 0.0
    for i, (beat, shot_duration) in enumerate(zip(selected, durations), start=1):
        shot_end = cursor + shot_duration
        if i == shot_count:
            shot_end = duration
        size, camera, source, dialogue_key, sound_key, lane, _weight, note = beat
        dialogue = ""
        exchange_turn = None
        repeated_dialogue_beat = bool(dialogue_key and dialogue_key in used_dialogue_keys)
        if dialogue_key:
            used_dialogue_keys.add(dialogue_key)
        if dialogue_key.startswith("exchange:") and not repeated_dialogue_beat:
            exchange_turn = exchange_turns.get(dialogue_key.split(":", 1)[1])
            dialogue = str((exchange_turn or {}).get("line") or "")
            if not exchange_turn:
                fallback_index = {"external_pressure": 0, "protagonist_decision": 1, "witness_objection": 2, "evidence_or_cost": 0}.get(dialogue_key.split(":", 1)[1], 0)
                dialogue = keys[fallback_index] if len(keys) > fallback_index else ""
        elif dialogue_key and not dialogue_key.startswith("exchange:") and not repeated_dialogue_beat:
            dialogue = keys[int(dialogue_key[-1])] if len(keys) > int(dialogue_key[-1]) else ""
        if dialogue and dialogue.strip().lower() in used_dialogue_lines:
            dialogue = ""
            exchange_turn = None
        elif dialogue:
            used_dialogue_lines.add(dialogue.strip().lower())
        visual_action = scene_value(scene, source)
        if exchange_turn and exchange_turn.get("action") and not repeated_dialogue_beat and source != "final_image":
            visual_action = str(exchange_turn["action"])
        occurrence_key = (source, visual_action)
        occurrence = visual_occurrences.get(occurrence_key, 0)
        visual_occurrences[occurrence_key] = occurrence + 1
        if source == "final_image" and i == shot_count:
            occurrence = 0
        elif source == "final_image" and occurrence == 0:
            occurrence = 1
        visual_action = alternate_coverage(source, visual_action, occurrence)
        sound_text = {
            "negative_space": sound.get("silence_or_negative_space", "ambient negative space"),
            "dialogue first": sound.get("dialogue_priority", "dialogue first"),
            "sparse motif": sound.get("music_function", "sparse motif"),
            "motif unresolved": str(sound.get("motif", "motif")) + " unresolved",
        }.get(sound_key, sound_key)
        if sound.get("post_drop_aftermath_proof") and (sound_key == "negative_space" or i == shot_count):
            sound_text = str(sound_text) + "; post-drop aftermath proof: " + str(sound.get("post_drop_aftermath_proof"))
        if exchange_turn and exchange_turn.get("room_sound"):
            sound_text = str(exchange_turn["room_sound"]) + "; " + str(sound.get("dialogue_priority", "dialogue first"))
        lighting = (scene.get("visual_action") or {}).get("lighting_color_design") or {}
        lighting_text = "; ".join(f"{key.replace('_', ' ')}: {value}" for key, value in lighting.items() if value)
        shots.append({
            "shot_id": f"{scene.get('scene_id', 'SXX')}_DS{i:03d}",
            "timecode": f"{cursor:.2f}-{shot_end:.2f}",
            "duration_seconds": round(shot_end - cursor, 2),
            "scene_id": scene.get("scene_id", "SXX"),
            "shot_size": size,
            "camera_intent": camera,
            "visual_action": visual_action,
            "dialogue": dialogue,
            "sound_design": sound_text,
            "lighting_color_direction": lighting_text,
            "generation_lane": lane,
            "continuity_dependencies": continuity_dependencies or infer_continuity_dependencies(scene, size, visual_action, dialogue, str(sound_text)),
            "director_note": "director seed generated from exact scene fields; refine staging before production: " + note + (("; subtext: " + str(exchange_turn.get("subtext"))) if exchange_turn and exchange_turn.get("subtext") and not repeated_dialogue_beat else ""),
        })
        cursor = shot_end
    return {
        "scene_id": scene.get("scene_id", "SXX"),
        "duration_seconds": duration,
        "coverage": "continuous_exact_format_director_seed",
        "shots": shots,
        "validation_rules": ["seed must be manually/directorially refined before production", "no gaps or overlaps", "sound and power transitions must remain explicit", "shot pacing must remain intentionally varied"],
    }


def write_seed_boards(scenes_dir: Path, output_dir: Path, continuity_dependencies: list[str] | None = None) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(scenes_dir.glob("S*.json")):
        scene = json.loads(path.read_text(encoding="utf-8"))
        board = build_seed_board(scene, continuity_dependencies)
        out = output_dir / f"{scene.get('scene_id', path.stem)}_storyboard.json"
        out.write_text(json.dumps(board, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rows.append({"scene_id": scene.get("scene_id"), "path": str(out), "shot_count": len(board["shots"]), "duration_seconds": board["duration_seconds"]})
    return {"scene_count": len(rows), "boards": rows}

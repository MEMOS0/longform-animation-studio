"""Cross-scene sound/music arc integrity.

This validator looks at the whole film's sonic shape: mode variation, negative
space, music restraint, motif recurrence/transformation, action silence, and
aftermath. It is a creative warning system, not a mix-quality or retention
predictor.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .sound_envelope_planning import classify_scene_sound_mode

VULNERABLE_AUDIBILITY_TERMS = re.compile(r"breath|cry|infant|child|creature|whimper|voice|cloth|contact|heartbeat|footstep|object|proof|water|fabric", re.I)
RELATIONAL_REFRAME_TERMS = re.compile(r"recognition|care|belonging|cost|contact|home|communal|community|consent|bond|relational|grief|mercy|protection", re.I)
DYNAMIC_DROP_PATTERNS = [
    re.compile(r"\b(?:noise|music|crowd|machinery|score|sound|clatter|laughter)\s+(?:drops?|falls? away|recedes?|withdraws|thins?)\b", re.I),
    re.compile(r"\b(?:drops?|falls?|recedes?|withdraws|thins?)\s+(?:into|to|toward)\s+(?:close|quiet|silence|hush|room tone|breath)", re.I),
    re.compile(r"\b(?:near-silent|held silence|decisive silence|negative space|public noise drops|music withdraws|falls away)\b", re.I),
    re.compile(r"\b(?:crescendo|spectacle|chaos|noise|action|music|machine noise)\s+pauses?\b", re.I),
    re.compile(r"\bpauses?\s+(?:around|for|into)\s+(?:the exact|a|one|close|quiet|silence|breath)", re.I),
]
RELATIONAL_RESTORATION_TERMS = re.compile(r"restor\w+\s+(?:her|his|their|the|a)?\s*(?:family member\'?s|family|kin|mother\'?s?|father\'?s?|child\'?s?|sibling\'?s?)?\s*(?:mutual\s+)?(?:place at the table|seat at the table|place|seat|bond|trust|dignity|belonging)\b", re.I)


def has_dynamic_drop(text: str) -> bool:
    return any(pattern.search(text) for pattern in DYNAMIC_DROP_PATTERNS)


def has_relational_reframe(text: str) -> bool:
    return bool(RELATIONAL_REFRAME_TERMS.search(text) or RELATIONAL_RESTORATION_TERMS.search(text))
QUIET_RESOLUTION_TERMS = re.compile(r"breath|contact|home|communal|community|environmental|air|consent|recognition|free|return|open|shared|room tone|quiet|silence|sparse", re.I)
ACTION_SILENCE_TERMS = re.compile(r"silence|pause|click|breath|held|drop|thin|negative space|withhold|quiet", re.I)
AFTERMATH_TIME_TERMS = re.compile(r"first five seconds|first seconds|immediately after|after the drop|after pressure drops", re.I)
AFTERMATH_MATERIAL_TERMS = re.compile(r"breath|footstep|contact|object|cloth|water|metal|room tone|voice|cry|injury|hand|repair|gravel|fabric|creature|child|infant", re.I)
AFTERMATH_PROOF_TERMS = re.compile(r"cost|care|recognition|belonging|grief|survival|injury|protection|aftermath|consequence|home|trust", re.I)
GENERIC_MUSIC_TERMS = re.compile(r"constant music|music wallpaper|generic epic|uplifting throughout|heroic score throughout|triumphant music throughout", re.I)
EARLY_EMOTION_COMMAND = re.compile(r"triumphant|heroic|uplifting|victorious|soaring", re.I)
NEGATION_NEAR = re.compile(r"\b(?:no|not|without|withhold|must not|does not|never)\b[^.]{0,80}$", re.I)


def _norm(text: Any) -> str:
    return str(text or "").strip().lower()


def evaluate_sound_music_arc(premise: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Sound arcs require scene-level evidence."}
    rows = []
    for scene in scenes:
        sound = scene.get("sound_design") or {}
        rows.append({
            "scene_id": scene.get("scene_id"),
            "mode": classify_scene_sound_mode(scene),
            "explicit_mode": bool(_norm(sound.get("mode_intent"))),
            "music": _norm(sound.get("music_function")),
            "silence": _norm(sound.get("silence_or_negative_space")),
            "motif": _norm(sound.get("motif")),
            "dialogue_priority": _norm(sound.get("dialogue_priority")),
            "sonic_subject": _norm(sound.get("sonic_subject")),
            "vulnerable_audibility": _norm(sound.get("vulnerable_audibility")),
            "post_dynamic_drop_reframe": _norm(sound.get("post_dynamic_drop_reframe")),
            "post_drop_aftermath_proof": _norm(sound.get("post_drop_aftermath_proof")),
        })

    music_values = [row["music"] for row in rows if row["music"]]
    silence_values = [row["silence"] for row in rows if row["silence"]]
    motif_values = [row["motif"] for row in rows if row["motif"]]
    music_duplicate = Counter(music_values).most_common(1)[0][1] / len(music_values) if music_values else 1.0
    silence_duplicate = Counter(silence_values).most_common(1)[0][1] / len(silence_values) if silence_values else 1.0
    modes = [row["mode"] for row in rows]
    last_action = max((i for i, mode in enumerate(modes) if mode == "action_or_event_dense"), default=-1)
    final = rows[-1]
    first = rows[0]
    final_text = final["music"] + "\n" + final["silence"] + "\n" + final["motif"]
    all_sound_text = "\n".join("\n".join([row["music"], row["silence"], row["motif"], row["dialogue_priority"]]) for row in rows)

    early_music_warnings = []
    for row in rows[: max(1, len(rows) // 2)]:
        for match in EARLY_EMOTION_COMMAND.finditer(row["music"]):
            before = row["music"][: match.start()]
            if not NEGATION_NEAR.search(before):
                early_music_warnings.append(row["scene_id"])

    dialogue_rows = [row for row in rows if row["mode"] == "dialogue_forward"]
    dialogue_protected = sum(1 for row in dialogue_rows if re.search(r"dialogue|close|intelligible|sparse|practical", row["dialogue_priority"]))
    action_rows = [row for row in rows if row["mode"] == "action_or_event_dense"]
    action_with_silence = sum(1 for row in action_rows if ACTION_SILENCE_TERMS.search(row["silence"] + "\n" + row["music"]))

    motif_recurs = bool(motif_values and first["motif"] and final["motif"] and (first["motif"] == final["motif"] or len(set(re.findall(r"[a-z0-9]+", first["motif"])) & set(re.findall(r"[a-z0-9]+", final["motif"]))) >= 2))
    motif_transforms = bool(re.search(r"transform|return|resolve|open|share|communal|home|contact|consent|recognition|chosen|free", final_text))

    checks = {
        "mode_intent_is_explicit_or_inferable_for_every_scene": all(row["mode"] for row in rows),
        "explicit_mode_intent_coverage_is_high": sum(1 for row in rows if row["explicit_mode"]) / len(rows) >= 0.75,
        "sound_modes_vary_across_pressure_and_reconsolidation": len(set(modes)) >= 2,
        "music_intents_do_not_repeat_as_a_template": len(music_values) == len(rows) and music_duplicate < 0.75,
        "negative_space_is_specific_not_repeated": len(silence_values) == len(rows) and silence_duplicate < 0.75,
        "music_does_not_command_triumph_before_change_is_behavioral": not early_music_warnings and not GENERIC_MUSIC_TERMS.search(all_sound_text),
        "dialogue_forward_scenes_protect_intelligibility": not dialogue_rows or dialogue_protected / len(dialogue_rows) >= 0.75,
        "action_scenes_use_decisive_silence_or_negative_space": not action_rows or action_with_silence / len(action_rows) >= 0.6,
        "loud_peak_has_later_reconsolidation": last_action < 0 or last_action < len(rows) - 1,
        "final_scene_returns_to_relational_or_material_resolution_sound": bool(QUIET_RESOLUTION_TERMS.search(final_text)),
        "sonic_subject_is_explicit_for_every_scene": all(row["sonic_subject"] for row in rows),
        "vulnerable_sound_is_named_beneath_pressure": all(VULNERABLE_AUDIBILITY_TERMS.search(row["sonic_subject"] + chr(10) + row["vulnerable_audibility"] + chr(10) + row["silence"]) for row in rows),
        "post_drop_aftermath_proof_is_material_and_emotional": all(
            (not has_dynamic_drop(row["music"] + chr(10) + row["silence"]))
            or (AFTERMATH_TIME_TERMS.search(row["post_drop_aftermath_proof"]) and AFTERMATH_MATERIAL_TERMS.search(row["post_drop_aftermath_proof"]) and AFTERMATH_PROOF_TERMS.search(row["post_drop_aftermath_proof"]))
            for row in rows
        ),
        "dynamic_drops_reframe_relation_not_only_procedure": all(
            has_relational_reframe(row["post_dynamic_drop_reframe"] + chr(10) + row["music"] + chr(10) + row["silence"])
            for row in rows
            if has_dynamic_drop(row["music"] + chr(10) + row["silence"])
        ),
        "motif_recurs_and_transforms_in_the_ending": bool(motif_values) and motif_recurs and motif_transforms,
    }
    labels = {
        "mode_intent_is_explicit_or_inferable_for_every_scene": "some scenes cannot be assigned a sound mode",
        "explicit_mode_intent_coverage_is_high": "most scenes lack explicit sound mode intent; the sonic arc is being inferred instead of directed",
        "sound_modes_vary_across_pressure_and_reconsolidation": "sound modes do not vary enough across pressure, testimony/proof, action, and reconsolidation",
        "music_intents_do_not_repeat_as_a_template": "music-function text repeats as a template instead of evolving with power, proof, and recognition",
        "negative_space_is_specific_not_repeated": "silence/negative-space descriptions repeat or are missing; each scene needs a distinct acoustic job",
        "music_does_not_command_triumph_before_change_is_behavioral": "music declares triumph/heroism before behavior proves it, or uses generic wallpaper language",
        "dialogue_forward_scenes_protect_intelligibility": "dialogue-forward scenes do not explicitly protect close intelligibility beneath room/crowd texture",
        "action_scenes_use_decisive_silence_or_negative_space": "action scenes lack decisive silence, breath, click, pause, or negative space around causality",
        "loud_peak_has_later_reconsolidation": "the loudest/action peak is not followed by quieter testimony, contact, or consequence space",
        "final_scene_returns_to_relational_or_material_resolution_sound": "final sound design does not return to breath/contact/home/community/environmental resolution",
        "sonic_subject_is_explicit_for_every_scene": "each scene must state whether the mix is listening to a vulnerable body/bond, proof object, crowd/system, or machine rather than only naming a mood",
        "vulnerable_sound_is_named_beneath_pressure": "breath, voice, cry, contact, object, creature/child, or material evidence must remain audible beneath pressure instead of being swallowed by spectacle",
        "post_drop_aftermath_proof_is_material_and_emotional": "the first seconds after a dynamic drop must name concrete material/body evidence and what emotional consequence it proves, not merely the end of danger",
        "dynamic_drops_reframe_relation_not_only_procedure": "post-pressure dynamic drops must reveal recognition, cost, care, or belonging rather than merely marking mission/system completion",
        "motif_recurs_and_transforms_in_the_ending": "the sonic motif does not recur early and transform into the ending's changed meaning",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "scene_modes": [{"scene_id": row["scene_id"], "mode": row["mode"], "explicit_mode": row["explicit_mode"]} for row in rows],
        "mode_counts": dict(Counter(modes)),
        "music_template_duplicate_ratio": round(music_duplicate, 3),
        "negative_space_duplicate_ratio": round(silence_duplicate, 3),
        "craft_rule": "A professional sound arc is shaped, not merely loud. Music must evolve with power/proof/recognition, negative space must have scene-specific jobs, action needs decisive silence, dialogue-forward scenes need protected intelligibility, and the ending must transform the recurring motif into relational/material resolution.",
    }

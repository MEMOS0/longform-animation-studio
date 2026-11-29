"""Evidence-informed sound-envelope planning and validation.

The reference envelopes are descriptive craft heuristics from analyzed market
examples, not retention/CTR targets. The correct sound distribution follows the
story's evidence system: testimony, care labor, creature action, ecological
procedure, investigation, or serial migration.
"""
from __future__ import annotations

import re
from typing import Any

ACTION_TERMS = re.compile(r"battle|attack|chase|rescue|explosion|storm|fire|flood|creature|army|war|crash|run|escape|threat|monster|fight|combat|collision", re.I)
SPARSE_TERMS = re.compile(r"silence|silent|quiet|near-silent|negative space|sparse|breath|room tone|withhold|drop", re.I)
PROCEDURAL_TERMS = re.compile(r"ledger|proof|evidence|record|receipt|timestamp|witness|measurement|archive|testimony|confession|hearing|document|photograph", re.I)

ARCHETYPES = {
    "social_test_melodrama": {
        "label": "contemporary caregiving/class melodrama",
        "dominant_modes": {"dialogue_forward", "mixed"},
        "minimum_dialogue_or_mixed_ratio": 0.70,
        "loud_allowed": "public exposure, irreversible confrontation, social punishment",
        "quiet_required": "consent, recognition, boundary testimony, care knowledge, aftermath",
        "rule": "Dialogue carries status revelation and consent; sound intensity marks exposure/consequence rather than decorative action.",
    },
    "creature_economic_melodrama": {
        "label": "creature-care economic melodrama",
        "dominant_modes": {"mixed", "dialogue_forward"},
        "minimum_dialogue_or_mixed_ratio": 0.60,
        "loud_allowed": "commodification threat, rescue, public accusation, infrastructure consequence",
        "quiet_required": "first touch, fear/trust, consent, proof assembly, non-possessive ending",
        "rule": "Alternate labor/care dialogue with creature/object texture; keep proof and consent quiet enough to be exact.",
    },
    "compressed_creature_survival": {
        "label": "visual-first compressed creature survival",
        "dominant_modes": {"action_or_event_dense", "mixed", "sparse_reconsolidation"},
        "minimum_dialogue_or_mixed_ratio": 0.0,
        "loud_allowed": "predator threat, escape, weather, mechanical failure, rescue",
        "quiet_required": "animal care, reciprocal trust, object reuse, aftermath",
        "rule": "Action can dominate, but dialogue islands and quiet care must explain moral differentiation and consequence.",
    },
    "transformation_romance": {
        "label": "transformation romance / social performance",
        "dominant_modes": {"dialogue_forward", "mixed"},
        "minimum_dialogue_or_mixed_ratio": 0.65,
        "loud_allowed": "public performance, exposure, family/social confrontation",
        "quiet_required": "gaze inversion, consent repair, memory debt, recognition, chosen closure",
        "rule": "Social performance may be loud, but recognition and consent repair need controlled quiet.",
    },
    "default": {
        "label": "general long-form drama",
        "dominant_modes": {"mixed", "dialogue_forward"},
        "minimum_dialogue_or_mixed_ratio": 0.55,
        "loud_allowed": "irreversible threat, public exposure, rescue, confrontation",
        "quiet_required": "confession, moral choice, consent, aftermath",
        "rule": "Use loudness only for irreversible change; preserve sonic room for testimony and consequence.",
    },
}


def _scene_text(scene: dict[str, Any]) -> str:
    return " ".join(str(x or "") for x in [
        scene.get("objective"), scene.get("conflict"), scene.get("turn"),
        (scene.get("visual_action") or {}).get("first_image"), (scene.get("visual_action") or {}).get("final_image"),
        (scene.get("sound_design") or {}).get("music_function"), (scene.get("sound_design") or {}).get("silence_or_negative_space"),
    ]).lower()


def classify_scene_sound_mode(scene: dict[str, Any]) -> str:
    explicit = str((scene.get("sound_design") or {}).get("mode_intent") or "").strip()
    if explicit in {"action_or_event_dense", "dialogue_forward", "sparse_reconsolidation", "mixed"}:
        return explicit
    exchange = (scene.get("dialogue_design") or {}).get("spoken_exchange") or []
    turns = [turn for turn in exchange if isinstance(turn, dict) and str(turn.get("line") or "").strip()]
    text = _scene_text(scene)
    action = bool(ACTION_TERMS.search(text))
    sparse = bool(SPARSE_TERMS.search(text))
    procedural = bool(PROCEDURAL_TERMS.search(text))
    if action and len(turns) <= 2 and not procedural:
        return "action_or_event_dense"
    if sparse and len(turns) <= 2:
        return "sparse_reconsolidation"
    if len(turns) >= 3:
        return "dialogue_forward"
    return "mixed"


def evaluate_sound_envelope_plan(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    contract = premise.get("channel_contract") or "default"
    archetype = ARCHETYPES.get(contract, ARCHETYPES["default"])
    rows = []
    for scene in scenes:
        mode = classify_scene_sound_mode(scene)
        rows.append({
            "scene_id": scene.get("scene_id"),
            "mode": mode,
            "dialogue_turns": len((scene.get("dialogue_design") or {}).get("spoken_exchange") or []),
            "objective": scene.get("objective"),
        })
    count = max(1, len(rows))
    mode_counts: dict[str, int] = {}
    for row in rows:
        mode_counts[row["mode"]] = mode_counts.get(row["mode"], 0) + 1
    dialogue_or_mixed = (mode_counts.get("dialogue_forward", 0) + mode_counts.get("mixed", 0)) / count
    warnings: list[str] = []
    strengths: list[str] = []
    if rows and len(set(row["mode"] for row in rows)) == 1:
        only_mode = rows[0]["mode"]
        if only_mode in {"action_or_event_dense", "sparse_reconsolidation"}:
            warnings.append("all scenes fall into one inferred sound mode; plan contrast between pressure, proof, action, and reconsolidation")
    if archetype["minimum_dialogue_or_mixed_ratio"] and dialogue_or_mixed < archetype["minimum_dialogue_or_mixed_ratio"]:
        warnings.append(f"{archetype['label']} usually needs more dialogue/mixed sonic space for testimony, consent, labor, or procedure")
    action_positions = [i for i, row in enumerate(rows) if row["mode"] == "action_or_event_dense"]
    if action_positions:
        last_action = action_positions[-1]
        if not any(row["mode"] in {"sparse_reconsolidation", "dialogue_forward", "mixed"} for row in rows[last_action + 1:]):
            warnings.append("the final loud/action movement has no later sonic reconsolidation or testimony space")
    if rows and rows[-1]["mode"] == "action_or_event_dense" and contract != "compressed_creature_survival":
        warnings.append("final scene is action/event-dense; relational or institutional endings generally need aftermath, consent, or communal consequence space")
    quiet_text = " ".join(str((scene.get("sound_design") or {}).get("silence_or_negative_space") or "") for scene in scenes).lower()
    if scenes and not re.search(r"silence|quiet|thin|drop|negative space|breath|room tone", quiet_text):
        warnings.append("no explicit quiet/negative-space allocation; loudness cannot mark power transitions if everything stays dense")
    if mode_counts.get("sparse_reconsolidation") or re.search(r"quiet|silence|near-silent|negative space", quiet_text):
        strengths.append("quiet/reconsolidation space is explicit")
    if mode_counts.get("dialogue_forward"):
        strengths.append("dialogue-forward testimony/negotiation space is explicit")
    if len(set(row["mode"] for row in rows)) >= 3:
        strengths.append("sound modes alternate across action, dialogue/mixed, and quiet space")
    score = max(0.0, 1.0 - len(warnings) * 0.18) if scenes else 0.0
    return {
        "score_0_to_1": round(score, 2),
        "contract": contract,
        "reference_archetype": archetype["label"],
        "planning_rule": archetype["rule"],
        "loud_allowed": archetype["loud_allowed"],
        "quiet_required": archetype["quiet_required"],
        "scene_modes": rows,
        "mode_counts": mode_counts,
        "dialogue_or_mixed_ratio": round(dialogue_or_mixed, 3),
        "warnings": warnings,
        "strengths": strengths,
        "evidence_boundary": "Reference envelopes are descriptive within-video craft evidence, not audience-response causality or retention targets. Validate against scene intent and actual generated audio later.",
    }

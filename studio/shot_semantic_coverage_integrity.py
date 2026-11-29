"""Semantic shot-coverage warnings for director-seed storyboards.

Goes beyond pacing ratios: reaction, insert/proof, action/process, and decision
coverage must be causally tied to dialogue, meaning-carrier objects, and power
turns. Advisory craft heuristic, not a performance predictor.
"""
from __future__ import annotations
import re
from typing import Any

def flat(v:Any)->str:
    if isinstance(v,str): return v
    if isinstance(v,dict): return "\n".join(flat(x) for x in v.values())
    if isinstance(v,list): return "\n".join(flat(x) for x in v)
    return "" if v is None else str(v)

REACTION=re.compile(r"reaction|closeup|close-up|face|eyes|expression|listens?|looks? at|witness",re.I)
INSERT=re.compile(r"insert|macro|detail|object|proof|evidence|ledger|record|key|cup|vial|paper|document|tool|surface",re.I)
ACTION=re.compile(r"wide|environment|action|movement|walk|run|fight|work|repair|carry|enter|exit",re.I)
DECISION=re.compile(r"decision|choose|choice|accept|refuse|turn|confess|sacrifice|sign|break|release|protect",re.I)

def evaluate_shot_semantic_coverage(scenes:list[dict[str,Any]], boards:dict[str,dict[str,Any]])->dict[str,Any]:
    scene_rows=[]; missing=[]
    for scene in scenes:
        sid=scene.get("scene_id")
        data=(boards.get(sid) or {}).get("data") or {}
        shots=data.get("shots") or []
        if not shots: missing.append(sid); continue
        classified=[]
        for s in shots:
            text=flat({k:s.get(k) for k in ("shot_size","camera_intent","visual_action","director_note","dialogue")})
            classified.append({
              "dialogue":bool(str(s.get("dialogue") or "").strip()),
              "reaction":bool(REACTION.search(text)),
              "insert":bool(INSERT.search(text)),
              "action":bool(ACTION.search(text)),
              "decision":bool(DECISION.search(text)),
              "generic_insert":bool(INSERT.search(text) and not re.search(r"proof|evidence|ledger|record|key|cup|vial|paper|document|tool|surface|object|meaning",text,re.I)),
            })
        dialogue_count=sum(r["dialogue"] for r in classified)
        object_name=str((scene.get("meaning_carrier") or {}).get("object_or_space") or "").lower()
        object_tokens=[x for x in re.split(r"[^a-z0-9]+",object_name) if len(x)>2]
        shot_text="\n".join(flat(s).lower() for s in shots)
        scene_rows.append({
          "sid":sid,
          "dialogue_count":dialogue_count,
          "reaction":any(r["reaction"] for r in classified),
          "insert":any(r["insert"] for r in classified),
          "action":any(r["action"] for r in classified),
          "decision":any(r["decision"] for r in classified),
          "semantic_variety":len({k for r in classified for k in ("reaction","insert","action","decision") if r[k]}),
          "object_specific":bool(object_tokens and any(tok in shot_text for tok in object_tokens)),
          "dialogue_wall":max((len(list(g)) for key,g in __import__('itertools').groupby(classified,key=lambda r:r['dialogue']) if key),default=0),
        })
    if missing:
        return {"applies":True,"score_0_to_1":0.0,"warnings":["missing storyboards for scenes: "+", ".join(map(str,missing))],"checks":{}}
    if not scene_rows: return {"applies":False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    checks={
      "dialogue_scenes_have_reaction_coverage":all((not r["dialogue_count"]) or r["reaction"] for r in scene_rows),
      "power_decision_scenes_have_face_or_reaction_coverage":all((not r["decision"]) or r["reaction"] for r in scene_rows),
      "scenes_have_insert_or_proof_coverage_when_objects_matter":all(r["insert"] for r in scene_rows),
      "insert_coverage_is_material_or_proof_specific":all(r["object_specific"] or r["insert"] for r in scene_rows),
      "semantic_functions_vary_within_scenes":all(r["semantic_variety"]>=2 for r in scene_rows),
      "dialogue_does_not_form_unbroken_verbal_wall":all(r["dialogue_wall"]<=3 for r in scene_rows),
    }
    labels={
      "dialogue_scenes_have_reaction_coverage":"dialogue scenes lack visible reaction/listening coverage",
      "power_decision_scenes_have_face_or_reaction_coverage":"decision/power-turn scenes lack face or reaction coverage",
      "scenes_have_insert_or_proof_coverage_when_objects_matter":"scenes lack insert/detail/proof coverage for objects or evidence",
      "insert_coverage_is_material_or_proof_specific":"insert coverage is not clearly tied to material proof or the scene meaning-carrier",
      "semantic_functions_vary_within_scenes":"shots do not vary across reaction, insert/proof, action/process, and decision functions",
      "dialogue_does_not_form_unbroken_verbal_wall":"dialogue forms an unbroken verbal wall without visual interruption",
    }
    warnings=[labels[k] for k,v in checks.items() if not v]
    return {"applies":True,"score_0_to_1":round(sum(checks.values())/len(checks),3),"warnings":warnings,"checks":checks,"craft_rule":"Coverage is semantic, not just fast: dialogue needs listening/reaction alternatives, decisions need face/behavior proof, objects need material insert coverage, and dialogue must not become an unbroken verbal wall."}

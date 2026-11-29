"""Audience-reorientation warnings for time jumps and compressed chronology.

Transparent craft heuristic, not a performance predictor. When a scene leap
compresses time, the audience needs visible consequence, place/time anchoring,
and a live unresolved question rather than exposition-only teleporting.
"""
from __future__ import annotations
import re
from typing import Any

def flatten(v: Any) -> str:
    if isinstance(v,str): return v
    if isinstance(v,dict): return "\n".join(flatten(x) for x in v.values())
    if isinstance(v,list): return "\n".join(flatten(x) for x in v)
    return "" if v is None else str(v)

TIME_RE=re.compile(r"years? later|months? later|weeks? later|days? later|next morning|that night|meanwhile|time jump|timejump|epilogue|flash-forward|flash forward",re.I)
ANCHOR_RE=re.compile(r"morning|night|dawn|dusk|winter|spring|summer|autumn|rain|snow|light|clock|calendar|season|older|grown|aged|new|same room|same place|threshold|door|window|road|village|city|capital|home",re.I)
CONSEQUENCE_RE=re.compile(r"consequence|aftermath|because|after|wound|scar|ruin|damaged?|broken|missing|empty|evidence|proof|cost|debt|loss|changed|still|now",re.I)
QUESTION_RE=re.compile(r"question|whether|will|can|who|what|why|how|unanswered|unresolved|must|still lacks|not yet|before",re.I)

def evaluate_time_jump_reorientation(premise:dict[str,Any], architecture:dict[str,Any], scenes:list[dict[str,Any]])->dict[str,Any]:
    rows=[]
    for i,scene in enumerate(scenes):
        text=flatten(scene).lower()
        if i==0 or not TIME_RE.search(text): continue
        entry=flatten((scene.get("edit_hook") or {}).get("entry_hook") or "").lower()
        visual=flatten(scene.get("visual_action") or {}).lower()
        rows.append({
            "scene_id":scene.get("scene_id",str(i+1)),
            "has_time_anchor":bool(TIME_RE.search(entry+visual) or ANCHOR_RE.search(entry+visual)),
            "has_visible_consequence":bool(CONSEQUENCE_RE.search(entry+visual)),
            "has_live_question":bool(QUESTION_RE.search(entry)),
        })
    if not rows: return {"applies":False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    checks={
      "every_time_jump_has_place_or_time_anchor":all(r["has_time_anchor"] for r in rows),
      "every_time_jump_reorientsthrough_visible_consequence":all(r["has_visible_consequence"] for r in rows),
      "every_time_jump_preserves_a_live_dramatic_question":all(r["has_live_question"] for r in rows),
      "time_jumps_do_not_cluster_without_reorientation":len(rows)<3 or all(sum(r.values())-1>=2 for r in rows),
    }
    labels={
      "every_time_jump_has_place_or_time_anchor":"time-jump entries lack concrete place/time/age/light anchors",
      "every_time_jump_reorientsthrough_visible_consequence":"time-jump entries do not visibly orient through prior consequence",
      "every_time_jump_preserves_a_live_dramatic_question":"time-jump entries do not preserve a live unresolved dramatic question",
      "time_jumps_do_not_cluster_without_reorientation":"multiple time jumps cluster without adequate audience reorientation",
    }
    warnings=[labels[k] for k,v in checks.items() if not v]
    return {"applies":True,"score_0_to_1":round(sum(checks.values())/len(checks),3),"warnings":warnings,"checks":checks,"time_jump_scenes":[r["scene_id"] for r in rows]}

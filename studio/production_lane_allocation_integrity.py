"""Production-cost lane allocation warnings.

Checks that draft/mid/hero generation lanes follow dramatic and technical need,
not habit. Advisory planning heuristic; never authorization to spend.
"""
from __future__ import annotations
import re
from typing import Any

def flat(v:Any)->str:
    if isinstance(v,str): return v
    if isinstance(v,dict): return "\n".join(flat(x) for x in v.values())
    if isinstance(v,list): return "\n".join(flat(x) for x in v)
    return "" if v is None else str(v)

def evaluate_production_lane_allocation(boards:dict[str,dict[str,Any]], prompt_shots:dict[str,dict[str,Any]]|None=None)->dict[str,Any]:
    shots=[]
    for board in boards.values():
        shots.extend(((board.get("data") or {}).get("shots") or []))
    if not shots: return {"applies":False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    valid={"draft","mid","hero"}
    rows=[]
    for s in shots:
        text=flat(s).lower(); lane=s.get("generation_lane")
        rows.append({
          "lane":lane,
          "hero":lane=="hero",
          "duration_seconds":float(s.get("duration_seconds") or 0),
          "dialogue":bool(str(s.get("dialogue") or "").strip()),
          "reaction":bool(re.search(r"reaction|closeup|face|listening|witness",text)),
          "proof":bool(re.search(r"proof|evidence|object|insert|macro|detail|meaning_carrier",text)),
          "spectacle":bool(re.search(r"creature|dragon|battle|crowd|flight|magic|transformation|action|wide|environment|final image|payoff",text)),
          "deps":list(s.get("continuity_dependencies") or []),
          "prompt":(prompt_shots or {}).get(s.get("shot_id"),{}),
        })
    total=len(rows); hero=sum(r["hero"] for r in rows); lanes={r["lane"] for r in rows}
    lane_seconds={lane:round(sum(r["duration_seconds"] for r in rows if r["lane"]==lane),2) for lane in sorted(lanes)}
    total_seconds=round(sum(r["duration_seconds"] for r in rows),2)
    hero_seconds=lane_seconds.get("hero",0.0)
    hero_rows=[r for r in rows if r["hero"]]
    simple_hero=[r for r in hero_rows if r["dialogue"] and r["reaction"] and not r["spectacle"] and not r["proof"]]
    spectacle_or_payoff=sum(1 for r in hero_rows if r["spectacle"] or r["proof"])
    hero_missing_deps=sum(1 for r in hero_rows if len(r["deps"])<3)
    prompt_missing=sum(1 for r in hero_rows if prompt_shots is not None and not r["prompt"])
    checks={
      "lane_values_are_valid":all(r["lane"] in valid for r in rows),
      "at_least_two_cost_lanes_are_used":len(lanes & valid)>=2,
      "hero_lane_is_minority_not_default":0<hero<=max(1,int(total*.25)),
      "hero_lane_seconds_are_not_default":not total_seconds or 0<hero_seconds<=total_seconds*.35,
      "hero_lane_concentrates_on_spectacle_proof_or_payoff":not hero_rows or spectacle_or_payoff/len(hero_rows)>=.6,
      "simple_dialogue_reaction_is_not_hero_by_default":len(simple_hero)<=max(1,int(hero*.2)),
      "hero_shots_carry_continuity_dependencies":hero_missing_deps==0,
      "hero_prompts_exist_when_manifest_loaded":prompt_missing==0,
    }
    labels={
      "lane_values_are_valid":"generation lane values must be draft, mid, or hero",
      "at_least_two_cost_lanes_are_used":"lane allocation does not separate cheap blocking from higher-cost shots",
      "hero_lane_is_minority_not_default":"hero lane is absent or too common; expensive generation risks becoming default",
      "hero_lane_seconds_are_not_default":"hero-lane seconds are absent or exceed the advisory minority budget even when hero shot count looks acceptable",
      "hero_lane_concentrates_on_spectacle_proof_or_payoff":"hero lane is not concentrated on spectacle, proof inserts, or payoff shots",
      "simple_dialogue_reaction_is_not_hero_by_default":"simple dialogue/reaction coverage is consuming hero-lane budget",
      "hero_shots_carry_continuity_dependencies":"hero shots lack sufficient continuity dependencies before expensive generation",
      "hero_prompts_exist_when_manifest_loaded":"hero shots are missing production prompts in the loaded manifest",
    }
    warnings=[labels[k] for k,v in checks.items() if not v]
    return {"applies":True,"score_0_to_1":round(sum(checks.values())/len(checks),3),"warnings":warnings,"checks":checks,"lane_counts":{x:sum(1 for r in rows if r['lane']==x) for x in sorted(lanes)},"lane_seconds":lane_seconds,"total_planned_seconds":total_seconds,"craft_rule":"Hero spend must follow dramatic/technical need: spectacle, proof-critical inserts, and payoff images; ordinary dialogue/reaction coverage stays draft or mid unless continuity demands otherwise. Evaluate both shot count and planned seconds because a few long hero shots can consume more budget than many short ones."}

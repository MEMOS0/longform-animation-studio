"""Storyboard continuity-dependency specificity and consistency checks."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

GENERIC_ONLY = {"protagonist_face_costume", "location_geography", "relationship_continuity", "meaning_carrier_continuity", "sound_motif_continuity"}
OBJECT_TERMS = re.compile(r"object|proof|evidence|ledger|record|key|cup|vial|form|paper|tool|macro|insert|final_image", re.I)
FACE_TERMS = re.compile(r"closeup|reaction|decision|evidence reaction", re.I)
SPACE_TERMS = re.compile(r"wide|environment|vertical|action|consequence|final image", re.I)


def evaluate_storyboard_continuity_dependencies(boards: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows=[]; warnings=[]
    if not boards:
        return {"applies":False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    for sid, wrapped in sorted(boards.items()):
        board=wrapped.get('data') if isinstance(wrapped,dict) and isinstance(wrapped.get('data'),dict) else wrapped
        shots=(board or {}).get('shots') or []
        if not shots: continue
        dep_sets=[]; missing=[]; generic_only=[]; object_missing=[]; face_missing=[]; space_missing=[]; dialogue_missing=[]
        for shot in shots:
            deps=list(shot.get('continuity_dependencies') or [])
            dep_sets.append(tuple(deps))
            if not deps: missing.append(shot.get('shot_id'))
            if deps and set(deps).issubset(GENERIC_ONLY): generic_only.append(shot.get('shot_id'))
            text=' '.join(str(shot.get(k) or '') for k in ['shot_size','visual_action','sound_design'])
            if OBJECT_TERMS.search(text) and not any(('meaning_carrier:' in d or 'proof_object' in d) for d in deps): object_missing.append(shot.get('shot_id'))
            if FACE_TERMS.search(str(shot.get('shot_size') or '').lower()) and not any('face_microexpression' in d or 'performance' in d for d in deps): face_missing.append(shot.get('shot_id'))
            if SPACE_TERMS.search(str(shot.get('shot_size') or '').lower()) and not any('location_geography' in d or 'spatial_status' in d for d in deps): space_missing.append(shot.get('shot_id'))
            if str(shot.get('dialogue') or '').strip() and not any('relationship_distance' in d or 'performance' in d for d in deps): dialogue_missing.append(shot.get('shot_id'))
        duplicate=Counter(dep_sets).most_common(1)[0][1]/len(dep_sets)
        rows.append({'scene_id':sid,'shot_count':len(shots),'dependency_duplicate_ratio':round(duplicate,3),'missing':missing,'generic_only':generic_only,'object_missing':object_missing,'face_missing':face_missing,'space_missing':space_missing,'dialogue_missing':dialogue_missing})
        if missing: warnings.append(f'{sid}: shots missing continuity dependencies')
        if duplicate>.65: warnings.append(f'{sid}: dependency sets repeat as a template across shots')
        if generic_only: warnings.append(f'{sid}: some shots use only generic placeholder dependencies')
        if object_missing: warnings.append(f'{sid}: object/proof shots lack object-surface or meaning-carrier dependencies')
        if face_missing: warnings.append(f'{sid}: reaction/decision shots lack face/performance continuity dependencies')
        if space_missing: warnings.append(f'{sid}: wide/action/spatial shots lack geography/power-map dependencies')
        if dialogue_missing: warnings.append(f'{sid}: dialogue shots lack relationship/eyeline/performance dependencies')
    total=max(1,len(rows))
    failed=len({w.split(':',1)[0] for w in warnings})
    score=max(0.0,1.0-failed/total*.45-len(warnings)*.025)
    checks={
      'every_shot_declares_dependencies': not any(r['missing'] for r in rows),
      'dependency_sets_vary_by_shot_function': not any(r['dependency_duplicate_ratio']>.65 for r in rows),
      'dependencies_are_specific_not_placeholder_only': not any(r['generic_only'] for r in rows),
      'object_proof_shots_carry_material_dependencies': not any(r['object_missing'] for r in rows),
      'reaction_decision_shots_carry_performance_dependencies': not any(r['face_missing'] for r in rows),
      'spatial_shots_carry_geography_power_dependencies': not any(r['space_missing'] for r in rows),
      'dialogue_shots_carry_relationship_performance_dependencies': not any(r['dialogue_missing'] for r in rows),
    }
    return {'applies':True,'score_0_to_1':round(score,3),'warnings':warnings,'checks':checks,'scenes':rows,'craft_rule':'Continuity dependencies must be shot-function-specific: object/proof shots carry material state, closeups carry face/performance, wides carry geography/power maps, dialogue carries eyeline/relationship distance, and recurring assets remain stable without one generic dependency list pasted onto every shot.'}

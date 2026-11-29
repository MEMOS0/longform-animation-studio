"""Screenplay prose/readability integrity for generated working drafts."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .screenplay_renderer import render_screenplay

ABSTRACT_ACTION = re.compile(r"feels|feeling|emotion|theme|power shift|meaning altered|controlled attention|resolved tension", re.I)
BEHAVIOR = re.compile(r"lift|cross|sit|open|close|place|turn|hold|touch|hide|shield|work|measure|carry|step|enter|leave|look|point|accept|refuse|guide|kneel|walk|drop|repair|feed|protect|use|try|tries|warn|notice|display|speak|reach|expose|offer|make|shift|set|block|move|break|pull|meet|becomes visible", re.I)
GENERIC_SOUND = re.compile(r"object resonance|public silence|communal movement|breath, object contact|tool contact, footstep|crowd texture, cutlery", re.I)


def _norm(x: Any) -> str: return re.sub(r"\s+", " ", str(x or "").strip().lower())

def evaluate_screenplay_prose_integrity(premise: dict[str, Any], scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes: return {"applies":False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    text=render_screenplay(premise,scenes)
    sections=re.split(r"\n## S",text)[1:]
    action_lines=[]; sound_lines=[]; parentheticals=[]; dialogue_lines=[]; rhythm_lines=[]
    for scene in scenes:
        rhythm_lines.append(_norm((scene.get('dialogue_design') or {}).get('scene_rhythm')))
        for turn in (scene.get('dialogue_design') or {}).get('spoken_exchange') or []:
            action_lines.append(_norm(turn.get('action')))
            sound_lines.append(_norm(turn.get('room_sound')))
            parentheticals.append(_norm(str(turn.get('delivery') or '').split(';')[0]))
            dialogue_lines.append(_norm(turn.get('line')))
    def dup(vals):
        vals=[v for v in vals if v]
        return Counter(vals).most_common(1)[0][1]/len(vals) if vals else 1.0
    action_dup=dup(action_lines);sound_dup=dup(sound_lines);delivery_dup=dup(parentheticals);line_dup=dup(dialogue_lines);rhythm_dup=dup(rhythm_lines)
    concrete=sum(1 for x in action_lines if BEHAVIOR.search(x) and not ABSTRACT_ACTION.search(x))/max(1,len(action_lines))
    sound_specific=sum(1 for x in sound_lines if len(set(re.findall(r'[a-z]+',x)))>=6)/max(1,len(sound_lines))
    section_quality=[]
    for sec in sections:
      body=sec.lower()
      section_quality.append('final image' in body and 'exit hook:' in body and ('sound —' in body or 'sound space' in body))
    checks={
      'action_lines_are_behavioral_not_abstract': concrete>=.75,
      'action_lines_do_not_repeat_across_scenes': action_dup<.35,
      'room_sound_lines_are_scene_specific': sound_dup<.35 and sound_specific>=.75,
      'delivery_parentheticals_vary_by_scene_and_power': delivery_dup<.5,
      'dialogue_lines_do_not_repeat': line_dup<.25,
      'scene_rhythm_not_identical_across_film': rhythm_dup<.75,
      'screenplay_sections_include_image_sound_and_hook': sum(section_quality)/len(section_quality)>=.9 if section_quality else False,
      'screenplay_has_scene_prose_not_only_metadata': len(re.findall(r'\n[A-Z][A-Z\s\'\-]+\n\(',text))>=sum(1 for scene in scenes for turn in (scene.get('dialogue_design') or {}).get('spoken_exchange') or []),
    }
    labels={
      'action_lines_are_behavioral_not_abstract':'action prose uses abstract emotion/power language instead of visible behavior',
      'action_lines_do_not_repeat_across_scenes':'action prose repeats across scenes as template writing',
      'room_sound_lines_are_scene_specific':'room-sound prose repeats or lacks enough specific acoustic detail',
      'delivery_parentheticals_vary_by_scene_and_power':'delivery parentheticals repeat instead of tracking changing power/listening',
      'dialogue_lines_do_not_repeat':'dialogue lines repeat across scenes',
      'scene_rhythm_not_identical_across_film':'scene rhythm descriptions are identical across the film',
      'screenplay_sections_include_image_sound_and_hook':'screenplay sections omit image, sound, or exit-hook consequence fields',
      'screenplay_has_scene_prose_not_only_metadata':'screenplay does not render the designed spoken turns into speaker/action prose',
    }
    warnings=[label for k,label in labels.items() if not checks[k]]
    score=sum(1 for ok in checks.values() if ok)/len(checks)
    return {'applies':True,'score_0_to_1':round(score,3),'warnings':warnings,'checks':checks,'duplicate_ratios':{'action':round(action_dup,3),'room_sound':round(sound_dup,3),'delivery':round(delivery_dup,3),'dialogue':round(line_dup,3),'rhythm':round(rhythm_dup,3)},'craft_rule':'A generated screenplay draft must read as scene prose, not metadata slots: visible behavior, scene-specific acoustics, varied delivery/listening, non-repeated dialogue, distinct rhythm, and clear image/sound/hook consequences.'}

"""Edit-hook causal chain integrity."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

GENERIC_HOOK = re.compile(r"what happens next|what will happen|will she survive|can she succeed|to be continued|what now", re.I)
CONSEQUENCE_TERMS = re.compile(r"consequence|after|because|cost|visible|prior|previous|unanswered|result|while|remains|before|until", re.I)
CLOSURE_TERMS = re.compile(r"answer|repay|resolve|repair|restore|transform|chosen|home|community|consent|dignity|truth|belonging", re.I)
SPECIFIC_TERMS = re.compile(r"object|proof|trust|power|audience|trap|timeline|public|repair|home|work|safety|witness|question|spatial|economic|creature|consent|authority|detail|shame|guilt|kindness|suffering|profit|worth", re.I)


def _norm(v: Any) -> str: return str(v or '').strip().lower()
def _salient(text: str) -> set[str]: return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w)>=4 and w not in {'what','will','does','can','the','and','that','with','before','after','while','whose','whom'}}

def evaluate_edit_hook_causality(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenes: return {"applies": False,"score_0_to_1":1.0,"warnings":[],"checks":{}}
    rows=[]
    for s in scenes:
        hook=s.get('edit_hook') or {}
        rows.append({'scene_id':s.get('scene_id'),'entry':_norm(hook.get('entry_hook')),'exit':_norm(hook.get('exit_hook')),'objective':_norm(s.get('objective')),'turn':_norm(s.get('turn')),'first':_norm((s.get('visual_action') or {}).get('first_image')),'final':_norm((s.get('visual_action') or {}).get('final_image'))})
    entries=[r['entry'] for r in rows]; exits=[r['exit'] for r in rows]
    entry_dup=Counter(entries).most_common(1)[0][1]/len(entries)
    exit_dup=Counter(exits).most_common(1)[0][1]/len(exits)
    boundaries=[]
    for prev,nxt in zip(rows,rows[1:]):
        hook_words=_salient(prev['exit'])
        consequence_words=_salient(prev['turn']+' '+prev['final'])
        entry_words=_salient(nxt['entry'])
        develops=bool(hook_words & entry_words) and bool(consequence_words & entry_words or CONSEQUENCE_TERMS.search(nxt['entry']))
        boundaries.append(develops)
    eventual=[]
    for i,row in enumerate(rows[:-1]):
        hook_words=_salient(row['exit'])
        future=' '.join((r['objective']+' '+r['turn']+' '+r['entry']+' '+r['final']) for r in rows[i+1:])
        eventual.append(bool(hook_words & _salient(future)))
    final_exit=rows[-1]['exit']
    checks={
      'every_scene_has_entry_and_exit_hooks': all(r['entry'] and r['exit'] for r in rows),
      'entry_hooks_reorient_to_prior_consequence': all(CONSEQUENCE_TERMS.search(r['entry']) for r in rows[1:]),
      'opening_entry_establishes_world_before_exposition': bool(rows[0]['entry'] and re.search(r"enter|establish|inside|before",rows[0]['entry'])),
      'exit_hooks_are_specific_not_generic_cliffhangers': all(r['exit'] and not GENERIC_HOOK.search(r['exit']) and (SPECIFIC_TERMS.search(r['exit']) or len(_salient(r['exit']))>=4) for r in rows[:-1]),
      'exit_hooks_do_not_repeat_as_template': exit_dup < .5,
      'entry_hooks_do_not_repeat_as_template': entry_dup < .5,
      'scene_boundaries_link_unanswered_question_to_visible_consequence': sum(boundaries)/len(boundaries) >= .75 if boundaries else True,
      'hooks_are_eventually_developed_or_repaid': sum(eventual)/len(eventual) >= .8 if eventual else True,
      'final_hook_closes_central_question_without_sequel_bait': bool(CLOSURE_TERMS.search(final_exit)) and not re.search(r"(?<!rather than teasing a )(?<!instead of teasing a )(?<!not a )(?:sequel|to be continued|next episode)",final_exit),
    }
    labels={
      'every_scene_has_entry_and_exit_hooks':'some scenes lack entry/exit edit hooks',
      'entry_hooks_reorient_to_prior_consequence':'entry hooks do not reorient the audience to the prior visible consequence and unresolved question',
      'opening_entry_establishes_world_before_exposition':'opening entry does not establish world, object, power geography, or cost before exposition',
      'exit_hooks_are_specific_not_generic_cliffhangers':'exit hooks use generic jeopardy instead of specific trust/proof/power/public consequences',
      'exit_hooks_do_not_repeat_as_template':'exit hooks repeat as templates',
      'entry_hooks_do_not_repeat_as_template':'entry hooks repeat as templates',
      'scene_boundaries_link_unanswered_question_to_visible_consequence':'scene boundaries fail to link the previous unanswered question to a visible consequence',
      'hooks_are_eventually_developed_or_repaid':'some hooks are never meaningfully developed or repaid later',
      'final_hook_closes_central_question_without_sequel_bait':'final hook does not close the central question or slides into sequel bait',
    }
    warnings=[label for k,label in labels.items() if not checks[k]]
    score=sum(1 for ok in checks.values() if ok)/len(checks)
    types=[]
    for r in rows:
      text=r['exit']; typ='proof' if re.search(r'proof|object|detail|timeline',text) else 'trust' if re.search(r'trust|kindness|ally|person',text) else 'public' if re.search(r'public|audience|shame|guilt',text) else 'power' if re.search(r'power|authority|trap|profit|suffering',text) else 'closure' if CLOSURE_TERMS.search(text) else 'other'
      types.append({'scene_id':r['scene_id'],'hook_type':typ})
    return {'applies':True,'score_0_to_1':round(score,3),'warnings':warnings,'checks':checks,'boundary_links':boundaries,'eventual_development':eventual,'hook_type_sequence':types,'craft_rule':'Edit hooks are causal orientation, not random cliffhangers: each scene enters on the visible consequence of the prior turn while keeping a specific unresolved question legible; hooks must later develop or repay, and the final hook must answer the central dramatic/material question without sequel bait.'}

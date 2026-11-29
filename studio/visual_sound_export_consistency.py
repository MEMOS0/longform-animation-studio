"""Scene/storyboard/prompt visual-sound consistency validation."""
from __future__ import annotations

import re
from typing import Any

GENERIC_DIALOGUE_SOUND = re.compile(r"^(?:dialogue first|close dialogue remains|sparse motif|object/room texture)", re.I)


def evaluate_visual_sound_export_consistency(scenes: list[dict[str, Any]], boards: dict[str, dict[str, Any]], prompt_shots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if not scenes or not boards or not prompt_shots:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}
    scene_by_id={str(s.get('scene_id')):s for s in scenes}
    missing_lighting=[]; generic_room=[]; prompt_lighting_missing=[]; audio_mismatch=[]; missing_prompt=[]
    total_dialogue=0
    for sid,wrapped in boards.items():
        board=wrapped.get('data') if isinstance(wrapped,dict) and isinstance(wrapped.get('data'),dict) else wrapped
        scene=scene_by_id.get(str(sid),{})
        expected_light=bool(((scene.get('visual_action') or {}).get('lighting_color_design') or {}))
        spoken={(t.get('line') or '').strip():t for t in (scene.get('dialogue_design') or {}).get('spoken_exchange') or []}
        for shot in (board or {}).get('shots',[]):
            shot_id=str(shot.get('shot_id'))
            if expected_light and not str(shot.get('lighting_color_direction') or '').strip(): missing_lighting.append(shot_id)
            dialogue=str(shot.get('dialogue') or '').strip()
            if dialogue:
                total_dialogue+=1
                turn=spoken.get(dialogue)
                if turn and GENERIC_DIALOGUE_SOUND.search(str(shot.get('sound_design') or '')): generic_room.append(shot_id)
            prompt=prompt_shots.get(shot_id)
            if not prompt:
                missing_prompt.append(shot_id);continue
            if str(shot.get('lighting_color_direction') or '').strip() and not str(prompt.get('lighting_color_direction') or '').strip(): prompt_lighting_missing.append(shot_id)
            if str(prompt.get('audio_direction') or '') != str(shot.get('sound_design') or ''): audio_mismatch.append(shot_id)
    checks={
      'storyboard_shots_carry_scene_lighting_direction': not missing_lighting,
      'dialogue_shots_use_scene_specific_room_sound': not generic_room,
      'prompts_preserve_lighting_direction': not prompt_lighting_missing,
      'prompt_audio_matches_storyboard_sound': not audio_mismatch,
      'prompts_exist_for_board_shots': not missing_prompt,
    }
    labels={
      'storyboard_shots_carry_scene_lighting_direction':'storyboard shots do not carry scene lighting/color direction',
      'dialogue_shots_use_scene_specific_room_sound':'dialogue shots fall back to generic dialogue sound instead of scene-specific room acoustics',
      'prompts_preserve_lighting_direction':'production prompts drop lighting/color direction',
      'prompt_audio_matches_storyboard_sound':'production prompt audio diverges from storyboard sound design',
      'prompts_exist_for_board_shots':'some storyboard shots are missing prompt records',
    }
    warnings=[label for k,label in labels.items() if not checks[k]]
    score=sum(1 for ok in checks.values() if ok)/len(checks)
    return {'applies':True,'score_0_to_1':round(score,3),'warnings':warnings,'checks':checks,'missing_lighting':missing_lighting[:40],'generic_room_sound':generic_room[:40],'prompt_lighting_missing':prompt_lighting_missing[:40],'audio_mismatch':audio_mismatch[:40],'dialogue_shot_count':total_dialogue,'craft_rule':'Visual/sound direction must survive the chain from scene packet to storyboard to production prompt: lighting/color direction cannot be dropped, dialogue shots need scene-specific room acoustics, and exported audio must match the board exactly.'}

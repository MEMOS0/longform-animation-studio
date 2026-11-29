"""Board-to-production-prompt continuity dependency consistency."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

GENERIC_ASSET = re.compile(r"^continuity reference asset for ", re.I)


def load_prompt_shots(prompt_dir: Path | None) -> dict[str, dict[str, Any]]:
    rows = {}
    if not prompt_dir or not prompt_dir.exists():
        return rows
    for path in sorted(prompt_dir.glob("S*_shot_prompts.json")):
        try:
            shots = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for shot in shots if isinstance(shots, list) else []:
            rows[str(shot.get("shot_id"))] = shot
    return rows


def evaluate_board_prompt_dependency_integrity(boards: dict[str, dict[str, Any]], prompt_shots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if not boards or not prompt_shots:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}, "craft_rule": "Prompt dependency validation requires boards and exported prompts."}
    board_shots = {}
    for wrapped in boards.values():
        board = wrapped.get("data") if isinstance(wrapped, dict) and isinstance(wrapped.get("data"), dict) else wrapped
        for shot in (board or {}).get("shots", []):
            board_shots[str(shot.get("shot_id"))] = shot
    missing_prompts=[]; mismatched=[]; generic_assets=[]; object_prompt_weak=[]; qa_generic=[]
    for shot_id, board_shot in board_shots.items():
        prompt = prompt_shots.get(shot_id)
        if not prompt:
            missing_prompts.append(shot_id); continue
        board_deps = list(board_shot.get("continuity_dependencies") or [])
        prompt_deps = list(prompt.get("continuity_dependencies") or [])
        if board_deps != prompt_deps:
            mismatched.append(shot_id)
        assets = prompt.get("required_reference_assets") or []
        dep_to_asset = {a.get("dependency"): str(a.get("asset_prompt") or "") for a in assets if isinstance(a, dict)}
        for dep in prompt_deps:
            asset = dep_to_asset.get(dep, "")
            if not asset or GENERIC_ASSET.search(asset):
                generic_assets.append(shot_id + ":" + dep)
            if dep.startswith("meaning_carrier:"):
                obj = dep.split(":",1)[1].lower()
                if obj and obj not in asset.lower():
                    object_prompt_weak.append(shot_id + ":" + dep)
        if len(set(prompt.get("qa_checks") or [])) < 4:
            qa_generic.append(shot_id)
    extra_prompts = sorted(set(prompt_shots) - set(board_shots))
    checks = {
        "every_board_shot_has_prompt": not missing_prompts,
        "no_orphan_prompt_shots": not extra_prompts,
        "dependency_lists_match_exactly": not mismatched,
        "reference_asset_prompts_are_specific": not generic_assets,
        "meaning_carrier_asset_names_object": not object_prompt_weak,
        "qa_checks_are_present": not qa_generic,
    }
    labels = {
        "every_board_shot_has_prompt": "some storyboard shots are missing production prompts",
        "no_orphan_prompt_shots": "production prompts contain orphan shots not present in storyboards",
        "dependency_lists_match_exactly": "prompt continuity dependency lists diverge from storyboard shots",
        "reference_asset_prompts_are_specific": "reference asset prompts are generic placeholders instead of usable continuity sheets",
        "meaning_carrier_asset_names_object": "meaning-carrier asset prompts do not name the object/space they must preserve",
        "qa_checks_are_present": "some prompts lack sufficient QA checks",
    }
    warnings=[label for k,label in labels.items() if not checks[k]]
    score=sum(1 for ok in checks.values() if ok)/len(checks)
    return {"applies":True,"score_0_to_1":round(score,3),"warnings":warnings,"checks":checks,"missing_prompts":missing_prompts,"orphan_prompts":extra_prompts,"mismatched_dependency_shots":mismatched,"generic_asset_rows":generic_assets[:40],"craft_rule":"Production prompts must preserve the storyboard dependency contract exactly, and every dependency needs a usable reference-sheet brief—especially named meaning-carrier object/space continuity—rather than a generic placeholder."}

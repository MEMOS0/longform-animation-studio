"""End-to-end handoff package completeness validation.

Checks that a generated concept package can actually be handed to another agent:
planning artifacts, screenplays, storyboards, prompts, evaluations, consistency
gates, and no-paid-generation warnings are all present and mutually coherent.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_EVALUATION_KEYS = [
    "sound_music_arc",
    "visual_causality_continuity",
    "full_runtime_pacing",
    "lighting_color_arc",
    "edit_hook_causality",
    "screenplay_prose_integrity",
    "storyboard_continuity_dependencies",
    "board_prompt_dependency_integrity",
    "visual_sound_export_consistency",
]


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate_handoff_package(package_root: str | Path, premise_id: str) -> dict[str, Any]:
    root = Path(package_root)
    stem = premise_id
    paths = {
        "premise": root / f"{stem}_premise.json",
        "architecture": root / f"{stem}_architecture.json",
        "evaluation": root / f"{stem}_evaluation.json",
        "screenplay": root / f"{stem}_screenplay.md",
        "scenes_dir": root / f"{stem}_scenes",
        "storyboards_dir": root / f"{stem}_storyboards",
        "prompts_dir": root / f"{stem}_production_prompts",
    }
    missing = [name for name, path in paths.items() if not path.exists()]
    warnings: list[str] = []
    artifact_counts: dict[str, int] = {}
    if missing:
        warnings.append("missing handoff artifacts: " + ", ".join(missing))
    scene_files = sorted(paths["scenes_dir"].glob("S*.json")) if paths["scenes_dir"].exists() else []
    board_files = sorted(paths["storyboards_dir"].glob("S*_storyboard.json")) if paths["storyboards_dir"].exists() else []
    prompt_files = sorted(paths["prompts_dir"].glob("S*_shot_prompts.json")) if paths["prompts_dir"].exists() else []
    manifest_path = paths["prompts_dir"] / "production_manifest.json"
    artifact_counts.update({"scenes": len(scene_files), "storyboards": len(board_files), "prompt_files": len(prompt_files)})

    evaluation = _load(paths["evaluation"]) if paths["evaluation"].exists() else {}
    premise = _load(paths["premise"]) if paths["premise"].exists() else {}
    missing_eval_keys = [key for key in REQUIRED_EVALUATION_KEYS if key not in evaluation]
    schema_errors = evaluation.get("schema_errors") or {}
    schema_error_count = sum(len(v or []) for v in schema_errors.values() if isinstance(v, list))
    weak_gates = []
    for key in REQUIRED_EVALUATION_KEYS:
        value = evaluation.get(key)
        if isinstance(value, dict) and value.get("applies", True) and float(value.get("score_0_to_1", 1.0)) < 0.9:
            weak_gates.append(key)

    ids_match = bool(premise.get("premise_id") == stem)
    scene_ids = sorted(p.stem for p in scene_files)
    board_ids = sorted(p.stem.replace("_storyboard", "") for p in board_files)
    prompt_ids = sorted(p.stem.replace("_shot_prompts", "") for p in prompt_files)
    id_alignment = scene_ids == board_ids == prompt_ids and len(scene_ids) >= 8
    manifest = _load(manifest_path) if manifest_path.exists() else {}
    reference_assets = manifest.get("reference_assets") or []
    generic_assets = [a for a in reference_assets if str((a or {}).get("asset_prompt", "")).startswith("continuity reference asset for")]
    screenplay_text = paths["screenplay"].read_text(encoding="utf-8") if paths["screenplay"].exists() else ""
    screenplay_has_all_scenes = all(f"## {sid}" in screenplay_text for sid in scene_ids)

    checks = {
        "all_core_artifacts_exist": not missing,
        "premise_id_matches_package": ids_match,
        "scene_storyboard_prompt_ids_align": id_alignment,
        "schema_validation_is_clean": schema_error_count == 0,
        "modern_consistency_gates_present": not missing_eval_keys,
        "consistency_gates_not_weak": not weak_gates,
        "storyboard_coverage_complete": bool((evaluation.get("storyboard_coverage") or {}).get("complete_exact_coverage")),
        "production_manifest_is_planning_not_media": str(manifest.get("scope", "")).startswith("pre_generation") and "explicit approval" in str(manifest.get("spend_warning", "")),
        "reference_assets_are_specific": bool(reference_assets) and not generic_assets,
        "screenplay_covers_every_scene": screenplay_has_all_scenes,
    }
    labels = {
        "all_core_artifacts_exist": "core handoff artifacts are missing",
        "premise_id_matches_package": "premise id does not match package stem",
        "scene_storyboard_prompt_ids_align": "scene, storyboard, and prompt scene ids/counts do not align",
        "schema_validation_is_clean": "evaluation still contains schema validation errors",
        "modern_consistency_gates_present": "evaluation is missing modern sound/visual/pacing/prose/dependency consistency gates",
        "consistency_gates_not_weak": "one or more consistency gates score weakly and need revision before handoff",
        "storyboard_coverage_complete": "exact storyboard coverage is incomplete or invalid",
        "production_manifest_is_planning_not_media": "production manifest does not clearly remain a planning artifact with spend warning",
        "reference_assets_are_specific": "reference assets are missing or still generic placeholders",
        "screenplay_covers_every_scene": "screenplay does not cover every scene id",
    }
    warnings.extend(label for key, label in labels.items() if not checks[key])
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "missing_artifacts": missing,
        "artifact_counts": artifact_counts,
        "missing_evaluation_keys": missing_eval_keys,
        "weak_gates": weak_gates,
        "craft_rule": "A handoff package is complete only when another agent can trace premise→architecture→scenes→screenplay→storyboards→production prompts→reference assets→evaluation without missing artifacts, schema errors, weak consistency gates, generic assets, or accidental paid-generation ambiguity.",
    }

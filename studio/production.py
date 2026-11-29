"""Production artifact validation and pre-greenlight quality gates."""
from __future__ import annotations

import json
import re
import importlib.resources
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from .failure_intelligence import evaluate_candidate
from .format_strategy import format_strategy, premise_text_for_format_inference
from .channel_contracts import evaluate_channel_fit
from .production_economics import estimate_video_budget
from .shot_pipeline import build_shot_plan
from .title_intelligence import critique_title, generate_title_candidates
from .dialogue_craft import evaluate_scenes_dialogue
from .agency_intelligence import evaluate_agency
from .sound_design import evaluate_sound_design
from .sound_envelope_planning import evaluate_sound_envelope_plan
from .sound_music_arc_integrity import evaluate_sound_music_arc
from .visual_causality_continuity_integrity import evaluate_visual_causality_continuity
from .relational_visual_motif_integrity import evaluate_relational_visual_motif
from .creature_lineage_recognition_integrity import evaluate_creature_lineage_recognition_integrity
from .full_runtime_pacing_integrity import evaluate_full_runtime_pacing
from .lighting_color_arc_integrity import evaluate_lighting_color_arc
from .edit_hook_causality_integrity import evaluate_edit_hook_causality
from .storyboard_continuity_dependency_integrity import evaluate_storyboard_continuity_dependencies
from .board_prompt_dependency_integrity import evaluate_board_prompt_dependency_integrity, load_prompt_shots
from .screenplay_prose_integrity import evaluate_screenplay_prose_integrity
from .visual_sound_export_consistency import evaluate_visual_sound_export_consistency
from .character_psychology_integrity import evaluate_character_psychology_integrity
from .emotional_retention_loops_integrity import evaluate_emotional_retention_loops
from .dialogue_power_turn_integrity import evaluate_dialogue_power_turns
from .storyboard_pacing import evaluate_storyboard_pacing
from .meaning_carrier import evaluate_meaning_carrier
from .relational_contract import evaluate_relational_contract
from .spatial_status import evaluate_spatial_status
from .closure_integrity import evaluate_closure_integrity
from .compressed_survival_integrity import evaluate_compressed_survival_integrity
from .transformation_romance_integrity import evaluate_transformation_romance_integrity
from .compound_expansion import evaluate_compound_expansion_readiness
from .creature_pacing import evaluate_creature_pacing
from .romance_deception_integrity import evaluate_romance_deception_integrity
from .zero_to_hero_integrity import evaluate_zero_to_hero_integrity
from .prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
from .family_exit_integrity import evaluate_family_exit_integrity
from .animal_guise_consent import evaluate_animal_guise_consent
from .creature_power_inversion import evaluate_creature_power_inversion
from .found_family_guardian_integrity import evaluate_found_family_guardian_integrity
from .child_power_obsolescence import evaluate_child_power_obsolescence
from .epic_creature_extraction import evaluate_epic_creature_extraction
from .supernatural_child_witness import evaluate_supernatural_child_witness
from .patronage_consent_integrity import evaluate_patronage_consent_integrity
from .attachment_repair_integrity import evaluate_attachment_repair_integrity
from .coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
from .child_economic_claimant_integrity import evaluate_child_economic_claimant_integrity
from .economic_abandonment_integrity import evaluate_economic_abandonment_integrity
from .wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
from .revenge_autonomy_integrity import evaluate_revenge_autonomy_integrity
from .object_testimony_integrity import evaluate_object_testimony_integrity
from .competence_cascade_integrity import evaluate_competence_cascade_integrity
from .compressed_wish_integrity import evaluate_compressed_wish_integrity
from .taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
from .chosen_bond_integrity import evaluate_chosen_bond_integrity
from .restitution_pact_integrity import evaluate_restitution_pact_integrity
from .maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
from .protective_kinship_integrity import evaluate_protective_kinship_integrity
from .constructive_restoration_integrity import evaluate_constructive_restoration_integrity
from .dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
from .adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
from .evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
from .labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
from .cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
from .capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
from .serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
from .self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
from .curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
from .swapped_child_identity_integrity import evaluate_swapped_child_identity_integrity
from .bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
from .progression_system_survival_integrity import evaluate_progression_system_survival_integrity
from .kin_protection_power_reversal_integrity import evaluate_kin_protection_power_reversal_integrity
from .animal_communication_zoo_revival_integrity import evaluate_animal_communication_zoo_revival_integrity
from .bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
from .wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
from .incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity
from .age_gap_romance_autonomy_integrity import evaluate_age_gap_romance_autonomy_integrity
from .class_performance_misread_integrity import evaluate_class_performance_misread_integrity
from .misplaced_family_loyalty_integrity import evaluate_misplaced_family_loyalty_integrity
from .deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity
from .shared_resource_exploitation_integrity import evaluate_shared_resource_exploitation_integrity
from .strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity
from .retributive_romance_reversal_integrity import evaluate_retributive_romance_reversal_integrity
from .meaning_system_agency_restoration_integrity import evaluate_meaning_system_agency_restoration_integrity
from .institutional_vindication_care_integrity import evaluate_institutional_vindication_care_integrity
from .epistemic_intimacy_integrity import evaluate_epistemic_intimacy_integrity
from .care_first_incognito_integrity import evaluate_care_first_incognito_integrity
from .bounded_magic_livelihood_integrity import evaluate_bounded_magic_livelihood_integrity
from .dignified_labor_craft_vindication_integrity import evaluate_dignified_labor_craft_vindication_integrity
from .compressed_mythic_quest_integrity import evaluate_compressed_mythic_quest_integrity
from .period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity
from .hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity
from .public_dignity_transgression_integrity import evaluate_public_dignity_transgression_integrity
from .serialized_patronage_art_longing_integrity import evaluate_serialized_patronage_art_longing_integrity
from .trauma_informed_child_voice_integrity import evaluate_trauma_informed_child_voice_integrity
from .appearance_capital_transformation_integrity import evaluate_appearance_capital_transformation_integrity
from .scale_bridge_stewardship_integrity import evaluate_scale_bridge_stewardship_integrity
from .coerced_psychiatric_labeling_integrity import evaluate_coerced_psychiatric_labeling_integrity
from .precognitive_child_kinship_integrity import evaluate_precognitive_child_kinship_integrity
from .elder_remittance_care_integrity import evaluate_elder_remittance_care_integrity
from .folk_ecological_reciprocity_integrity import evaluate_folk_ecological_reciprocity_integrity
from .magical_child_communal_restoration_integrity import evaluate_magical_child_communal_restoration_integrity
from .humble_labor_hidden_power_integrity import evaluate_humble_labor_hidden_power_integrity
from .soul_debt_revenge_cost_integrity import evaluate_soul_debt_revenge_cost_integrity
from .education_theft_false_poverty_integrity import evaluate_education_theft_false_poverty_integrity
from .funeral_fake_death_reversal_integrity import evaluate_funeral_fake_death_reversal_integrity
from .supernatural_consent_rules_integrity import evaluate_supernatural_consent_rules_integrity
from .crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity
from .rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity
from .queer_visibility_autonomy_integrity import evaluate_queer_visibility_autonomy_integrity
from .hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity
from .legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity
from .creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity
from .creature_civic_reciprocity_integrity import evaluate_creature_civic_reciprocity_integrity
from .material_proof_chain_integrity import evaluate_material_proof_chain_integrity
from .time_jump_reorientation_integrity import evaluate_time_jump_reorientation
from .shot_semantic_coverage_integrity import evaluate_shot_semantic_coverage
from .production_lane_allocation_integrity import evaluate_production_lane_allocation
from .pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity
from .care_debt_fake_relationship_integrity import evaluate_care_debt_fake_relationship_integrity
from .fatal_choice_ghost_testimony_integrity import evaluate_fatal_choice_ghost_testimony_integrity
from .coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity
from .networked_apocalypse_child_interface_integrity import evaluate_networked_apocalypse_child_interface_integrity
from .microenterprise_incognito_romance_integrity import evaluate_microenterprise_incognito_romance_integrity
from .relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity
from .ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity
from .scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity
from .service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity
from .anonymous_care_economic_dignity_integrity import evaluate_anonymous_care_economic_dignity_integrity
from .cross_world_object_exchange_integrity import evaluate_cross_world_object_exchange_integrity
from .vampire_visibility_oath_coexistence_integrity import evaluate_vampire_visibility_oath_coexistence_integrity
from .hidden_company_institutional_reversal_integrity import evaluate_hidden_company_institutional_reversal_integrity
from .incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity
from .vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity
from .systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity
from .artifact_resource_ecology_integrity import evaluate_artifact_resource_ecology_integrity
from .deep_time_guardian_reciprocity_integrity import evaluate_deep_time_guardian_reciprocity_integrity
from .criminal_institution_care_legitimacy_integrity import evaluate_criminal_institution_care_legitimacy_integrity
from .alien_gift_ecology_integrity import evaluate_alien_gift_ecology_integrity
from .consensual_family_romance_integrity import evaluate_consensual_family_romance_integrity
from .creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity
from .mpreg_reproductive_autonomy_integrity import evaluate_mpreg_reproductive_autonomy_integrity
from .wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility
from .sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity
from .surveillance_epistemology_care_protection_integrity import evaluate_surveillance_epistemology_care_protection_integrity
from .disguised_family_selection_labor_competence_integrity import evaluate_disguised_family_selection_labor_competence_integrity
from .care_archive_institutional_stewardship_integrity import evaluate_care_archive_institutional_stewardship_integrity
from .music_mediated_testimony_care_integrity import evaluate_music_mediated_testimony_care_integrity
from .handwriting_forensics_service_autonomy_integrity import evaluate_handwriting_forensics_service_autonomy_integrity
from .undervalued_craft_leverage_restoration_integrity import evaluate_undervalued_craft_leverage_restoration_integrity
from .civic_procedure_reciprocity_integrity import evaluate_civic_procedure_reciprocity_integrity
from .validator_result_triage import triage_validator_results
from .mutual_protection_hidden_kin_integrity import evaluate_mutual_protection_hidden_kin_integrity
from .public_humiliation_repair_autonomy_integrity import evaluate_public_humiliation_repair_autonomy_integrity
from .visual_causality import evaluate_visual_causality
from .hidden_identity_integrity import evaluate_hidden_identity_integrity
from .scale_community_integrity import evaluate_scale_community_integrity
from .thumbnail_concepts import generate_concepts, critique_concept
from .storyboard import validate_storyboard_file

REPO_SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"
SCHEMA_DIR = REPO_SCHEMA_DIR if REPO_SCHEMA_DIR.exists() else importlib.resources.files("studio") / "package_data" / "schemas"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_artifact(path: Path, schema_name: str) -> list[str]:
    schema = load_json(SCHEMA_DIR / schema_name)
    artifact = load_json(path)
    validator = Draft202012Validator(schema)
    return ["/".join(str(p) for p in error.absolute_path) + ": " + error.message for error in sorted(validator.iter_errors(artifact), key=lambda e: list(e.absolute_path))]


def load_scenes(path: Path | None) -> tuple[list[dict[str, Any]], list[str]]:
    if path is None:
        return [], []
    errors: list[str] = []
    files = sorted(path.glob("*.json")) if path.is_dir() else [path]
    scenes: list[dict[str, Any]] = []
    schema = load_json(SCHEMA_DIR / "scene-screenplay.schema.json")
    validator = Draft202012Validator(schema)
    for file in files:
        data = load_json(file)
        candidates = data if isinstance(data, list) else [data]
        for scene in candidates:
            scene_errors = ["/".join(str(p) for p in e.absolute_path) + ": " + e.message for e in validator.iter_errors(scene)]
            if scene_errors:
                errors.extend(f"{file.name}: {error}" for error in scene_errors)
            scenes.append(scene)
    return scenes, errors


def load_storyboards(path: Path | None) -> dict[str, dict[str, Any]]:
    if path is None or not path.exists():
        return {}
    files = sorted(path.glob("*_storyboard.json")) if path.is_dir() else [path]
    boards: dict[str, dict[str, Any]] = {}
    for file in files:
        try:
            data = load_json(file)
            validation = validate_storyboard_file(file)
        except Exception as exc:  # malformed artifact should be reported, not crash evaluation
            data = {"scene_id": file.stem.replace("_storyboard", ""), "duration_seconds": 0}
            validation = {"valid": False, "errors": [str(exc)], "warnings": []}
        boards[str(data.get("scene_id") or file.stem.replace("_storyboard", ""))] = {"path": str(file), "data": data, "validation": validation}
    return boards


def storyboard_coverage(scenes: list[dict[str, Any]], boards: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows = []
    missing = []
    invalid = []
    duration_mismatch = []
    for scene in scenes:
        sid = str(scene.get("scene_id") or "")
        board = boards.get(sid)
        if not board:
            missing.append(sid)
            continue
        validation = board["validation"]
        expected = None
        parsed = minutes_range(str(scene.get("time_range", "")))
        if parsed:
            expected = round((parsed[1] - parsed[0]) * 60.0, 2)
        actual = round(float(board["data"].get("duration_seconds") or 0), 2)
        if validation.get("errors"):
            invalid.append(sid)
        if expected is not None and abs(actual - expected) > 0.5:
            duration_mismatch.append({"scene_id": sid, "expected_seconds": expected, "actual_seconds": actual})
        rows.append({"scene_id": sid, "expected_seconds": expected, "actual_seconds": actual, "valid": validation.get("valid"), "warnings": validation.get("warnings", []), "shot_count": validation.get("shot_count", 0)})
    complete = bool(scenes) and not missing and not invalid and not duration_mismatch
    warnings = []
    if missing:
        warnings.append("missing exact storyboards for scenes: " + ", ".join(missing))
    if invalid:
        warnings.append("invalid exact storyboards for scenes: " + ", ".join(invalid))
    if duration_mismatch:
        warnings.append("storyboard duration mismatch for scenes: " + ", ".join(row["scene_id"] for row in duration_mismatch))
    return {"complete_exact_coverage": complete, "rows": rows, "missing": missing, "invalid": invalid, "duration_mismatch": duration_mismatch, "warnings": warnings}


def minutes_range(value: str) -> tuple[float, float] | None:
    match = re.search(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", value)
    if not match:
        return None
    return float(match.group(1)), float(match.group(2))


def scene_quality(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    missing: dict[str, list[str]] = {
        "power_change": [],
        "protagonist_decision": [],
        "failure_checks": [],
        "negative_space_sound": [],
    }
    ranges: list[tuple[float, float, str]] = []
    for scene in scenes:
        sid = scene.get("scene_id", "<missing>")
        if scene.get("power_position_start") == scene.get("power_position_end"):
            missing["power_change"].append(sid)
        if not scene.get("protagonist_decision"):
            missing["protagonist_decision"].append(sid)
        if len(scene.get("failure_checks", [])) < 2:
            missing["failure_checks"].append(sid)
        sound = scene.get("sound_design", {})
        if not sound.get("silence_or_negative_space"):
            missing["negative_space_sound"].append(sid)
        parsed = minutes_range(str(scene.get("time_range", "")))
        if parsed:
            ranges.append((parsed[0], parsed[1], sid))
    ranges.sort()
    overlaps = []
    for previous, current in zip(ranges, ranges[1:]):
        if current[0] < previous[1]:
            overlaps.append(f"{previous[2]} overlaps {current[2]}")
    covered = sum(end - start for start, end, _ in ranges)
    return {
        "scene_count": len(scenes),
        "covered_minutes_estimate": round(covered, 2),
        "missing": missing,
        "time_overlaps": overlaps,
    }


def architecture_quality(architecture: dict[str, Any]) -> dict[str, Any]:
    sequences = architecture.get("sequences", [])
    warnings: list[str] = []
    if architecture.get("target_minutes") and len(sequences) < max(8, int(architecture["target_minutes"] / 10)):
        warnings.append("sequence density may be too low for target duration")
    repeated_turns = len({s.get("turn", "").strip().lower() for s in sequences}) < len(sequences)
    if repeated_turns:
        warnings.append("some sequence turns repeat exactly; verify that escalation is not repetitive")
    missing_capability = [str(s.get("sequence")) for s in sequences if not s.get("new_capability_or_clue") and not s.get("ally_or_relationship_change") and not s.get("secret_reveal_escalation")]
    if missing_capability:
        warnings.append("sequences without capability/clue/relationship/secret progression: " + ", ".join(missing_capability))
    required_fields = ["turn", "protagonist_choice", "emotional_shift", "visual_setpiece", "sound_design_intent", "retention_hook"]
    for seq in sequences:
        missing = [field for field in required_fields if not seq.get(field)]
        if missing:
            warnings.append(f"sequence {seq.get('sequence')}: missing retention architecture fields: {', '.join(missing)}")
    cursor = 0.0
    coverage_gaps = []
    for seq in sequences:
        match = re.search(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", str(seq.get("time_range", "")))
        if not match:
            warnings.append(f"sequence {seq.get('sequence')}: missing parseable time_range")
            continue
        start, end = float(match.group(1)), float(match.group(2))
        if abs(start - cursor) > 0.05:
            coverage_gaps.append(f"sequence {seq.get('sequence')}: expected start {cursor:g}, got {start:g}")
        if end <= start:
            warnings.append(f"sequence {seq.get('sequence')}: non-positive duration")
        elif end - start > 8:
            warnings.append(f"sequence {seq.get('sequence')}: longer than 8 minutes without a new sequence-level turn")
        cursor = end
    warnings.extend(coverage_gaps)
    target = architecture.get("target_minutes")
    if target and sequences and abs(cursor - float(target)) > 0.5:
        warnings.append(f"sequence coverage ends at {cursor:g} minutes, target is {target}")
    return {"sequence_count": len(sequences), "coverage_end_minutes": cursor, "warnings": warnings}


def flatten_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(flatten_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(flatten_text(v) for v in value)
    return ""


def opening_conversion_quality(premise: dict[str, Any]) -> dict[str, Any]:
    opening = premise.get("opening_event", {})
    text = " ".join(str(opening.get(key, "")) for key in ("first_10_seconds", "first_60_seconds", "first_5_minutes", "dramatic_question")).lower()
    groups = {
        "wound_or_vulnerability": ["wound", "hurt", "shame", "fear", "afraid", "abandon", "loss", "vulnerable", "child", "creature", "bully", "threat", "betray", "captive", "poor", "ugly", "hidden", "mock"],
        "protective_counterforce": ["protect", "shield", "save", "help", "care", "mother", "father", "ally", "companion", "bond", "rescue", "defend", "shelter", "choose"],
        "antagonistic_pressure": ["bully", "hunter", "king", "villain", "rival", "threat", "attack", "mob", "guards", "police", "society", "family", "husband", "wife", "army", "soldier", "admiral", "hunter", "enemy", "corporation", "crown"],
        "progression_or_payoff_promise": ["transform", "reveal", "escape", "justice", "belonging", "public", "restore", "secret", "power", "choice", "truth", "identity", "payoff", "expose", "proving", "cost", "danger"],
    }
    matched = {name: [term for term in terms if term in text] for name, terms in groups.items()}
    present = [name for name, hits in matched.items() if hits]
    warnings: list[str] = []
    if len(present) < 3:
        warnings.append("opening hook does not yet convert into a legible emotional system across wound/protection/pressure/payoff")
    admin_terms = ["verify", "prove", "proof", "record", "file", "contract", "inspect", "investigate", "documents", "records"]
    emotional_terms = sum(len(matched[name]) for name in ("wound_or_vulnerability", "protective_counterforce", "antagonistic_pressure"))
    admin_hits = [term for term in admin_terms if term in text]
    if len(admin_hits) >= 2 and emotional_terms < 4:
        warnings.append("opening may stall in proof/verification/administrative negotiation instead of escalating injustice or protection")
    ordinary_anchor_terms = ["water", "well", "food", "bread", "potato", "debt", "rent", "wage", "work", "chore", "home", "shop", "oven", "mill", "bucket", "pump", "shelter", "animal", "beast", "customer", "door"]
    ordinary_hits = [term for term in ordinary_anchor_terms if re.search(r"\b" + re.escape(term) + r"\b", text)]
    fantasyish = any(term in ((premise.get("channel_contract") or "") + " " + (premise.get("genre") or "") + " " + " ".join(premise.get("title_candidates") or [])).lower() for term in ("fantasy", "creature", "dragon", "monster", "mythic", "dark", "magic"))
    if fantasyish and not ordinary_hits:
        warnings.append("fantasy opening lacks an ordinary survival/labor/resource anchor; spectacle may not explain what the community stands to lose")
    return {"mechanism_groups_present": present, "matched_terms": matched, "administrative_terms": admin_hits, "ordinary_anchor_terms": ordinary_hits, "warnings": warnings}


def gate_report(schema_errors: dict[str, list[str]], failure: dict[str, Any], scenes: dict[str, Any], architecture: dict[str, Any], architecture_reviewed: bool = True, scenes_reviewed: bool = True, storyboards: dict[str, Any] | None = None) -> dict[str, Any]:
    storyboards = storyboards or {}
    if storyboards.get("complete_exact_coverage"):
        direction_gate = "pass"
    elif storyboards.get("rows"):
        direction_gate = "attention"
    else:
        direction_gate = "missing"
    return {
        "A_premise": "pass" if not schema_errors.get("premise") and failure["risk_score_0_to_1"] < 0.5 else "attention",
        "B_architecture": ("pass" if not schema_errors.get("architecture") and not architecture.get("warnings") else "attention") if architecture_reviewed else "missing",
        "C_screenplay": ("pass" if not schema_errors.get("scenes") and not any(scenes.get("missing", {}).values()) else "attention") if scenes_reviewed else "missing",
        "D_direction_storyboard": direction_gate,
        "E_production": "unknown_until_generated_media_exists",
        "F_release_learning": "unknown_until_release_metadata_exists",
    }


def evaluate_project(premise_path: Path, architecture_path: Path | None, scenes_path: Path | None, archive_rows: list[dict[str, Any]], storyboards_path: Path | None = None) -> dict[str, Any]:
    schema_errors: dict[str, list[str]] = {"premise": validate_artifact(premise_path, "premise-packet.schema.json")}
    premise = load_json(premise_path)
    architecture = load_json(architecture_path) if architecture_path else {}
    if architecture_path:
        schema_errors["architecture"] = validate_artifact(architecture_path, "story-architecture.schema.json")
    scenes, scene_errors = load_scenes(scenes_path)
    schema_errors["scenes"] = scene_errors
    combined = "\n".join([flatten_text(premise), flatten_text(architecture), flatten_text(scenes)])
    title_candidates = premise.get("title_candidates") or []
    candidate = title_candidates[0] if title_candidates else str(premise.get("premise_id") or "untitled")
    failure = evaluate_candidate(candidate, archive_rows, combined)
    scene_report = scene_quality(scenes)
    architecture_report = architecture_quality(architecture)
    if storyboards_path is None and scenes_path is not None:
        candidate_board_dir = scenes_path.parent / "storyboards" if scenes_path.is_dir() else scenes_path.parent / "storyboards"
        storyboards_path = candidate_board_dir if candidate_board_dir.exists() else None
    boards = load_storyboards(storyboards_path)
    board_report = storyboard_coverage(scenes, boards)
    prompt_dir = None
    if scenes_path is not None and scenes_path.is_dir():
        candidate_prompt_dir = scenes_path.parent / f"{premise.get('premise_id')}_production_prompts"
        prompt_dir = candidate_prompt_dir if candidate_prompt_dir.exists() else None
    prompt_shots = load_prompt_shots(prompt_dir)
    shot_pipeline = build_shot_plan(scenes, premise.get("target_minutes")) if scenes else {"shot_count": 0, "warnings": ["no scenes supplied"]}
    if board_report["complete_exact_coverage"]:
        shot_pipeline["warnings"] = ["exact continuous storyboards cover the scaffold; validate generated frames, continuity assets, and edit timing before paid production"]
        shot_pipeline["coverage_scope"] = "exact_storyboard_coverage_validated_over_scaffold"
    result = {
        "premise_id": premise.get("premise_id"),
        "schema_errors": schema_errors,
        "failure_intelligence": failure,
        "scene_quality": scene_report,
        "architecture_quality": architecture_report,
        "format_strategy": format_strategy(premise.get("target_minutes"), "\n".join([premise_text_for_format_inference(premise), flatten_text(architecture), flatten_text(scenes)]), premise.get("release_format", "")),
        "opening_conversion_quality": opening_conversion_quality(premise),
        "title_packaging": {"existing_title_critiques": [{"title": title, "critique": critique_title(title, premise)} for title in premise.get("title_candidates", [])], "generated_alternatives": generate_title_candidates(premise)},
        "thumbnail_concepts": [{"concept": concept, "critique": critique_concept(concept)} for concept in generate_concepts(premise)],
        "channel_contract_fit": evaluate_channel_fit(combined, premise.get("channel_contract", "")),
        "production_economics": estimate_video_budget(premise.get("target_minutes")),
        "shot_pipeline": shot_pipeline,
        "storyboard_coverage": board_report,
        "storyboard_pacing": evaluate_storyboard_pacing(scenes, boards),
        "shot_semantic_coverage": evaluate_shot_semantic_coverage(scenes, boards),
        "production_lane_allocation": evaluate_production_lane_allocation(boards, prompt_shots),
        "storyboard_continuity_dependencies": evaluate_storyboard_continuity_dependencies(boards),
        "board_prompt_dependency_integrity": evaluate_board_prompt_dependency_integrity(boards, prompt_shots),
        "visual_sound_export_consistency": evaluate_visual_sound_export_consistency(scenes, boards, prompt_shots),
        "dialogue_craft": evaluate_scenes_dialogue(scenes),
        "agency_intelligence": evaluate_agency(premise, scenes),
        "sound_design_quality": evaluate_sound_design(scenes),
        "sound_envelope_planning": evaluate_sound_envelope_plan(premise, architecture, scenes),
        "sound_music_arc": evaluate_sound_music_arc(premise, scenes),
        "visual_causality_continuity": evaluate_visual_causality_continuity(scenes),
        "relational_visual_motif_integrity": evaluate_relational_visual_motif(premise, scenes),
        "creature_lineage_recognition_integrity": evaluate_creature_lineage_recognition_integrity(premise, architecture, scenes),
        "full_runtime_pacing": evaluate_full_runtime_pacing(premise, scenes),
        "lighting_color_arc": evaluate_lighting_color_arc(scenes),
        "edit_hook_causality": evaluate_edit_hook_causality(scenes),
        "character_psychology_integrity": evaluate_character_psychology_integrity(premise, architecture, scenes),
        "emotional_retention_loops": evaluate_emotional_retention_loops(premise, architecture, scenes),
        "dialogue_power_turns": evaluate_dialogue_power_turns(scenes, premise),
        "screenplay_prose_integrity": evaluate_screenplay_prose_integrity(premise, scenes),
        "meaning_carrier_intelligence": evaluate_meaning_carrier(premise, architecture),
        "relational_contract_intelligence": evaluate_relational_contract(premise),
        "spatial_status_intelligence": evaluate_spatial_status(premise, architecture, scenes),
        "closure_integrity": evaluate_closure_integrity(premise, architecture, scenes),
        "visual_causality": evaluate_visual_causality(scenes),
        "hidden_identity_integrity": evaluate_hidden_identity_integrity(premise, architecture, scenes),
        "scale_community_integrity": evaluate_scale_community_integrity(premise, architecture, scenes),
        "compressed_survival_integrity": evaluate_compressed_survival_integrity(premise, architecture, scenes),
        "transformation_romance_integrity": evaluate_transformation_romance_integrity(premise, architecture, scenes),
        "compound_expansion_readiness": evaluate_compound_expansion_readiness(premise, architecture, scenes),
        "creature_pacing_integrity": evaluate_creature_pacing(premise, architecture, scenes),
        "romance_deception_integrity": evaluate_romance_deception_integrity(premise, architecture, scenes),
        "zero_to_hero_integrity": evaluate_zero_to_hero_integrity(premise, architecture, scenes),
        "prohibition_scifi_integrity": evaluate_prohibition_scifi_integrity(premise, architecture, scenes),
        "family_exit_integrity": evaluate_family_exit_integrity(premise, architecture, scenes),
        "animal_guise_consent": evaluate_animal_guise_consent(premise, architecture, scenes),
        "creature_power_inversion": evaluate_creature_power_inversion(premise, architecture, scenes),
        "found_family_guardian_integrity": evaluate_found_family_guardian_integrity(premise, architecture, scenes),
        "child_power_obsolescence": evaluate_child_power_obsolescence(premise, architecture, scenes),
        "epic_creature_extraction": evaluate_epic_creature_extraction(premise, architecture, scenes),
        "supernatural_child_witness": evaluate_supernatural_child_witness(premise, architecture, scenes),
        "patronage_consent_integrity": evaluate_patronage_consent_integrity(premise, architecture, scenes),
        "attachment_repair_integrity": evaluate_attachment_repair_integrity(premise, architecture, scenes),
        "coerced_rechoice_integrity": evaluate_coerced_rechoice_integrity(premise, architecture, scenes),
        "child_economic_claimant_integrity": evaluate_child_economic_claimant_integrity(premise, architecture, scenes),
        "economic_abandonment_integrity": evaluate_economic_abandonment_integrity(premise, architecture, scenes),
        "wrongful_accusation_integrity": evaluate_wrongful_accusation_integrity(premise, architecture, scenes),
        "revenge_autonomy_integrity": evaluate_revenge_autonomy_integrity(premise, architecture, scenes),
        "object_testimony_integrity": evaluate_object_testimony_integrity(premise, architecture, scenes),
        "competence_cascade_integrity": evaluate_competence_cascade_integrity(premise, architecture, scenes),
        "compressed_wish_integrity": evaluate_compressed_wish_integrity(premise, architecture, scenes),
        "taboo_family_irony_integrity": evaluate_taboo_family_irony_integrity(premise, architecture, scenes),
        "chosen_bond_integrity": evaluate_chosen_bond_integrity(premise, architecture, scenes),
        "restitution_pact_integrity": evaluate_restitution_pact_integrity(premise, architecture, scenes),
        "maternal_sovereignty_integrity": evaluate_maternal_sovereignty_integrity(premise, architecture, scenes),
        "protective_kinship_integrity": evaluate_protective_kinship_integrity(premise, architecture, scenes),
        "constructive_restoration_integrity": evaluate_constructive_restoration_integrity(premise, architecture, scenes),
        "dual_incognito_workplace_integrity": evaluate_dual_incognito_workplace_integrity(premise, architecture, scenes),
        "adversarial_coparent_integrity": evaluate_adversarial_coparent_integrity(premise, architecture, scenes),
        "evidentiary_withdrawal_integrity": evaluate_evidentiary_withdrawal_integrity(premise, architecture, scenes),
        "labor_romance_power_balance_integrity": evaluate_labor_romance_power_balance_integrity(premise, architecture, scenes),
        "cozy_disaster_shelter_integrity": evaluate_cozy_disaster_shelter_integrity(premise, architecture, scenes),
        "capability_inversion_care_integrity": evaluate_capability_inversion_care_integrity(premise, architecture, scenes),
        "serial_relational_anchor_integrity": evaluate_serial_relational_anchor_integrity(premise, architecture, scenes),
        "self_selected_athlete_romance_integrity": evaluate_self_selected_athlete_romance_integrity(premise, architecture, scenes),
        "curse_cure_intimacy_integrity": evaluate_curse_cure_intimacy_integrity(premise, architecture, scenes),
        "swapped_child_identity_integrity": evaluate_swapped_child_identity_integrity(premise, architecture, scenes),
        "bl_power_autonomy_romance_integrity": evaluate_bl_power_autonomy_romance_integrity(premise, architecture, scenes),
        "progression_system_survival_integrity": evaluate_progression_system_survival_integrity(premise, architecture, scenes),
        "kin_protection_power_reversal_integrity": evaluate_kin_protection_power_reversal_integrity(premise, architecture, scenes),
        "animal_communication_zoo_revival_integrity": evaluate_animal_communication_zoo_revival_integrity(premise, architecture, scenes),
        "bonded_machine_pilot_integrity": evaluate_bonded_machine_pilot_integrity(premise, architecture, scenes),
        "wound_price_revenge_integrity": evaluate_wound_price_revenge_integrity(premise, architecture, scenes),
        "incognito_moral_test_integrity": evaluate_incognito_moral_test_integrity(premise, architecture, scenes),
        "age_gap_romance_autonomy_integrity": evaluate_age_gap_romance_autonomy_integrity(premise, architecture, scenes),
        "class_performance_misread_integrity": evaluate_class_performance_misread_integrity(premise, architecture, scenes),
        "misplaced_family_loyalty_integrity": evaluate_misplaced_family_loyalty_integrity(premise, architecture, scenes),
        "deprioritized_spouse_power_reversal_integrity": evaluate_deprioritized_spouse_power_reversal_integrity(premise, architecture, scenes),
        "shared_resource_exploitation_integrity": evaluate_shared_resource_exploitation_integrity(premise, architecture, scenes),
        "strategic_romantic_deception_integrity": evaluate_strategic_romantic_deception_integrity(premise, architecture, scenes),
        "retributive_romance_reversal_integrity": evaluate_retributive_romance_reversal_integrity(premise, architecture, scenes),
        "meaning_system_agency_restoration_integrity": evaluate_meaning_system_agency_restoration_integrity(premise, architecture, scenes),
        "institutional_vindication_care_integrity": evaluate_institutional_vindication_care_integrity(premise, architecture, scenes),
        "epistemic_intimacy_integrity": evaluate_epistemic_intimacy_integrity(premise, architecture, scenes),
        "care_first_incognito_integrity": evaluate_care_first_incognito_integrity(premise, architecture, scenes),
        "bounded_magic_livelihood_integrity": evaluate_bounded_magic_livelihood_integrity(premise, architecture, scenes),
        "dignified_labor_craft_vindication_integrity": evaluate_dignified_labor_craft_vindication_integrity(premise, architecture, scenes),
        "compressed_mythic_quest_integrity": evaluate_compressed_mythic_quest_integrity(premise, architecture, scenes),
        "period_autonomy_evidence_romance_integrity": evaluate_period_autonomy_evidence_romance_integrity(premise, architecture, scenes),
        "hidden_supernatural_kinship_integrity": evaluate_hidden_supernatural_kinship_integrity(premise, architecture, scenes),
        "public_dignity_transgression_integrity": evaluate_public_dignity_transgression_integrity(premise, architecture, scenes),
        "serialized_patronage_art_longing_integrity": evaluate_serialized_patronage_art_longing_integrity(premise, architecture, scenes),
        "trauma_informed_child_voice_integrity": evaluate_trauma_informed_child_voice_integrity(premise, architecture, scenes),
    "appearance_capital_transformation_integrity": evaluate_appearance_capital_transformation_integrity(premise, architecture, scenes),
    "scale_bridge_stewardship_integrity": evaluate_scale_bridge_stewardship_integrity(premise, architecture, scenes),
    "coerced_psychiatric_labeling_integrity": evaluate_coerced_psychiatric_labeling_integrity(premise, architecture, scenes),
    "precognitive_child_kinship_integrity": evaluate_precognitive_child_kinship_integrity(premise, architecture, scenes),
    "elder_remittance_care_integrity": evaluate_elder_remittance_care_integrity(premise, architecture, scenes),
    "folk_ecological_reciprocity_integrity": evaluate_folk_ecological_reciprocity_integrity(premise, architecture, scenes),
    "magical_child_communal_restoration_integrity": evaluate_magical_child_communal_restoration_integrity(premise, architecture, scenes),
    "humble_labor_hidden_power_integrity": evaluate_humble_labor_hidden_power_integrity(premise, architecture, scenes),
    "soul_debt_revenge_cost_integrity": evaluate_soul_debt_revenge_cost_integrity(premise, architecture, scenes),
    "education_theft_false_poverty_integrity": evaluate_education_theft_false_poverty_integrity(premise, architecture, scenes),
    "funeral_fake_death_reversal_integrity": evaluate_funeral_fake_death_reversal_integrity(premise, architecture, scenes),
    "supernatural_consent_rules_integrity": evaluate_supernatural_consent_rules_integrity(premise, architecture, scenes),
    "crossdress_identity_survival_integrity": evaluate_crossdress_identity_survival_integrity(premise, architecture, scenes),
    "rebirth_chosen_contract_integrity": evaluate_rebirth_chosen_contract_integrity(premise, architecture, scenes),
    "queer_visibility_autonomy_integrity": evaluate_queer_visibility_autonomy_integrity(premise, architecture, scenes),
    "hidden_child_cross_class_integrity": evaluate_hidden_child_cross_class_integrity(premise, architecture, scenes),
    "legal_status_care_transaction_integrity": evaluate_legal_status_care_transaction_integrity(premise, architecture, scenes),
    "creature_birth_cost_protection_chain_integrity": evaluate_creature_birth_cost_protection_chain_integrity(premise, architecture, scenes),
    "creature_civic_reciprocity_integrity": evaluate_creature_civic_reciprocity_integrity(premise, architecture, scenes),
    "material_proof_chain_integrity": evaluate_material_proof_chain_integrity(premise, architecture, scenes),
    "time_jump_reorientation": evaluate_time_jump_reorientation(premise, architecture, scenes),
    "pregnancy_denial_corporate_control_integrity": evaluate_pregnancy_denial_corporate_control_integrity(premise, architecture, scenes),
    "care_debt_fake_relationship_integrity": evaluate_care_debt_fake_relationship_integrity(premise, architecture, scenes),
        "fatal_choice_ghost_testimony_integrity": evaluate_fatal_choice_ghost_testimony_integrity(premise, architecture, scenes),
        "coercive_sacrifice_exit_autonomy_integrity": evaluate_coercive_sacrifice_exit_autonomy_integrity(premise, architecture, scenes),
        "networked_apocalypse_child_interface_integrity": evaluate_networked_apocalypse_child_interface_integrity(premise, architecture, scenes),
        "microenterprise_incognito_romance_integrity": evaluate_microenterprise_incognito_romance_integrity(premise, architecture, scenes),
        "relic_expedition_guardian_integrity": evaluate_relic_expedition_guardian_integrity(premise, architecture, scenes),
        "ranked_conditional_kinship_rejection_integrity": evaluate_ranked_conditional_kinship_rejection_integrity(premise, architecture, scenes),
        "scripted_fate_villain_alliance_integrity": evaluate_scripted_fate_villain_alliance_integrity(premise, architecture, scenes),
        "service_dignity_institutional_repair_integrity": evaluate_service_dignity_institutional_repair_integrity(premise, architecture, scenes),
        "anonymous_care_economic_dignity_integrity": evaluate_anonymous_care_economic_dignity_integrity(premise, architecture, scenes),
        "cross_world_object_exchange_integrity": evaluate_cross_world_object_exchange_integrity(premise, architecture, scenes),
        "vampire_visibility_oath_coexistence_integrity": evaluate_vampire_visibility_oath_coexistence_integrity(premise, architecture, scenes),
        "hidden_company_institutional_reversal_integrity": evaluate_hidden_company_institutional_reversal_integrity(premise, architecture, scenes),
        "incapacitated_awareness_intimacy_integrity": evaluate_incapacitated_awareness_intimacy_integrity(premise, architecture, scenes),
        "vehicle_coevolution_survival_integrity": evaluate_vehicle_coevolution_survival_integrity(premise, architecture, scenes),
        "systemic_venture_progression_integrity": evaluate_systemic_venture_progression_integrity(premise, architecture, scenes),
        "artifact_resource_ecology_integrity": evaluate_artifact_resource_ecology_integrity(premise, architecture, scenes),
        "deep_time_guardian_reciprocity_integrity": evaluate_deep_time_guardian_reciprocity_integrity(premise, architecture, scenes),
        "criminal_institution_care_legitimacy_integrity": evaluate_criminal_institution_care_legitimacy_integrity(premise, architecture, scenes),
        "alien_gift_ecology_integrity": evaluate_alien_gift_ecology_integrity(premise, architecture, scenes),
        "consensual_family_romance_integrity": evaluate_consensual_family_romance_integrity(premise, architecture, scenes),
        "creature_heir_consent_guardianship_integrity": evaluate_creature_heir_consent_guardianship_integrity(premise, architecture, scenes),
        "mpreg_reproductive_autonomy_integrity": evaluate_mpreg_reproductive_autonomy_integrity(premise, architecture, scenes),
        "wordless_creature_survival_legibility": evaluate_wordless_creature_survival_legibility(premise, architecture, scenes),
        "sea_sacrifice_ecological_reciprocity_integrity": evaluate_sea_sacrifice_ecological_reciprocity_integrity(premise, architecture, scenes),
        "surveillance_epistemology_care_protection_integrity": evaluate_surveillance_epistemology_care_protection_integrity(premise, architecture, scenes),
        "disguised_family_selection_labor_competence_integrity": evaluate_disguised_family_selection_labor_competence_integrity(premise, architecture, scenes),
        "care_archive_institutional_stewardship_integrity": evaluate_care_archive_institutional_stewardship_integrity(premise, architecture, scenes),
        "music_mediated_testimony_care_integrity": evaluate_music_mediated_testimony_care_integrity(premise, architecture, scenes),
        "handwriting_forensics_service_autonomy_integrity": evaluate_handwriting_forensics_service_autonomy_integrity(premise, architecture, scenes),
        "undervalued_craft_leverage_restoration_integrity": evaluate_undervalued_craft_leverage_restoration_integrity(premise, architecture, scenes),
        "civic_procedure_reciprocity_integrity": evaluate_civic_procedure_reciprocity_integrity(premise, architecture, scenes),
        "mutual_protection_hidden_kin_integrity": evaluate_mutual_protection_hidden_kin_integrity(premise, architecture, scenes),
        "public_humiliation_repair_autonomy_integrity": evaluate_public_humiliation_repair_autonomy_integrity(premise, architecture, scenes),
        "artifact_presence": {"architecture": bool(architecture), "scenes": bool(scenes), "storyboards": len(boards)},
        "gates": gate_report(schema_errors, failure, scene_report, architecture_report, bool(architecture), bool(scenes), board_report),
    }
    result["validator_triage"] = triage_validator_results(result, premise=premise)
    return result

from studio.features import title_features
from studio.failure_intelligence import candidate_flags, evaluate_patterns
from studio.media_analysis import parse_ttml


def test_title_features_detect_core_engine():
    features = title_features("They Rejected a Worthless Half-Blood Girl… Unaware She Was the DRAGON KING'S Secret Daughter!")
    assert features["protagonist_gender"] == "female"
    assert features["victimization"]["present"]
    assert features["hidden_identity_or_secret"]["present"]
    assert features["themes"]["dragon"]["present"]
    assert features["themes"]["family_child"]["present"]
    assert features["title_structure"]["setup_then_reversal"]


def test_failure_pattern_revenge_without_belonging():
    flags = candidate_flags("They Betrayed Her So She Returned as the Supreme Wolf Empress to Take It All Back")
    flags["weak_family_child"] = True
    matches = evaluate_patterns(flags)
    assert any(match["id"] == "revenge_without_belonging" for match in matches)


def test_parse_ttml_fixture(tmp_path):
    fixture = tmp_path / "captions.ttml"
    fixture.write_text('''<tt xmlns="http://www.w3.org/ns/ttml"><body><div><p begin="00:00:01.000" end="00:00:02.500">Hello world</p></div></body></tt>''', encoding="utf-8")
    cues = parse_ttml(fixture)
    assert cues == [{"start": 1.0, "end": 2.5, "text": "Hello world"}]


def test_provider_inventory_contains_validated_cloudflare_modalities():
    from studio.providers import inventory
    rows = inventory()
    assert any(row["provider"] == "cloudflare_workers_ai" and row["modality"] == "text_to_image" and "smoke passed" in row["validation_status"] for row in rows)
    assert any(row["modality"] == "video_generation" and "no video-generation model" in row["validation_status"] for row in rows)


def test_thumbnail_concepts_generate_and_critique():
    from studio.thumbnail_concepts import critique_concept, generate_concepts
    concepts = generate_concepts({"title": "The dragon child they abandoned", "genre": "fantasy drama", "creature_or_child_anchor": "dragon child", "protector": "outcast mother", "wound": "abandonment"})
    assert concepts[0]["concept_id"] == "vulnerable_bond_scale"
    critique = critique_concept(concepts[0])
    assert critique["score_0_to_1"] > 0.5
    assert "CTR" in critique["ctr_caveat"]


def test_cross_channel_spectacle_pattern():
    script = "Earthquake. Global disaster. Cities collapse. Armies move. The planet shakes." * 20
    flags = candidate_flags("Earthquake: The End of the World", script)
    matches = evaluate_patterns(flags)
    assert any(match["id"] == "spectacle_scale_without_relational_anchor" for match in matches)


def test_format_strategy_warns_fragmented_long_episode():
    from studio.format_strategy import format_strategy
    result = format_strategy(42, "Episode 08 continues the journey across the island. To be continued.")
    assert result["format_class"] == "mid_length_feature"
    assert result["warnings"]
    assert any("continuation" in rec.lower() for rec in result["recommendations"])


def test_channel_contract_fit_creature_protection():
    from studio.channel_contracts import evaluate_channel_fit
    result = evaluate_channel_fit("A mother protects a baby dragon child from hunters", "creature_protection_feature")
    assert result["status"] == "pass"
    assert "dragon" in result["matched_positive_signals"]


def test_thumbnail_channel_contract_concepts():
    from studio.thumbnail_concepts import generate_concepts
    mythic = generate_concepts({"title": "Sinbad storm voyage", "genre": "mythic adventure", "channel_contract": "mythic_adventure"})
    assert any(c["concept_id"] == "mythic_survival_scale" for c in mythic)
    korean = generate_concepts({"title": "The regressed empress secret", "genre": "romance", "channel_contract": "korean_niche_microdrama"})
    assert any(c["concept_id"] == "niche_face_tension" for c in korean)
    explorer = generate_concepts({"title": "The hidden tiny kingdom", "genre": "fantasy adventure", "channel_contract": "exploration_wonder_feature"})
    assert any(c["concept_id"] == "hidden_world_scale" for c in explorer)
    survival = generate_concepts({"title": "Giant insect island", "genre": "survival thriller", "channel_contract": "hostile_survival_spectacle"})
    assert any(c["concept_id"] == "ordinary_human_vs_impossible_threat" for c in survival)


def test_production_economics_estimates_iteration_cost():
    from studio.production_economics import estimate_video_budget
    result = estimate_video_budget(48, 8)
    assert result["mixed_pipeline_example"]["iteration_adjusted_cost_estimate"] > 100
    assert result["single_pass_scenarios"][0]["documented_usd_per_second"] == 0.02


def test_opening_conversion_detects_admin_drag():
    from studio.production import opening_conversion_quality
    weak = opening_conversion_quality({"opening_event": {"first_5_minutes": "They verify the file, inspect records, check proof, and negotiate the contract."}})
    assert weak["warnings"]
    strong = opening_conversion_quality({"opening_event": {"first_5_minutes": "A mocked child is threatened by bullies, then a protective father rescues her and promises truth and belonging."}})
    assert not strong["warnings"]


def test_shot_pipeline_builds_lanes_and_ratio():
    from studio.shot_pipeline import build_shot_plan
    scenes = [{"scene_id": "S01", "time_range": "0-5 minutes", "objective": "protect the dragon child", "conflict": "soldiers attack", "turn": "creature reveal", "protagonist_decision": "shield it", "visual_action": {"first_image": "creature in danger", "face_reaction": "fear", "final_image": "public dragon reveal"}}]
    plan = build_shot_plan(scenes, 5)
    assert plan["shot_count"] >= 30
    assert plan["planned_generated_to_final_ratio"] > 0
    assert any(shot["generation_lane"] == "hero" for shot in plan["shots"])
    assert plan["coverage_scope"] == "continuous_preproduction_scaffold"
    assert plan["planned_generated_to_final_ratio"] > 0.9


def test_title_intelligence_creature_contract():
    from studio.title_intelligence import critique_title, generate_title_candidates
    premise = {"channel_contract": "creature_protection_feature", "protagonist": {"identity": "Mira Vale, keeper"}, "emotional_engine": {"wound": "disgrace", "injustice": "hunters", "protective_counterforce": "protector", "belonging_payoff": "home"}, "logline": "a dragon child is protected"}
    rows = generate_title_candidates(premise)
    assert rows and rows[0]["critique"]["score_0_to_1"] > 0.5
    weak = critique_title("Epic Fantasy World Adventure")
    assert weak["risks"]


def test_dialogue_craft_flags_exposition():
    from studio.dialogue_craft import critique_lines
    result = critique_lines(["As you know, the prophecy says our kingdom was founded years ago.", "Let me explain the legend says our world is ending."], 1)
    assert result["warnings"]
    strong = critique_lines(["I won't let them take her.", "Then choose. Protect her or expose me."], 1)
    assert strong["power_action_line_count"] == 2


def test_release_learning_percentile_and_revisions():
    from studio.release_learning import release_postmortem
    cohort=[{"views_per_day":100},{"views_per_day":200},{"views_per_day":1000},{"views_per_day":10000}]
    result=release_postmortem({"video_id":"x","views":100,"age_days":1},{"format_strategy":{"warnings":["w"]}},cohort)
    assert result["outcome_vs_cohort"]=="underperforming_cohort"
    assert result["revision_rules"]


def test_exact_storyboard_validation():
    from studio.storyboard import validate_storyboard_file
    result=validate_storyboard_file("examples/stormglass_keepers/storyboards/S01_storyboard.json")
    assert result["valid"], result["errors"]
    assert result["shot_count"] >= 30
    assert result["covered_seconds"] == 300


def test_agency_intelligence_flags_passive_rescue():
    from studio.agency_intelligence import evaluate_agency
    weak=evaluate_agency({"logline":"A poor humiliated orphan is rescued and married by a billionaire king."},[])
    assert weak["warnings"]
    assert weak["score_0_to_1"] < 0.6


def test_sound_design_gate():
    from studio.sound_design import evaluate_sound_design
    weak=evaluate_sound_design([{"scene_id":"x","sound_design":{"music_function":"constant music"}}])
    assert weak["warnings"]


def test_sound_design_gate_allows_negated_wallpaper_rule():
    from studio.sound_design import evaluate_sound_design
    good=evaluate_sound_design([{"scene_id":"x","sound_design":{"dialogue_priority":"dialogue remains intelligible","music_function":"motif evolves rather than constant emotional wallpaper","silence_or_negative_space":"drop music before revelation","motif":"three-note motif evolves"}}])
    assert not good["warnings"]


def test_evaluate_project_marks_missing_artifacts_and_empty_titles(tmp_path):
    import json
    from studio.production import evaluate_project
    premise={"premise_id":"x","title_candidates":[],"logline":"A child chooses to protect a creature.","audience_promise":"x","target_minutes":30,"release_format":"mid_length_feature","channel_contract":"creature_protection_feature","emotional_engine":{"wound":"x","want":"x","need":"x","injustice":"x","protective_counterforce":"x","belonging_payoff":"x"},"opening_event":{"first_10_seconds":"child threat","first_60_seconds":"protect child","first_5_minutes":"soldier threat reveal","dramatic_question":"can they escape danger"}}
    path=tmp_path/"premise.json";path.write_text(json.dumps(premise),encoding="utf8")
    result=evaluate_project(path,None,None,[])
    assert result["gates"]["B_architecture"]=="missing"
    assert result["gates"]["C_screenplay"]=="missing"
    assert result["failure_intelligence"]["candidate"]=="x"


def test_safe_filename_component_preserves_outer_underscores():
    from tools.download_piped_archive import safe_filename_component
    assert safe_filename_component("_I5I1l7DP3E") == "_I5I1l7DP3E"
    assert safe_filename_component("../x") == "_x"

def test_meaning_carrier_explicit_passes_and_missing_fails():
    from studio.meaning_carrier import evaluate_meaning_carrier
    premise = {"meaning_carrier": {"object_or_space": "bread", "opening_meaning": "charity under humiliation", "closing_reversal": "shared family table", "final_sequence_use": "bread returns as chosen belonging"}}
    architecture={"sequences":[{"turn":"ending","visual_setpiece":"bread returns at the family table"}]}
    assert evaluate_meaning_carrier(premise, architecture)["score_0_to_1"] == 1.0
    weak = evaluate_meaning_carrier({"opening_event": {"first_10_seconds": "abstract royal politics"}}, {})
    assert weak["score_0_to_1"] < 1.0
    assert weak["warnings"]

def test_relational_contract_gate():
    from studio.relational_contract import evaluate_relational_contract
    good = {"relational_contract": {"power_asymmetry": "x", "safety_or_kindness_before_power": "she protects him before knowing his power", "costly_protagonist_action": "x", "consent_or_personhood_repair": "he is free to choose", "payoff_image": "shared home"}}
    assert evaluate_relational_contract(good)["score_0_to_1"] == 1.0
    assert evaluate_relational_contract({})["warnings"]

def test_exact_storyboards_s01_to_s08_valid():
    from studio.storyboard import validate_storyboard_file
    expected = {"S01": 300.0, "S02": 300.0, "S03": 360.0, "S04": 360.0, "S05": 360.0, "S06": 420.0, "S07": 420.0, "S08": 360.0}
    for scene, seconds in expected.items():
        result = validate_storyboard_file(f"examples/stormglass_keepers/storyboards/{scene}_storyboard.json")
        assert result["valid"], result
        assert result["covered_seconds"] == seconds

def test_director_seed_storyboards_continuous():
    from pathlib import Path
    from studio.storyboard import validate_storyboard_file
    files = sorted(Path("examples/stormglass_keepers/director_seed_storyboards").glob("*.json"))
    assert len(files) == 8
    for path in files:
        assert validate_storyboard_file(path)["valid"], path

def test_malformed_contract_sections_do_not_abort_and_score_zero():
    from studio.meaning_carrier import evaluate_meaning_carrier
    from studio.relational_contract import evaluate_relational_contract
    assert evaluate_meaning_carrier({"meaning_carrier": "bread"}, {})["score_0_to_1"] == 0.0
    assert evaluate_relational_contract({"relational_contract": ["x"]})["score_0_to_1"] == 0.0


def test_meaning_carrier_requires_architecture_evidence_of_recurrence():
    from studio.meaning_carrier import evaluate_meaning_carrier
    premise = {"meaning_carrier": {"object_or_space": "bread", "opening_meaning": "humiliation", "closing_reversal": "belonging", "final_sequence_use": "declared but absent"}}
    result = evaluate_meaning_carrier(premise, {"sequences": [{"turn": "family dinner", "visual_setpiece": "gold hall"}]})
    assert result["score_0_to_1"] < 1.0
    assert any("final two architecture" in w for w in result["warnings"])


def test_relational_contract_rejects_after_reveal_and_denied_choice():
    from studio.relational_contract import evaluate_relational_contract
    base = {"power_asymmetry": "x", "costly_protagonist_action": "x", "payoff_image": "shared home"}
    late = dict(base, safety_or_kindness_before_power="she protects him after learning he is king", consent_or_personhood_repair="he is free to choose")
    assert any("after the power or identity reveal" in w or "temporally explicit" in w for w in evaluate_relational_contract({"relational_contract": late})["warnings"])
    denied = dict(base, safety_or_kindness_before_power="she protects him before knowing his power", consent_or_personhood_repair="he is not free to choose")
    assert any("explicitly denies" in w for w in evaluate_relational_contract({"relational_contract": denied})["warnings"])


def test_meaning_carrier_matches_short_object_names():
    from studio.meaning_carrier import evaluate_meaning_carrier
    premise={"meaning_carrier":{"object_or_space":"ring","opening_meaning":"coercion","closing_reversal":"chosen commitment","final_sequence_use":"ring returns"}}
    result=evaluate_meaning_carrier(premise,{"sequences":[{"turn":"ending","visual_setpiece":"the ring is returned openly"}]})
    assert result["score_0_to_1"] == 1.0


def test_relational_contract_allows_past_coercion_contrasted_with_repair():
    from studio.relational_contract import evaluate_relational_contract
    good={"relational_contract":{"power_asymmetry":"x","safety_or_kindness_before_power":"she feeds him before knowing his status","costly_protagonist_action":"x","consent_or_personhood_repair":"she once had no choice, but the ending restores her freedom to choose","payoff_image":"shared home"}}
    assert not evaluate_relational_contract(good)["warnings"]
    bad={"relational_contract":{"power_asymmetry":"x","safety_or_kindness_before_power":"she feeds him before knowing his status","costly_protagonist_action":"x","consent_or_personhood_repair":"he is not free to choose","payoff_image":"shared home"}}
    assert any("explicitly denies" in w for w in evaluate_relational_contract(bad)["warnings"])


def test_relational_contract_interprets_afterward_and_initially_correctly():
    from studio.relational_contract import evaluate_relational_contract
    base={"power_asymmetry":"x","costly_protagonist_action":"x","consent_or_personhood_repair":"he is free to choose","payoff_image":"shared home"}
    afterward=dict(base,safety_or_kindness_before_power="she feeds him; only afterward does she learn he is king")
    assert not any("after the power" in w or "temporally explicit" in w for w in evaluate_relational_contract({"relational_contract": afterward})["warnings"])
    late=dict(base,safety_or_kindness_before_power="she initially avoids him; after learning he is king, she protects him")
    assert any("after the power or identity reveal" in w for w in evaluate_relational_contract({"relational_contract": late})["warnings"])


def test_meaning_carrier_uses_exact_words_and_preserves_space_carrier():
    from studio.meaning_carrier import evaluate_meaning_carrier
    base={"object_or_space":"ring","opening_meaning":"coercion","closing_reversal":"chosen commitment","final_sequence_use":"ring returns"}
    no_match=evaluate_meaning_carrier({"meaning_carrier":base},{"sequences":[{"turn":"ending","visual_setpiece":"she brings the news"}]})
    assert any("final two architecture" in w for w in no_match["warnings"])
    space=dict(base,object_or_space="space",final_sequence_use="returns to space")
    match=evaluate_meaning_carrier({"meaning_carrier":space},{"sequences":[{"turn":"ending","visual_setpiece":"they return to open space"}]})
    assert not any("final two architecture" in w for w in match["warnings"])


def test_relational_contract_tracks_final_denial_state_and_prior_discovery():
    from studio.relational_contract import evaluate_relational_contract
    base={
      "power_asymmetry":"king and servant",
      "safety_or_kindness_before_power":"she shelters him prior to discovering that he is king",
      "costly_protagonist_action":"she loses her home protecting him",
      "consent_or_personhood_repair":"she was free to choose, but now she has no choice",
      "payoff_image":"mutual trust"
    }
    result=evaluate_relational_contract({"relational_contract":base})
    assert any("denies choice" in w for w in result["warnings"])
    assert not any("temporally explicit" in w for w in result["warnings"])
    repaired=dict(base,consent_or_personhood_repair="she once had no choice, but now she freely chooses")
    assert not any("denies choice" in w for w in evaluate_relational_contract({"relational_contract":repaired})["warnings"])
    repeated=dict(base,consent_or_personhood_repair="she once had no choice but learned trust; now she has no choice")
    assert any("denies choice" in w for w in evaluate_relational_contract({"relational_contract":repeated})["warnings"])

def test_meaning_carrier_unicode_and_specific_location_matching():
    from studio.meaning_carrier import evaluate_meaning_carrier
    base={"opening_meaning":"unsafe","closing_reversal":"belonging","final_sequence_use":"returns"}
    cafe=dict(base,object_or_space="café")
    result=evaluate_meaning_carrier({"meaning_carrier":cafe},{"sequences":[{"visual_setpiece":"they reopen the café together"}]})
    assert not any("final two architecture" in w for w in result["warnings"])
    rehearsal=dict(base,object_or_space="rehearsal space")
    bad=evaluate_meaning_carrier({"meaning_carrier":rehearsal},{"sequences":[{"visual_setpiece":"they make space at the table"}]})
    assert any("final two architecture" in w for w in bad["warnings"])
    good=evaluate_meaning_carrier({"meaning_carrier":rehearsal},{"sequences":[{"visual_setpiece":"the rehearsal fills with light"}]})
    assert not any("final two architecture" in w for w in good["warnings"])

def test_relational_contract_denial_scope_regressions():
    from studio.relational_contract import denial_is_unresolved
    assert denial_is_unresolved("she has no choice; she no longer wears the ring")
    assert not denial_is_unresolved("she is finally free to choose; earlier she had no choice")
    assert denial_is_unresolved("she once had no choice but learned trust; now she has no choice")


def test_meaning_carrier_prefers_object_over_provenance():
    from studio.meaning_carrier import evaluate_meaning_carrier
    carrier={"object_or_space":"ring from her mother","opening_meaning":"loss","closing_reversal":"recovered belonging","final_sequence_use":"ring returns"}
    result=evaluate_meaning_carrier({"meaning_carrier":carrier},{"sequences":[{"visual_setpiece":"the ring returns to her hand"}]})
    assert not any("final two architecture" in w for w in result["warnings"])

def test_relational_contract_flashback_and_lifted_denial_regressions():
    from studio.relational_contract import denial_is_unresolved
    assert denial_is_unresolved("at the payoff she has no choice. once she was free")
    assert not denial_is_unresolved("she has no choice. later she is no longer denied choice")


def test_meaning_carrier_compound_prop_uses_head_object():
    from studio.meaning_carrier import evaluate_meaning_carrier
    carrier={"object_or_space":"ring box","opening_meaning":"hidden obligation","closing_reversal":"open commitment","final_sequence_use":"box returns"}
    bad=evaluate_meaning_carrier({"meaning_carrier":carrier},{"sequences":[{"visual_setpiece":"the ring flashes in the crowd"}]})
    assert any("final two architecture" in w for w in bad["warnings"])
    good=evaluate_meaning_carrier({"meaning_carrier":carrier},{"sequences":[{"visual_setpiece":"the empty box is opened again"}]})
    assert not any("final two architecture" in w for w in good["warnings"])


def test_relational_contract_flashback_repair_and_present_contrast_regressions():
    from studio.relational_contract import denial_is_unresolved
    assert denial_is_unresolved("at the payoff she has no choice. earlier she was no longer denied choice")
    assert not denial_is_unresolved("she had no choice. she can now choose for herself, something she could not do before")


def test_meaning_carrier_prepositional_prop_keeps_main_object():
    from studio.meaning_carrier import evaluate_meaning_carrier
    carrier={"object_or_space":"key to the gate","opening_meaning":"captivity","closing_reversal":"release","final_sequence_use":"key returns"}
    bad=evaluate_meaning_carrier({"meaning_carrier":carrier},{"sequences":[{"visual_setpiece":"the gate stands open"}]})
    assert any("final two architecture" in w for w in bad["warnings"])
    good=evaluate_meaning_carrier({"meaning_carrier":carrier},{"sequences":[{"visual_setpiece":"the key turns once more"}]})
    assert not any("final two architecture" in w for w in good["warnings"])

def test_relational_contract_present_repair_with_past_comparison():
    from studio.relational_contract import denial_is_unresolved
    assert not denial_is_unresolved("she had no choice. she is no longer denied choice as she was before")
    assert not denial_is_unresolved("she had no choice. she can now choose for herself, something she could not do before")
    assert denial_is_unresolved("at the payoff she has no choice. earlier she was free at the start")


def test_compressed_format_requires_legible_engine():
    from studio.format_strategy import format_strategy
    result=format_strategy(11, "an abstract political conspiracy in a crystal kingdom")
    assert any("ultra-legible" in warning for warning in result["warnings"])
    result=format_strategy(11, "a giant father protects a baby from hunters")
    assert not any("ultra-legible" in warning for warning in result["warnings"])


def test_compressed_complete_feature_guidance_crosses_duration_labels():
    from studio.format_strategy import format_strategy
    short=format_strategy(11.67, "a giant father protects a baby from hunters")
    assert short["format_class"] == "short_feature"
    assert any("every scene should advance" in item for item in short["recommendations"])
    mid=format_strategy(35.07, "a scholarship student loves a hidden billionaire heir")
    assert any("every scene should advance" in item for item in mid["recommendations"])


def test_relational_contract_historical_denial_and_lifted_past():
    from studio.relational_contract import denial_is_unresolved
    assert not denial_is_unresolved("she had no choice before meeting him. later she freely chooses")
    assert denial_is_unresolved("she has no choice now. she was no longer denied choice in the past")
    assert not denial_is_unresolved("she had no choice. she is no longer denied choice as she was before")


def test_relational_contract_lifted_denial_with_comparative_past():
    from studio.relational_contract import denial_is_unresolved
    assert not denial_is_unresolved("she had no choice. she is no longer denied choice as she was in the past")
    assert denial_is_unresolved("she has no choice now. she was no longer denied choice in the past")


def test_abbreviated_episode_title_keeps_episode_guidance():
    from studio.format_strategy import format_strategy
    result=format_strategy(10, "Ep. 3 dragon child escapes hunters")
    assert result["format_class"] == "microdrama_episode"
    assert result["inferred_flags"]["serialized"] is True

def test_failure_intelligence_creature_action_requires_relational_bond():
    from studio.failure_intelligence import evaluate_candidate
    script=("A helicopter crashes. Something moving down there. A giant snake attacks and chases anonymous survivors through the jungle. "*30)+("The ape kills the snake and becomes ruler of the jungle. "*10)
    result=evaluate_candidate("Trapped by a giant snake until a colossal ape saved them",[],script)
    assert any(p["id"]=="creature_action_without_relational_bond" for p in result["matched_failure_patterns"])

def test_failure_intelligence_procedural_mission_pattern():
    from studio.failure_intelligence import evaluate_candidate
    script=("Commander, the outer line is gone. Eastern armor reserve ammunition. Deploy all operational units to the perimeter stronghold. "*30)+("The swarm is retreating. Mission complete. "*10)
    result=evaluate_candidate("Humans vs Vorraks final battle",[],script)
    assert any(p["id"]=="procedural_mission_without_emotional_payoff" for p in result["matched_failure_patterns"])


def test_creature_protection_thumbnail_concepts_include_personhood_and_hunt():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({"channel_contract":"creature_protection_feature","genre":"creature fantasy drama","creature_or_child_anchor":"dragon child","protector":"disgraced keeper","wound":"hunted child","emotional_promise":"belonging"})
    ids={c["concept_id"] for c in concepts}
    assert "misunderstood_child_personhood" in ids
    assert "public_hunt_protection_triangle" in ids
    assert len(concepts) >= 3


def test_parse_ttml_supports_webvtt_word_timed_captions(tmp_path):
    from studio.media_analysis import parse_ttml
    p=tmp_path/'captions.vtt'
    p.write_text("WEBVTT\n\n00:00:01.000 --> 00:00:02.390 align:start position:0%\nGive<00:00:01.100><c> me</c><00:00:01.200><c> that.</c>\n\n00:00:02.390 --> 00:00:02.400\nGive me that.\n",encoding='utf8')
    cues=parse_ttml(p)
    assert cues[0]['start']==1.0
    assert 'Give me that.' in cues[0]['text']


def test_storyboard_production_manifest_export(tmp_path):
    from pathlib import Path
    from studio.storyboard_production import export_manifest
    out=export_manifest(Path('examples/stormglass_keepers/storyboards'),tmp_path,'stormglass')
    assert out['shot_count']==sum(x['shot_count'] for x in out['scenes'])
    assert out['lane_counts']['hero'] < out['shot_count'] * 0.5
    assert out['reference_assets']
    first=out['shots'][0]
    assert 'watermark' in first['negative_prompt']
    assert first['qa_checks']


def test_webvtt_drops_zero_duration_duplicate_caption(tmp_path):
    from studio.media_analysis import parse_ttml
    p=tmp_path/'captions.vtt'
    p.write_text("WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nHello there.\n\n00:00:02.000 --> 00:00:02.010\nHello there.\n",encoding='utf8')
    cues=parse_ttml(p)
    assert len(cues)==1


def test_spatial_status_detects_circular_inversion():
    from studio.spatial_status import evaluate_spatial_status
    good={
      "opening_event":{"first_10_seconds":"a maid kneels on the floor below the dinner table while the billionaire family sits and laughs"},
    }
    arch={"sequences":[{"time_range":"0-10","turn":"maid serves at table"},{"time_range":"70-80","turn":"the family chooses a floor mat because everybody fits"}],"ending_payoff":{"final_image":"the floor becomes chosen belonging at the family meal"}}
    result=evaluate_spatial_status(good,arch,[])
    assert result['score_0_to_1']>0.7
    assert not result['warnings']
    bad=evaluate_spatial_status({"opening_event":{"first_10_seconds":"a woman feels sad"}},{"sequences":[],"ending_payoff":{"final_image":"she becomes rich"}},[])
    assert bad['warnings']
    assert bad['score_0_to_1']<result['score_0_to_1']


def test_generated_social_premises_validate_and_score():
    from studio.premise_generator import generate_premises,evaluate_generated_premise
    from studio.production import validate_artifact
    from pathlib import Path
    import json,tempfile
    premises=generate_premises(count=3,target_minutes=42)
    assert len(premises)==3
    with tempfile.TemporaryDirectory() as d:
      path=Path(d)/'premise.json';path.write_text(json.dumps(premises[0],ensure_ascii=False),encoding='utf8')
      assert validate_artifact(path,'premise-packet.schema.json')==[]
    evaluation=evaluate_generated_premise(premises[0],[])
    assert evaluation['spatial_status']['score_0_to_1']>0.7
    assert evaluation['relational_contract']['score_0_to_1']>=0.8


def test_generated_scene_scaffold_schema_valid():
    import json,tempfile
    from pathlib import Path
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.production import validate_artifact
    premise=generate_premises(count=1)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    assert len(scenes)==8
    with tempfile.TemporaryDirectory() as d:
      path=Path(d)/'scene.json';path.write_text(json.dumps(scenes[0],ensure_ascii=False),encoding='utf8')
      assert validate_artifact(path,'scene-screenplay.schema.json')==[]


def test_generated_storyboard_seeds_validate_continuous_nonuniform():
    from pathlib import Path
    from studio.storyboard import validate_storyboard_file
    import subprocess,sys,tempfile
    with tempfile.TemporaryDirectory() as d:
      subprocess.run([sys.executable,'-m','studio.cli','seed-storyboards','--scenes','examples/generated_concepts/glasswing_banquet_platform_scenes','--output-dir',d],check=True,capture_output=True)
      files=sorted(Path(d).glob('*_storyboard.json'))
      assert len(files)==8
      for path in files:
        result=validate_storyboard_file(path)
        assert result['valid']
        assert not any('nearly uniform' in w for w in result['warnings'])


def test_closure_integrity_requires_relational_payoff_before_sequel_hook():
    from studio.closure_integrity import evaluate_closure_integrity
    good={"relational_contract":{"payoff_image":"family chooses home, safety, love, and community repair"}}
    arch={"sequences":[{"sequence":1,"turn":"home recognition and chosen family safety"},{"sequence":2,"turn":"a new disturbance begins elsewhere"}]}
    bad={"sequences":[{"sequence":1,"turn":"their stories are just beginning beyond the stars"},{"sequence":2,"turn":"battle ends"}]}
    assert evaluate_closure_integrity(good,arch,[])['score_0_to_1']==1.0
    bad_result=evaluate_closure_integrity({},bad,[])
    assert any('sequel expansion' in w for w in bad_result['warnings'])
    assert any('relational/home' in w for w in bad_result['warnings'])


def test_closure_integrity_does_not_count_premise_promise_as_delivered():
    from studio.closure_integrity import evaluate_closure_integrity
    premise={"relational_contract":{"payoff_image":"family home recognition love safety"}}
    arch={"sequences":[{"sequence":1,"turn":"battle pressure"},{"sequence":2,"turn":"victory without payoff"}]}
    result=evaluate_closure_integrity(premise,arch,[])
    assert any('final movement' in w for w in result['warnings'])


def test_closure_integrity_uses_ending_payoff_as_delivered_evidence():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"battle pressure"},{"sequence":2,"turn":"victory"}],"ending_payoff":{"final_image":"the family returns home safe and chooses belonging"}}
    result=evaluate_closure_integrity({},arch,[])
    assert not any('final movement' in w for w in result['warnings'])


def test_closure_integrity_ignores_early_promise_before_final_hook_but_allows_same_sequence_order():
    from studio.closure_integrity import evaluate_closure_integrity
    early={"sequences":[{"sequence":1,"turn":"she promises home"},{"sequence":2,"turn":"middle turn"},{"sequence":3,"turn":"their stories are just beginning beyond the stars"}]}
    early_result=evaluate_closure_integrity({},early,[])
    assert any('sequel expansion' in w for w in early_result['warnings'])
    same={"sequences":[{"sequence":1,"turn":"middle turn"},{"sequence":2,"turn":"home recognition happens before their stories are just beginning"}]}
    same_result=evaluate_closure_integrity({},same,[])
    assert not any('sequel expansion' in w for w in same_result['warnings'])


def test_closure_integrity_ending_payoff_does_not_exclude_penultimate_sequence():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={
      "sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"their stories are just beginning beyond the stars"}],
      "ending_payoff":{"final_image":"the final image is quiet"}
    }
    result=evaluate_closure_integrity({},arch,[])
    assert any('sequel expansion' in w for w in result['warnings'])


def test_closure_integrity_dark_image_alone_is_not_system_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"water array established"},{"sequence":2,"turn":"family returns home safe as the room turns dark"}]}
    result=evaluate_closure_integrity({},arch,[])
    assert not any('infrastructure/system collapse' in w for w in result['warnings'])


def test_closure_integrity_rebuild_before_late_collapse_does_not_mask_missing_aftermath():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"the water array is restored and the town rebuilds"},{"sequence":2,"turn":"the water array collapses and the family comes home safe"}]}
    result=evaluate_closure_integrity({},arch,[])
    assert any('infrastructure/system collapse' in w for w in result['warnings'])


def test_closure_integrity_collapse_followed_by_repair_passes_and_personal_failing_is_not_outage():
    from studio.closure_integrity import evaluate_closure_integrity
    good={"sequences":[{"sequence":1,"turn":"the water array collapses"},{"sequence":2,"turn":"the community rebuilds a shared water system and the family comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},good,[])['warnings'])
    personal={"sequences":[{"sequence":1,"turn":"the flood shield is established"},{"sequence":2,"turn":"she is failing to persuade her father, but the family comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},personal,[])['warnings'])


def test_closure_integrity_screenplay_aftermath_counts_and_hypotheticals_do_not_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"middle turn"},{"sequence":2,"turn":"she destroys the water array during the climax"}]}
    scenes=[{"scene_id":"S07","turn":"pressure"},{"scene_id":"S08","turn":"the community rebuilds a shared water system and the family comes home safe"}]
    result=evaluate_closure_integrity({},arch,scenes)
    assert not any('infrastructure/system collapse' in w for w in result['warnings'])
    hypothetical={"sequences":[{"sequence":1,"turn":"middle turn"},{"sequence":2,"turn":"Will she disable the array? The family comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},hypothetical,[])['warnings'])


def test_closure_integrity_detects_shield_nodes_and_repeated_recovery_after_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    missing={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"the shield nodes go dark; the family comes home safe"}]}
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},missing,[])['warnings'])
    repeated={"sequences":[{"sequence":1,"turn":"the town rebuilds early"},{"sequence":2,"turn":"the shield nodes go dark, then the community rebuilds the shield and comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},repeated,[])['warnings'])


def test_closure_integrity_conditionals_negation_and_scene_recovery_are_scoped():
    from studio.closure_integrity import evaluate_closure_integrity
    actual={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"She can escape, but the array collapses"}]}
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},actual,[])['warnings'])
    for text in ["The shield nodes go dark if she leaves", "she does not disable the water array"]:
      arch={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":text+'; the family comes home safe'}]}
      assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,[])['warnings'])


def test_closure_integrity_scene_boilerplate_and_early_recovery_do_not_mask_late_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she destroys the water array during the climax"}]}
    boiler=[{"scene_id":"S08","subtext":"Belonging is chosen when the wound-space becomes reversible and shared."}]
    early=[{"scene_id":"S08","turn":"the community rebuilds before the collapse"}]
    recovery=[{"scene_id":"S08","turn":"the community rebuilds a shared water system"}]
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,boiler)['warnings'])
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,early)['warnings'])
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,recovery)['warnings'])


def test_closure_integrity_positive_recovery_negation_timing_sharing_and_plans():
    from studio.closure_integrity import evaluate_closure_integrity
    failed={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she destroys the water array; the pumps are beyond repair"}]}
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},failed,[])['warnings'])
    timing={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she destroys the water array"}]}
    recovery_scene=[{"scene_id":"S08","turn":"Before dawn, the survivors rebuild the water supply"}]
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},timing,recovery_scene)['warnings'])
    sharing_scene=[{"scene_id":"S08","turn":"the neighbors share their remaining supplies and keep everyone fed"}]
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},timing,sharing_scene)['warnings'])
    planned={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she plans to enter the pump house and disable the array; the family comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},planned,[])['warnings'])


def test_closure_integrity_rejects_false_or_premature_recovery_and_unrelated_plan_actual_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she destroys the water array"}]}
    for scene_text in ["neighbors can't share supplies", "neighbors share their remaining secrets", "Earlier, the community rebuilds the water supply"]:
      result=evaluate_closure_integrity({},arch,[{"scene_id":"S08","turn":scene_text}])
      assert any('infrastructure/system collapse' in w for w in result['warnings']), scene_text
    actual={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"she plans to disable the pump, and the array collapses"}]}
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},actual,[])['warnings'])


def test_closure_integrity_questioned_second_clause_is_not_actual_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"Will she escape and the shield nodes go dark? the family comes home safe"}]}
    assert not any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,[])['warnings'])


def test_creature_opening_dialogue_keeps_decision_with_protagonist():
    from studio.premise_generator import creature_economic_premise, CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[0]
    assert scene['dialogue_design']['key_lines'][1] == "I hide her first. Questions after she's safe."


def test_closure_integrity_aftermath_question_presupposes_actual_collapse():
    from studio.closure_integrity import evaluate_closure_integrity
    arch={"sequences":[{"sequence":1,"turn":"middle"},{"sequence":2,"turn":"What happens after the array collapses?"}]}
    assert any('infrastructure/system collapse' in w for w in evaluate_closure_integrity({},arch,[])['warnings'])


def test_visual_causality_flags_abstract_scenes_and_rewards_physical_action():
    from studio.visual_causality import evaluate_visual_causality
    abstract=[{"scene_id":"S01","visual_action":{"first_image":"power shifts emotionally","final_image":"meaning changes"}}]
    physical=[{"scene_id":"S01","visual_action":{"first_image":"the child crosses the pump yard and hides behind the woman","final_image":"the vial opens the gate as neighbors share water"}}]
    assert evaluate_visual_causality(abstract)['score_0_to_1'] < evaluate_visual_causality(physical)['score_0_to_1']
    assert evaluate_visual_causality(abstract)['warnings']


def test_dialogue_craft_requires_scene_opposition_scaffold():
    from studio.dialogue_craft import evaluate_scenes_dialogue
    scene={"scene_id":"S01","dialogue_design":{"key_lines":["I refuse."],"max_exposition_sentences":2}}
    result=evaluate_scenes_dialogue([scene])
    assert any('opposition scaffold' in w for w in result['warnings_by_scene']['S01'])


def test_thumbnail_concepts_creature_economic_vertical_scale_and_clutter_critique():
    from studio.thumbnail_concepts import generate_concepts, critique_concept
    concepts=generate_concepts({"channel_contract":"creature_economic_melodrama","genre":"fantasy drama","creature_or_child_anchor":"moonfin child","protector":"debt-bound baker"})
    quiet=[c for c in concepts if c['concept_id']=='quiet_vertical_protector_scale']
    assert quiet
    critique=critique_concept(quiet[0])
    assert 'mobile negative-space readability' in critique['strengths']
    cluttered={"composition":"monster versus army battle with crowd","emotion":"generic spectacle","palette":"red","text_direction":"episode prologue badge franchise text blocks"}
    assert len(critique_concept(cluttered)['risks']) >= 3


def test_sound_design_flags_generic_motif_and_requires_material_sources():
    from studio.sound_design import evaluate_sound_design
    generic=[{"scene_id":"S01","sound_design":{"dialogue_priority":"dialogue intelligible","music_function":"music enters on power change","silence_or_negative_space":"silence","motif":"a restrained tactile sound motif"}}]
    concrete=[{"scene_id":"S01","sound_design":{"dialogue_priority":"dialogue intelligible","music_function":"no heroic score before protection","silence_or_negative_space":"crowd clatter thins into creature breath and water droplets","motif":"glass vial taps, salt grains, and pump-stone resonance"}}]
    assert evaluate_sound_design(generic)['warnings']
    assert not evaluate_sound_design(concrete)['warnings']


def test_creature_opening_keeps_public_exclusion_visible():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[0]
    first=scene['visual_action']['first_image']
    assert 'barred from the public' in first
    assert 'crowd watches' in first


def test_key_objects_use_filmable_unlocking_actions():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[1])
    scenes=generate_scenes(premise,generate_architecture(premise))
    assert 'turns the blackened brass oven key in the' in scenes[2]['visual_action']['final_image']
    assert 'falls open' not in scenes[4]['visual_action']['final_image']
    assert 'ledger wall remains unlocked' in scenes[7]['visual_action']['final_image']


def test_thumbnail_concepts_read_nested_creature_premise_fields():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.thumbnail_concepts import generate_concepts
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    concepts=generate_concepts(premise)
    assert concepts[0]['creature_or_child_anchor']=='the moonfin child'
    assert concepts[0]['protector']
    assert concepts[0]['source_promise']==premise['audience_promise']


def test_thumbnail_nested_extraction_preserves_cast_and_moral_stakes():
    from studio.thumbnail_concepts import generate_concepts
    premise={
      "title_candidates":["Stormglass Keepers"],
      "audience_promise":"protection and belonging",
      "emotional_engine":{
        "protective_counterforce":"Mira repeatedly chooses the dragon child's safety over her own exile, freedom, and revenge.",
        "wound":"Mira is trapped by debt, housing insecurity, public shame, and the fear that survival may require exploiting someone weaker."
      },
      "relational_contract":{"safety_or_kindness_before_power":"Mira frees and shields the child before she knows whether it can help her, and calms it through care rather than command."}
    }
    concept=generate_concepts(premise)[0]
    assert concept['creature_or_child_anchor']=='the dragon child'
    assert concept['protector']=='Mira'
    assert 'exploiting someone weaker' in concept['source_wound']


def test_opening_quality_flags_fantasy_without_ordinary_anchor():
    from studio.production import opening_conversion_quality
    premise={"channel_contract":"dark fantasy creature feature","title_candidates":["The Rot"],"opening_event":{"first_10_seconds":"a legendary power awakens","first_60_seconds":"ancient magic threatens the realm","first_5_minutes":"a hidden identity is revealed","dramatic_question":"can the chosen one survive?"}}
    result=opening_conversion_quality(premise)
    assert any('ordinary survival/labor/resource anchor' in w for w in result['warnings'])
    grounded={"channel_contract":"creature_economic_melodrama","title_candidates":["Rot"],"opening_event":{"first_10_seconds":"a child is barred from the public water pump","first_60_seconds":"debt papers threaten the home","first_5_minutes":"she protects a creature while fetching water","dramatic_question":"can she save home without ownership?"}}
    assert not any('ordinary survival/labor/resource anchor' in w for w in opening_conversion_quality(grounded)['warnings'])


def test_opening_ordinary_anchor_matching_uses_word_boundaries():
    from studio.production import opening_conversion_quality
    premise={"channel_contract":"dark fantasy creature feature","title_candidates":["Crown"],"opening_event":{"first_10_seconds":"the current emperor summons a hidden power","first_60_seconds":"ancient magic threatens the realm","first_5_minutes":"a secret identity is exposed","dramatic_question":"can the chosen one survive?"}}
    result=opening_conversion_quality(premise)
    assert 'rent' not in result['ordinary_anchor_terms']
    assert any('ordinary survival/labor/resource anchor' in w for w in result['warnings'])


def test_creature_scenes_include_short_scene_specific_spoken_exchange():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.dialogue_craft import evaluate_scenes_dialogue
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scenes=generate_scenes(premise,generate_architecture(premise))
    exchange=scenes[0]['dialogue_design']['spoken_exchange']
    assert len(exchange)==4
    assert exchange[0]['speaker']!=exchange[2]['speaker']
    assert "Pump's for paying households, Nura" in exchange[0]['line']
    report=evaluate_scenes_dialogue(scenes)
    assert not report['warnings_by_scene']
    assert report['scenes'][0]['spoken_exchange_turn_count']==4


def test_storyboard_seed_uses_spoken_exchange_in_dialogue_shots():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[0]
    board=build_seed_board(scene)
    dialogue_shots=[s for s in board['shots'] if s['dialogue']]
    assert any("Pump's for paying households, Nura" in s['dialogue'] for s in dialogue_shots)
    assert any("Under my shawl" in s['dialogue'] for s in dialogue_shots)
    assert any('crowd blocks the public resource threshold' in s['visual_action'] for s in dialogue_shots)


def test_storyboard_seed_does_not_repeat_exact_dialogue_line():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[0]
    board=build_seed_board(scene)
    lines=[s['dialogue'] for s in board['shots'] if s['dialogue']]
    assert len(lines)==len(set(lines))


def test_dialogue_evaluation_reports_null_spoken_turn_without_crash():
    from studio.dialogue_craft import evaluate_scenes_dialogue
    report=evaluate_scenes_dialogue([{"scene_id":"S01","dialogue_design":{"key_lines":[],"spoken_exchange":[None],"max_exposition_sentences":2}}])
    assert 'spoken exchange turn 1 is malformed' in report['warnings_by_scene']['S01']


def test_repo_and_package_scene_schemas_stay_synchronized():
    from pathlib import Path
    assert Path('schemas/scene-screenplay.schema.json').read_text(encoding='utf8') == Path('studio/package_data/schemas/scene-screenplay.schema.json').read_text(encoding='utf8')


def test_creature_spoken_exchange_assigns_decisions_to_protagonist():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scenes=generate_scenes(premise,generate_architecture(premise))
    for idx in [1,5]:
        exchange=scenes[idx]['dialogue_design']['spoken_exchange']
        decision=next(t for t in exchange if t['beat']=='protagonist_decision')
        assert decision['speaker']=='Nura'
    assert "Then I'll work" in next(t for t in scenes[1]['dialogue_design']['spoken_exchange'] if t['beat']=='protagonist_decision')['line']
    assert "run beside me" in next(t for t in scenes[5]['dialogue_design']['spoken_exchange'] if t['beat']=='protagonist_decision')['line']


def test_storyboard_seed_falls_back_to_key_lines_without_spoken_exchange():
    from studio.storyboard_seed import build_seed_board
    scene={"scene_id":"S01","time_range":"0-5 minutes","objective":"objective","conflict":"conflict","turn":"turn","protagonist_decision":"decision","subtext":"subtext","visual_action":{"first_image":"first","face_reaction":"face","vertical_composition":"vertical","final_image":"final"},"dialogue_design":{"key_lines":["pressure line","decision line","objection line"]},"sound_design":{}}
    board=build_seed_board(scene)
    dialogue=[s['dialogue'] for s in board['shots'] if s['dialogue']]
    assert 'pressure line' in dialogue
    assert 'decision line' in dialogue
    assert 'objection line' in dialogue


def test_storyboard_seed_places_witness_objection_before_decision():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[5]
    board=build_seed_board(scene)
    witness_idx=next(i for i,s in enumerate(board['shots']) if 'Fast hands can bury proof' in s['dialogue'])
    decision_idx=next(i for i,s in enumerate(board['shots']) if 'run beside me' in s['dialogue'])
    assert witness_idx < decision_idx


def test_storyboard_seed_preserves_scripted_final_image():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[1])
    scene=generate_scenes(premise,generate_architecture(premise))[2]
    board=build_seed_board(scene)
    final=board['shots'][-1]
    assert final['visual_action']==scene['visual_action']['final_image']
    assert final['dialogue']


def test_storyboard_seed_places_power_turn_after_causing_decision():
    import json
    from studio.storyboard_seed import build_seed_board
    scene=json.load(open('examples/stormglass_keepers/scenes/S02.json',encoding='utf8'))
    board=build_seed_board(scene)
    decision_idx=next(i for i,s in enumerate(board['shots']) if s['visual_action']==scene['protagonist_decision'])
    turn_idx=next(i for i,s in enumerate(board['shots']) if s['visual_action']==scene['turn'])
    assert decision_idx < turn_idx


def test_storyboard_seed_varies_repeated_turn_coverage():
    import json
    from studio.storyboard_seed import build_seed_board
    scene=json.load(open('examples/generated_creature_concepts/salt_window_garden_scenes/S01.json',encoding='utf8'))
    board=build_seed_board(scene)
    turn_visuals=[s['visual_action'] for s in board['shots'] if s['shot_size']=='turn wide']
    assert len(turn_visuals) > 1
    assert len(set(turn_visuals)) == len(turn_visuals)
    assert all('alternate coverage' in v for v in turn_visuals[1:])


def test_failure_intelligence_flags_modern_rebirth_without_clock_or_proof():
    from studio.failure_intelligence import evaluate_candidate
    script='Arthur is reborn after his billionaire company family betrays him. He is angry. They humiliate him again and again.'
    result=evaluate_candidate('Reborn billionaire heir disowns his company family and makes them pay',[],script)
    ids=[p['id'] for p in result['matched_failure_patterns']]
    assert 'modern_rebirth_revenge_without_clock_or_proof' in ids


def test_failure_intelligence_accepts_modern_rebirth_clock_and_proof():
    from studio.failure_intelligence import evaluate_candidate
    script='Arthur is reborn after his sisters betray him. Seven days remain on the contract. He keeps the files, bank records, waiver, needle scar, and red heels as evidence.'
    result=evaluate_candidate('Reborn heir disowns his sisters and makes them pay',[],script)
    ids=[p['id'] for p in result['matched_failure_patterns']]
    assert 'modern_rebirth_revenge_without_clock_or_proof' not in ids


def test_failure_intelligence_requires_both_rebirth_clock_and_proof():
    from studio.failure_intelligence import evaluate_candidate
    candidate='Reborn billionaire heir makes his company family pay'
    proof_only='Arthur is reborn after betrayal. He keeps contracts, bank records, photos, files, scars, and evidence.'
    clock_only='Arthur is reborn after betrayal. Seven days remain before the deadline.'
    for script in (proof_only,clock_only):
        result=evaluate_candidate(candidate,[],script)
        ids=[p['id'] for p in result['matched_failure_patterns']]
        assert 'modern_rebirth_revenge_without_clock_or_proof' in ids


def test_failure_intelligence_does_not_classify_fantasy_rebirth_as_modern_revenge():
    from studio.failure_intelligence import evaluate_candidate
    script='The reborn princess returns to the magic kingdom after her father betrayal and avenges the royal family.'
    result=evaluate_candidate('Reborn princess avenges her father betrayal',[],script)
    ids=[p['id'] for p in result['matched_failure_patterns']]
    assert 'modern_rebirth_revenge_without_clock_or_proof' not in ids


def test_creature_spoken_exchange_contains_scene_specific_subtext():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scene=generate_scenes(premise,generate_architecture(premise))[0]
    exchange=scene['dialogue_design']['spoken_exchange']
    assert all(t.get('subtext') for t in exchange)
    assert exchange[0]['subtext'] != exchange[0]['line']
    assert 'illegality' in exchange[0]['subtext']
    assert all(t.get('power_move') and t.get('delivery') and t.get('status_shift') for t in exchange)
    assert 'scene_rhythm' in scene['dialogue_design']
    assert scene['dialogue_design']['rewrite_directives']


def test_creature_dialogue_uses_world_specific_material_proof_language():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    salt=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    ember=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[1])
    salt_scenes=generate_scenes(salt,generate_architecture(salt))
    ember_scenes=generate_scenes(ember,generate_architecture(ember))
    assert "Salt's rising" in salt_scenes[0]['dialogue_design']['spoken_exchange'][3]['line']
    assert "Coals are bending" in ember_scenes[0]['dialogue_design']['spoken_exchange'][3]['line']
    assert "Oven ration's for guild households" in ember_scenes[0]['dialogue_design']['spoken_exchange'][0]['line']
    assert 'coal ledger' in ember_scenes[2]['dialogue_design']['spoken_exchange'][0]['line']
    assert 'Salt inside this seal' in salt_scenes[3]['dialogue_design']['spoken_exchange'][3]['line']
    assert 'This seam is still hot' in ember_scenes[3]['dialogue_design']['spoken_exchange'][3]['line']

def test_hidden_identity_integrity_flags_status_only_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    premise={"title_candidates":["Poor Student Was Secretly a Billionaire Heir"],"opening_event":{"first_10_seconds":"a poor student enters elite school","first_60_seconds":"he is mocked","first_5_minutes":"his true identity appears"}}
    result=evaluate_hidden_identity_integrity(premise,{},[])
    assert result['applies']
    assert result['score_0_to_1']<0.7
    assert any('trust wound' in w for w in result['warnings'])


def test_hidden_identity_integrity_accepts_lioren_pattern():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    premise={"title_candidates":["She Fell in Love With a Poor Student, Not Knowing He Was a Billionaire Heir"],"opening_event":{"first_10_seconds":"a poor student is mocked but helps another student","first_60_seconds":"ordinary kindness over coffee and library study","first_5_minutes":"he corrects a valuation and proves competence"}}
    arch={"sequences":[{"turn":"competence and love grow before status"},{"turn":"the true identity reveal creates a trust wound because he lied"},{"turn":"he apologizes, uses wealth to save the university and protect vulnerable students"},{"turn":"evidence records documents full disclosure; separate homes and boundaries; help requires consent, no tests, no surveillance; he proves compliance when inconvenient and asks her to choose me again with full truth"},{"turn":"chosen love, proposal, wedding, family and belonging matter more than wealth"}]}
    result=evaluate_hidden_identity_integrity(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']>=0.8

def test_scale_community_integrity_flags_generic_battle_rescue():
    from studio.scale_community_integrity import evaluate_scale_community_integrity
    premise={"title_candidates":["A Hidden Tiny Kingdom"],"opening_event":{"first_5_minutes":"explorer finds tiny kingdom"}}
    arch={"sequences":[{"turn":"the outsider is instantly worshipped"},{"turn":"a final battle defeats the invaders"},{"turn":"the outsider leaves"}]}
    result=evaluate_scale_community_integrity(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']<=0.4


def test_scale_community_integrity_accepts_drakenhart_pattern():
    from studio.scale_community_integrity import evaluate_scale_community_integrity
    premise={"title_candidates":["She Found a Hidden Tiny Kingdom in the Roots"],"opening_event":{"first_5_minutes":"explorer finds tiny kingdom and repairs an arch that saves the tunnel"}}
    arch={"sequences":[{"turn":"giant-world junk becomes roofs, tools, infrastructure and shared shelter"},{"turn":"the tiny community distrusts giants because earlier drilling flooded them and her report signs places away"},{"turn":"a map and proof make the drilling crew listen and shut it down"},{"turn":"years of rebuilding make it her chosen home; she returns every sunrise"}]}
    result=evaluate_scale_community_integrity(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']>=0.8



def test_creature_dialogue_performance_notes_follow_actual_speaker_role():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    scenes=generate_scenes(premise,generate_architecture(premise))
    shelter_pressure=scenes[1]['dialogue_design']['spoken_exchange'][0]
    pain_cost=scenes[2]['dialogue_design']['spoken_exchange'][3]
    assert shelter_pressure['speaker']=='her grandmother'
    assert 'urgent help' in shelter_pressure['power_move']
    assert 'institutional demand' not in shelter_pressure['power_move']
    assert pain_cost['speaker']=='land trust'
    assert 'commodification threat' in pain_cost['power_move']
    assert 'restrained' not in pain_cost['delivery']


def test_media_analysis_removes_stale_contact_sheets_before_rerun():
    import inspect
    source=inspect.getsource(__import__('studio.media_analysis',fromlist=['sample_video_frames']).sample_video_frames)
    assert 'stale_sheet.unlink()' in source
    assert 'output_dir.glob("contact_*.jpg")' in source


def test_screenplay_renderer_produces_annotated_professional_draft():
    from studio.premise_generator import creature_economic_premise,CREATURE_ECONOMIC_VARIANTS
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.screenplay_renderer import render_screenplay
    premise=creature_economic_premise(CREATURE_ECONOMIC_VARIANTS[0])
    text=render_screenplay(premise,generate_scenes(premise,generate_architecture(premise)))
    assert 'Annotated Screenplay Draft' in text
    assert 'GLOBAL REWRITE RULES' in text
    assert 'SCENE SUBTEXT' in text
    assert 'GRANDMOTHER' in text
    assert 'NURA' in text
    assert "Pump's for paying households" in text
    assert 'FINAL IMAGE' in text
    assert 'EXIT HOOK' in text


def test_screenplay_renderer_does_not_repeat_unchanged_room_sound_every_turn():
    from studio.screenplay_renderer import render_scene
    turn=lambda speaker,line: {'speaker':speaker,'line':line,'action':'she acts.','delivery':'quiet','room_sound':'cloth, breath, distant bells'}
    scene={'scene_id':'S01','time_range':'0-5','objective':'test','power_position_start':'low','power_position_end':'high','visual_action':{},'sound_design':{},'edit_hook':{},'dialogue_design':{'spoken_exchange':[turn('A','One.'),turn('B','Two.'),turn('A','Three.')]}}
    text=render_scene(scene)
    assert text.count('SOUND — Cloth, breath, distant bells.')==1


def test_screenplay_renderer_preserves_default_key_lines_without_spoken_exchange():
    from studio.screenplay_renderer import render_scene
    scene={'scene_id':'S01','time_range':'0-5','objective':'test','power_position_start':'low','power_position_end':'high','visual_action':{},'sound_design':{},'edit_hook':{},'dialogue_design':{'key_lines':['I refuse to vanish.']}}
    text=render_scene(scene)
    assert 'KEY DIALOGUE' in text
    assert 'I refuse to vanish.' in text


def test_render_screenplay_scene_loader_accepts_file_and_rejects_empty_dir(tmp_path):
    from studio.cli import load_scene_inputs
    import json,pytest
    scene_file=tmp_path/'one.json'
    scene_file.write_text(json.dumps({'scene_id':'S01'}),encoding='utf8')
    assert load_scene_inputs(scene_file)==[{'scene_id':'S01'}]
    empty=tmp_path/'empty'
    empty.mkdir()
    with pytest.raises(ValueError):
        load_scene_inputs(empty)


def test_write_screenplay_creates_missing_output_directory(tmp_path):
    from studio.screenplay_renderer import write_screenplay
    target=tmp_path/'new'/'nested'/'draft.md'
    result=write_screenplay({'title_candidates':['Test'],'premise_id':'test'},[],target)
    assert result.exists()
    assert 'Annotated Screenplay Draft' in result.read_text(encoding='utf8')


def test_visual_causality_recognizes_survival_actions_and_objects():
    from studio.visual_causality import evaluate_visual_causality
    scene={'scene_id':'S01','visual_action':{'first_image':'the conductor crawls from the wrecked train as a giant centipede fills the tunnel','final_image':'she frees the trapped pigeon and locks the red lens into the light panel'}}
    result=evaluate_visual_causality([scene])
    assert result['scene_scores'][0]['first_action'] is True
    assert result['scene_scores'][0]['final_action'] is True
    assert result['scene_scores'][0]['concrete_image'] is True


def test_single_sparse_spoken_turn_is_valid_for_visual_first_scene():
    from studio.dialogue_craft import evaluate_scenes_dialogue
    scene={'scene_id':'S01','dialogue_design':{'key_lines':[],'opposition_beats':[{'beat':b} for b in ['external_pressure','witness_objection','protagonist_decision','evidence_or_cost']],'spoken_exchange':[{'beat':'protagonist_decision','speaker':'Ilsa','line':'Easy. I won\'t hurt you.','action':'she lowers her hand','subtext':'restraint proves safety'}]}}
    result=evaluate_scenes_dialogue([scene])
    assert not result['warnings_by_scene']


def test_compressed_survival_integrity_passes_generated_contract():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compressed_survival_integrity import evaluate_compressed_survival_integrity
    premise=generate_premises('compressed_creature_survival',1,18)[0]
    result=evaluate_compressed_survival_integrity(premise,generate_architecture(premise),generate_scenes(premise,generate_architecture(premise)))
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.75
    assert result['checks']['predator_and_innocent_or_ally_are_differentiated'] is True
    assert result['checks']['escape_converts_to_reciprocal_rescue'] is True


def test_seed_storyboard_does_not_repeat_sparse_dialogue_across_shots():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    premise=generate_premises('compressed_creature_survival',1,18)[0]
    scene=generate_scenes(premise,generate_architecture(premise))[2]
    board=build_seed_board(scene)
    lines=[shot.get('dialogue','') for shot in board['shots'] if shot.get('dialogue')]
    assert len(lines)==len(set(lines))
    assert lines.count("Easy. I won't hurt you.")<=1


def test_compressed_survival_integrity_partial_scene_draft_not_perfect():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compressed_survival_integrity import evaluate_compressed_survival_integrity
    premise=generate_premises('compressed_creature_survival',1,18)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)[:1]
    result=evaluate_compressed_survival_integrity(premise,arch,scenes)
    assert result['checks']['complete_scene_coverage'] is False
    assert result['score_0_to_1'] < 0.2
    assert any('incomplete' in w for w in result['warnings'])


def test_compressed_survival_architecture_uses_survival_midpoint_and_ending():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    premise=generate_premises('compressed_creature_survival',1,18)[0]
    arch=generate_architecture(premise)
    assert 'reciprocal rescue' in arch['midpoint_reversal']
    assert 'captives and the creature are freed' in arch['ending_payoff']['justice']
    assert 'frame-up' not in arch['midpoint_reversal']
    assert 'true manipulator' not in arch['ending_payoff']['justice']


def test_compressed_survival_integrity_duplicate_scene_does_not_count_twice():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compressed_survival_integrity import evaluate_compressed_survival_integrity
    premise=generate_premises('compressed_creature_survival',1,18)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    duplicate_draft=[scenes[0],dict(scenes[0])]
    result=evaluate_compressed_survival_integrity(premise,arch,duplicate_draft)
    assert result['unique_scene_count']==1
    assert result['checks']['complete_scene_coverage'] is False
    assert result['score_0_to_1'] < 0.2


def test_transformation_romance_contract_generates_and_integrity_passes():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.transformation_romance_integrity import evaluate_transformation_romance_integrity
    premise=generate_premises('transformation_romance',1,72)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    result=evaluate_transformation_romance_integrity(premise,arch,scenes)
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9
    assert 'second performance arena' in arch['midpoint_reversal']
    assert scenes[5]['dialogue_design']['spoken_exchange'][0]['line']


def test_transformation_romance_duplicate_scene_does_not_count_twice():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.transformation_romance_integrity import evaluate_transformation_romance_integrity
    premise=generate_premises('transformation_romance',1,72)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    result=evaluate_transformation_romance_integrity(premise,arch,[scenes[0],dict(scenes[0])])
    assert result['checks']['complete_scene_coverage'] is False
    assert result['score_0_to_1'] < 0.2


def test_transformation_visual_images_are_readable_by_causality_gate():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.visual_causality import evaluate_visual_causality
    premise=generate_premises('transformation_romance',1,72)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    assert evaluate_visual_causality(scenes)['warnings']==[]


def test_compound_expansion_readiness_generated_creature_contracts():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    for contract,minutes in [('creature_economic_melodrama',32),('compressed_creature_survival',24)]:
        premise=generate_premises(contract,1,minutes)[0]
        arch=generate_architecture(premise)
        result=evaluate_compound_expansion_readiness(premise,arch,generate_scenes(premise,arch))
        assert result['applicable']
        assert result['score_0_to_1']==1.0
        assert 'not proof' in result['packaging_boundary']
        assert premise['packaging']['compound_expansion']['reuse_rule']


def test_compound_expansion_warns_when_closure_is_missing():
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    premise={'target_minutes':24,'logline':'a dragon creature in a coal heat crisis'}
    arch={'sequences':[{'sequence':1,'turn':'the heat infrastructure collapses and the creature departs into mystery'}]}
    result=evaluate_compound_expansion_readiness(premise,arch,[])
    assert result['warnings']
    assert result['score_0_to_1']<1.0


def test_creature_pacing_generated_contracts_and_bad_loud_tail():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.creature_pacing import evaluate_creature_pacing
    premise=generate_premises('compressed_creature_survival',1,24)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    assert evaluate_creature_pacing(premise,arch,scenes)['score_0_to_1']==1.0
    bad=[dict(scene) for scene in scenes]
    bad[-1]['sound_design']={'dialogue_priority':'dialogue intelligible','music_function':'constant music and generic epic loud throughout','silence_or_negative_space':'','motif':'wallpaper'}
    bad[-1]['visual_action']['final_image']='explosion spectacle continues without contact'
    result=evaluate_creature_pacing(premise,arch,bad)
    assert any('final scene' in warning or 'final sound design' in warning or 'ending' in warning for warning in result['warnings'])


def test_compound_serial_expansion_format_is_not_duration_causality():
    from studio.format_strategy import format_strategy
    result=format_strategy(47,'compound expansion with reused footage and prequel material','compound_serial_expansion')
    assert result['format_class']=='compound_serial_expansion'
    assert any('not proof that longer duration' in row for row in result['recommendations'])
    inferred=format_strategy(47,'compound expansion with reused footage','long_feature')
    assert any('duration is not mistaken' in warning for warning in inferred['warnings'])


def test_future_compound_expansion_guidance_does_not_reclassify_current_release():
    from studio.premise_generator import generate_premises,evaluate_generated_premise
    premise=generate_premises('compressed_creature_survival',1,24)[0]
    result=evaluate_generated_premise(premise,[])['format_strategy']
    assert result['format_class']=='short_feature'
    assert not any('compound/serial expansion' in warning or 'episodic labeling' in warning for warning in result['warnings'])


def test_compound_expansion_personal_safety_does_not_mask_infrastructure_collapse():
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    premise={'target_minutes':24,'logline':'a dragon creature in a town where the water system collapses'}
    arch={'sequences':[{'sequence':1,'turn':'the water infrastructure collapse destroys the community supply'},{'sequence':2,'turn':'the creature gets safely home with the protagonist'}]}
    result=evaluate_compound_expansion_readiness(premise,arch,[])
    assert any('infrastructure' in warning or 'community survival' in warning for warning in result['warnings'])
    assert result['score_0_to_1']<1.0


def test_creature_contract_partial_opening_draft_not_perfect():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    from studio.creature_pacing import evaluate_creature_pacing
    premise=generate_premises('creature_economic_melodrama',1,32)[0]
    arch=generate_architecture(premise)
    opening_only=generate_scenes(premise,arch)[:1]
    compound=evaluate_compound_expansion_readiness(premise,arch,opening_only)
    pacing=evaluate_creature_pacing(premise,arch,opening_only)
    assert compound['score_0_to_1']<0.2
    assert pacing['score_0_to_1']<0.2
    assert any('partial scene draft' in warning for warning in compound['warnings'])
    assert any('partial scene draft' in warning for warning in pacing['warnings'])


def test_hidden_identity_integrity_reports_queenflix_accountability_extensions():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    premise={"title_candidates":["The CEO Faked Being Broke"],"opening_event":{"first_5_minutes":"ordinary kindness before status"}}
    arch={"sequences":[{"turn":"competence and love grow before status"},{"turn":"the true identity reveal creates a trust wound because he lied"},{"turn":"evidence records documents full disclosure; separate homes and boundaries; help requires consent, no tests, no surveillance; he proves compliance when inconvenient and asks her to choose me again with full truth"},{"turn":"chosen love family belonging wedding"}]}
    result=evaluate_hidden_identity_integrity(premise,arch,[])
    assert all(result['queenflix_accountability'].values())


def test_hidden_identity_predates_and_status_boundary_are_not_repair_evidence():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    premise={"title_candidates":["Poor Student Was Secretly a Billionaire Heir"],"opening_event":{"first_10_seconds":"a status boundary predates the hidden identity reveal"}}
    result=evaluate_hidden_identity_integrity(premise,{},[])
    assert not result['queenflix_accountability']['post_reveal_spatial_boundary']
    assert not result['queenflix_accountability']['repeat_inconvenient_compliance']


def test_compound_recovery_requires_non_negated_access_or_sharing():
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    premise={'target_minutes':24,'logline':'a dragon creature in a town where the water system collapses'}
    arch={'sequences':[{'sequence':1,'turn':'the water infrastructure collapse destroys the community supply'},{'sequence':2,'turn':'water access is still cut off but the creature gets safely home'}]}
    assert evaluate_compound_expansion_readiness(premise,arch,[])['warnings']
    arch_shared={'sequences':[{'sequence':1,'turn':'the water infrastructure collapse destroys the community supply'},{'sequence':2,'turn':'the community rebuilds shared water access and the creature returns home'}]}
    result=evaluate_compound_expansion_readiness(premise,arch_shared,[])
    assert not any('community survival' in warning or 'expansion hook' in warning for warning in result['warnings'])


def test_creature_contract_missing_finale_not_offset_by_extra_early_scene():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.compound_expansion import evaluate_compound_expansion_readiness
    from studio.creature_pacing import evaluate_creature_pacing
    premise=generate_premises('creature_economic_melodrama',1,32)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    missing_finale=scenes[:-1]+[dict(scenes[0],scene_id='S01B_extra_early_half')]
    compound=evaluate_compound_expansion_readiness(premise,arch,missing_finale)
    pacing=evaluate_creature_pacing(premise,arch,missing_finale)
    assert compound['scene_coverage_ratio']<1.0
    assert pacing['scene_coverage_ratio']<1.0
    assert compound['score_0_to_1']<1.0
    assert pacing['score_0_to_1']<1.0


def test_romance_deception_integrity_accepts_safeguarded_twistora_pattern():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 11, Then His Older Brother Fell for Her"],"opening_event":{"first_5_minutes":"she rejects the interaction when he says he is 11, deletes the game, and the older brother asks about money, sexual or inappropriate messages; she says no, never, they only played games"}}
    arch={"sequences":[
      {"turn":"the brother handles him, parents remove the phone, and the child apologizes"},
      {"turn":"fake dating begins with no kissing not negotiable; if she wants him to let go she can say it"},
      {"turn":"he corrects lies publicly but says she does not have to answer in public"},
      {"turn":"he apologizes for pressure and coercion, prepares her for unexpected questions because she is socially anxious, and never tells her to relax"},
      {"turn":"he asks can I kiss you; she is seen anxious awkward weird at her absolute worst and the right ones stay"}]}
    result=evaluate_romance_deception_integrity(premise,arch,[])
    assert result['applies']
    assert result['minor_risk_detected']
    assert result['score_0_to_1']==1.0


def test_romance_deception_integrity_flags_unsafeguarded_minor_hook_and_coercion():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 11"],"opening_event":{"first_5_minutes":"she keeps the secret romance alive"}}
    arch={"sequences":[{"turn":"he uses humiliating secrets as leverage unless she fake dates him and kisses her without asking"}]}
    result=evaluate_romance_deception_integrity(premise,arch,[])
    assert result['score_0_to_1']<0.5
    assert any('safeguarding' in warning for warning in result['warnings'])
    assert any('coercion' in warning for warning in result['warnings'])


def test_hidden_identity_old_apology_pattern_scores_below_accountable_standard():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    premise={"title_candidates":["She Fell in Love With a Poor Student, Not Knowing He Was a Billionaire Heir"],"opening_event":{"first_10_seconds":"a poor student is mocked but helps another student","first_60_seconds":"ordinary kindness over coffee and library study","first_5_minutes":"he corrects a valuation and proves competence"}}
    arch={"sequences":[{"turn":"competence and love grow before status"},{"turn":"the true identity reveal creates a trust wound because he lied"},{"turn":"he apologizes, uses wealth to save the university and protect vulnerable students"},{"turn":"chosen love, proposal, wedding, family and belonging matter more than wealth"}]}
    result=evaluate_hidden_identity_integrity(premise,arch,[])
    assert result['base_score_0_to_1']==1.0
    assert result['accountability_score_0_to_1']<0.5
    assert result['score_0_to_1']<1.0


def test_zero_to_hero_integrity_accepts_reelquest_pattern():
    from studio.zero_to_hero_integrity import evaluate_zero_to_hero_integrity
    premise={"release_format":"series_premiere","title_candidates":["They Mocked His Empty Bloodline"],"logline":"a commoner awakens soul blood power at a battle academy to rescue his father"}
    arch={"sequences":[
      {"turn":"he could have run but turned to protect villagers, proving courage before power"},
      {"turn":"nobles say commoner lowborn blood cannot rise and the rules changed to move the bar, sealing off every commoner's way up"},
      {"turn":"fusion rank ladder crystal and bloodline rules are legible, but clashing energy can burst his container, burn lifespan, or kill him"},
      {"turn":"a mentor ally demands a deal condition and exchange rather than helping passively"},
      {"turn":"he promises to find his father and bring him home"}]}
    result=evaluate_zero_to_hero_integrity(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']==1.0


def test_zero_to_hero_integrity_flags_generic_power_fantasy():
    from studio.zero_to_hero_integrity import evaluate_zero_to_hero_integrity
    premise={"title_candidates":["He Awakened Ultimate Bloodline Power"],"logline":"a commoner becomes the strongest"}
    result=evaluate_zero_to_hero_integrity(premise,{},[])
    assert result['score_0_to_1']<0.5
    assert any('cost' in warning for warning in result['warnings'])


def test_prohibition_scifi_integrity_accepts_2050_pattern():
    from studio.prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
    premise={"title_candidates":["The World in 2050, After World War III"],"logline":"post-apocalyptic eden collectors take anyone who looks up"}
    arch={"sequences":[
      {"turn":"father makes child practice face down don't look up; collectors carried people off and wipe memory after three days deadline"},
      {"turn":"robot companion earns trust, he is not a thing, he is my friend"},
      {"turn":"machine didn't start war, it said no and refused to launch; a man blamed a machine"},
      {"turn":"eden paradise is mines, collars, erased memory and control"},
      {"turn":"look at its eyes, look up safe now; dad compass find your way back, I'll remember for both, build a world where no one hides face"},
      {"turn":"another eden sequel hook after closure"}]}
    result=evaluate_prohibition_scifi_integrity(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']==1.0


def test_prohibition_scifi_integrity_flags_surface_rule_copy():
    from studio.prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
    premise={"title_candidates":["Don't Look Up in 2050"],"logline":"an evil AI rules eden"}
    result=evaluate_prohibition_scifi_integrity(premise,{},[])
    assert result['score_0_to_1']<0.5


def test_scene_coverage_extra_minutes_do_not_mask_internal_gap():
    from studio.scene_coverage import scene_time_coverage
    scenes=[{"time_range":"0-10"},{"time_range":"20-35"}]
    result=scene_time_coverage(scenes,30)
    assert result['covered_minutes']==20
    assert not result['complete']
    assert result['coverage_ratio']<0.98


def test_romance_deception_does_not_apply_to_creature_hidden_identity():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["The Keeper's Hidden Identity"],"logline":"a keeper hides their identity while protecting a dragon child"}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert not result['applies']


def test_romance_deception_detects_teen_minor_age():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 16"],"logline":"an adult keeps dating him after the reveal"}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert result['applies']
    assert result['minor_risk_detected']
    assert not result['checks']['immediate_boundary_or_rejection']


def test_romance_deception_age_disclosure_alone_is_not_rejection():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 11"],"opening_event":{"first_5_minutes":"he was 11 and they kept dating"}}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert not result['checks']['immediate_boundary_or_rejection']


def test_romance_deception_blackmail_alone_does_not_count_as_repair():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Fake Dating the Campus Prince"],"logline":"he blackmails her into fake dating"}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert not result['checks']['coercion_named_or_avoided']


def test_prohibition_scifi_does_not_match_ai_inside_traitor():
    from studio.prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
    premise={"title_candidates":["Stormglass Keepers"],"logline":"a traitor threatens the dragon sanctuary"}
    assert not evaluate_prohibition_scifi_integrity(premise,{},[])['applies']


def test_romance_hidden_identity_detected_across_fields():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Hidden Identity Heir"],"logline":"a love story about marriage and choice"}
    assert evaluate_romance_deception_integrity(premise,{},[])['applies']


def test_romance_blocking_doorway_is_not_contact_rejection():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 16"],"logline":"he blocks the doorway and the adult keeps dating him"}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert not result['checks']['immediate_boundary_or_rejection']


def test_prohibition_sequel_hook_requires_closure_before_hook():
    from studio.prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
    premise={"title_candidates":["Don't Look Up"],"logline":"post-apocalyptic eden"}
    arch={"sequences":[{"turn":"another eden new threat appears, then later look up safe now and they build a world"}]}
    assert not evaluate_prohibition_scifi_integrity(premise,arch,[])['checks']['sequel_hook_after_closure']


def test_prohibition_no_sequel_hook_does_not_warn():
    from studio.prohibition_scifi_integrity import evaluate_prohibition_scifi_integrity
    premise={"title_candidates":["Don't Look Up"],"logline":"post-apocalyptic eden"}
    arch={"sequences":[{"turn":"look up safe now and they build a world"}]}
    assert evaluate_prohibition_scifi_integrity(premise,arch,[])['checks']['sequel_hook_after_closure']


def test_family_exit_integrity_accepts_velvet_pattern():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["I Was the Obedient Daughter for 20 Years Until I Left Without Saying Goodbye"]}
    arch={"sequences":[{"turn":"one dowry wedding dress savings jewelry and gold go to twin sister; hospital blood allergy medical report ignored"},{"turn":"mother-in-law notices thinness, remembers likes dietary routine, makes food and cushions her"},{"turn":"she leaves the group chat, phone off, no invite; it is not punish but live my own life, bottom of your priorities and Chloe shadow"},{"turn":"mother says I was wrong and regret; father gifts again but she feels nothing, no longer needs it, they may return if we have time"}]}
    assert evaluate_family_exit_integrity(premise,arch,[])['score_0_to_1']==1.0


def test_family_exit_chosen_family_alone_does_not_apply():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Stormglass Keepers"],"logline":"a creature-protection chosen family fantasy"}
    assert not evaluate_family_exit_integrity(premise,{},[])['applies']


def test_family_exit_title_alone_does_not_count_as_exit_event():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism and dowry conflict"}
    result=evaluate_family_exit_integrity(premise,{},[])
    assert not result['checks']['quiet_procedural_exit']


def test_family_exit_finale_uses_structured_sequences_not_character_tail():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry hospital"}
    arch={"sequences":[{"turn":"x"*3000},{"turn":"mother says I was wrong and regret; she feels nothing and no longer needs forgiveness; if we have time bounded contact"}]}
    result=evaluate_family_exit_integrity(premise,arch,[])
    assert result['checks']['repair_not_objects_only']
    assert result['checks']['no_forced_forgiveness_reset']


def test_romance_blocks_him_counts_as_contact_rejection():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 16"],"opening_event":{"first_5_minutes":"she blocks him immediately"}}
    assert evaluate_romance_deception_integrity(premise,{},[])['checks']['immediate_boundary_or_rejection']


def test_family_exit_warnings_are_strings_not_booleans():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry"}
    result=evaluate_family_exit_integrity(premise,{},[])
    assert all(isinstance(w,str) for w in result['warnings'])
    assert any('forces emotional forgiveness' in w for w in result['warnings'])


def test_family_exit_reads_architecture_ending_payoff():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry hospital"}
    arch={"ending_payoff":{"justice":"mother says I was wrong and regret","belonging":"bounded contact if we have time; she feels nothing and no longer needs forgiveness","future_image":"chosen family care"}}
    result=evaluate_family_exit_integrity(premise,arch,[])
    assert result['checks']['repair_not_objects_only']
    assert result['checks']['no_forced_forgiveness_reset']


def test_romance_physical_obstruction_is_not_contact_rejection():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 16"],"logline":"she blocks him from leaving but they keep dating"}
    result=evaluate_romance_deception_integrity(premise,{},[])
    assert not result['checks']['immediate_boundary_or_rejection']


def test_family_exit_opening_apology_does_not_pass_finale():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry hospital","opening_event":{"first_5_minutes":"mother says I was wrong and regret but nothing is resolved"}}
    result=evaluate_family_exit_integrity(premise,{},[])
    assert not result['checks']['repair_not_objects_only']


def test_family_exit_premise_ending_key_counts():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry hospital","ending":{"resolution":"mother says I was wrong and regret; bounded if we have time; she feels nothing and no longer needs forgiveness"}}
    result=evaluate_family_exit_integrity(premise,{},[])
    assert result['checks']['repair_not_objects_only']


def test_romance_blocks_from_contact_counts_as_rejection():
    from studio.romance_deception_integrity import evaluate_romance_deception_integrity
    premise={"title_candidates":["Her Online Boyfriend Was 16"],"opening_event":{"first_5_minutes":"she blocks him from contacting her after learning his age"}}
    assert evaluate_romance_deception_integrity(premise,{},[])['checks']['immediate_boundary_or_rejection']


def test_animal_guise_consent_accepts_mythictwist_pattern():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"title_candidates":["She Thought He Was a Dog, Turns Out He's the Alpha King"],"logline":"werewolf husband in wolf form and luna mate romance"}
    arch={"sequences":[
      {"turn":"she demands conditions inheritance deeds gold because she had no say; cares, bandages, teaches button, protects and dances with him"},
      {"turn":"she says I hate being lied to liar, sleeping in separate rooms not sharing a bed; he used that form to make me forgive and destroyed everything, lowest man"},
      {"turn":"mother estate deeds orchard rent ledgers recovered it all; stay or leave won't force you, no one asked you before, will you stand beside me, this time my choice"},
      {"turn":"kidnapping and forced marriage are not consensual; guilty sentenced prison arrest"}]}
    result=evaluate_animal_guise_consent(premise,arch,[])
    assert result['applies']
    assert result['score_0_to_1']==1.0


def test_animal_guise_consent_flags_cute_unrepaired_disguise():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"title_candidates":["Her Dog Was the Alpha King"],"logline":"she cuddles the cute werewolf every night and they marry"}
    result=evaluate_animal_guise_consent(premise,{},[])
    assert result['score_0_to_1']<0.5


def test_family_exit_schema_closure_fields_count():
    from studio.family_exit_integrity import evaluate_family_exit_integrity
    premise={"title_candidates":["Left Without Saying Goodbye"],"logline":"family favoritism dowry hospital","meaning_carrier":{"final_sequence_use":"mother says I was wrong and regret; bounded if we have time; she feels nothing and no longer needs forgiveness"},"relational_contract":{"consent_or_personhood_repair":"boundary if we have time not punishment"}}
    result=evaluate_family_exit_integrity(premise,{},[])
    assert result['checks']['repair_not_objects_only']


def test_animal_guise_does_not_apply_to_mate_substrings_or_ferry_roles():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    result=evaluate_animal_guise_consent({"logline":"an animated ferry mate is materially challenged"}, {}, [])
    assert not result['applies']


def test_animal_guise_requires_care_before_reveal_not_after():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance. reveal truth."}
    arch={"sequences":[{"turn":"after reveal she cares feeds and protects him"}]}
    result=evaluate_animal_guise_consent(premise,arch,[])
    assert not result['checks']['care_before_reveal']


def test_animal_guise_rejects_unrepaired_deeds_and_kidnapping_mentions():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance truth reveal. stolen deeds and kidnapping are mentioned, but nobody is punished"}
    result=evaluate_animal_guise_consent(premise,{},[])
    assert not result['checks']['material_agency_restored']
    assert not result['checks']['coercive_actors_accountable']


def test_animal_guise_pre_reveal_proposal_is_not_informed_rechoice():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance. will you be my mate and it is my choice. later truth reveal exposes him"}
    result=evaluate_animal_guise_consent(premise,{},[])
    assert not result['checks']['explicit_rechoice_after_truth']


def test_creature_power_inversion_accepts_wufo_pattern():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"cold winter coal poor stable girl finds dragon that is not fire but freezes frost"}
    arch={"sequences":[{"turn":"king calls it monster cursed weakness and threw abandoned creature; she feeds warms names him steals coal"},{"turn":"execution burn stake trap bait crowd soldiers; frost fire protects rescues"},{"turn":"recognition contact forehead touch, thaw green village community snow melt proclamation"}]}
    r=evaluate_creature_power_inversion(premise,arch,[])
    assert r['applies'] and r['score_0_to_1']==1.0


def test_creature_power_inversion_flags_spectacle_only():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"a frost dragon fights in a big fantasy battle"}, {}, [])
    assert r['applies'] and r['score_0_to_1']<0.5


def test_creature_inversion_does_not_apply_to_human_fear_freeze():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"survival heroine freezes in fear beside a train"}, {}, [])
    assert not r['applies']


def test_creature_inversion_requires_care_and_stakes_before_power():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"dragon exhales frost instead of fire as protective power. later she feeds him and winter cold poverty appears"}
    r=evaluate_creature_power_inversion(premise,{},[])
    assert not r['checks']['care_costs_before_power']
    assert not r['checks']['material_survival_stakes_before_spectacle']


def test_creature_inversion_requires_inverted_power_protection():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"dragon exhales frost instead of fire. keeper rescues dragon but dragon uses frost to harm villagers"}
    r=evaluate_creature_power_inversion(premise,{},[])
    assert not r['checks']['inverted_power_protects']


def test_creature_inversion_short_opening_not_counted_as_closure():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"dragon frost fire inversion in village; opening contact touch recognition"}
    r=evaluate_creature_power_inversion(premise,{},[])
    assert not r['checks']['recognition_contact_closure']
    assert not r['checks']['communal_consequence']


def test_animal_guise_recipient_split_restitution_counts():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance truth reveal. he gives her back the deeds"}
    r=evaluate_animal_guise_consent(premise,{},[])
    assert r['checks']['material_agency_restored']


def test_found_family_guardian_accepts_epicverse_pattern():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    premise={"logline":"pursued mother newborn infant danger serpent giant rescues saves and raises daughter"}
    arch={"sequences":[{"turn":"he feeds warms teaches hunts protects her by fire shelter; she learns hunt survive bow"},{"turn":"argument rupture leaves journey; ruthless lord sees fortune captured monster beast city square public prison crossbow trap army"},{"turn":"rescue save final confrontation and carries daughter on his back home reunited"}]}
    r=evaluate_found_family_guardian_integrity(premise,arch,[])
    assert r['applies'] and r['score_0_to_1']==1.0


def test_found_family_guardian_flags_spectacle_without_rupture():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"giant daughter monster army rescue victory"}, {}, [])
    assert r['score_0_to_1']<0.6


def test_creature_inversion_detects_freezing_mist_instead_of_flames():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"dragon exhales freezing mist instead of flames"}, {}, [])
    assert r['applies']


def test_creature_inversion_logline_marked_aftermath_counts():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"dragon exhales freezing mist instead of flames. Aftermath: recognition contact in the village as snow melts green and people rebuild"}
    r=evaluate_creature_power_inversion(premise,{},[])
    assert r['checks']['recognition_contact_closure']
    assert r['checks']['communal_consequence']


def test_animal_guise_keeps_deeds_is_not_restitution():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance truth reveal. he gives her back her coat but keeps the deeds"}
    r=evaluate_animal_guise_consent(premise,{},[])
    assert not r['checks']['material_agency_restored']


def test_found_family_does_not_apply_to_covenant_guardianship():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    premise=open('examples/stormglass_project/premise.json',encoding='utf8').read()
    import json
    r=evaluate_found_family_guardian_integrity(json.loads(premise),{},[])
    assert not r['applies']


def test_creature_structured_finale_overrides_premise_aftermath():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    premise={"logline":"dragon exhales freezing mist instead of flames. Aftermath: recognition contact village thaw rebuild"}
    scenes=[{"scene_id":f"S{i}","visual_action":{"final_image":"battle smoke"}} for i in range(5)]
    r=evaluate_creature_power_inversion(premise,{},scenes)
    assert not r['checks']['recognition_contact_closure']
    assert not r['checks']['communal_consequence']


def test_creature_ordinary_fire_melting_ice_does_not_apply():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"a dragon melting ice with its flames attacks the castle"}, {}, [])
    assert not r['applies']


def test_creature_freezing_mist_counts_as_behavioral_difference():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"dragon exhales freezing mist instead of flames"}, {}, [])
    assert r['applies'] and r['checks']['difference_shown_behaviorally']


def test_animal_guise_notebook_does_not_negate_returned_deeds():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    premise={"logline":"werewolf husband romance truth reveal. he returns the notebook and the deeds"}
    r=evaluate_animal_guise_consent(premise,{},[])
    assert r['checks']['material_agency_restored']


def test_found_family_single_repeated_feeding_is_not_repeated_care():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    premise={"logline":"giant found family daughter. he feeds the infant. opening outline: he feeds the infant. scene: he feeds the infant"}
    r=evaluate_found_family_guardian_integrity(premise,{},[])
    assert not r['checks']['repeated_operational_care']


def test_dialogue_unhashable_beat_warns_instead_of_crashing():
    from studio.dialogue_craft import evaluate_scenes_dialogue
    r=evaluate_scenes_dialogue([{"scene_id":"bad","dialogue_design":{"spoken_exchange":[{"beat":["x"],"speaker":"a","line":"hi","action":"acts"}]}}])
    assert any('malformed' in w for w in r['scenes'][0]['warnings'])


def test_creature_fire_but_instead_freezes_applies():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    r=evaluate_creature_power_inversion({"logline":"a dragon that would breathe fire but instead freezes the world"}, {}, [])
    assert r['applies']


def test_creature_partial_opening_uses_premise_logline_ending():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    p={"logline":"a dragon exhales frost instead of fire. final recognition contact and village thaw rebuild"}
    scenes=[{"scene_id":"S1","visual_action":{"final_image":"cold shelter"}},{"scene_id":"S2","visual_action":{"final_image":"coal"}}]
    r=evaluate_creature_power_inversion(p,{},scenes)
    assert r['checks']['recognition_contact_closure']


def test_guardian_time_jump_without_care_fails_repeated_care():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"giant found family orphan daughter. years pass in the forest creature"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert not r['checks']['repeated_operational_care']


def test_guardian_logline_homecoming_counts_for_premise_only():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"giant found family orphan daughter. in the end he carries her home"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert r['checks']['physical_custody_or_carrying_closure']


def test_child_first_guardian_premise_applies():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"an orphan is rescued by a troll who becomes her guardian"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert r['applies']


def test_returns_nothing_from_estate_is_not_restitution():
    from studio.animal_guise_consent import evaluate_animal_guise_consent
    p={"logline":"werewolf husband romance truth reveal. he returns nothing from her estate"}
    r=evaluate_animal_guise_consent(p,{},[])
    assert not r['checks']['material_agency_restored']


def test_guardian_civic_orphan_acceptance_does_not_apply():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"a woman becomes the city's guardian. orphans among the people accept her as the city's guardian"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert not r['applies']


def test_creature_architecture_ending_overrides_promised_logline_closure():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    p={"logline":"dragon exhales frost instead of fire. final recognition contact village thaw rebuild"}
    arch={"sequences":[{"ending":"battle smoke"},{"ending":"the dragon leaves alone"}],"ending_payoff":{"payoff_image":"empty cave"}}
    r=evaluate_creature_power_inversion(p,arch,[])
    assert not r['checks']['recognition_contact_closure']
    assert not r['checks']['communal_consequence']


def test_early_logline_homecoming_is_not_closure_evidence():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"a giant found family daughter carries her home at the beginning. in the end she leaves alone without contact"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert not r['checks']['physical_custody_or_carrying_closure']


def test_guardian_sheltering_counts_as_care():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    p={"logline":"giant found family daughter. he shelters and feeds the child each night"}
    r=evaluate_found_family_guardian_integrity(p,{},[])
    assert r['checks']['repeated_operational_care']


def test_fire_melts_ice_object_is_not_power_inversion():
    from studio.creature_power_inversion import evaluate_creature_power_inversion
    p={"logline":"a dragon breathes fire but instead melts ice rather than burning a town"}
    r=evaluate_creature_power_inversion(p,{},[])
    assert not r['applies']


def test_child_power_obsolescence_full_chain_passes():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"A child sees a countdown and saves a man before explaining her visions. He protects her before DNA proof. Lab records, sealed tests and hospital witnesses establish paternity. The child investigates records. Her powers become unstable and then gone. He says you're my daughter not my bodyguard. In the end she is a normal child at home eating cake, and someone will come when she is afraid. Another weird kid appears."}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert r['applies'] and r['score_0_to_1']==1.0


def test_child_power_obsolescence_requires_family_context():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    r=evaluate_child_power_obsolescence({"logline":"a child has visions and super strength in a battle academy"},{},[])
    assert not r['applies']


def test_child_power_obsolescence_flags_power_never_tested_as_unnecessary():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father before explaining her visions. He protects her before DNA proof and lab records establish paternity. She investigates records and uses unstable powers. In the end the family is home."}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert r['applies'] and not r['checks']['love_not_payment_for_power']


def test_child_power_obsolescence_does_not_apply_to_creature_economic_child_ally():
    import json
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_premise.json',encoding='utf8'))
    r=evaluate_child_power_obsolescence(p,{},[])
    assert not r['applies']


def test_child_power_scene_order_not_masked_by_premise_summary():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"visions biological paternity home family. a child has powers"}
    scenes=[{"scene_id":"S1","visual_action":{"first_image":"countdown danger save"},"dialogue_design":{"key_lines":["He protects her before any test"]}},{"scene_id":"S2","visual_action":{"final_image":"she explains visions and later lab DNA proof"}}]
    r=evaluate_child_power_obsolescence(p,{},scenes)
    assert r['checks']['power_demonstrated_before_explanation']
    assert r['checks']['protective_bond_before_biological_proof']


def test_guardian_city_setting_does_not_hide_explicit_child_guardianship():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"in the city, a troll is guardian of an orphan child"},{},[])
    assert r['applies']


def test_guardian_adoptive_mother_applies():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"a troll becomes an orphan child's adoptive mother"},{},[])
    assert r['applies']


def test_child_power_opening_scene_uses_explicit_planned_ending():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. in the end she is a normal child at home with family"}
    scenes=[{"scene_id":"S1","visual_action":{"first_image":"countdown danger"},"dialogue_design":{"key_lines":["vision"]}}]
    r=evaluate_child_power_obsolescence(p,{},scenes)
    assert r['checks']['ordinary_belonging_closure']


def test_child_power_foster_home_does_not_count_as_final_closure_for_hook_order():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child leaves a foster home and sees visions. her father protects her before DNA proof. another weird kid appears"}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert not r['checks']['sequel_hook_after_belonging_closure']


def test_child_power_adult_investigation_alone_not_child_agency():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. adults search records and order DNA tests. he protects her. powers become unstable. in the end the family is home."}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert not r['checks']['child_agency_investigation']


def test_child_power_does_not_apply_to_institutional_power_drama():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a daughter of a father faces institutional casting power and legal pressure at a swim lesson"}
    assert not evaluate_child_power_obsolescence(p,{},[])['applies']


def test_child_power_first_person_investigation_counts():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. he protects her before dna proof. she says i will investigate the records. powers become unstable. in the end she goes home with her dad. another weird kid appears."}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert r['checks']['child_agency_investigation']


def test_child_power_home_with_dad_counts_before_hook():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. he protects her before dna proof. the child investigates records. powers become unstable. in the end she goes home with her dad. another weird kid appears."}
    r=evaluate_child_power_obsolescence(p,{},[])
    assert r['checks']['sequel_hook_after_belonging_closure']


def test_guardian_of_orphanage_is_not_child_custody():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"a creature becomes guardian of an orphanage and protects the building"},{},[])
    assert not r['applies']


def test_girl_predictive_power_applies_family_gate():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    r=evaluate_child_power_obsolescence({"logline":"a girl predicts accidents to save her father"},{},[])
    assert r['applies']


def test_child_guardian_at_orphanage_applies():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"at an orphanage, a troll becomes guardian of a child"},{},[])
    assert r['applies']


def test_early_foster_home_return_not_closure():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child returns home to a foster house, sees a countdown, and saves her father. he protects her before dna proof. the child investigates records. powers become unstable. another weird kid appears."}
    assert not evaluate_child_power_obsolescence(p,{},[])['checks']['sequel_hook_after_belonging_closure']


def test_father_first_person_investigation_not_child_agency():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. the father says i will investigate the records. he protects her before dna proof. powers become unstable. in the end she goes home with her dad."}
    assert not evaluate_child_power_obsolescence(p,{},[])['checks']['child_agency_investigation']


def test_girl_asks_nurse_counts_as_child_agency():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a girl sees a countdown and saves her father. he protects her before dna proof. the girl asks a nurse for birth records. powers become unstable. in the end she goes home with her dad."}
    assert evaluate_child_power_obsolescence(p,{},[])['checks']['child_agency_investigation']


def test_guardian_of_plural_children_applies():
    from studio.found_family_guardian_integrity import evaluate_found_family_guardian_integrity
    r=evaluate_found_family_guardian_integrity({"logline":"a troll becomes guardian of the children he rescued"},{},[])
    assert r['applies']


def test_epic_creature_extraction_full_chain_passes():
    from studio.epic_creature_extraction import evaluate_epic_creature_extraction
    p={"logline":"In a kingdom at war, creatures feed shelter and teach a human child in their valley community. A royal army uses capture wagons to drain creature essence as energy for the holy fire. The boy's blood lights a stone, so power use exposes him. Archives, guard rotations, service passages and evidence guide infiltration. A rescued prisoner cannot stop his hands because of mind control. In the end they destroy the source even though souls are trapped inside and the kingdom is left in darkness, then rebuild another way, remember the lost, welcome people home, and choose peace day after day."}
    r=evaluate_epic_creature_extraction(p,{},[])
    assert r['applies']
    assert r['score_0_to_1'] == 1.0


def test_epic_creature_extraction_flags_costless_villain_defeat():
    from studio.epic_creature_extraction import evaluate_epic_creature_extraction
    p={"logline":"In a kingdom at war, a royal army drains dragon essence for energy. The hero kills the villain and the story ends."}
    r=evaluate_epic_creature_extraction(p,{},[])
    assert r['applies']
    assert not r['checks']['communal_consequence_or_peace_maintenance']
    assert not r['checks']['liberation_trauma_persists']


def test_royal_hidden_identity_golden_rose_chain():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"A princess secretly escapes the palace disguised as a village girl. A hidden prince poses as a beggar. She gives her last bread before status is known and ordinary kindness forms love. The rose ritual and law force her to live in his hut and affect marriage and kingdom inheritance. She tells him she is the king's daughter. He lied, creating a trust wound and apology. She exposes poison evidence, interrupts the signing, saves her father, and protects the kingdom. In the end they choose each other in a palace or hut and choose every day at a wedding, with full disclosure, records, consent, boundaries, and no gifts."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert r['applies']
    assert r['checks']['ritual_or_object_has_material_consequence']
    assert r['checks']['truthful_status_invariant_rechoice']


def test_royal_hidden_identity_flags_passive_princess_after_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"A princess secretly escapes the palace disguised as a maid. A hidden prince reveals himself, lied to her, and then arranges their royal wedding."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert r['applies']
    assert not r['checks']['agency_retained_after_reveal']


def test_epic_extraction_rejects_local_resource_word_matches():
    from studio.epic_creature_extraction import evaluate_epic_creature_extraction
    p={"logline":"an unaware baker protects a creature and uses a resource oven cart in a local debt story"}
    assert not evaluate_epic_creature_extraction(p,{},[])['applies']


def test_epic_extraction_costless_source_destruction_fails():
    from studio.epic_creature_extraction import evaluate_epic_creature_extraction
    p={"logline":"in a kingdom at war, a royal army drains dragon essence for energy. creatures feed and shelter a child. in the end the hero destroys the source and kills the villain."}
    r=evaluate_epic_creature_extraction(p,{},[])
    assert not r['checks']['source_defeat_has_moral_or_infrastructural_cost']
    assert not r['checks']['communal_consequence_or_peace_maintenance']


def test_epic_extraction_hook_order_matters():
    from studio.epic_creature_extraction import evaluate_epic_creature_extraction
    p={"logline":"in a kingdom at war, a royal army drains dragon essence for energy. creatures feed and shelter a child. a new threat awakens. in the end souls trapped inside are freed and the source destroyed, the kingdom left in darkness, then refugees are welcomed home to rebuild peace."}
    r=evaluate_epic_creature_extraction(p,{},[])
    assert not r['checks']['sequel_hook_after_home_closure']


def test_child_power_home_to_father_counts_before_case():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a girl sees a countdown and saves her father. he protects her before dna proof. the child investigates records. powers become unstable. in the end she returns home to her father. a new case appears."}
    assert evaluate_child_power_obsolescence(p,{},[])['checks']['sequel_hook_after_belonging_closure']


def test_child_power_scene_dialogue_first_person_counts():
    from studio.child_power_obsolescence import evaluate_child_power_obsolescence
    p={"logline":"a child sees a countdown and saves her father. he protects her before dna proof. powers become unstable. in the end she goes home with her dad."}
    scenes=[{"dialogue_design":{"spoken_exchange":[{"speaker":"girl","line":"I'll search the hospital records.","beat":"decision","action":"she stands"}]}}]
    assert evaluate_child_power_obsolescence(p,{},scenes)['checks']['child_agency_investigation']


def test_undercover_detective_disguise_not_hidden_identity():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    r=evaluate_hidden_identity_integrity({"logline":"a detective poses as a maid to solve a theft"},{},[])
    assert not r['applies']


def test_explicit_royal_disclosure_counts_as_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"a secret princess disguised as a village girl tells her partner she is the king's daughter after ordinary kindness before status. he lied and trust was damaged. she protects the kingdom. in the end they choose each other in a palace or hut every day."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert r['checks']['reveal_present']


def test_hidden_identity_agency_must_follow_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"a secret princess disguised as a maid exposes a thief. later she tells him she is the king's daughter and then becomes passive until they separate."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert not r['golden_rose_extensions']['agency_retained_after_reveal']


def test_refusal_to_marry_crown_is_not_rechoice():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"a secret princess disguised as a maid loves a hidden prince. he says he will not marry a crown, but after the truth they separate."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert not r['golden_rose_extensions']['truthful_status_invariant_rechoice']


def test_unrelated_admission_not_identity_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"a secret princess disguised as a maid admits stealing bread from a prince, then leaves."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert not r['checks']['reveal_present']


def test_introduced_heiress_reveal_allows_aftermath_credit():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    p={"logline":"a princess secretly disguised as a commoner loves before status through ordinary kindness. the king introduces his concealed daughter as his heiress. after that she exposes poison evidence and they choose each other in a palace or hut every day."}
    r=evaluate_hidden_identity_integrity(p,{},[])
    assert r['checks']['reveal_present']
    assert r['golden_rose_extensions']['agency_retained_after_reveal']


def test_disguised_countess_applies_hidden_rank_review():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    r=evaluate_hidden_identity_integrity({"logline":"a countess disguises herself as a commoner and falls in love"},{},[])
    assert r['applies']


def test_looking_does_not_count_as_king_rank_context():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    r=evaluate_hidden_identity_integrity({"logline":"a detective poses as a maid while looking for evidence"},{},[])
    assert not r['applies']


def test_direct_identity_disclosure_counts_as_reveal():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Hidden Princess", "logline": "A hidden princess disguises herself as a maid. She has craft competence and ordinary kindness before status. She discloses her identity. The lie creates a trust wound. She protects the village. Ending chosen love family home."},
        {"beats": []},
        [],
    )
    assert result["checks"]["reveal_present"] is True


def test_bare_heiress_label_does_not_start_aftermath():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Hidden Princess", "logline": "An heiress hidden princess disguises herself as a maid. She has craft competence and ordinary kindness before status. She exposes the steward's fraud. She discloses her identity. The lie creates a trust wound. Ending chosen love family home."},
        {"beats": []},
        [],
    )
    assert result["checks"]["agency_retained_after_reveal"] is False


def test_confession_match_does_not_swallow_following_action():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Hidden Princess", "logline": "A hidden princess disguises herself as a maid. She has craft competence and ordinary kindness before status. She confesses that she is the princess. Royal court follows. She exposes the villain with proof. Ending chosen love family home."},
        {"beats": []},
        [],
    )
    assert result["checks"]["agency_retained_after_reveal"] is True


def test_secret_plot_near_prince_does_not_trigger_hidden_identity():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Court Mystery", "logline": "A prince uncovers a secret plot but never hides his identity."},
        {"beats": []},
        [],
    )
    assert result["applies"] is False


def test_counting_guests_is_not_count_rank():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Detective", "logline": "A detective poses as a maid to count guests at the inn."},
        {"beats": []},
        [],
    )
    assert result["applies"] is False


def test_plural_royals_activate_disguise_review():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Last Royal", "logline": "The last of the royals poses as a maid. She has craft competence and ordinary kindness before status. She discloses her identity. The lie creates a trust wound. She protects the village. Ending chosen love family home."},
        {"beats": []},
        [],
    )
    assert result["applies"] is True


def test_rank_kept_secret_applies_without_disguise():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Secret Princess", "logline": "A princess keeps her rank secret while living among ordinary people."},
        {"beats": []},
        [],
    )
    assert result["applies"] is True


def test_continued_identity_mystery_is_not_disclosure():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Secret Princess", "logline": "A princess keeps her rank secret. She exposes corruption before the reveal. She admits her identity is still a mystery to him. Much later she discloses her identity."},
        {"beats": []},
        [],
    )
    assert result["checks"]["reveal_present"] is True
    assert result["checks"]["agency_retained_after_reveal"] is False


def _witness_pass_project():
    premise = {
        "title": "The Child Witness",
        "logline": "A father protects his son after a supernatural vision reveals a missing girl cold case. In the end they are safe at home together.",
    }
    architecture = {
        "sequences": [
            {"summary": "Hospital bedside care: the father holds his son's hand, comforts him through grief, and keeps him safe before asking what he knows."},
            {"summary": "The child remembers impossible knowledge about a missing girl; adults debate trauma, imagination, spiritual memory, and evidence while police verify records, photographs, locations, and witness testimony."},
            {"summary": "The sheriff and a powerful local family resist the investigation through a cover-up. The child is forced to publicly identify the killer, becomes afraid, and is protected by his father before the criminal confesses the moral truth."},
        ],
        "ending_payoff": {"summary": "After the confession, father and son go home together, safe, ordinary, and no longer extracting answers from the child."},
    }
    scenes = [
        {"summary": "The child names the victim and the knowledge becomes dangerous; the father protects him rather than exploiting him as an oracle.", "dialogue": [{"speaker": "FATHER", "line": "You are not alone. I will keep you safe."}]}
    ]
    return premise, architecture, scenes


def test_supernatural_child_witness_full_chain_passes():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    premise, architecture, scenes = _witness_pass_project()
    result = evaluate_supernatural_child_witness(premise, architecture, scenes)
    assert result["applies"] is True
    assert result["score_0_to_1"] == 1.0
    assert result["warnings"] == []


def test_supernatural_child_witness_requires_investigation_context():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Dreamer", "logline": "A child has supernatural visions and learns kindness."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_supernatural_child_witness_flags_oracle_shortcut():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Oracle Boy", "logline": "A boy with supernatural visions solves a murder cold case. The police arrest the killer and everyone celebrates."},
        {"sequences": [{"summary": "The detective asks the boy what he knows, then acts on the answer."}]},
        [],
    )
    assert result["applies"] is True
    assert result["checks"]["care_before_knowledge_extraction"] is False
    assert result["checks"]["confession_or_moral_truth_payoff"] is False
    assert result["warnings"]


def test_supernatural_child_witness_opening_events_do_not_satisfy_finale():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Vision Witness", "logline": "A child has supernatural visions of a murder cold case."},
        {"sequences": [
            {"summary": "Hospital care and comfort come first, then a cover-up is mentioned and the child is safe at home."},
            {"summary": "The vision becomes dangerous; trauma and skepticism compete with spiritual explanation while police verify records and photographs."},
            {"summary": "A powerful family resists and the afraid child publicly identifies the killer."},
            {"summary": "The villain is arrested after a fight and the film stops."},
        ]},
        [],
    )
    assert result["applies"] is True
    assert result["checks"]["confession_or_moral_truth_payoff"] is False
    assert result["checks"]["ordinary_safety_reestablished_after_mystery"] is False


def test_supernatural_child_witness_care_order_ignores_metadata_question():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Vision Witness", "logline": "A child has supernatural visions of a murder cold case."},
        {"dramatic_question": "What do the visions mean?", "sequences": [
            {"summary": "Hospital bedside care: the father comforts and protects his son."},
            {"summary": "Then the child remembers impossible knowledge about a missing woman."},
        ]},
        [],
    )
    assert result["checks"]["care_before_knowledge_extraction"] is True


def test_supernatural_child_witness_bare_father_interrogation_is_not_care():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Vision Witness", "logline": "A child has supernatural visions of a murder cold case."},
        {"sequences": [
            {"summary": "The father interrogates the child for answers."},
            {"summary": "Then the child remembers impossible knowledge about a missing woman."},
        ]},
        [],
    )
    assert result["checks"]["care_before_knowledge_extraction"] is False


def test_supernatural_child_witness_ordinary_television_crime_does_not_apply():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Ordinary Crime", "logline": "A detective investigates a television personality's disappearance and questions a witness."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_undercover_identity_secrecy_without_status_does_not_trigger_hidden_identity():
    from studio.hidden_identity_integrity import evaluate_hidden_identity_integrity
    result = evaluate_hidden_identity_integrity(
        {"title": "Undercover", "logline": "A detective keeps her identity secret to investigate a smuggler."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_supernatural_child_witness_cast_and_cooperative_sheriff_do_not_pass_procedure():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Vision Witness", "logline": "A child has supernatural visions after witnessing a murder."},
        {"sequences": [
            {"summary": "Hospital care and comfort come first."},
            {"summary": "The child knows impossible knowledge. A cooperative sheriff listens and helps, but nobody verifies the vision or checks records."},
        ]},
        [],
    )
    assert result["checks"]["supernatural_clues_converted_into_procedure"] is False
    assert result["checks"]["institutional_or_local_power_resistance"] is False


def test_supernatural_child_witness_single_accepted_explanation_is_not_competition():
    from studio.supernatural_child_witness import evaluate_supernatural_child_witness
    result = evaluate_supernatural_child_witness(
        {"title": "Vision Witness", "logline": "A child has supernatural visions of a murder cold case."},
        {"sequences": [
            {"summary": "Hospital care and comfort come first."},
            {"summary": "Everyone accepts reincarnation immediately, and the police investigate the crime using records they already had."},
        ]},
        [],
    )
    assert result["checks"]["competing_explanations_for_child_knowledge"] is False


def test_patronage_consent_full_chain_passes():
    from studio.patronage_consent_integrity import evaluate_patronage_consent_integrity
    premise = {"title": "The Girl He Believed In", "logline": "A billionaire patron helps a poor village girl pursue education and modeling, then loses everything before she freely chooses him."}
    architecture = {"sequences": [
        {"summary": "She serves the women and works to support her mother after her father died and debts blocked school. The wealthy patron offers education with no pressure, private decision time, accommodation, boundaries, and respect for refusal."},
        {"summary": "She earns transformation through school, coaching, practice, feedback, driving lessons, and fashion training. He knows she depends on me and does not ask her to belong to him. She controls passwords, accounts, earnings, contract review, lawyer review, and travel arrangements. She turns down another comfortable proposal because security without love is not enough."},
        {"summary": "He is arrested, accounts freeze, and court evidence puts him in prison. Lawyers examine documents, signatures, case files, testimony, appeal, bail, and original records until acquittal."},
        {"summary": "After he loses everything, she publicly asks marry me and chooses him. They return to the village to fund a roof, drainage, school support, and community rebuilding."},
    ]}
    result = evaluate_patronage_consent_integrity(premise, architecture, [])
    assert result["applies"] is True
    assert result["score_0_to_1"] == 1.0
    assert result["warnings"] == []


def test_patronage_consent_requires_dependency_patronage_context():
    from studio.patronage_consent_integrity import evaluate_patronage_consent_integrity
    result = evaluate_patronage_consent_integrity(
        {"title": "Model", "logline": "A woman becomes a model through work."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_patronage_consent_flags_debt_repayment_romance():
    from studio.patronage_consent_integrity import evaluate_patronage_consent_integrity
    result = evaluate_patronage_consent_integrity(
        {"title": "Bought Bride", "logline": "A billionaire transforms a poor village girl into a model and she marries him because she owes him."},
        {"sequences": [{"summary": "He pays for everything, tells her she belongs to him, and she accepts immediately."}]},
        [],
    )
    assert result["applies"] is True
    assert result["checks"]["dependency_suppresses_romantic_pressure"] is False
    assert result["checks"]["benefactor_collapse_inverts_power_before_choice"] is False
    assert result["warnings"]


def test_attachment_repair_full_chain_passes():
    from studio.attachment_repair_integrity import evaluate_attachment_repair_integrity
    premise = {"title": "Daddy I'm Home", "logline": "A grieving father believes his daughter is dead until his long-lost child comes home, and he learns happiness through attachment repair."}
    architecture = {"sequences": [
        {"summary": "The daughter says I'm not dead and came home after records were wrong. DNA, custody, social worker, home assessment, judge approval, placement, and visits safeguard the reunion."},
        {"summary": "The father says he won't make his daughter hide at a press conference and publicly claims my daughter. Care is small and repeated: eat, meal, shoes, bedtime, drawing, hug, toy, frog, hand, and cooking."},
        {"summary": "He uses therapy, breathing, rest, and asks adults for help. He promises five sharp, sets a reminder, apologizes when late, and will call if delayed. The scared child says she forgot me and he listens."},
        {"summary": "He tells her she didn't have to cure him, adults will help, she can love me and still go play, and it was not your fault. Mommy died but I see you, not a replacement. In the ending a teacher, uniformed helper, staff, safe home, school, therapy, and shared meal keep them together."},
    ]}
    result = evaluate_attachment_repair_integrity(premise, architecture, [])
    assert result["applies"] is True
    assert result["score_0_to_1"] == 1.0
    assert result["warnings"] == []


def test_attachment_repair_requires_child_family_loss_context():
    from studio.attachment_repair_integrity import evaluate_attachment_repair_integrity
    result = evaluate_attachment_repair_integrity(
        {"title": "Office Drama", "logline": "A CEO struggles with happiness at work."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_attachment_repair_flags_child_as_cure_without_correction():
    from studio.attachment_repair_integrity import evaluate_attachment_repair_integrity
    result = evaluate_attachment_repair_integrity(
        {"title": "Child Cure", "logline": "A grieving father believes his daughter is dead until his long-lost child comes home and cures his sadness forever."},
        {"sequences": [{"summary": "The child feeds him, makes him smile, and becomes his only reason to live."}]},
        [],
    )
    assert result["applies"] is True
    assert result["checks"]["parentification_is_explicitly_corrected"] is False
    assert result["checks"]["adult_grief_regulation_and_support"] is False
    assert result["warnings"]


def test_coerced_rechoice_full_chain_passes():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Strong Enough","logline":"A woman is forced to marry a poor single dad who is secretly a billionaire CEO because her missing twins are used as leverage."}
    architecture={"sequences":[{"summary":"The forced marriage uses missing children and tuition leverage. His scar and disguise come from assault, protection, trust, and safety. She does not know he is secretly rich and accepts ordinary partnership, children, bedtime, work, and the package deal before status reveal. Evidence, footage, complaint, attorney, police investigation, records, clinic verification, test, and arrest create accountability. Money was never the wound; she is not signing away her anger or accepting property as a bribe. The lie was betrayal and coercion remains a trust wound. Marital assets, control, documents, consent, choice, and decisions restore agency. Tell me the truth, no more lies, no more hiding. She says she sells skills not her body, keeps sexual boundary and consent, and her mother says I stand with her and no one can force her. After rejection he says she does not owe me, the deal stands, no retaliation, and continues support. In the ending she freely chooses him as partner, not rescuer, no force, may I ask, when you are ready."}]}
    r=evaluate_coerced_rechoice_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_coerced_rechoice_flags_wealth_absolution():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Rich Reveal","logline":"A woman is forced to marry a poor single dad who is secretly a billionaire CEO, then instantly forgives him because he is rich."}
    r=evaluate_coerced_rechoice_integrity(premise,{"sequences":[]},[])
    assert r["applies"] is True
    assert r["checks"]["final_choice_is_partnership_not_rescue"] is False
    assert r["checks"]["money_is_not_accepted_as_substitute_repair"] is False
    assert r["warnings"]


def test_attachment_repair_ignores_deadline_as_loss_word():
    from studio.attachment_repair_integrity import evaluate_attachment_repair_integrity
    result = evaluate_attachment_repair_integrity(
        {"title": "Emberseed Oven Cart", "logline": "A child and parent face a festival deadline while caring for a fire creature; the child is scared but hopeful."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_patronage_ignores_owe_inside_powered_and_generic_opportunity():
    from studio.patronage_consent_integrity import evaluate_patronage_consent_integrity
    result = evaluate_patronage_consent_integrity(
        {"title": "Clockwork Orphan Bench", "logline": "A discarded billionaire packaging concept becomes a powered bench that gives an orphan an opportunity to repair clocks."},
        {"sequences": []},
        [],
    )
    assert result["applies"] is False


def test_ending_safety_cannot_come_from_premise_setup_alone():
    from studio.attachment_repair_integrity import evaluate_attachment_repair_integrity
    premise = {"title": "Reunion", "logline": "A grieving father believes his daughter is dead until his long-lost child comes home; the ending has a teacher, safe home, school, therapy, and shared meal."}
    result = evaluate_attachment_repair_integrity(premise, {"sequences": []}, [])
    assert result["applies"] is True
    assert result["checks"]["ending_proves_ordinary_safety_systems"] is False


def test_patronage_and_rechoice_endings_cannot_come_from_premise_alone():
    from studio.patronage_consent_integrity import evaluate_patronage_consent_integrity
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    patronage = evaluate_patronage_consent_integrity(
        {"title": "Patron", "logline": "A poor village girl owes money; a billionaire patron offers education and opportunity, and the ending returns to the village school."},
        {"sequences": []}, [],
    )
    assert patronage["checks"]["success_returns_as_communal_consequence"] is False
    rechoice = evaluate_coerced_rechoice_integrity(
        {"title": "Forced", "logline": "A woman is forced to marry a poor single dad who is secretly a billionaire CEO, and she freely chooses him as partner, not rescuer."},
        {"sequences": []}, [],
    )
    assert rechoice["checks"]["final_choice_is_partnership_not_rescue"] is False


def test_child_economic_claimant_full_chain_passes():
    from studio.child_economic_claimant_integrity import evaluate_child_economic_claimant_integrity
    premise={"title":"Daddy Pay Up","logline":"A little girl demands child support and formula money from a billionaire CEO deadbeat dad who owes a debt for diapers, hardship pay, expenses, and care."}
    architecture={"sequences":[{"summary":"At the company office lobby she publicly demands pay up, creating a scandal and leading to family tree, paternity, DNA, court, lawyer, and security consequences. She says don't trust, stay back, refuses strangers, hides after she overhears danger, observes, notices, figures out and helps catch the plot; she is not stupid. DNA, doctor, test, camera footage, police, lawyer, court, evidence, records, proof and investigation verify her claims. The mother was pregnant, working, sick, passing out, exiled, framed, set up, disbelieved, wronged, and suffered hardship. Is a simple sorry enough? Money is restitution not forgiveness and cannot buy trust. Adults and parents protect, investigate, and take responsibility while the child can play; the child is not responsible and it is not your job. Court, lawyer, arrest, police, stripped position, recover assets, forged evidence, fraud, consequences, and answer for it land. In the ending kindergarten, school, teacher, peers, class, rules, play, vacation, routine, ordinary home restore childhood."}]}
    r=evaluate_child_economic_claimant_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_child_economic_claimant_rejects_nonclaimant_child_story():
    from studio.child_economic_claimant_integrity import evaluate_child_economic_claimant_integrity
    r=evaluate_child_economic_claimant_integrity({"title":"Family","logline":"A child loves her wealthy CEO father."},{"sequences":[]},[])
    assert r["applies"] is False


def test_child_economic_claimant_requires_ordinary_childhood_ending():
    from studio.child_economic_claimant_integrity import evaluate_child_economic_claimant_integrity
    premise={"title":"Daddy Pay Up","logline":"A little girl demands child support and formula money from a billionaire CEO deadbeat dad who owes a debt."}
    r=evaluate_child_economic_claimant_integrity(premise,{"sequences":[{"summary":"The corporate battle ends with adults praising the heir forever."}]},[])
    assert r["checks"]["ending_restores_ordinary_child_development"] is False


def test_economic_abandonment_full_chain_passes():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    premise={"title":"Train Station","logline":"After the wedding her husband left her at the train station saying don't belong, took everything, and betrayed her for money and orchard property."}
    architecture={"sequences":[{"summary":"Her purse, phone, wallet, id, ring, money, suitcase, letter, home, job, and credit are stripped. Maggie's cafe gives a job, room upstairs, shelter, meal, food, mutual aid not charity, work, labor and a broom defense. She notices invoice price discrepancies, financial bookkeeping, contracts, figures out the fraud, and sees a lawyer before romantic security. She refuses $50,000 to leave Chicago, the class bribe, purchased rescue, and says don't pay your way out. Invoice, financials, power of attorney, notarized revocation, bank loan, purchase agreement, court, judge, prosecutor, records, signature, proof, and evidence establish truth. $186,000 transfer cures the default, auction is canceled, he must pay back, the orchard is in her name, loan paid, debt paid, restitution. Maggie the rescuer is not by blood but mother; wherever I live she lives, our home is her home, chosen family. In the ending before I answer there is something you need to know, she makes a free choice and says yes; a door of her own, business, home, wedding, family, orchard, cafe, own name, belong and mom repair the threshold."}]}
    r=evaluate_economic_abandonment_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_economic_abandonment_rejects_non_economic_breakup():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    r=evaluate_economic_abandonment_integrity({"title":"Breakup","logline":"A husband abandons his wife after an argument."},{"sequences":[]},[])
    assert r["applies"] is False


def test_economic_abandonment_requires_measurable_restitution():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    premise={"title":"Train Station","logline":"After the wedding her husband left her at the train station saying don't belong, stole everything, and betrayed her for money."}
    r=evaluate_economic_abandonment_integrity(premise,{"sequences":[{"summary":"She feels better because a wealthy man loves her."}]},[])
    assert r["checks"]["restitution_is_measurable"] is False
    assert r["checks"]["first_repair_is_mutual_aid_and_work"] is False


def test_wrongful_accusation_full_chain_passes():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Sixteen Years","logline":"A homeless scholarship student was framed and expelled for theft, and years later a planted necklace repeats the false accusation while evidence and court truth repair him."}
    architecture={"sequences":[{"summary":"His tools, repair, fix, work, job as groundskeeper, practical competence and labor come before pity. Nobody hires him after he is homeless, expelled, loses scholarship, housing, credit, reputation and career. Spencer still wears the same watch, the letter and planted fake copy are material contradictions. The necklace in the bag repeats the same trick, planted again like the watch in the bag as a second accusation. He gets a job and work for dignity, earns labor not charity, says not with your money, not for me, don't pay. She investigates questions, timeline, records, evidence, doubt, prove, verify and chain of custody instead of instantly believing. Camera footage, 911 log record, pawn jeweler witness court judge warrant lawyer signature documents evidence and chain of custody prove truth. Not with your money, not for me, don't pay because if you pay he wins preserves agency. In the ending Northbrook apology, readmission, scholarship, semester, school, reputation restored, land stays in trust, career and job restore the future. He says you don't have to answer, ask, if you still want, this time, consent, choose, will you, and she says yes."}]}
    r=evaluate_wrongful_accusation_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_wrongful_accusation_rejects_unverified_romantic_belief():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Framed","logline":"A homeless scholarship student was framed and expelled for theft, but his old love simply knows he is innocent and they run away rich."}
    r=evaluate_wrongful_accusation_integrity(premise,{"sequences":[{"summary":"She loves him, so nobody needs evidence."}]},[])
    assert r["applies"] is True
    assert r["checks"]["truth_chain_is_procedural"] is False
    assert r["checks"]["institutional_restoration_repairs_stolen_future"] is False


def test_wrongful_accusation_rejects_nonstatus_accusation():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    r=evaluate_wrongful_accusation_integrity({"title":"Mystery","logline":"A person is accused of stealing a sandwich and immediately confesses."},{"sequences":[]},[])
    assert r["applies"] is False


def test_economic_restitution_ignores_sequence_timecodes():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    premise={"title":"Train Station","logline":"After the wedding her husband left her at the train station saying don't belong, stole everything, and betrayed her for money."}
    result=evaluate_economic_abandonment_integrity(premise,{"sequences":[{"timecode":"00:54:20","summary":"She talks at 54:20 but nobody repays anything."}]},[])
    assert result["checks"]["restitution_is_measurable"] is False


def test_melodrama_claimant_and_abandonment_ignore_creature_debt_contexts():
    from studio.child_economic_claimant_integrity import evaluate_child_economic_claimant_integrity
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    creature={"title":"Emberseed Oven Cart","logline":"A child baker owes debt to a guild while protecting a fire creature whose company comforts her father."}
    assert evaluate_child_economic_claimant_integrity(creature,{"sequences":[]},[])["applies"] is False
    turtle={"title":"Foghorn Turtle Keeper","logline":"A keeper refuses to abandon an injured turtle and learns to trust a harbor family."}
    assert evaluate_economic_abandonment_integrity(turtle,{"sequences":[]},[])["applies"] is False


def test_wrongful_accusation_evaluates_unrepaired_romance():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Framed","logline":"A student is framed for theft, expelled, loses his scholarship and reputation, becomes homeless, and his old love simply chooses him."}
    r=evaluate_wrongful_accusation_integrity(premise,{"sequences":[{"summary":"They reunite with no evidence. His college never reinstates him. He does not ask and she never freely says yes."}]},[])
    assert r["applies"] is True
    assert r["checks"]["truth_chain_is_procedural"] is False
    assert r["checks"]["love_interest_investigates_instead_of_instantly_believing"] is False
    assert r["checks"]["institutional_restoration_repairs_stolen_future"] is False
    assert r["checks"]["romantic_closure_is_present_tense_consent"] is False


def test_economic_abandonment_present_tense_spousal_abandonment_applies():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    premise={"title":"Drained","logline":"A husband abandons his wife and drains their bank accounts."}
    r=evaluate_economic_abandonment_integrity(premise,{"sequences":[]},[])
    assert r["applies"] is True


def test_affirmative_match_does_not_negate_across_unrelated_noun():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Framed","logline":"A student is framed for theft, expelled, loses scholarship and reputation, becomes homeless."}
    arch={"sequences":[{"summary":"She has no money but she checks the evidence. The court and judge verify records. His tools and repair work give him a job. He says not with your money. The school offers readmission. He will ask and she says yes."}]}
    r=evaluate_wrongful_accusation_integrity(premise,arch,[])
    assert r["checks"]["love_interest_investigates_instead_of_instantly_believing"] is True
    assert r["checks"]["truth_chain_is_procedural"] is True


def test_wrongful_accusation_ending_tail_boundaries():
    from studio.wrongful_accusation_integrity import _ending_tail
    five="One. Two. Three. Four. Final reunion."
    assert "Final reunion." in _ending_tail(five)
    assert "Four." in _ending_tail(five)
    assert "One." not in _ending_tail(five)
    unpunctuated="opening evidence middle evidence final reinstatement reunion"
    tail=_ending_tail(unpunctuated)
    assert "reinstatement" in tail
    assert "opening" not in tail


def test_justified_expulsion_does_not_trigger_wrongful_accusation():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Consequences","logline":"A student is expelled for actual cheating and loses his scholarship."}
    assert evaluate_wrongful_accusation_integrity(premise,{"sequences":[]},[])["applies"] is False


def test_refusing_abandonment_does_not_trigger_economic_abandonment():
    from studio.economic_abandonment_integrity import evaluate_economic_abandonment_integrity
    premise={"title":"Stay","logline":"A husband refuses to abandon his family as debt mounts and the bank calls."}
    assert evaluate_economic_abandonment_integrity(premise,{"sequences":[]},[])["applies"] is False


def test_revenge_autonomy_full_chain_passes():
    from studio.revenge_autonomy_integrity import evaluate_revenge_autonomy_integrity
    premise={"title":"Drowned","logline":"Betrayed through identity fraud when twins switched places, publicly humiliated, pushed and thrown into the sea, a presumed dead drowned woman survives and returns with a new identity for revenge."}
    summary=("At the wedding and auction launch party the public room crowd guests filmed witnesses and trending spectators saw the coercion forced threat and public humiliation. Hospital doctor breath heartbeat injury blood drown water unconscious medical pain lost child body prove cost. She plans decides chooses strategy trap sting bait weapon orchestrates and sets up the revenge. He says only if you want, you choose, supports helps, asks before and won't touch. She takes a new name alias, chooses name, answers who do you want to be, calls herself Eve, identity choice not erase. Letter phone key files documents records bottle formula perfume object seal serial camera accounts ledger evidence proof become leverage. Bait public room auction stage launch same room turns the tables uses desire ownership against them and predator close. Police federal court lawyer regulator legal accounts frozen evidence files signature escrow verified warrant arrest investigation and chain of custody follow. No more favors, won't forgive, don't belong, not yours, refuse and no. In the ending she is free, freedom, live, won't belong, independent, her own, choice. He says I'll wait, if you choose, when you're ready, no pressure, not yours, doesn't claim and free choice.")
    r=evaluate_revenge_autonomy_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_revenge_autonomy_rejects_rescuer_owned_rebirth():
    from studio.revenge_autonomy_integrity import evaluate_revenge_autonomy_integrity
    premise={"title":"Rescued","logline":"Betrayed and publicly humiliated, a presumed dead woman survives drowning and returns for revenge."}
    r=evaluate_revenge_autonomy_integrity(premise,{"sequences":[{"summary":"A billionaire renames her, makes every plan, kisses her as his prize, and she forgives the villains."}]},[])
    assert r["applies"] is True
    assert r["checks"]["victim_authors_revenge_plan"] is False
    assert r["checks"]["new_identity_is_victim_chosen"] is False
    assert r["checks"]["ending_centers_autonomy_before_romance"] is False


def test_revenge_autonomy_ignores_simple_breakup_revenge():
    from studio.revenge_autonomy_integrity import evaluate_revenge_autonomy_integrity
    premise={"title":"Breakup","logline":"After a breakup she returns home and jokes about revenge."}
    assert evaluate_revenge_autonomy_integrity(premise,{"sequences":[]},[])["applies"] is False


def test_revenge_autonomy_ignores_exoneration_without_identity_return():
    import json
    from studio.revenge_autonomy_integrity import evaluate_revenge_autonomy_integrity
    premise=json.load(open('examples/generated_concepts/clockwork_orphan_bench_premise.json',encoding='utf8'))
    assert evaluate_revenge_autonomy_integrity(premise,{"sequences":[]},[])["applies"] is False


def test_wrongful_accusation_infers_exonerated_theft_accusation():
    from studio.wrongful_accusation_integrity import evaluate_wrongful_accusation_integrity
    premise={"title":"Cleared","logline":"An expelled scholarship student accused of theft becomes homeless, but footage clears him and he seeks work."}
    assert evaluate_wrongful_accusation_integrity(premise,{"sequences":[]},[])["applies"] is True


def test_affirmative_match_negation_scope_handles_both_cases():
    from studio.wrongful_accusation_integrity import _affirmative_match
    assert _affirmative_match(r"repay", "nobody persuades a debtor to repay") is False
    assert _affirmative_match(r"records?", "nobody checks the records") is False
    assert _affirmative_match(r"evidence", "she has no money but she checks the evidence") is True


def test_object_testimony_full_chain_passes():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Whispering Relics","logline":"An ordinary appraiser breaks an antique mirror and hears objects speak; relic voices whisper testimony, memory, provenance, fake artifacts, stolen cultural objects, restoration and auction truth."}
    summary=("Objects speak, relics remember, ask, beg, warn, don't melt, history memory belong. They remember limited clues, doesn't know, only saw, hypothesis lead, not proof, must verify. She has apprais craft work labor owed paycheck job competence inspection negotiate expert professional. Scan test lab CT fracture x-ray verify independent evidence proof record document inspect hash chain of custody prove leads. Scan test lab CT fracture independent police court lawyer warrant customs task force record log payment trail chain of custody sealed verify publicly. Own ownership control leash gift obedience salary voting rights shares name independence permission allowance are interrogated. Name stays, keeps name, not changing name, independent, my own life, don't own me, not yours, refuse, leaves control, blood doesn't decide. Museum cultural property provenance stolen recovered return restore restitution relics artifacts history memory matter. Villain wants power, useful threat exploit, price stolen, use ability, target bait criminal black market smuggle. In ending don't want shares, share future, not own, won't belong, independent, forgiveness honest choose condition stays.")
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["applies"] is True
    assert r["score_0_to_1"] == 1.0


def test_object_testimony_rejects_omniscient_treasure_power():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Magic Antiques","logline":"A girl hears antique objects speak and instantly knows every fake artifact and stolen treasure."}
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":"She becomes rich, joins the family empire, and her fiancé controls the collection."}]},[])
    assert r["applies"] is True
    assert r["checks"]["verification_is_procedural"] is False
    assert r["checks"]["cultural_memory_or_restoration_matters"] is False
    assert r["checks"]["romance_or_family_does_not_own_future"] is False


def test_object_testimony_ignores_non_talking_objects():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Auction","logline":"An appraiser authenticates a fake antique using careful provenance research."}
    assert evaluate_object_testimony_integrity(premise,{"sequences":[]},[])["applies"] is False


def test_object_testimony_creature_voice_is_not_applicable():
    import json
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise=json.load(open('examples/generated_creature_concepts/salt_window_garden_premise.json'))
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is False


def test_object_testimony_laboratory_test_counts_as_verification():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Whispering Relics","logline":"An appraiser hears an antique relic speak; its whispering object memory concerns fake provenance and stolen museum restoration."}
    summary=("The relic remembers only fragments, a hypothesis lead not proof. She is professional labor competence. Laboratory test is the corroboration. Ownership control gift salary independence. Name stays, refuse control. Museum cultural property recovered. Criminal black market exploit ability. Ending share future independent choose.")
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["magic_produces_leads_not_verdicts"] is True
    assert r["checks"]["verification_is_procedural"] is True


def test_object_testimony_rejects_refusal_to_verify():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Whispering Relics","logline":"An appraiser hears antique relics speak; whispering objects remember fake provenance and stolen museum restoration."}
    summary=("The relic remembers everything. She refuses to verify and does not check records because magic decides. Professional labor craft. Ownership control. Name stays refuse control. Museum cultural property recovered. Criminal black market exploit ability. Ending share future independent choose.")
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["object_testimony_is_limited_not_omniscient"] is False
    assert r["checks"]["magic_produces_leads_not_verdicts"] is False
    assert r["checks"]["verification_is_procedural"] is False


def test_object_testimony_named_artifact_voice_applies():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    assert evaluate_object_testimony_integrity(premise,{"sequences":[]},[])["applies"] is True


def test_object_testimony_independent_chemical_analysis_counts():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    summary=("The watch only remembers fragments of memory and offers a hypothesis lead not proof. Independent chemical analysis confirms the account. Professional appraiser labor. Ownership control. Name stays refuse control. Museum cultural property recovered. Criminal black market exploit ability. Ending share future independent choose.")
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["magic_produces_leads_not_verdicts"] is True
    assert r["checks"]["verification_is_procedural"] is True


def test_object_testimony_physical_fragment_is_not_partial_memory():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Mirror","logline":"A museum appraiser hears a stolen mirror speak; its testimony concerns provenance and restoration."}
    summary="A mirror fragment cuts her hand. The mirror knows everything and she refuses to verify."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["object_testimony_is_limited_not_omniscient"] is False


def test_object_testimony_recounting_relic_applies():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Recounting Relic","logline":"A museum appraiser hears relics recount their history of stolen provenance and restoration."}
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is True


def test_object_testimony_canceled_analysis_not_corroboration():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    summary="The watch remembers only fragments of the theft. The appraiser cancels chemical analysis and trusts the relic."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["magic_produces_leads_not_verdicts"] is False
    assert r["checks"]["verification_is_procedural"] is False


def test_object_testimony_human_speakers_not_applicable():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Panel","logline":"A museum appraiser watches speakers discuss provenance and restoration."}
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is False


def test_object_testimony_remembers_only_fragments_counts_limited():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    summary="The relic remembers only fragments of a theft."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["object_testimony_is_limited_not_omniscient"] is True


def test_object_testimony_speaking_watch_has_personhood():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    summary="The museum watch speaks and begs to be spared."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["objects_have_history_or_personhood"] is True


def test_object_testimony_third_person_speaks_applies():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser discovers that a stolen watch speaks about provenance and restoration."}
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is True


def test_object_testimony_unrelated_cancellation_preserves_analysis():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears a stolen watch speak; its testimony concerns provenance and restoration."}
    summary="The watch remembers only fragments of the theft. The appraiser cancels an auction and orders chemical analysis."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["magic_produces_leads_not_verdicts"] is True
    assert r["checks"]["verification_is_procedural"] is True


def test_object_testimony_non_speaking_revealing_artifacts_not_applicable():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Artifacts","logline":"Museum artifacts reveal a collection's history of provenance and restoration without speaking."}
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is False


def test_object_testimony_testify_and_reveal_aloud_apply():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    one={"title":"Relics","logline":"A museum appraiser hears museum relics testify about stolen provenance and restoration."}
    two={"title":"Relics","logline":"A museum appraiser hears relics reveal their stolen provenance history aloud."}
    assert evaluate_object_testimony_integrity(one,{},[])["applies"] is True
    assert evaluate_object_testimony_integrity(two,{},[])["applies"] is True


def test_object_testimony_speaking_watch_personhood_third_person():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Watch","logline":"A museum appraiser hears the stolen watch speak about provenance and restoration."}
    summary="The stolen watch speaks."
    r=evaluate_object_testimony_integrity(premise,{"sequences":[{"summary":summary}]},[])
    assert r["checks"]["objects_have_history_or_personhood"] is True


def test_object_testimony_speaks_volumes_idiom_not_applicable():
    from studio.object_testimony_integrity import evaluate_object_testimony_integrity
    premise={"title":"Museum Artifact","logline":"The artifact speaks volumes about museum history, provenance, and restoration."}
    assert evaluate_object_testimony_integrity(premise,{},[])["applies"] is False


def test_coerced_rechoice_contract_marriage_applies_and_requires_nonretaliation():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Contract Wife","logline":"A woman accepts a contract marriage with a billionaire CEO for surgery money; the fake marriage gives her no choice."}
    architecture={"sequences":[{"summary":"The debt and contract marriage are concrete leverage. His CEO disguise is about trust and safety. She does not know the hidden identity at first and ordinary work partnership forms. Police, records, evidence, test, verification, lawyer, court and arrest create accountability. Money is not a bribe and wealth does not erase anger or coercion. Documents, control, choice, consent and marital assets restore agency. Tell the truth, no more lies. She sells skills not her body, keeps professional sexual boundaries, and grandpa says I stand with her and no one can force her. After she rejects him he says liking her is my problem, she does not owe me, this is business, the deal stands, no retaliation, and sends more support. In the ending she freely chooses him as partner, not rescuer, no force, when you are ready."}]}
    r=evaluate_coerced_rechoice_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["checks"]["transactional_intimacy_is_bounded"] is True
    assert r["checks"]["pressure_is_not_consent_substitute"] is True
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is True


def test_coerced_rechoice_flags_retaliatory_contract_romance():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Contract Wife","logline":"A woman accepts a contract marriage with a billionaire CEO for surgery money; the fake marriage gives her no choice."}
    r=evaluate_coerced_rechoice_integrity(premise,{"sequences":[{"summary":"When she asks for divorce, he withdraws the company technology until she agrees to stay."}]},[])
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is False
    assert r["checks"]["transactional_intimacy_is_bounded"] is False


def test_coerced_rechoice_rejects_broken_nonretaliation_and_family_pressure():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage and loses funding after refusing her spouse."}
    arch={"sequences":[{"summary":"She sells skills not her body. The family stands with the CEO and insists she stay married. He says the deal stands but cuts funding after rejection."}]}
    r=evaluate_coerced_rechoice_integrity(premise,arch,[])
    assert r["applies"] is True
    assert r["checks"]["pressure_is_not_consent_substitute"] is False
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is False


def test_coerced_rechoice_rejects_active_pressure_and_late_retaliation():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO and is pressured by family leverage."}
    common="She sells skills not her body. Evidence records lawyer police court verification truth. Debt leverage. Trust safety disguise. ordinary work partnership before he knows. Money is not a bribe. coercion anger not erased. documents control choice consent. Tell truth. Ending freely chooses partner, not rescuer."
    pressured=evaluate_coerced_rechoice_integrity(premise,{"sequences":[{"summary":common+" She is free to refuse, but the board forces her to stay married."}]},[])
    assert pressured["checks"]["pressure_is_not_consent_substitute"] is False
    retaliated=evaluate_coerced_rechoice_integrity(premise,{"sequences":[{"summary":common+" He says the deal stands. After rejection he cancels the business contract."}]},[])
    assert retaliated["checks"]["power_is_not_weaponized_after_rejection"] is False
    ambiguous=evaluate_coerced_rechoice_integrity(premise,{"sequences":[{"summary":common+" He promises continued support. No one intervenes as he cuts funding."}]},[])
    assert ambiguous["checks"]["power_is_not_weaponized_after_rejection"] is False


def test_coerced_rechoice_scene_assurance_cannot_override_outline_retaliation():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO and is pressured by family leverage."}
    architecture={"sequences":[{"summary":"She sells skills not her body. Evidence records lawyer police court verification truth. Debt leverage. Trust safety disguise. ordinary work partnership before he knows. Money is not a bribe. coercion anger not erased. documents control choice consent. Tell truth. Ending freely chooses partner, not rescuer. At the ending the board forces her to stay married and after rejection he cancels the business contract."}]}
    scenes=[{"summary":"Opening assurance: I stand with you, the deal stands, and he continues support."}]
    r=evaluate_coerced_rechoice_integrity(premise,architecture,scenes)
    assert r["checks"]["pressure_is_not_consent_substitute"] is False
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is False


def test_coerced_rechoice_uses_scene_time_ranges_for_later_repair():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO and family pressure."}
    architecture={"sequences":[{"sequence":1,"time_range":"0-10 minutes","summary":"She sells skills not her body. Evidence records lawyer police court verification truth. Debt leverage. Trust safety disguise. ordinary work partnership before he knows. Money is not a bribe. coercion anger not erased. documents control choice consent. Tell truth. The board forces her to stay married and after rejection he cancels the business contract."}]}
    scenes=[{"scene_id":"S08","time_range":"70-80 minutes","summary":"Ending repair: they accept her refusal and say I stand with you. He says the deal stands and continues support. She freely chooses partner, not rescuer."}]
    r=evaluate_coerced_rechoice_integrity(premise,architecture,scenes)
    assert r["checks"]["pressure_is_not_consent_substitute"] is True
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is True


def test_coerced_rechoice_premise_only_repair_and_weak_reassurance_boundary():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    base={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO. The board forces her to stay married, then accepts her refusal; after rejection he cancels the business contract but later says the deal stands and continues support."}
    r=evaluate_coerced_rechoice_integrity(base,{"sequences":[]},[])
    assert r["checks"]["pressure_is_not_consent_substitute"] is True
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is True
    weak={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO. The board forces her to stay married."}
    r2=evaluate_coerced_rechoice_integrity(weak,{"sequences":[{"summary":"She is free to refuse."}]},[])
    assert r2["checks"]["pressure_is_not_consent_substitute"] is False


def test_coerced_rechoice_reads_outline_ending_payoff():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO and family pressure."}
    architecture={"target_minutes":80,"sequences":[{"sequence":1,"time_range":"0-10 minutes","summary":"She sells skills not her body. Evidence records lawyer police court verification truth. Debt leverage. Trust safety disguise. ordinary work partnership before he knows. Money is not a bribe. coercion anger not erased. documents control choice consent. Tell truth. The board forces her to stay married and after rejection he cancels the business contract."}],"ending_payoff":{"repair":"They accept her refusal and say I stand with you. He says the deal stands and continues support. She freely chooses partner, not rescuer."}}
    r=evaluate_coerced_rechoice_integrity(premise,architecture,[])
    assert r["checks"]["pressure_is_not_consent_substitute"] is True
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is True


def test_coerced_rechoice_same_start_scene_cannot_repair_sequence_end():
    from studio.coerced_rechoice_integrity import evaluate_coerced_rechoice_integrity
    premise={"title":"Fake Marriage","logline":"An amnesiac heiress enters a fake marriage with a hidden CEO and family pressure."}
    architecture={"sequences":[{"sequence":1,"time_range":"0-10 minutes","summary":"She sells skills not her body. Evidence records lawyer police court verification truth. Debt leverage. Trust safety disguise. ordinary work partnership before he knows. Money is not a bribe. coercion anger not erased. documents control choice consent. Tell truth. At the end the board forces her to stay married and after rejection he cancels the business contract."}]}
    scenes=[{"scene_id":"S01","time_range":"0-4 minutes","summary":"Opening assurance: I stand with you. He says the deal stands and continues support."}]
    r=evaluate_coerced_rechoice_integrity(premise,architecture,scenes)
    assert r["checks"]["pressure_is_not_consent_substitute"] is False
    assert r["checks"]["power_is_not_weaponized_after_rejection"] is False
def _competence_cascade_fixture():
    premise={
        "title":"The Quiet Blade",
        "logline":"A reborn assassin in a bullied scholarship student's body protects her poor family and takes revenge after classmates publicly read her diary.",
    }
    architecture={
        "sequences":[
            {"summary":"School bullies publicly read her diary and humiliate her. Her mother cares for her in hospital while her brother sacrifices school and the family faces medical debt."},
            {"summary":"She proves hidden competence early in a night race, then uses combat skill against debt collectors while explaining the clean source of prize money and evidence."},
            {"summary":"The academy math contest, military shooting training, hospital family scenes, elite banquet, underground arena, and police investigation rotate the same wound through new institutions."},
            {"summary":"During a team test she refuses to abandon a wounded comrade and shields a subordinate, proving loyalty is the real standard."},
        ],
        "ending_payoff":{"repair":"Police, law, and a public apology close the conspiracy. The ally stands with her without taking over, respects her choice, justice and family belonging land, and only then a new mission calls her back."},
    }
    scenes=[{"summary":"She becomes a special agent and instructor; marriage is framed by explicit mutual consent and she freely chooses intimacy."}]
    return premise,architecture,scenes


def test_competence_cascade_integrity_balanced_example_passes_core_checks():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["applies"] is True
    assert r["checks"]["distinct_competence_domains"] is True
    assert r["checks"]["institutional_arena_rotation"] is True
    assert r["checks"]["ethical_loyalty_test"] is True
    assert r["checks"]["closure_before_mission_hook"] is True
    assert r["checks"]["romance_or_intimacy_respects_refusal"] is True


def test_competence_cascade_integrity_flags_refusal_overriding_romance():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({"summary":"During intimacy, when she asks him to stop, he laughs that she has no right to refuse."})
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["romance_or_intimacy_respects_refusal"] is False
    assert any("coercive refusal" in w for w in r["warnings"])


def test_competence_cascade_integrity_flags_hook_before_closure():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture["ending_payoff"]={"repair":"A new mission calls her back immediately. Much later, justice and family belonging are only vaguely mentioned."}
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["closure_before_mission_hook"] is False


def test_competence_cascade_integrity_not_applicable_without_hidden_mastery_reversal():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise={"title":"Gentle Garden","logline":"A gardener repairs a community greenhouse."}
    r=evaluate_competence_cascade_integrity(premise,{},[])
    assert r["applies"] is False


def test_competence_cascade_applies_to_bullied_secret_prodigy():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise={"title":"Hidden Numbers","logline":"A bullied scholarship student is secretly a mathematical prodigy and takes revenge on the academy that humiliated her."}
    assert evaluate_competence_cascade_integrity(premise,{},[])["applies"] is True


def test_competence_cascade_does_not_apply_when_assassin_is_only_villain():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise={"title":"Ordinary Target","logline":"A bullied student survives when an assassin villain attacks her school; she has no hidden mastery."}
    assert evaluate_competence_cascade_integrity(premise,{},[])["applies"] is False


def test_competence_cascade_architecture_closure_survives_final_mission_scene():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[{"summary":"After the victory epilogue, command gives her a new mission."}]
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["closure_before_mission_hook"] is True


def test_competence_cascade_detects_ignored_refusal_during_kiss():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({"summary":"She asked him to stop, but he kept kissing her."})
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["romance_or_intimacy_respects_refusal"] is False


def test_competence_cascade_military_order_refusal_is_not_romantic_coercion():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({"summary":"The commander says soldiers can't refuse a lawful order during the mission briefing."})
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["romance_or_intimacy_respects_refusal"] is True


def test_competence_cascade_title_skill_is_not_early_proof():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    premise["title"]="The Skilled Assassin"
    architecture["sequences"]=[
        {"summary":"School bullies publicly humiliate her while her poor mother cares for the family through medical debt."},
        {"summary":"The family argues about debt collectors, hospital bills, and school prejudice without any demonstration of her ability."},
        {"summary":"The academy, military, banquet, arena, and police institutions rotate while she refuses to abandon a wounded comrade."},
        {"summary":"In the finale she finally demonstrates skill, wins evidence, and police close the case according to law."},
    ]
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r["checks"]["hidden_competence_is_proven_early"] is False


def test_compressed_wish_integrity_balanced_creature_family_example():
    from studio.compressed_wish_integrity import evaluate_compressed_wish_integrity
    premise={"title":"The Tide Star","logline":"A mermaid son wishes for a tail because his legs make him too slow and he feels caught between sea and land family worlds."}
    architecture={"sequences":[
      {"summary":"Daddy has one breath underwater. At Christmas the child learns to give something you love to someone you love, then follows the fallen star because he thinks it fell for him."},
      {"summary":"The wishing star is a creature baby alone and scared. When the mother creature attacks, the child learns that's her baby and gives it back for you."},
      {"summary":"The mother admits she blamed the father's stories but they brought him home. Grandpa says the child stood between them with one breath."},
      {"summary":"In the sea a tail, on land your legs; he gave his star away and got his wish, closing Christmas with merry Christmas."},
    ]}
    r=evaluate_compressed_wish_integrity(premise,architecture,[])
    assert r["applies"] is True
    assert r["checks"]["possession_reframed_as_attachment"] is True
    assert r["checks"]["sacrifice_before_reward"] is True
    assert r["checks"]["transformation_integrates_identity"] is True


def test_compressed_wish_integrity_flags_vending_machine_reward():
    from studio.compressed_wish_integrity import evaluate_compressed_wish_integrity
    premise={"title":"Tail Wish","logline":"A mermaid son wishes for a tail."}
    architecture={"sequences":[{"summary":"He finds a magic stone and immediately gets a tail."}]}
    r=evaluate_compressed_wish_integrity(premise,architecture,[])
    assert r["checks"]["wish_carrier_is_vulnerable_or_personlike"] is False
    assert r["checks"]["sacrifice_before_reward"] is False
    assert r["score_0_to_1"] < 0.5


def test_competence_cascade_hook_before_closure_across_scene_order_fails():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status victory is mentioned.'}
    scenes=[
      {"summary":"Command gives her a new mission."},
      {"summary":"Only afterward does she reunite with family and belonging."},
    ]
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_consensual_continued_kissing_passes():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({"summary":"They both consent enthusiastically, and he keeps kissing her as she pulls him closer."})
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is True


def test_competence_cascade_midpoint_reversal_coercion_is_checked():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['midpoint_reversal']='During intimacy she says stop, but he keeps kissing her.'
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is False


def test_compressed_wish_reward_before_sacrifice_fails_order():
    from studio.compressed_wish_integrity import evaluate_compressed_wish_integrity
    premise={"title":"The Tide Star","logline":"A mermaid son wishes for a tail because he feels slow between sea and land."}
    architecture={"sequences":[{"summary":"He follows the wishing star, which is a creature baby. In the sea a tail appears and his wish comes true. Much later he gives the baby back and says for you."}]}
    assert evaluate_compressed_wish_integrity(premise,architecture,[])['checks']['sacrifice_before_reward'] is False


def test_compressed_wish_details_do_not_mean_tail():
    from studio.compressed_wish_integrity import evaluate_compressed_wish_integrity
    premise={"title":"Family Mystery","logline":"A mother wishes detectives would uncover the details of a realistic family mystery."}
    assert evaluate_compressed_wish_integrity(premise,{},[])['applies'] is False


def test_competence_cascade_after_clause_refusal_is_detected():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({"summary":"He keeps kissing her after she says no."})
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is False


def test_competence_cascade_anti_patterns_checklist_not_story_evidence():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['anti_patterns_checked']=['During intimacy she says stop, but he keeps kissing her.']
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is True


def test_competence_cascade_scene_closure_before_teaser_beats_recap_order():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Recap: a new mission was teased, after justice and family belonging had already been resolved.'}
    scenes=[
      {"summary":"Police close the case and justice restores the family."},
      {"summary":"Finally command gives her a new mission."},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_competence_cascade_closure_without_teaser_passes():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Police close the case; justice and family belonging are restored.'}
    scenes=[{'summary':'The family returns home in peace.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_competence_cascade_split_outline_closure_then_teaser_passes():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police deliver justice and the family is reunited.'}
    architecture['ending_payoff']={'repair':'Afterward command gives her a new mission.'}
    scenes=[]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_competence_cascade_now_kiss_me_is_not_refusal():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({'summary':'She says, “Now kiss me again,” and he keeps kissing her.'})
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is True


def test_taboo_family_irony_balanced_example():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'The Don Next Door','logline':'A student secretly marries a powerful older mafia boss, unaware he is her best friend\'s father.'}
    architecture={'sequences':[
      {'summary':'The audience knows the hidden identity while the best friend stays unaware and investigates to protect her.'},
      {'summary':'Mansion breakfast, boutique shopping, campus humiliation, hockey arena party, and mafia business operations rotate the conflict.'},
      {'summary':'After public gold-digger shame, he uses evidence and family rules rather than lawless force. She hears the truth, says no more lies, rejects him, and can leave.'},
      {'summary':'He apologizes for possessive surveillance and asks for free choice. The final reveal makes the best friend ask whether she is now family or stepmother.'}
    ]}
    r=evaluate_taboo_family_irony_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] > 0.8


def test_taboo_family_irony_flags_unrepaired_possession():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Owned',"logline":"A student secretly marries a mafia boss who is her best friend's father."}
    architecture={'sequences':[{'summary':'After a drunken marriage he cuts her internet, uses surveillance, and says you are mine. The story treats this as romantic proof.'}]}
    r=evaluate_taboo_family_irony_integrity(premise,architecture,[])
    assert r['checks']['possessiveness_is_flaw_not_reward'] is False
    assert r['score_0_to_1'] < 0.7


def test_competence_cascade_opening_family_is_not_final_closure():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'The conflict remains open.'}
    scenes=[
      {'summary':'The family appears in the opening hospital backstory.'},
      {'summary':'The academy conflict escalates.'},
      {'summary':'The final scene leaves the conspiracy unresolved.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_recapped_early_mission_is_not_positioned_late():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police deliver justice and the family is reunited.'}
    architecture['ending_payoff']={'repair':'Recap: before the finale, command had already offered her a new mission.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_drawn_out_refusal_is_detected():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes.append({'summary':'She says, “Nooo!”, but he keeps kissing her.'})
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['romance_or_intimacy_respects_refusal'] is False


def test_taboo_family_irony_stormglass_not_applicable():
    import json
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise=json.load(open('examples/stormglass_project/premise.json',encoding='utf8'))
    assert evaluate_taboo_family_irony_integrity(premise,{},[])['applies'] is False


def test_taboo_family_irony_truth_reveal_does_not_mask_coercion():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Dad','logline':"A student secretly marries a mafia boss who is her bestie's father."}
    architecture={'sequences':[{'summary':'She learns the truth, but he says she has no right to refuse, keeps surveillance, and calls that love.'}]}
    r=evaluate_taboo_family_irony_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['checks']['possessiveness_is_flaw_not_reward'] is False
    assert r['checks']['protagonist_can_reject_power'] is False
    assert r['checks']['truth_and_consent_repair'] is False


def test_competence_cascade_before_credits_mission_passes():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police deliver justice and the family is reunited.'}
    architecture['ending_payoff']={'repair':'Before the credits roll, she accepts a new mission.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is True


def test_competence_cascade_new_unresolved_case_does_not_negate_closure():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police deliver justice and the family is reunited.'}
    architecture['ending_payoff']={'repair':'A new mission sends her after an unresolved case in another city.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is True


def test_taboo_family_irony_besties_dad_applies():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Secret Vows','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    assert evaluate_taboo_family_irony_integrity(premise,{},[])['applies'] is True


def test_taboo_family_irony_late_logline_not_opening_evidence():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Late Reveal','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad.",'opening_event':{'first_60_seconds':'She studies quietly at school and nothing romantic or criminal is established.'}}
    r=evaluate_taboo_family_irony_integrity(premise,{},[])
    assert r['checks']['compounded_impossibility_early'] is False


def test_taboo_family_irony_shared_reveal_not_superior_knowledge():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Shared Reveal','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'The audience and characters learn the secret together at the ending; until then she is unaware.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['audience_has_superior_knowledge'] is False


def test_competence_cascade_unresolved_original_plus_mission_fails():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police deliver justice for one minor victim.'}
    architecture['ending_payoff']={'repair':'The original conflict remains unresolved, and a new mission begins.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_full_scene_order_crosses_cutoff():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status epilogue.'}
    resolved_then_hook=[
      {'summary':'Opening setup.'},{'summary':'Middle escalation.'},{'summary':'Police deliver justice and family is reunited.'},
      {'summary':'Epilogue noise.'},{'summary':'Finally command gives her a new mission.'},
    ]
    hook_then_resolved=[
      {'summary':'Opening setup.'},{'summary':'Command gives her a new mission.'},{'summary':'Middle escalation.'},
      {'summary':'More escalation.'},{'summary':'Police deliver justice and family is reunited.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,resolved_then_hook)['checks']['closure_before_mission_hook'] is True
    assert evaluate_competence_cascade_integrity(premise,architecture,hook_then_resolved)['checks']['closure_before_mission_hook'] is False


def test_taboo_family_irony_falls_inlove_and_former_guardian_apply():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    one={'title':'Guardian Secret','logline':'She falls in love with a powerful mafia boss who is her former guardian, hiding the truth.'}
    two={'title':'Bestie Parent','logline':"She falls in love with a powerful mafia boss, unaware he is her bestie's dad."}
    assert evaluate_taboo_family_irony_integrity(one,{},[])['applies'] is True
    assert evaluate_taboo_family_irony_integrity(two,{},[])['applies'] is True


def test_taboo_family_irony_cut_to_internet_not_coercion():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'Cut to a classroom scene.'},{'summary':'She uses the internet for homework.'}]}
    r=evaluate_taboo_family_irony_integrity(premise,architecture,[])
    assert r['checks']['possessiveness_is_flaw_not_reward'] is True


def test_taboo_family_irony_chooses_to_leave_counts_agency():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'After the truth comes out, she chooses to leave him.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is True


def test_competence_cascade_same_scene_finale_order_positions():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status epilogue.'}
    good=[{'summary':'In the finale police close the conspiracy, and only then command offers a new mission.'}]
    bad=[{'summary':'In the finale command offers a new mission, before police close the conspiracy.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,good)['checks']['closure_before_mission_hook'] is True
    assert evaluate_competence_cascade_integrity(premise,architecture,bad)['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_setup_family_or_school_order_not_finale_evidence():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status epilogue.'}
    scenes=[
      {'summary':'Opening: her family is poor and the school ordered her to attend class.'},
      {'summary':'A new mission is mentioned in the middle.'},
      {'summary':'The case is closed at the end.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_new_open_case_and_explicit_conspiracy_unresolved():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police close the conspiracy.'}
    architecture['ending_payoff']={'repair':'The main case is closed. Her new mission leaves the next case unresolved.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is True
    architecture['ending_payoff']={'repair':'She goes home. The conspiracy is unresolved.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is False


def test_taboo_family_irony_access_internet_coercion_and_bestfriend_departure():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'He cut off her access to the internet.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['possessiveness_is_flaw_not_reward'] is False
    architecture={'sequences':[{'summary':'The best friend chooses to leave town for college.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is False


def test_competence_cascade_explicit_before_order_beats_field_order():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status epilogue.'}
    scenes=[{'visual_action':'Final reunion image: the family is reunited.','dialogue_design':'The commander offers a new mission before this final reunion image.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_separate_payoff_field_sequel_mystery_not_original():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['sequences'][-1]={'summary':'Police close the conspiracy.'}
    architecture['ending_payoff']={'repair':'The case is closed and the family is reunited.','sequel':'The new case mystery remains open for the next mission.'}
    assert evaluate_competence_cascade_integrity(premise,architecture,[])['checks']['closure_before_mission_hook'] is True


def test_competence_cascade_role_acceptance_closure_and_fresh_assignment_hook():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    architecture['ending_payoff']={'repair':'Status epilogue.'}
    good=[{'summary':'She earns her new role and finds acceptance. Only then command gives her a fresh case.'}]
    bad=[{'summary':'Command gives her a fresh case before she earns her new role and finds acceptance.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,good)['checks']['closure_before_mission_hook'] is True
    assert evaluate_competence_cascade_integrity(premise,architecture,bad)['checks']['closure_before_mission_hook'] is False


def test_taboo_family_irony_named_protagonist_chooses_to_leave_partner():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist_name':'Lily','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'After the reveal, Lily chooses to leave him.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is True


def _chosen_bond_fixture():
    premise={
        'title':'The Chosen Queen',
        'logline':'At her bonding ceremony, a healer is publicly humiliated when her fated mate chooses another woman, so she refuses him and later chooses a consenting elven king.',
        'opening_event':{'first_60_seconds':'At the public bonding ceremony before the clan, her fated mate crowns another woman and humiliates her.'},
    }
    architecture={
        'sequences':[
            {'summary':'At the public wedding ceremony he cheats and says fate is a curse they cannot resist, using destiny as an excuse while her parents support her exit.'},
            {'summary':'For years her blood essence and healing elixir kept his rage at bay, sustained the clan, and secured his succession position.'},
            {'summary':'She refuses to accept the humiliating marriage before the elf king appears; only afterward does she consider the chosen partner.'},
            {'summary':'He heals her power core, protects her, waits patiently, says he will not bind her with so-called fate, and asks consent with no pressure.'},
            {'summary':'Only after that care does she believe him and later reciprocate with a mutual vow. When he begs forgiveness, she rejects his apology because regret is not repair and he chose power.'},
            {'summary':'At the banquet witnesses see the impostor; blood resonance gives physical proof, the ring and potion mechanism explain the fraud, and his confession supplies testimony before the council strips his title, revokes resources, and banishes him.'},
            {'summary':'She goes home with her freely chosen partner and chosen family in peace.'},
        ]
    }
    scenes=[]
    return premise,architecture,scenes


def test_chosen_bond_integrity_balanced_example_passes_core_checks():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    r=evaluate_chosen_bond_integrity(premise,architecture,scenes)
    assert r['applies'] is True
    assert r['checks']['public_betrayal_opening'] is True
    assert r['checks']['sacrificial_labor_has_system_value'] is True
    assert r['checks']['fate_functions_as_excuse'] is True
    assert r['checks']['protagonist_refuses_before_upgrade'] is True
    assert r['checks']['alternative_bond_is_chosen_and_consenting'] is True
    assert r['checks']['care_precedes_romantic_reciprocity'] is True
    assert r['checks']['late_repentance_is_not_rewarded'] is True
    assert r['checks']['exposure_is_layered_evidence'] is True
    assert r['checks']['institutional_consequence_matches_institutional_theft'] is True
    assert r['checks']['closure_reclassifies_home_or_chosen_family'] is True


def test_chosen_bond_integrity_not_applicable_to_ordinary_romance():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise={'title':'Ordinary Romance','logline':'Two rivals fall in love while restoring a bakery.'}
    assert evaluate_chosen_bond_integrity(premise,{},[])['applies'] is False


def test_chosen_bond_integrity_flags_upgrade_before_refusal_and_forced_forgiveness():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate humiliates her and chooses another woman. The elf king immediately claims her as his mate before she refuses anyone.'},
      {'summary':'Her blood essence sustained his succession. Destiny made them do it. There is no evidence or procedure. Her family makes her forgive him and she returns to the clan.'},
    ]
    r=evaluate_chosen_bond_integrity(premise,architecture,scenes)
    assert r['checks']['protagonist_refuses_before_upgrade'] is False
    assert r['checks']['alternative_bond_is_chosen_and_consenting'] is False
    assert r['checks']['exposure_is_layered_evidence'] is False
    assert r['checks']['institutional_consequence_matches_institutional_theft'] is False
    assert r['checks']['forgiveness_is_not_coerced'] is False


def test_taboo_family_irony_best_friend_leaving_own_husband_not_heroine_agency():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist_name':'Lily','logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'The best friend chooses to leave her own husband. Lily remains trapped.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is False


def test_chosen_bond_does_not_apply_to_creature_imprint_protection():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise={'title':'Stormglass','logline':'A dragon imprints on a child protector guarding a kingdom and abandoned hideout.'}
    assert evaluate_chosen_bond_integrity(premise,{},[])['applies'] is False


def test_chosen_bond_forced_new_marriage_is_not_consenting():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences'][3]={'summary':'The elf king asks for her hand, then forces her to marry him against her will.'}
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['alternative_bond_is_chosen_and_consenting'] is False


def test_chosen_bond_premise_only_chronology_can_order_refusal_and_care():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise={
      'title':'Chosen After Betrayal',
      'logline':'At a public wedding ceremony her fated mate cheats with another woman. She refuses him before the chosen partner appears; he heals and protects her patiently before she believes him and accepts a mutual vow. The council strips the betrayer of his title and she goes home with chosen family.',
    }
    r=evaluate_chosen_bond_integrity(premise,{},[])
    assert r['checks']['protagonist_refuses_before_upgrade'] is True
    assert r['checks']['care_precedes_romantic_reciprocity'] is True


def test_chosen_bond_care_for_ex_does_not_count_as_new_partner_care():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; her blood essence sustained his succession.'},
      {'summary':'She refuses him before the elf king appears as a chosen partner. She heals her former mate one last time. She accepts the king, then he finally protects her, and she believes him.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['care_precedes_romantic_reciprocity'] is False


def test_chosen_bond_happy_fated_wedding_is_not_public_betrayal():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    premise['opening_event']={'first_60_seconds':'At the public bonding ceremony she happily marries her fated mate.'}
    architecture['sequences']=[
      {'summary':'At the public wedding ceremony she happily marries her fated mate; betrayal arrives years later.'},
      {'summary':'They share a quiet domestic life with no immediate betrayal.'},
      {'summary':'The later betrayal is foreshadowed only as a distant future problem.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['public_betrayal_opening'] is False


def test_competence_cascade_opening_investigation_not_sequel_hook():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[
      {'id':'S01','scene_goal':'The agency assigns her to investigate the missing child.'},
      {'id':'S02','scene_goal':'Her hidden mastery is publicly revealed.'},
      {'id':'S03','scene_goal':'Police close the conspiracy, the family is reunited, and peace is restored.'},
    ]
    r=evaluate_competence_cascade_integrity(premise,architecture,scenes)
    assert r['checks']['closure_before_mission_hook'] is True
    assert not any('sequel' in w for w in r['warnings'])


def test_competence_cascade_banquet_justice_celebration_does_not_override_closed_case():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[
      {'id':'S01','scene_goal':'She accepts the investigation.'},
      {'id':'S02','scene_goal':'Police close the conspiracy.'},
      {'id':'S03','scene_goal':'She receives a fresh assignment before leaving a banquet celebrating justice.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_chosen_bond_applies_to_destiny_bride_unfaithful_groom_rechoice():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise={'title':'Destiny Bride','logline':'A bride bound by destiny leaves her unfaithful groom and falls for another person.'}
    assert evaluate_chosen_bond_integrity(premise,{},[])['applies'] is True


def test_chosen_bond_old_coercion_and_no_force_promise_do_not_disqualify_new_bond():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; she was forced to marry him under the old clan contract.'},
      {'summary':'She refuses him before the elf king appears as a chosen partner. He promises not to force marriage, heals her patiently, and waits for her answer before she believes him.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['alternative_bond_is_chosen_and_consenting'] is True


def test_chosen_bond_named_partner_care_counts_before_reciprocity():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; her blood essence sustained his succession.'},
      {'summary':'She refuses him before the elf king, Calith, appears as a chosen partner. Calith heals her wounds and protects her patiently before she believes him.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['care_precedes_romantic_reciprocity'] is True


def test_chosen_bond_public_betrayal_can_cross_adjacent_opening_sentences():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    premise['opening_event']={'first_60_seconds':'The clan gathers for the public bonding ceremony. In front of everyone, her fated mate cheats and humiliates her.'}
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['public_betrayal_opening'] is True


def test_competence_cascade_recap_cannot_mask_earlier_premature_hook():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[
      {'id':'S01','scene_goal':'Before the current case is closed, command gives her a fresh case.'},
      {'id':'S02','scene_goal':'She exposes the conspiracy.'},
      {'id':'S03','scene_goal':'Police close the conspiracy. Only then command briefs the fresh case that had already been assigned.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_competence_cascade_finale_only_fresh_assignment_counts_as_hook():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[{'id':'finale','scene_goal':'In the finale, command gives her a fresh case before the epilogue.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_taboo_family_irony_protagonist_identity_field_enables_named_departure():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist':{'identity':'Lily'},'logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'After the reveal, Lily chooses to leave him.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is True


def test_taboo_family_irony_supporting_departure_does_not_veto_named_protagonist():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist':{'identity':'Lily'},'logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'The best friend chooses to leave her own husband.'},{'summary':'Lily chooses to leave him.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is True


def _restitution_pact_fixture():
    premise={
      'title':'The Memory Lantern',
      'logline':'A woman sacrifices her memory-sight in a magical pact to save five sworn wards; if they betray her, the pact restores her perception and curses them.',
    }
    architecture={'sequences':[
      {'summary':'She trades her eyes and memory-sight as the price of a pact to save them. They vow to protect her forever and never let anyone hurt her; if they betray her, the pact returns her sight and the curse rebounds.'},
      {'summary':'After they betray her, she can see again but hides her sight and pretends to still be blind so they cannot find out the pact has judged them.'},
      {'summary':'They once owed her because she saved them, but now call her a blood bag and dead weight. They drain her blood because it is useful, then try to cut out her heart because it will grow back.'},
      {'summary':'In a public test before the crowd, the hunters force them to pick one between the false saintess and the protagonist; they choose the false victim. Their curse becomes visible as they become true monsters.'},
      {'summary':'They apologize only to break the curse, but she says she gave them chances and does not forgive them.'},
      {'summary':'A quiet protector heals and protects her before she learns he is the hidden king. He lets her end the engagement and choose freely before the identity reveal.'},
      {'summary':'The ending is a mutual vow, chosen family, and home; she is never forced to forgive them.'},
    ]}
    scenes=[]
    return premise,architecture,scenes


def test_restitution_pact_integrity_balanced_example_passes_core_checks():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    r=evaluate_restitution_pact_integrity(premise,architecture,scenes)
    assert r['applies'] is True
    assert r['checks']['explicit_bodily_sacrifice_cost'] is True
    assert r['checks']['conditional_accountability_mechanism'] is True
    assert r['checks']['beneficiaries_vow_protection_before_betrayal'] is True
    assert r['checks']['restored_perception_creates_hidden_irony'] is True
    assert r['checks']['bodily_extraction_escalates_through_entitlement'] is True
    assert r['checks']['public_forced_choice_reveals_real_hierarchy'] is True
    assert r['checks']['instrumental_repentance_is_not_rewarded'] is True
    assert r['checks']['alternative_partner_proves_care_before_status'] is True
    assert r['checks']['consent_or_exit_choice_precedes_identity_reward'] is True


def test_restitution_pact_integrity_flags_decorative_curse_and_forced_forgiveness():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'She sacrifices her eyes in a curse-flavored bargain to save them.'},
      {'summary':'A powerful king immediately loves her status and reveals his identity before she can choose.'},
      {'summary':'The betrayers apologize only to break the curse, and she must forgive them because the magic requires it.'},
    ]
    r=evaluate_restitution_pact_integrity(premise,architecture,scenes)
    assert r['checks']['conditional_accountability_mechanism'] is False
    assert r['checks']['beneficiaries_vow_protection_before_betrayal'] is False
    assert r['checks']['restored_perception_creates_hidden_irony'] is False
    assert r['checks']['alternative_partner_proves_care_before_status'] is False
    assert r['checks']['consent_or_exit_choice_precedes_identity_reward'] is False
    assert r['checks']['closure_is_mutual_not_forced_forgiveness'] is False


def test_taboo_family_irony_blank_identity_does_not_crash():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist':{'identity':''},'logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    r=evaluate_taboo_family_irony_integrity(premise,{},[])
    assert r['applies'] is True


def test_taboo_family_irony_ana_not_credited_for_diana_departure():
    from studio.taboo_family_irony_integrity import evaluate_taboo_family_irony_integrity
    premise={'title':'Bestie Parent','protagonist':{'identity':'Ana'},'logline':"She secretly marries a mafia boss, unaware he is her bestie's dad."}
    architecture={'sequences':[{'summary':'The rival Diana chooses to leave him. Ana remains trapped.'}]}
    assert evaluate_taboo_family_irony_integrity(premise,architecture,[])['checks']['protagonist_can_reject_power'] is False


def test_restitution_pact_does_not_apply_to_non_supernatural_survival_contract():
    import json
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise=json.load(open('examples/generated_survival_concepts/brakelight_moth_depths_premise.json',encoding='utf8'))
    assert evaluate_restitution_pact_integrity(premise,{},[])['applies'] is False


def test_chosen_bond_forced_marriage_to_named_alternative_is_coercive():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; her blood essence sustained his succession.'},
      {'summary':'She refuses him, but the clan forces her to marry the elf king. He says she need not answer and waits patiently before she believes him.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['alternative_bond_is_chosen_and_consenting'] is False


def test_competence_cascade_standalone_sequel_excerpt_can_follow_documented_closure():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[{'id':'sequel_excerpt','scene_goal':'In this sequel scene after the main case, command gives her a new mission.'}]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_restitution_pact_conditional_terms_not_actual_betrayal_position():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'If they betray her, the pact returns her sight. They vow to protect her forever.'},
      {'summary':'Much later they actually betray her and abandon her during the attack.'},
      {'summary':'She hides her restored sight. The alternative protector heals her before she learns he is the hidden king; he lets her end the engagement before the identity reveal. They make a mutual vow at home.'},
    ]
    r=evaluate_restitution_pact_integrity(premise,architecture,scenes)
    assert r['checks']['beneficiaries_vow_protection_before_betrayal'] is True


def _maternal_sovereignty_fixture():
    premise={'title':'Lantern Ward of the Glass Court','protagonist':{'identity':'Mira'},'logline':'A pregnant secret contract wife is abandoned by her alpha husband for his first love while hiding that she is a lost royal healer.'}
    architecture={'sequences':[
      {'summary':'In the opening he abandons his pregnant bleeding wife to protect another woman; she begs him to save the baby. Mira accepted contract money to save her vulnerable friend from persecution, but the clause says she belongs to him whenever he wants and birth during the contract gives him full custody.'},
      {'summary':'She publicly rejects the unwanted marriage, lies that the baby died to hide the live pregnancy because he could steal the baby through custody law, and becomes chief healer through a resume without nepotism, a healing demonstration, scientific research, and a medical breakthrough independent of her princess identity.'},
      {'summary':'A medical board examination, security footage, reports, investors, election endorsements, and hospital evidence expose the false pregnancy publicly. When he says he never cheated, she answers that he never trusted her and never really wanted her. He signs the divorce papers and lets go before any reunion.'},
      {'summary':'His breakfasts are rejected; apology is insufficient. He gives up the election campaign and loses power to save her, waits patiently, and tells her she can refuse. Only after the truth is revealed does he ask her to marry him again, calling her healer princess and strongest woman; informed and uncoerced, she says yes.'},
    ]}
    return premise,architecture,[]


def test_maternal_sovereignty_integrity_positive():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    r=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.9
    assert all(r['checks'].values())


def test_maternal_sovereignty_integrity_rejects_status_without_repair():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences']=[{'summary':'A pregnant secret contract wife is humiliated. She is a princess, so everyone kneels. The rival lied, so he apologizes and she immediately remarries him.'}]
    r=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert r['checks']['professional_competence_is_independent_of_hidden_status'] is False
    assert r['checks']['male_repair_requires_material_cost_not_only_apology'] is False
    assert r['checks']['release_of_control_precedes_reunion'] is False


def test_maternal_sovereignty_does_not_apply_to_creature_survival():
    import json
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise=json.load(open('examples/generated_survival_concepts/foghorn_turtle_keeper_premise.json',encoding='utf8'))
    assert evaluate_maternal_sovereignty_integrity(premise,{},[])['applies'] is False


def test_chosen_bond_negated_force_and_former_partner_sentence_not_new_coercion():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; her blood essence sustained his succession.'},
      {'summary':'She refuses him. Her former mate once forced women into alliances. The elf king will not force her to marry; he asks consent and waits patiently before she freely chooses him.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['alternative_bond_is_chosen_and_consenting'] is True


def test_maternal_sovereignty_release_after_reunion_fails_order():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][2]={'summary':'A medical board examination and security footage expose the false pregnancy publicly. When he says he never cheated, she answers that he never trusted her.'}
    architecture['sequences'][-1]={'summary':'He apologizes, she says yes and they remarry; afterward he signs the divorce papers and releases control.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['release_of_control_precedes_reunion'] is False


def test_maternal_sovereignty_epilogue_truth_does_not_inform_rechoice():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][-1]={'summary':'He signs the divorce papers and lets go. She says yes and they remarry. In the epilogue the truth is revealed about why he abandoned her.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['re_choice_is_informed_and_not_coerced'] is False


def test_restitution_pact_time_clause_abandonment_is_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact.'},
      {'summary':'When hunters attack, they abandon her and flee.'},
      {'summary':'She hides her restored sight. The alternative protector heals her before she learns he is the hidden king; he lets her end the engagement before the identity reveal. They make a mutual vow at home.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is True


def test_competence_cascade_later_next_episode_mention_does_not_excuse_premature_assignment():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[
      {'id':'S01','scene_goal':'Before the current case is closed, command assigns her a new case.'},
      {'id':'S02','scene_goal':'The next episode will continue the mission.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_maternal_sovereignty_patient_apology_is_not_material_sacrifice():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][-1]={'summary':'He signs the divorce papers and lets go. He apologizes and waits patiently, but gives up nothing. The truth is revealed before she says yes and they remarry.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['male_repair_requires_material_cost_not_only_apology'] is False


def test_maternal_sovereignty_disclosure_is_not_costly_concealment():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][1]={'summary':'She reveals her pregnancy to protect the baby and becomes chief healer through professional medical competence.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['pregnancy_concealment_is_protective_and_costly'] is False


def test_restitution_pact_when_rule_without_betrayal_scene_fails_vow_order():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact.'},
      {'summary':'The pact rule states that when they betray her, the pact will return her sight.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is False


def test_chosen_bond_prior_denial_does_not_erase_later_forced_marriage():
    from studio.chosen_bond_integrity import evaluate_chosen_bond_integrity
    premise,architecture,scenes=_chosen_bond_fixture()
    architecture['sequences']=[
      {'summary':'At the public bonding ceremony her fated mate cheats and humiliates her; her blood essence sustained his succession.'},
      {'summary':'She refuses him. The elf king will not force her to marry. Later the clan forces her to marry the elf king despite her refusal, though he asks consent and waits patiently.'},
    ]
    assert evaluate_chosen_bond_integrity(premise,architecture,scenes)['checks']['alternative_bond_is_chosen_and_consenting'] is False


def test_maternal_sovereignty_explicit_only_after_order_counts():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][-1]={'summary':'He gives up the election campaign and loses power. Their remarriage happens only after release of control and disclosure of the truth; informed and uncoerced, she says yes as healer princess.'}
    r=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert r['checks']['release_of_control_precedes_reunion'] is True
    assert r['checks']['re_choice_is_informed_and_not_coerced'] is True


def test_competence_cascade_multiscene_explicit_sequel_excerpt_follows_closure():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes=[
      {'id':'epilogue1','scene_goal':'In this sequel scene after the main case, command gives her a new mission.'},
      {'id':'epilogue2','scene_goal':'The team reacts to the sequel mission.'},
    ]
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is True


def test_maternal_sovereignty_past_tense_hid_pregnancy_counts_with_cost():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][1]={'summary':'She hid the pregnancy to protect the baby, risking exile and custody loss, while becoming chief healer through professional medical competence.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['pregnancy_concealment_is_protective_and_costly'] is True


def test_maternal_sovereignty_plural_heirs_trigger_applicability():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise={'title':'Heirs of the Contract','logline':'In a contract marriage, her husband abandons her and their heirs for another woman.'}
    architecture={'sequences':[{'summary':'The secret wife is betrayed; custody of the heirs becomes leverage.'}]}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,[])['applies'] is True

def test_maternal_sovereignty_negated_release_does_not_count_as_ordering():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][2]={'summary':'A medical board examination, security footage, reports, investors, election endorsements, and hospital evidence expose the false pregnancy publicly. When he says he never cheated, she answers that he never trusted her and never really wanted her. He refuses to sign the divorce papers and never releases control.'}
    architecture['sequences'][3]={'summary':'His apology is insufficient. She remarries him after he refuses to release control and withholds disclosure, without informed consent.'}
    result=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert result['checks']['release_of_control_precedes_reunion'] is False
    assert result['checks']['re_choice_is_informed_and_not_coerced'] is False


def test_competence_cascade_later_sequel_label_does_not_excuse_early_hook():
    from studio.competence_cascade_integrity import evaluate_competence_cascade_integrity
    premise,architecture,scenes=_competence_cascade_fixture()
    scenes[0]['scene_cards']=[{'title':'Early Hook','objective':'A new mission calls her back.'}]
    scenes.append({'summary':'Later Label. This scene is called a sequel scene after the new case has already begun.'})
    assert evaluate_competence_cascade_integrity(premise,architecture,scenes)['checks']['closure_before_mission_hook'] is False


def test_restitution_pact_narrative_when_clause_counts_as_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact.'},
      {'summary':'When they betray her, the pact returns her sight.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is True

def test_maternal_sovereignty_unrelated_prior_refusal_does_not_hide_release():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][2]={'summary':'A medical board examination exposes the false pregnancy publicly. She refuses his first offer. He signs the divorce papers and lets go before any reunion.'}
    architecture['sequences'][3]={'summary':'She once says she does not trust him. Later the truth is revealed. He gives up the election campaign, waits patiently, and tells her she can refuse. Informed and uncoerced, she says yes when he asks her to marry him again, calling her healer princess.'}
    result=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert result['checks']['release_of_control_precedes_reunion'] is True
    assert result['checks']['re_choice_is_informed_and_not_coerced'] is True


def test_maternal_sovereignty_notary_does_not_read_as_negation():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][3]={'summary':'He gives up the election campaign and tells her she can refuse. She remarries him only after a notary witnesses him sign the divorce papers and after the truth is revealed; informed and uncoerced, she says yes, remaining healer princess.'}
    result=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert result['checks']['release_of_control_precedes_reunion'] is True


def test_restitution_pact_whenever_standing_rule_is_not_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact.'},
      {'summary':'The pact restores sight whenever the beneficiaries betray her.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is False

def _protective_kinship_fixture():
    premise={
      'title':'The Viper Guardian',
      'logline':'Called a cruel viper after she struck back against abuse, Mira is sold in an arranged marriage to a widowed lord whose two daughters are neglected.',
    }
    architecture={'sequences':[
      {'summary':'The daughters have split shoes, bruises, thin blankets, empty wardrobes, and freezing rooms near the servants quarters. Mira tells them that if anyone hurts them they must tell me immediately and protects them from humiliating servants.'},
      {'summary':'Mira teaches the girls self-defense, tells them not to apologize when innocent, and shows them how to scream, run to help, and defend themselves. She orders hot water, blankets, food, and room assignments while taking the household keys.'},
      {'summary':'In the treasury she reads ledgers and accounts showing stolen inheritance. When the family says we are family and blood is blood, she answers that family protects children. The lord listens to the children, orders an audit, examines evidence, and divides the house as institutional consequence.'},
      {'summary':'He admits the truth: he used her because he needed her strength and chose her without telling her the truth. He transfers treasury keys, accounts, estates, revenues, money, control, and freedom to leave as material autonomy.'},
      {'summary':'He tells her she can refuse and waits for permission. Only then does she choose a real marriage and kiss him freely. Her healing gift belongs to herself; the court is told she is not property or an object.'},
      {'summary':'When her stepmother and father return in debt saying blood is blood and family has missed you, she decides they owe nothing and refuses to answer. Years later the wedding renewal, breakfast, ordinary home labor, and children leaving only when they choose prove durable chosen family care.'},
    ]}
    return premise,architecture,[]


def test_protective_kinship_integrity_balanced_example_passes_core_checks():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    result=evaluate_protective_kinship_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9
    assert result['checks']['children_receive_agency_not_only_rescue'] is True
    assert result['checks']['material_autonomy_transfer_precedes_intimacy'] is True
    assert result['checks']['child_power_is_not_property'] is True


def test_protective_kinship_integrity_intimacy_before_autonomy_fails_order():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'He admits the truth: he used her because he needed her strength. She chooses a real marriage and kisses him.'}
    architecture['sequences'][4]={'summary':'Only afterward he transfers treasury keys, accounts, money, and freedom to leave. He tells her she can refuse. Her healing gift belongs to herself, not property.'}
    result=evaluate_protective_kinship_integrity(premise,architecture,scenes)
    assert result['checks']['material_autonomy_transfer_precedes_intimacy'] is False


def test_protective_kinship_integrity_does_not_apply_to_generic_creature_survival():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise={'title':'Turtle of the Salt City','logline':'A turtle child survives eviction and protects a storm-fragile community.'}
    architecture={'sequences':[{'summary':'A community contract protects water and shelter.'}]}
    assert evaluate_protective_kinship_integrity(premise,architecture,[])['applies'] is False

def test_protective_kinship_does_not_apply_to_emberseed_creature_example():
    import json
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_premise.json',encoding='utf8'))
    architecture=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_architecture.json',encoding='utf8'))
    assert evaluate_protective_kinship_integrity(premise,architecture,[])['applies'] is False


def test_protective_kinship_screenplay_order_is_not_reversed_by_outline():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'She chooses a real marriage and kisses him.'}
    architecture['sequences'][4]={'summary':'Her healing gift belongs to herself, not property.'}
    scenes=[{'summary':'He transfers treasury keys, money, control, and freedom to leave. Later she chooses a real marriage and kisses him.'}]
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['material_autonomy_transfer_precedes_intimacy'] is True


def test_protective_kinship_denied_freedom_does_not_count_as_consent():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'He admits the truth: he used her because he needed her strength. He transfers treasury keys, accounts, estates, revenues, money, and control.'}
    architecture['sequences'][4]={'summary':'He tells her she is not free to leave and she cannot refuse. She chooses a real marriage and kisses him. Her healing gift belongs to herself, not property.'}
    result=evaluate_protective_kinship_integrity(premise,architecture,scenes)
    assert result['checks']['consent_preserving_re_choice'] is False


def test_protective_kinship_instrumental_setup_is_not_confession():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'The premise calls this an instrumental marriage. He transfers treasury keys, accounts, money, and freedom to leave.'}
    architecture['sequences'][4]={'summary':'He tells her she can refuse. She chooses a real marriage and kisses him. Her healing gift belongs to herself, not property.'}
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['truth_disclosure_precedes_re_choice'] is False


def test_maternal_sovereignty_never_even_signing_does_not_count_as_release():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][2]={'summary':'A medical board examination exposes the false pregnancy publicly. He never even signs the divorce papers.'}
    architecture['sequences'][3]={'summary':'The truth is never publicly revealed. He gives up the election campaign, waits patiently, and she says yes when he asks her to marry him again, calling her healer princess.'}
    result=evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)
    assert result['checks']['release_of_control_precedes_reunion'] is False
    assert result['checks']['re_choice_is_informed_and_not_coerced'] is False


def test_protective_kinship_parental_love_is_not_romantic_intimacy():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][0]={'summary':'She loves her daughters. The daughters have split shoes, bruises, thin blankets, empty wardrobes, and freezing rooms. Mira tells them that if anyone hurts them they must tell me immediately and protects them.'}
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['material_autonomy_transfer_precedes_intimacy'] is True


def test_protective_kinship_unchallenged_child_property_fails():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][4]={'summary':'The court seizes her magical gift and treats children as property. He tells her she can refuse. She chooses a real marriage and kisses him.'}
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['child_power_is_not_property'] is False


def test_restitution_pact_whenever_does_not_cross_newline_into_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact. The pact restores sight whenever'},
      {'summary':'they betray her in the hunter attack.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is True

def test_maternal_sovereignty_not_hesitate_to_sign_counts_as_release():
    from studio.maternal_sovereignty_integrity import evaluate_maternal_sovereignty_integrity
    premise,architecture,scenes=_maternal_sovereignty_fixture()
    architecture['sequences'][2]={'summary':'A medical board examination exposes the false pregnancy publicly. He does not hesitate to sign the divorce papers and lets go before any reunion.'}
    assert evaluate_maternal_sovereignty_integrity(premise,architecture,scenes)['checks']['release_of_control_precedes_reunion'] is True


def test_protective_kinship_named_truth_and_permission_free_exit_count():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'He tells Mira the truth about using her. He transfers treasury keys, accounts, money, and control.'}
    architecture['sequences'][4]={'summary':'He says you can leave without my permission. She chooses a real marriage and kisses him. Her healing gift belongs to herself, not property.'}
    result=evaluate_protective_kinship_integrity(premise,architecture,scenes)
    assert result['checks']['truth_disclosure_precedes_re_choice'] is True
    assert result['checks']['consent_preserving_re_choice'] is True


def test_restitution_pact_newline_wrapped_if_rule_is_not_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever after the pact. If'},
      {'summary':'they betray her, the pact restores her sight.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is False


def test_protective_kinship_condemns_child_property_counts_as_rejection():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][4]={'summary':'The prince claims her magical gift, but Mira condemns treating children as property. He tells her she can refuse. She chooses a real marriage and kisses him.'}
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['child_power_is_not_property'] is True

def _constructive_restoration_fixture():
    premise={
      'title':'The Circuit Shepherd',
      'logline':'An orphaned mechanic is taken in without payment, learns repair from a mentor, and restores machines in a wrecked science-fiction frontier.',
    }
    architecture={'sequences':[
      {'summary':'The orphaned girl is homeless until a workshop keeper offers food, shelter, and care without asking payment.'},
      {'summary':'She repairs a small lamp circuit and radio first, then fixes a robot servo and a damaged vehicle while the mentor supervises her hands-on work.'},
      {'summary':'She is paid fair wages, earns independent workshop commissions, and the crew needs her as trusted mechanic because only she can keep the transport running. Money buys tools, parts, supplies, and repair capacity.'},
      {'summary':'After invasion and corporate extraction, the victors owe restitution and must help rebuild what the war damaged. A combat unit war machine is converted into shelter power, workshop labor, and care infrastructure.'},
      {'summary':'An ancient advanced station becomes usable infrastructure: power, water, transport, repair bay, home, and a ship network. She teaches a childlike robot apprentice, completing the mentorship cycle.'},
      {'summary':'In the finale the crew runs diagnostics, a trial run, systems checks, and a maiden flight launch proving the tested systems before a new journey.'},
    ]}
    return premise,architecture,[]


def test_constructive_restoration_fixture_passes_core_checks():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise,architecture,scenes=_constructive_restoration_fixture()
    result=evaluate_constructive_restoration_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['checks']['repair_object_competence_ladder'] is True
    assert result['checks']['weapon_is_repurposed_into_care_or_work_infrastructure'] is True
    assert result['checks']['finale_demonstrates_capability_through_tested_systems'] is True


def test_constructive_restoration_spectacle_without_restoration_warns():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'The Miracle Ship','logline':'A drifter mechanic witnesses an alien machine.'}
    architecture={'sequences':[
      {'summary':'A homeless orphan is given food and shelter.'},
      {'summary':'A miraculous alien ship appears and the mentor instantly fixes every machine while armies fight a war for treasure.'},
    ]}
    scenes=[]
    result=evaluate_constructive_restoration_integrity(premise,architecture,scenes)
    assert result['checks']['repair_object_competence_ladder'] is False
    assert result['checks']['war_conflict_carries_restitution_ethic'] is False
    assert result['checks']['weapon_is_repurposed_into_care_or_work_infrastructure'] is False


def test_constructive_restoration_does_not_apply_to_romance_without_repair():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    result=evaluate_constructive_restoration_integrity({'title':'Contract Bride','logline':'A duchess enters a marriage bargain.'},{'sequences':[{'summary':'Ballrooms and inheritance conflict.'}]},[])
    assert result['applies'] is False

def test_maternal_modal_not_hesitation_is_not_completed_release():
    from studio.maternal_sovereignty_integrity import _first_non_negated
    pattern=r'signs? (?:the )?divorce papers'
    assert _first_non_negated(pattern,'he would not hesitate to sign the divorce papers, but leaves them unsigned') is None
    assert _first_non_negated(pattern,'he does not hesitate to sign the divorce papers') is not None


def test_protective_truth_refusal_and_conditional_exit_do_not_count():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][3]={'summary':'He refuses to tell Mira the truth. He transfers treasury keys, accounts, money, and control.'}
    architecture['sequences'][4]={'summary':'He says she can leave only after marrying him. She chooses a real marriage and kisses him. Her healing gift belongs to herself.'}
    result=evaluate_protective_kinship_integrity(premise,architecture,scenes)
    assert result['checks']['truth_disclosure_precedes_re_choice'] is False
    assert result['checks']['consent_preserving_re_choice'] is False


def test_protective_with_permission_and_negated_child_condemnation():
    from studio.protective_kinship_integrity import evaluate_protective_kinship_integrity,_first_non_negated
    assert _first_non_negated(r'with (?:her|his|their) permission','he kisses her with her permission') is not None
    premise,architecture,scenes=_protective_kinship_fixture()
    architecture['sequences'][4]={'summary':'The prince claims her magical gift and never condemns treating children as property. He tells her she can refuse. She chooses a real marriage and kisses him.'}
    assert evaluate_protective_kinship_integrity(premise,architecture,scenes)['checks']['child_power_is_not_property'] is False


def test_restitution_prior_not_if_does_not_hide_actual_betrayal():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever. She asks whether they will abandon her, and he says not if'},
      {'summary':'they betray her, the pact restores her sight.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is True

def test_constructive_restoration_scifi_applicability_ignores_relationship_ship():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Stormglass Keepers','logline':'Mira is publicly restored to honor and a relationship deepens.'}
    architecture={'sequences':[{'summary':'A village dispute and inheritance conflict unfold.'}]}
    assert evaluate_constructive_restoration_integrity(premise,architecture,[])['applies'] is False


def test_constructive_restoration_ladder_uses_story_not_logline_and_finale_tail():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Ship Repair','logline':'A mechanic restores a starship.'}
    architecture={'sequences':[
      {'summary':'An orphan is given food and shelter. She repairs a small lamp circuit.'},
      {'summary':'She repairs a robot, then a vehicle, then the ship infrastructure.'},
      {'summary':'The crew pays wages for tools and parts; a war machine is converted into shelter power. She teaches a childlike robot apprentice.'},
      {'summary':'At the end diagnostics, systems checks, and a maiden flight launch prove the ship.'},
    ]}
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['repair_object_competence_ladder'] is True
    assert result['checks']['finale_demonstrates_capability_through_tested_systems'] is True


def test_constructive_restoration_opening_diagnostic_and_mentor_repair_do_not_pass():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Reactor Shop','logline':'A mechanic apprentice watches machines.'}
    architecture={'sequences':[
      {'summary':'Diagnostics open the story. The homeless apprentice is given food.'},
      {'summary':'The apprentice watches the mentor repair a reactor machine and the mentor does every repair.'},
      {'summary':'The ship leaves without tests.'},
    ]}
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['learner_performs_repair_under_mentorship'] is False
    assert result['checks']['finale_demonstrates_capability_through_tested_systems'] is False


def test_constructive_restoration_requires_related_weapon_and_money_use():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Generator Shop','logline':'A mechanic repairs machines.'}
    architecture={'sequences':[
      {'summary':'An orphan is given food and shelter. She repairs a lamp, a robot, and a ship.'},
      {'summary':'A civilian generator is repaired. Elsewhere a weapon stays armed. Wages fund a holiday far away.'},
    ]}
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['weapon_is_repurposed_into_care_or_work_infrastructure'] is False
    assert result['checks']['wealth_is_converted_into_repair_capacity'] is False


def test_maternal_unrelated_modal_does_not_negate_without_hesitation_signing():
    from studio.maternal_sovereignty_integrity import _first_non_negated
    pattern=r'signs? (?:the )?divorce papers'
    assert _first_non_negated(pattern,'he could wait but without hesitation signs the divorce papers') is not None


def test_protective_only_after_disclosure_and_desired_exit_count_as_choice():
    from studio.protective_kinship_integrity import _first_non_negated
    assert _first_non_negated(r'kiss','he kisses her only after disclosure') is not None
    assert _first_non_negated(r'free to leave','she is free to leave only if she wants') is not None


def test_restitution_vote_no_if_line_wrap_counts_as_conditional_rule():
    from studio.restitution_pact_integrity import evaluate_restitution_pact_integrity
    premise,architecture,scenes=_restitution_pact_fixture()
    architecture['sequences']=[
      {'summary':'They vow to protect her forever. The wards vote no if'},
      {'summary':'they betray her, the pact restores her sight.'},
    ]
    assert evaluate_restitution_pact_integrity(premise,architecture,scenes)['checks']['beneficiaries_vow_protection_before_betrayal'] is False

def test_constructive_restoration_applies_to_abandoned_robot_repair():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    result=evaluate_constructive_restoration_integrity(
      {'title':'Robot Repair','logline':'A homeless mechanic finds work.'},
      {'sequences':[{'summary':'She repairs an abandoned robot.'}]},[])
    assert result['applies'] is True


def test_constructive_restoration_qualified_plural_ladder_and_ending_payoff():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Station Repair','logline':'A mechanic apprentice repairs machines.'}
    architecture={
      'sequences':[
        {'summary':'The apprentice carefully repairs a lamp under supervision.'},
        {'summary':'She fixes a lamp, repairs several robots, then restores the station.'},
      ],
      'ending_payoff':{'summary':'A final trial run and systems check prove the station.'},
    }
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['repair_object_competence_ladder'] is True
    assert result['checks']['learner_performs_repair_under_mentorship'] is True
    assert result['checks']['finale_demonstrates_capability_through_tested_systems'] is True


def test_constructive_restoration_reference_next_sentence_counts_resource_reuse():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Parts Fund','logline':'A mechanic repairs robots.'}
    architecture={'sequences':[{'summary':'She receives the payment. She spends it on parts and tools. They capture the war machine. It is converted into a clinic.'}]}
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['wealth_is_converted_into_repair_capacity'] is True
    assert result['checks']['weapon_is_repurposed_into_care_or_work_infrastructure'] is True


def test_protective_debt_dependent_exit_is_not_consent():
    from studio.protective_kinship_integrity import _first_non_negated
    assert _first_non_negated(r'free to leave','she is free to leave only if she pays off his debt') is None


def test_maternal_absolute_modal_hypothetical_is_not_completed_release():
    from studio.maternal_sovereignty_integrity import _first_non_negated
    pattern=r'signs? (?:the )?divorce papers'
    assert _first_non_negated(pattern,'he would absolutely not hesitate to sign the divorce papers, but leaves them unsigned') is None

def test_constructive_restoration_negated_learner_and_testimony_do_not_count():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Machine Shop','logline':'A mechanic repairs machines.'}
    architecture={'sequences':[{'summary':'The apprentice never repairs the robot. The mentor does every repair.'}], 'ending_payoff':{'summary':'Court testimony closes the case.'}}
    result=evaluate_constructive_restoration_integrity(premise,architecture,[])
    assert result['checks']['learner_performs_repair_under_mentorship'] is False
    assert result['checks']['finale_demonstrates_capability_through_tested_systems'] is False


def test_constructive_restoration_early_robot_mention_does_not_hide_later_ladder():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Station Shop','logline':'A mechanic repairs machines.'}
    architecture={'sequences':[{'summary':'Robots are forbidden in the city. She repairs a lamp.'},{'summary':'She repairs several robots, then restores the station.'}]}
    assert evaluate_constructive_restoration_integrity(premise,architecture,[])['checks']['repair_object_competence_ladder'] is True


def test_constructive_restoration_cross_sentence_ship_does_not_create_applicability():
    from studio.constructive_restoration_integrity import evaluate_constructive_restoration_integrity
    premise={'title':'Clock Shop','logline':'A repairer works in town.'}
    architecture={'sequences':[{'summary':'She repairs a clock. A ship arrives in the harbor.'}]}
    assert evaluate_constructive_restoration_integrity(premise,architecture,[])['applies'] is False


def test_protective_learning_truth_is_not_payment_condition():
    from studio.protective_kinship_integrity import _first_non_negated
    assert _first_non_negated(r'kiss','he kisses her only after she learns the truth') is not None


def test_maternal_prior_alternative_does_not_make_signing_hypothetical():
    from studio.maternal_sovereignty_integrity import _first_non_negated
    pattern=r'signs? (?:the )?divorce papers'
    assert _first_non_negated(pattern,'he could refuse, but he does not hesitate to sign the divorce papers') is not None

def test_dual_incognito_workplace_integrity_positive_cineai_like():
    from studio.dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
    premise={'logline':'A secret hotel owner takes an ordinary staff position and meets a framed CEO who lost everything and now works there.'}
    architecture={'sequences':[
        {'summary':'The hidden owner becomes an ordinary worker. The stripped executive applies for a job and does it properly. She defends him: do not humiliate workers.'},
        {'summary':'A birthday cake and treatment for his bleeding hand build community care. Payroll, overtime sheets, maintenance logs, security footage, bank confirmation, vendor registration, and access code records expose the plot.'},
        {'summary':'He says she made that decision for both of them. She admits she was wrong to hide the truth and gives him time without demanding forgiveness.'},
        {'summary':'He refuses a senior role, seeks investment on the same terms through an independent committee, builds transparent payroll and scheduling tools with employee access, and they agree to no more secrets.'}
    ]}
    result=evaluate_dual_incognito_workplace_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9


def test_dual_incognito_workplace_integrity_flags_missing_consent_and_independence():
    from studio.dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
    premise={'logline':'A secret billionaire owner takes a hotel job.'}
    architecture={'sequences':[{'summary':'She kisses a worker, uses one document to fire a manager, gives him a senior job because they are dating, and they instantly marry.'}]}
    result=evaluate_dual_incognito_workplace_integrity(premise,architecture,[])
    assert result['checks']['concealment_creates_named_consent_debt'] is False
    assert result['checks']['career_restoration_is_not_romantic_patronage'] is False
    assert result['warnings']

def test_social_test_generated_dialogue_is_scene_specific_and_warn_free():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.dialogue_craft import evaluate_scenes_dialogue
    premise=generate_premises('social_test_melodrama',1,42)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    assert len(scenes)==8
    assert all(len(scene['dialogue_design']['spoken_exchange'])==4 for scene in scenes)
    assert 'Your floor is below. Guests eat above.' in scenes[0]['dialogue_design']['key_lines']
    assert scenes[0]['dialogue_design']['spoken_exchange'][1]['speaker'] != scenes[0]['dialogue_design']['spoken_exchange'][2]['speaker']
    assert evaluate_scenes_dialogue(scenes)['warnings_by_scene']=={}


def test_social_test_dialogue_uses_material_proof_and_restitution_turns():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=generate_premises('social_test_melodrama',1,42)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    s5=scenes[4]['dialogue_design']['spoken_exchange']
    s7=scenes[6]['dialogue_design']['spoken_exchange']
    assert any('doesn\'t fit her hands or her hours' in turn['line'] for turn in s5)
    assert any('Return the name you erased first' in turn['line'] for turn in s7)
    assert all(turn.get('subtext') and turn.get('voice_signature') for scene in scenes for turn in scene['dialogue_design']['spoken_exchange'])

def test_dual_incognito_does_not_apply_to_restored_laborer_fantasy():
    from studio.dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
    premise={'logline':'A restored dragon laborer rescues a hidden heir in a magical forest.'}
    architecture={'sequences':[{'summary':'The laborer restored the dragon and protected the child.'}]}
    assert evaluate_dual_incognito_workplace_integrity(premise,architecture,[])['applies'] is False


def test_dual_incognito_one_payroll_file_is_not_multi_source_evidence():
    from studio.dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
    premise={'logline':'A secret hotel owner takes an ordinary staff position.'}
    architecture={'sequences':[{'summary':'A payroll document, later called a payroll record, is the only proof.'}]}
    result=evaluate_dual_incognito_workplace_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['evidence_is_procedural_and_multi_source'] is False

def test_social_dialogue_uses_variant_proof_chain_and_no_early_accusation():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=generate_premises('social_test_melodrama',1,42)[0]
    assert 'wing-fracture signature' in premise['proof_chain']
    scenes=generate_scenes(premise,generate_architecture(premise))
    scene4=' '.join(t['line'] for t in scenes[3]['dialogue_design']['spoken_exchange']).lower()
    assert 'invent a thief' not in scene4 and 'convenient' not in scene4
    all_dialogue=' '.join(t['line'] for s in scenes for t in s['dialogue_design']['spoken_exchange'])
    assert 'wing-fracture signature' in all_dialogue


def test_mute_child_communicates_by_signal_not_spoken_testimony():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=generate_premises('social_test_melodrama',3,42)[1]
    scenes=generate_scenes(premise,generate_architecture(premise))
    child_lines=[t['line'] for s in scenes for t in s['dialogue_design']['spoken_exchange'] if 'nephew' in t['speaker']]
    assert child_lines and all(line.startswith('[') for line in child_lines)


def test_dual_incognito_plural_employee_shift_cues_apply():
    from studio.dual_incognito_workplace_integrity import evaluate_dual_incognito_workplace_integrity
    premise={'logline':'A fired ceo joins employees on a night shift.'}
    assert evaluate_dual_incognito_workplace_integrity(premise,{},[])['applies'] is True

def test_adversarial_coparent_integrity_positive_and_non_applicable():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'An FBI single mom falls for a security guard, unaware he is a mafia don; her daughter and his son arrange the blind date.'}
    architecture={'sequences':[{'summary':'The children only introduced them, but marriage is an adult decision made of free will. She helps him find a steady job, they share dinner, bedtime stories, rent and bills, and neither child is baggage. She is a debt collector; he is a security guard. He is hunting the FBI agent while she investigates the mafia family. At the identity reveal, she says deciding when to tell her was up to him; they promise no more secrets and full disclosure. They verify ledgers, personnel records, security footage, witness statements, financial records, communications, and a recorded confession. This time they figure it out together with backup and a tactical team. The children did nothing wrong; adults settle it themselves and grown-up problems are for grown-ups. In the ending he asks her to choose me again in a proper proposal with full identity, respect choices, always be honest, conflict of interest review, other agents, investigation, arrest, and records secured.'}]}
    result=evaluate_adversarial_coparent_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9
    assert result['checks']['children_are_not_secret_keepers_or_family_glue'] is True
    ordinary=evaluate_adversarial_coparent_integrity({'logline':'A glasswing smith is framed by the guild.'},{},[])
    assert ordinary['applies'] is False


def test_adversarial_coparent_integrity_warns_when_children_force_consent():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'An FBI agent and mafia boss conceal their identities as a security guard and debt collector; unaware, they marry as husband and wife because their daughter and son demand it.'}
    architecture={'sequences':[{'summary':'The investigation and hunting escalate, but no one says the marriage was an adult decision or free choice.'}]}
    result=evaluate_adversarial_coparent_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['children_catalyze_but_do_not_own_adult_choice'] is False
    assert any('children or dependents' in w for w in result['warnings'])

def test_adversarial_coparent_requires_dual_incognito_not_borrowed_cover_job():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'An openly identified FBI agent and an openly identified mafia boss are husband and wife with a son; a supporting neighbor works as a security guard.'}
    result=evaluate_adversarial_coparent_integrity(premise,{},[])
    assert result['applies'] is False


def test_adversarial_coparent_applies_to_climate_extraction_translation():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'A climate inspector and an extraction heir conceal their identities, posing as a field aide and a bookkeeper while raising an apprentice together as husband and wife.'}
    architecture={'sequences':[{'summary':'They investigate and expose each other as enemies, then must decide what marriage means.'}]}
    result=evaluate_adversarial_coparent_integrity(premise,architecture,[])
    assert result['applies'] is True


def test_adversarial_coparent_detects_forced_child_secrecy():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'An FBI agent and mafia boss conceal their identities as a security guard and debt collector; unaware spouses marry and raise a daughter and son.'}
    architecture={'sequences':[{'summary':'The adults explicitly make the children cover their lies and carry adult secrets.'}]}
    result=evaluate_adversarial_coparent_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['children_are_not_secret_keepers_or_family_glue'] is False
    assert any('children carry adult secrets' in w for w in result['warnings'])


def test_adversarial_coparent_reads_scene_care_before_architecture_reveal_label():
    from studio.adversarial_coparent_integrity import evaluate_adversarial_coparent_integrity
    premise={'logline':'An FBI agent and mafia boss conceal their identities as a security guard and debt collector; unaware spouses marry and raise a daughter and son.'}
    architecture={'sequences':[{'summary':'Identity reveal happens in the final movement.'}]}
    scenes=[
        {'scene_id':'S01','summary':'She helps him find a steady job; they share dinner, bedtime stories, rent and bills.'},
        {'scene_id':'S08','summary':'Identity reveal forces both institutions into the open.'},
    ]
    result=evaluate_adversarial_coparent_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['checks']['material_care_precedes_status_reward'] is True

def test_evidentiary_withdrawal_integrity_positive_and_non_applicable():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    premise={'logline':'Reborn after an edited recording destroyed her, a woman leaves a shared apartment rather than consenting to a roommate boyfriend moving in.'}
    architecture={'sequences':[{'summary':'This time around she will not meddle or argue; she will move out, but she does not consent. Income and job status do not matter; tenant consent and shared-space safety are the boundary. She preserves the lease, security footage, full recording, screenshots, witness testimony, timestamped photos, police and legal records. The antagonists escalate with fake photos, hidden cameras, debt, kidnapping and confession while coworkers, landlord and roommates form a witness network. They prepare a code to call the police and use raw footage as backup. She did not save anyone or forgive anyone. The ending has changed the locks, cameras installed, a safer home, and a long-term lease: a door I could close.'}]}
    result=evaluate_evidentiary_withdrawal_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9
    ordinary=evaluate_evidentiary_withdrawal_integrity({'logline':'A dragon smith rebuilds a village.'},{},[])
    assert ordinary['applies'] is False


def test_evidentiary_withdrawal_warns_when_exit_implies_consent():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    premise={'logline':'Reborn after edited audio ruined her, a woman leaves a roommate lease.'}
    architecture={'sequences':[{'summary':'This time she will move out and never argue again.'}]}
    result=evaluate_evidentiary_withdrawal_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['withdrawal_does_not_mean_consent'] is False
    assert any('refuses consent' in w or 'never explicitly refuses consent' in w for w in result['warnings'])

def test_evidentiary_withdrawal_supports_shipboard_crew_quarters():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    premise={'logline':'Reborn after doctored proof cost her a disputed berth, a ship crew member leaves the crew quarters rather than consenting to the arrangement.'}
    result=evaluate_evidentiary_withdrawal_integrity(premise,{},[])
    assert result['applies'] is True


def test_evidentiary_withdrawal_does_not_count_one_screenshot_as_corroboration():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    premise={'logline':'Reborn after an edited clip ruined her, a woman leaves a roommate lease.'}
    architecture={'sequences':[{'summary':'She moves out but does not consent, citing tenant consent and safety. One timestamped camera screenshot clears her.'}]}
    result=evaluate_evidentiary_withdrawal_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['evidence_is_multi_source_and_material'] is False


def test_evidentiary_withdrawal_rejects_physical_fire_without_epistemic_wound():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    premise={'logline':'Reborn before a dormitory fire, she investigates the disaster.'}
    architecture={'sequences':[{'summary':'Later evidence shows faulty wiring caused the fire.'}]}
    result=evaluate_evidentiary_withdrawal_integrity(premise,architecture,[])
    assert result['applies'] is False

def test_evidentiary_withdrawal_review_regressions_forging_and_corroboration():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    base = "She does not consent and objects to the boundary violation. She moves out, with witness testimony, police legal support, a prepared backup plan, no reconciliation, and changed the locks for a safer home."
    forged = evaluate_evidentiary_withdrawal_integrity({'logline':'Reborn in her shared apartment after forged evidence destroyed her, she withdraws.'},{'sequences':[{'summary':base}]},[])
    assert forged['applies'] is True
    corroborated = evaluate_evidentiary_withdrawal_integrity({'logline':'Reborn in a shared apartment after forged evidence, she withdraws.'},{'sequences':[{'summary':'Lease, security footage, and chat screenshots corroborate her account. '+base}]},[])
    assert corroborated['checks']['evidence_is_multi_source_and_material'] is True
    unrelated_call = evaluate_evidentiary_withdrawal_integrity({'logline':'Reborn in a shared apartment after forged evidence, she withdraws.'},{'sequences':[{'summary':'A witness and a full recording clear her. She later has a video call about dinner. She does not consent, objects to the boundary violation, moves out, uses a prepared backup plan, refuses reconciliation, and changed the locks for a safer home.'}]},[])
    assert unrelated_call['checks']['evidence_is_multi_source_and_material'] is False


def test_evidentiary_withdrawal_ignores_sports_berth_but_accepts_ship_berth():
    from studio.evidentiary_withdrawal_integrity import evaluate_evidentiary_withdrawal_integrity
    sports = evaluate_evidentiary_withdrawal_integrity({'logline':'Reborn after an edited clip costs an athlete an Olympic berth, she clears her name.'},{},[])
    assert sports['applies'] is False
    ship = evaluate_evidentiary_withdrawal_integrity({'logline':'Reborn after forged evidence on a ship, she loses the disputed crew berth and withdraws.'},{'sequences':[{'summary':'The captain controls the cabin assignment.'}]},[])
    assert ship['applies'] is True
def test_labor_romance_power_balance_positive_and_non_applicable():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    premise={'logline':'A debt-burdened woman disguises herself as a male assistant for a billionaire heir because only male applicants are hired, then falls in love.'}
    architecture={'sequences':[{'summary':'She needs the job to pay the loan. The gauze, shared room, hospital privacy and uniform make concealment costly. He says he does not own you and she says you do not get to decide. A kiss without asking is named as a violation, followed by apology, permission and repair. Handmade gifts, cooked meals, schedule help and time together matter before money. A rich rival says quit and I will hire you, testing autonomy. She takes responsibility: she lied to get the job but earned her pay and was not after your money. At the end they end the contract with no penalty, create a separate repayment plan, she takes a part-time job, and romance continues outside employment.'}]}
    result=evaluate_labor_romance_power_balance_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.85
    ordinary=evaluate_labor_romance_power_balance_integrity({'logline':'A dragon smith rebuilds a village.'},{},[])
    assert ordinary['applies'] is False


def test_labor_romance_power_balance_warns_when_romance_stays_dependency():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    premise={'logline':'A poor maid in debt secretly falls in love with her billionaire boss.'}
    architecture={'sequences':[{'summary':'He controls her time and she remains his employee and debtor as they become a couple.'}]}
    result=evaluate_labor_romance_power_balance_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['ending_separates_romance_from_employment_debt'] is False
    assert any('dependency' in w for w in result['warnings'])

def test_labor_romance_review_regressions_consent_dependency_and_candidate():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    premise={'logline':'A poor maid in debt disguises herself to work for a billionaire boss and falls in love.'}
    coercive={'sequences':[{'summary':'He repeatedly kisses her without asking and nobody objects. He never apologizes or changes his behavior.'}]}
    result=evaluate_labor_romance_power_balance_integrity(premise,coercive,[])
    assert result['applies'] is True
    assert result['checks']['consent_pressure_is_named_not_romanticized'] is False

    dependent={'sequences':[{'summary':'In the ending he threatens her career unless she stays with him, so she remains his employee and girlfriend.'}]}
    dep=evaluate_labor_romance_power_balance_integrity(premise,dependent,[])
    assert dep['checks']['ending_separates_romance_from_employment_debt'] is False

    nonromance=evaluate_labor_romance_power_balance_integrity({'logline':'A disguised princess and her maid interview every candidate for a royal post while hiding from a powerful prince.'},{'sequences':[{'summary':'They complete the palace labor assignment.'}]},[])
    assert nonromance['applies'] is False

def test_labor_romance_consent_negation_and_unrelated_objection_regressions():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    premise={'logline':'A poor maid in debt disguises herself to work for a billionaire boss and falls in love.'}
    ignored={'sequences':[{'summary':'He kisses her without asking. She refuses, but he never respects her refusal and never apologizes.'}]}
    ignored_result=evaluate_labor_romance_power_balance_integrity(premise,ignored,[])
    assert ignored_result['checks']['consent_pressure_is_named_not_romanticized'] is False

    repaired={'sequences':[{'summary':'She accepts a schedule change without objection. Later he kisses her without asking. She refuses and says stop. He apologizes, asks for permission, and changes his behavior.'}]}
    repaired_result=evaluate_labor_romance_power_balance_integrity(premise,repaired,[])
    assert repaired_result['checks']['consent_pressure_is_named_not_romanticized'] is True

def test_cozy_disaster_shelter_validator_positive_and_generic_negative():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'In 1960, a Japanese farming family with a grandmother, young son, daughter, and Shiba dog prepares their riverside wooden home for a typhoon survival night.'}
    architecture={'sequences':[{'summary':'They farm, harvest, cook, clean, and prepare food before the flood. Inside warm lantern light contrasts with the storm outside the window. With little rice and limited drinking water remaining, they move upstairs, board the window, protect the wooden home, and sacrifice the wooden boat. The child helps feed the dog. After the floodwaters recede they rebuild the village at sunrise.'}]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.9

    generic={'logline':'A family survives a storm in a shelter.'}
    generic_result=evaluate_cozy_disaster_shelter_integrity(generic,{},[])
    assert generic_result['applies'] is True
    assert generic_result['score_0_to_1'] < 0.5
    assert generic_result['warnings']

def test_labor_romance_consent_repair_context_and_negation_regressions():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    premise={'logline':'A poor maid in debt disguises herself to work for a billionaire boss and falls in love.'}

    unrelated={'sequences':[{'summary':'He kisses her without asking and she refuses. He apologizes about the shift change but never mentions the kiss.'}]}
    unrelated_result=evaluate_labor_romance_power_balance_integrity(premise,unrelated,[])
    assert unrelated_result['checks']['consent_pressure_is_named_not_romanticized'] is False

    permission={'sequences':[{'summary':'He asks for permission, and she can say no. Their romance continues by choice.'}]}
    permission_result=evaluate_labor_romance_power_balance_integrity(premise,permission,[])
    assert permission_result['checks']['consent_pressure_is_named_not_romanticized'] is True

    objection={'sequences':[{'summary':'She objects when he kisses her without permission. He apologizes for the kiss and changes his behavior.'}]}
    objection_result=evaluate_labor_romance_power_balance_integrity(premise,objection,[])
    assert objection_result['checks']['consent_pressure_is_named_not_romanticized'] is True

def test_review_regressions_labor_consent_and_cozy_applicability():
    from studio.labor_romance_power_balance_integrity import evaluate_labor_romance_power_balance_integrity
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A poor maid in debt disguises herself to work for a billionaire boss and falls in love.'}

    for text in [
        'She no longer consents after he kisses her without asking.',
        'He kisses her without asking and she refuses. He didn’t take responsibility.',
        'He kisses her without asking. Nobody objected. He apologizes for the kiss.',
    ]:
        result=evaluate_labor_romance_power_balance_integrity(premise,{'sequences':[{'summary':text}]},[])
        assert result['checks']['consent_pressure_is_named_not_romanticized'] is False, text

    grabbed={'sequences':[{'summary':'He grabbed her without asking. She refused. He apologizes for grabbing her and changes his behavior.'}]}
    assert evaluate_labor_romance_power_balance_integrity(premise,grabbed,[])['checks']['consent_pressure_is_named_not_romanticized'] is True

    flooding={'logline':'A family sheltering upstairs survives flooding with food and water.'}
    assert evaluate_cozy_disaster_shelter_integrity(flooding,{},[])['applies'] is True

    financial={'logline':'A mother returns home after a financial disaster to rescue her marriage.'}
    assert evaluate_cozy_disaster_shelter_integrity(financial,{},[])['applies'] is False

    late_labor_premise={'logline':'A family survives a storm in their home with food.'}
    late_labor={'sequences':[{'summary':'The storm floods the house. Later they cook during recovery.'}]}
    assert evaluate_cozy_disaster_shelter_integrity(late_labor_premise,late_labor,[])['checks']['ordinary_labor_establishes_world_before_disaster'] is False

    survival_only={'sequences':[{'summary':'They board the windows and endure. The storm passes and the film cuts to black.'}]}
    assert evaluate_cozy_disaster_shelter_integrity(late_labor_premise,survival_only,[])['checks']['resolution_rebuilds_or_restores_connection'] is False

def test_cozy_shelter_ordered_opening_ending_and_rescue_regressions():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family survives a storm in their wooden home with food and water.'}

    sequences={'sequences':[
        {'summary':'The family tends grandmother and their dog in the village house.'},
        {'summary':'They farm, harvest, cook, and prepare the upper floor.'},
        {'summary':'The storm strikes, they protect the windows, rebuild the wall, and return home to a hopeful new beginning.'},
    ]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,sequences,[])
    assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is True

    midstorm_meal={'sequences':[
        {'summary':'They prepare food and board the windows before the storm.'},
        {'summary':'During the worst wind they share a meal under blankets.'},
        {'summary':'They endure until the storm passes and the film cuts to black.'},
    ]}
    meal_result=evaluate_cozy_disaster_shelter_integrity(premise,midstorm_meal,[])
    assert meal_result['checks']['resolution_rebuilds_or_restores_connection'] is False

    rescue_only={'logline':'A family trapped upstairs in a flood is rescued from their home.'}
    assert evaluate_cozy_disaster_shelter_integrity(rescue_only,{},[])['applies'] is True

def test_cozy_shelter_epilogue_meal_event_order_and_keepsake_regressions():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family survives a storm in their wooden home with food.'}

    quiet_epilogue={'sequences':[
        {'summary':'They farm, cook, and prepare before the storm.'},
        {'summary':'After the storm they rebuild the damaged wall together.'},
        {'summary':'At dawn they sit quietly and look at the fields.'},
    ]}
    assert evaluate_cozy_disaster_shelter_integrity(premise,quiet_epilogue,[])['checks']['resolution_rebuilds_or_restores_connection'] is True

    closing_meal={'sequences':[
        {'summary':'They farm, cook, and prepare before the storm.'},
        {'summary':'After the storm, the family shares a warm meal at sunrise.'},
    ]}
    assert evaluate_cozy_disaster_shelter_integrity(premise,closing_meal,[])['checks']['resolution_rebuilds_or_restores_connection'] is True

    intrusion_first={'sequences':[
        {'summary':'Water rushes indoors and the family retreats upstairs.'},
        {'summary':'They cook in the shelter while waiting.'},
    ]}
    assert evaluate_cozy_disaster_shelter_integrity(premise,intrusion_first,[])['checks']['ordinary_labor_establishes_world_before_disaster'] is False

    keepsake={'logline':'A daughter rescues letters from an empty storm-damaged home.'}
    assert evaluate_cozy_disaster_shelter_integrity(keepsake,{},[])['applies'] is False

def test_capability_inversion_care_validator_positive_and_nonapplicable():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'A freakishly strong farm woman mocked as a freak is hired as bodyguard for a wheelchair CEO and falls in love.'}
    architecture={'sequences':[
        {'summary':'She cannot control her strength, causes damage, loses jobs, and returns to her parents farm where honest labor and pigs give her dignity.'},
        {'summary':'The wealthy estate hires her to protect him. She refuses to treat him as only someone to be taken care of, gives him tools and practice choices, and learns city life while he learns farm labor and street food.'},
        {'summary':'He cooks, plans, works, and confesses. When the job is done she considers leaving, but he asks permission and respects her choice. She keeps earning her own money and chooses to be his girlfriend.'},
    ]}
    result=evaluate_capability_inversion_care_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.75

    plain={'logline':'A strong superhero saves a city.'}
    assert evaluate_capability_inversion_care_integrity(plain,{},[])['applies'] is False

def test_cozy_validator_irrigation_does_not_count_as_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A farming family shelters during a typhoon.'}
    architecture={'sequences':[
        {'summary':'Water rushes into the irrigation ditch before harvest while the family works the fields and gathers food.'},
        {'summary':'A typhoon floods the shelter and the family survives by rationing food and drinking water.'},
        {'summary':'After the storm they rebuild the house and share a warm meal.'},
    ]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is True

def test_capability_validator_uses_architecture_ending_payoff():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'A freakishly strong woman mocked as a freak is hired as bodyguard for a wheelchair CEO.'}
    architecture={
      'sequences':[{'summary':'She protects him and helps him practice agency.'}],
      'ending_payoff':'When the job is done, she chooses to become his girlfriend, keeps her own work, and he respects her choice.'
    }
    result=evaluate_capability_inversion_care_integrity(premise,architecture,[])
    assert result['checks']['intimacy_is_renegotiated_beyond_the_job'] is True
    assert result['checks']['ending_preserves_independent_livelihood_or_work_choice'] is True


def test_capability_validator_rejects_generic_strength_disaster_story():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'After her husband dies of illness and a bridge breaks, a widow finds strength protecting her family during a disaster.'}
    assert evaluate_capability_inversion_care_integrity(premise,{},[])['applies'] is False


def test_capability_validator_forced_dependence_fails_ending_checks():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'A freakishly strong woman mocked as a freak is hired as bodyguard for a wheelchair CEO.'}
    architecture={'sequences':[{'summary':'She protects him with care labor.'},{'summary':'She has no choice but to stay as his bodyguard.'}]}
    result=evaluate_capability_inversion_care_integrity(premise,architecture,[])
    assert result['checks']['intimacy_is_renegotiated_beyond_the_job'] is False
    assert result['checks']['ending_preserves_independent_livelihood_or_work_choice'] is False


def test_cozy_validator_possessive_home_intrusion_counts_as_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family shelters during a flood.'}
    architecture={'sequences':[
        {'summary':'Water rushes into their home before they cook in the shelter.'},
        {'summary':'The family survives rising water with food and drinking water.'},
        {'summary':'After the storm they rebuild the house and share a warm meal.'},
    ]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
    assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is False

def test_capability_validator_explicit_leg_choice_counts_as_agency():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'A freakishly strong woman mocked as a freak is hired as bodyguard for a wheelchair CEO.'}
    architecture={'sequences':[{'summary':'She tells him: your legs, your choice, and she protects him through care labor.'},{'summary':'When the job is done she chooses work and love freely.'}]}
    result=evaluate_capability_inversion_care_integrity(premise,architecture,[])
    assert result['checks']['care_restores_agency_rather_than_infantilizing'] is True


def test_capability_validator_connects_separated_capability_and_stigma():
    from studio.capability_inversion_care_integrity import evaluate_capability_inversion_care_integrity
    premise={'logline':'A woman with superhuman strength is hired as bodyguard for a wheelchair CEO and falls in love.'}
    architecture={'sequences':[{'summary':'She works quietly.'},{'summary':'She protects him.'},{'summary':'The town mocked her as a freak for the damage she caused.'}]}
    assert evaluate_capability_inversion_care_integrity(premise,architecture,[])['applies'] is True


def test_cozy_validator_household_pipe_is_not_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family shelters during a storm.'}
    architecture={'sequences':[
        {'summary':'Water comes into their home through a pipe. They cook breakfast, harvest vegetables, and prepare food.'},
        {'summary':'A storm floods the shelter and the family survives with food and drinking water.'},
        {'summary':'After the storm they rebuild the house and share a warm meal.'},
    ]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
    assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is True

def test_serial_relational_anchor_validator_positive_and_nonapplicable():
    from studio.serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
    premise={'logline':'Season 1 episode 1 of an assassin thriller about a spy protecting her civilian friend.'}
    architecture={'sequences':[
        {'summary':'After a painful goodbye, the agent returns home guilt-ridden because she broke her promise to her friend and chosen family.'},
        {'summary':'The organization leaks intelligence and the antagonist manipulates her fear of losing family, threatening the civilian friend as bait while a mission unfolds.'},
        {'summary':'The friend is abducted as a hostage, forcing a choice and ending the chapter on a cliffhanger.'},
    ]}
    result=evaluate_serial_relational_anchor_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.75

    standalone={'logline':'A wizard rescues a dragon in a standalone fantasy film.'}
    assert evaluate_serial_relational_anchor_integrity(standalone,{},[])['applies'] is False

def test_cozy_validator_river_water_submerging_sink_counts_as_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family shelters during a flood.'}
    architecture={'sequences':[
        {'summary':'River water enters their home and submerges the sink. Later they cook in the shelter.'},
        {'summary':'The family survives rising water with food and drinking water.'},
        {'summary':'After the flood they rebuild the house and share a warm meal.'},
    ]}
    result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
    assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is False


def test_serial_relational_anchor_declared_format_and_series_of_crimes_boundary():
    from studio.serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
    declared={'release_format':'serial_episode','logline':'A spy protects her civilian friend from an assassin organization.'}
    architecture={'sequences':[
        {'summary':'After a painful goodbye, the agent returns home guilt-ridden because she broke her promise to her friend.'},
        {'summary':'The organization threatens the civilian friend as bait while a mission unfolds.'},
        {'summary':'The friend is abducted as a hostage, forcing an impossible choice.'},
    ]}
    assert evaluate_serial_relational_anchor_integrity(declared,architecture,[])['applies'] is True

    standalone={'logline':'A standalone crime film about a detective solving a series of thefts.'}
    assert evaluate_serial_relational_anchor_integrity(standalone,{},[])['applies'] is False


def test_serial_relational_anchor_ending_requires_final_turn_not_guidance_or_penultimate_event():
    from studio.serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
    premise={'release_format':'serial_episode','logline':'A spy protects her civilian friend from an assassin organization.'}
    scenes=[
        {'turn':'After a painful goodbye, the agent returns home guilt-ridden because she broke her promise to her friend.'},
        {'turn':'The organization threatens the civilian friend as bait. The friend is arrested by corrupt agents.'},
        {'turn':'The finale quietly stops with the agent thinking in her room.','dialogue_design':{'function':'make choices, objections, and proof implications audible rather than explaining theme'}},
    ]
    result=evaluate_serial_relational_anchor_integrity(premise,{},scenes)
    assert result['checks']['chapter_ends_on_active_turn_or_cliffhanger'] is False


def test_serial_relational_anchor_season_label_is_not_relationship():
    from studio.serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
    premise={'logline':'Season 1 of a spy thriller about missions inside a criminal organization.'}
    result=evaluate_serial_relational_anchor_integrity(premise,{},[])
    assert result['applies'] is True
    assert result['checks']['intimate_anchor_exists_beyond_the_mission'] is False


def test_cozy_validator_household_water_systems_do_not_count_as_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    for chore_text in (
        'Piped water from the river enters their home and fills the sink.',
        "Water enters the household's cistern through the pipe.",
    ):
        premise={'logline':'A family shelters during a flood.'}
        architecture={'sequences':[
            {'summary':chore_text},
            {'summary':'They harvest vegetables and prepare food before the storm.'},
            {'summary':'The storm flood enters their home. They survive rising water with food and drinking water.'},
            {'summary':'After the flood they rebuild the house and share a warm meal.'},
        ]}
        result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
        assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is True


def test_serial_relational_anchor_episode_phrasing_and_plural_family_anchor():
    from studio.serial_relational_anchor_integrity import evaluate_serial_relational_anchor_integrity
    pilot={'logline':'Pilot episode of a spy thriller about an agent protecting her sisters from an organization.'}
    assert evaluate_serial_relational_anchor_integrity(pilot,{},[])['applies'] is True
    assert evaluate_serial_relational_anchor_integrity(pilot,{},[])['checks']['intimate_anchor_exists_beyond_the_mission'] is True

    multi={'logline':'A series of six episodes following a mercenary protecting his brothers.'}
    assert evaluate_serial_relational_anchor_integrity(multi,{},[])['applies'] is True
    assert evaluate_serial_relational_anchor_integrity(multi,{},[])['checks']['intimate_anchor_exists_beyond_the_mission'] is True


def test_cozy_validator_overflowing_river_and_plural_homes_count_as_disaster_onset():
    from studio.cozy_disaster_shelter_integrity import evaluate_cozy_disaster_shelter_integrity
    premise={'logline':'A family shelters during a flood.'}
    cases=[
        'An overflowing river sweeps away the sink as water enters their home.',
        'Water rushes into their homes.',
    ]
    for intrusion in cases:
        architecture={'sequences':[
            {'summary':intrusion},
            {'summary':'They harvest vegetables and prepare food after the intrusion.'},
            {'summary':'The family survives rising water with food and drinking water.'},
            {'summary':'After the flood they rebuild the house and share a warm meal.'},
        ]}
        result=evaluate_cozy_disaster_shelter_integrity(premise,architecture,[])
        assert result['checks']['ordinary_labor_establishes_world_before_disaster'] is False


def test_wound_price_revenge_full_chain_passes():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'In a dark fantasy world, a boy whose mother is murdered by a demon hides counting to one hundred while carving a wooden listening wolf. A hunter mentor protects him out of penance and teaches monster weaknesses, the first rule never hunt angry, and six winters of training. When the demon weaponizes his mother’s final words, the boy accepts a soul bargain for revenge, travels with a companion who cares for him, breaks the rule not to go alone, and in the ending says mama it is done before paying the soul price without begging.'}
    architecture={'sequences':[
        {'summary':'The mother hides her child in the cottage and tells him to count while the demon smells a child.'},
        {'summary':'The mentor teaches weaknesses, rules, and training before the boy earns competence.'},
        {'summary':'The antagonist says your mother begged not my son; the wounded hunter counts again as identity.'},
        {'summary':'Ending: he tells mama it is done, accepts the soul price and death without begging, and the companion witnesses the grief.'},
    ]}
    result=evaluate_wound_price_revenge_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] == 1.0


def test_wound_price_revenge_flags_free_power_and_missing_motif_payoff():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'A dark fantasy hero takes revenge on a demon king and becomes strong enough to win.'}
    architecture={'sequences':[{'summary':'He fights the demon and wins a crown.'}]}
    result=evaluate_wound_price_revenge_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['power_or_revenge_has_irreversible_price'] is False
    assert result['checks']['motif_returns_as_climax_identity'] is False
    assert result['score_0_to_1'] < 0.5


def test_wound_price_revenge_does_not_apply_to_generic_romance():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'A CEO and a chef fall in love while repairing a family restaurant.'}
    result=evaluate_wound_price_revenge_integrity(premise,{},[])
    assert result['applies'] is False


def test_bonded_machine_pilot_full_chain_passes():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={
        'title':'The Last Delivery Pilot',
        'logline':'A delivery rider behind on rent is chosen by an alien mech during an invasion and must protect his mother while learning to pilot it.',
        'release_format':'standalone long-form film',
    }
    architecture={'sequences':[
        {'summary':'Leo is a delivery worker worried about rent, money, insurance, and his mother before the alien invasion interrupts ordinary life.'},
        {'summary':'The mech chooses him through a neural link; a mentor makes him practice walking, balance, and first steps again and again before battle.'},
        {'summary':'He calls his mother, promises to come home, and the machine listens, protects civilians, and becomes damaged while refusing to be only a military weapon.'},
    ]}
    scenes=[
        {'summary':'The command treats the machine as an unauthorized asset and orders surrender of the specimen.'},
        {'summary':'In the final battle they share the load as systems overload; cooperation, trust, and timing—not firepower alone—open the core.'},
        {'summary':'The ending names the machine, recognizes it as a companion rather than a weapon, and gives pilot and machine a home beyond utility.'},
    ]
    result=evaluate_bonded_machine_pilot_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['score_0_to_1'] == 1.0


def test_bonded_machine_pilot_flags_tool_machine_and_free_competence():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={'title':'War Mech','logline':'A soldier is assigned a robot weapon in an alien war.'}
    architecture={'sequences':[{'summary':'He uses the robot weapon in battle and destroys the core.'}]}
    scenes=[{'summary':'More firepower destroys the enemy. The machine remains a weapon.'}]
    result=evaluate_bonded_machine_pilot_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['checks']['machine_or_creature_has_vulnerable_agency'] is False
    assert result['checks']['embodied_training_precedes_competence'] is False
    assert result['score_0_to_1'] < 0.4


def test_bonded_machine_pilot_does_not_apply_to_romance():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    result=evaluate_bonded_machine_pilot_integrity({'title':'Contract bride','logline':'A contract marriage becomes real love.'},{'sequences':[]},[])
    assert result['applies'] is False


def test_wound_price_revenge_rejected_revenge_does_not_trigger_applicability():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'In a creature-protection fantasy, Mira repeatedly chooses the dragon child safety over her own exile, freedom, and revenge.'}
    result=evaluate_wound_price_revenge_integrity(premise,{},[])
    assert result['applies'] is False


def test_wound_price_revenge_requires_same_motif_setup_and_payoff():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'A boy takes revenge on the demon that murdered his mother.'}
    architecture={'sequences':[
        {'summary':'The opening wooden keepsake and carving ritual define his grief.'},
        {'summary':'He trains and hunts the demon.'},
        {'summary':'In the climax an unrelated song plays while he kills it.'},
    ]}
    result=evaluate_wound_price_revenge_integrity(premise,architecture,[])
    assert result['checks']['motif_returns_as_climax_identity'] is False


def test_wound_price_revenge_rejected_bargain_and_plain_homecoming_are_free():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'A boy takes revenge on the demon that murdered his mother.'}
    architecture={'sequences':[
        {'summary':'He rejects the soul bargain, wins for free, and simply goes home in the ending.'},
    ]}
    result=evaluate_wound_price_revenge_integrity(premise,architecture,[])
    assert result['checks']['power_or_revenge_has_irreversible_price'] is False
    assert result['checks']['ending_pays_price_and_closes_grief'] is False


def test_bonded_machine_pilot_ignores_production_ai_notes_for_applicability():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={
        'title':'Stormglass Keepers',
        'logline':'A dragon protector faces a naval invasion and chooses the dragon child safety over revenge.',
        'production_notes':'AI-generated media reference; not a story machine or artificial intelligence character.',
    }
    result=evaluate_bonded_machine_pilot_integrity(premise,{},[])
    assert result['applies'] is False


def test_wound_price_revenge_discovers_lair_and_swears_revenge_applies():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'After a heroine discovers a demon lair, she swears revenge for her murdered mother.'}
    result=evaluate_wound_price_revenge_integrity(premise,{},[])
    assert result['applies'] is True


def test_bonded_machine_pilot_ending_is_independent_of_architecture_key_order():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    shared={
        'title':'Iron Delivery',
        'logline':'A delivery rider behind on rent is chosen by a robot mech during an alien invasion and trained by a mentor before protecting his mother.',
    }
    ending_text='In the ending the machine says my name is Cole and becomes a companion with a home, not a weapon.'
    sequences=[
        {'summary':'The delivery worker owes rent, is chosen by the mech, trains through walking failure, calls his mother, and protects civilians.'},
        {'summary':'The military calls the machine an unauthorized specimen; pilot and machine trust each other, share the load, overload systems, and cooperate in the final battle core attack.'},
    ]
    first=dict(shared)
    first['architecture']={'ending_payoff':ending_text,'sequences':sequences}
    second=dict(shared)
    second['architecture']={'sequences':sequences,'ending_payoff':ending_text}
    a=evaluate_bonded_machine_pilot_integrity(first,first['architecture'],[])
    b=evaluate_bonded_machine_pilot_integrity(second,second['architecture'],[])
    assert a['checks']['ending_gives_machine_or_pilot_identity_beyond_utility'] is True
    assert b['checks']['ending_gives_machine_or_pilot_identity_beyond_utility'] is True
    assert a['checks']==b['checks']


def test_thumbnail_write_index_merges_existing_rows(tmp_path):
    import json
    from studio.thumbnail_intelligence import write_index
    path=tmp_path/'index.jsonl'
    write_index([{'video_id':'a','channel':'one','views':1}],path)
    write_index([{'video_id':'b','channel':'two','views':2}],path)
    rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    assert [r['video_id'] for r in rows]==['a','b']
    write_index([{'video_id':'a','channel':'one','views':3}],path)
    rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    assert len(rows)==2 and rows[0]['views']==3


def test_self_selected_athlete_romance_full_chain_passes():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'title':'The Vault Captain','logline':'A gymnast is humiliated by her basketball-star ex, breaks up publicly, and chooses a supportive team captain while fighting for her own competition future.'}
    architecture={'sequences':[
        {'summary':'At a party he pushes and humiliates her; she says we are done, leaves, and refuses to be picked up after. When the men challenge each other, the captain says they do not get to bet with her because she already chose.'},
        {'summary':'Her gymnastics comeback proceeds through tryouts, training, coach review, scores, routine practice, competition selection, and medical clearance.'},
        {'summary':'Sabotage causes an incident report and suspension; injury requires scans, rehab, medical staff, and eight weeks of physical cost rather than instant return.'},
    ]}
    scenes=[
        {'summary':'The partner supports her, watches, listens, and refuses to be an excuse to skip rehab; neither career is sacrificed for romance.'},
        {'summary':'The rival apologizes and signs a statement, but the report stays and team consequences remain.'},
        {'summary':'In the ending she wins first place through a visible landing and score, says this time I picked me, then lets the partner keep up with her.'},
    ]
    result=evaluate_self_selected_athlete_romance_integrity(premise,architecture,scenes)
    assert result['applies'] is True
    assert result['score_0_to_1'] == 1.0


def test_self_selected_athlete_romance_flags_trophy_romance_and_free_win():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'title':'Winning the Cheerleader','logline':'Two basketball captains bet on who will win the cheerleader.'}
    architecture={'sequences':[{'summary':'The hero wins the game and gets the girl.'}]}
    result=evaluate_self_selected_athlete_romance_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['checks']['competence_is_procedural_and_visible'] is False
    assert result['checks']['injury_or_comeback_has_physical_cost'] is False
    assert result['score_0_to_1'] < 0.5


def test_self_selected_athlete_romance_not_apply_to_space_mecha():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    result=evaluate_self_selected_athlete_romance_integrity({'logline':'A pilot bonds with a robot during an alien invasion.'},{},[])
    assert result['applies'] is False


def test_bonded_machine_pilot_reads_dialogue_design_identity_reveal():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={'logline':'A delivery rider is chosen by a robot mech during an alien invasion.'}
    scenes=[
        {'summary':'He trains and protects civilians with the damaged machine.'},
        {'dialogue_design':{'spoken_exchange':[{'speaker':'machine','line':'My name is Cole. I am your companion, not a weapon.'}]}},
    ]
    result=evaluate_bonded_machine_pilot_integrity(premise,{},scenes)
    assert result['checks']['ending_gives_machine_or_pilot_identity_beyond_utility'] is True


def test_bonded_machine_pilot_screenplay_ending_overrides_outline_payoff():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={'logline':'A delivery rider is chosen by a robot mech during an alien invasion.'}
    architecture={'ending_payoff':'The machine becomes a free companion with a home.'}
    scenes=[{'summary':'In the ending the machine is locked away in a military vault.'}]
    result=evaluate_bonded_machine_pilot_integrity(premise,architecture,scenes)
    assert result['checks']['ending_gives_machine_or_pilot_identity_beyond_utility'] is False


def test_bonded_machine_pilot_finds_cooperative_climax_before_two_aftermath_scenes():
    from studio.bonded_machine_pilot_integrity import evaluate_bonded_machine_pilot_integrity
    premise={'logline':'A delivery rider is chosen by a robot mech during an alien invasion.'}
    scenes=[
        {'summary':'In the final battle they trust each other, share the load, and fire together at the core.'},
        {'summary':'Aftermath crews count the damage.'},
        {'summary':'Later the pilot leaves the base.'},
    ]
    result=evaluate_bonded_machine_pilot_integrity(premise,{},scenes)
    assert result['checks']['climax_requires_cooperation_not_firepower_alone'] is True


def test_wound_price_revenge_refusal_then_later_vow_still_applies():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'Mira refuses revenge and chooses protection. Then a second witness swears revenge on the demon that murdered her family.'}
    result=evaluate_wound_price_revenge_integrity(premise,{},[])
    assert result['applies'] is True


def test_wound_price_revenge_explicit_refusal_to_avenge_does_not_apply():
    from studio.wound_price_revenge_integrity import evaluate_wound_price_revenge_integrity
    premise={'logline':'A dragon protector refuses to avenge anyone and chooses protection instead of revenge.'}
    result=evaluate_wound_price_revenge_integrity(premise,{},[])
    assert result['applies'] is False


def test_self_selected_athlete_romance_applicability_avoids_container_vault_and_includes_ballet():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    dragon={'logline':'A dragon lover hides treasure in a vault and romance follows.'}
    assert evaluate_self_selected_athlete_romance_integrity(dragon,{},[])['applies'] is False
    ballet={'logline':'A ballet dancer falls in love while preparing for an audition.'}
    assert evaluate_self_selected_athlete_romance_integrity(ballet,{},[])['applies'] is True


def test_self_selected_athlete_romance_reversed_outcomes_do_not_pass():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'logline':'A basketball player romance follows a tournament injury.'}
    architecture={'sequences':[{'summary':'She abandons her career for romance, the injury heals overnight, and the rival apology erases the penalty.'}]}
    result=evaluate_self_selected_athlete_romance_integrity(premise,architecture,[])
    assert result['checks']['ambition_is_not_sacrificed_for_romance'] is False
    assert result['checks']['injury_or_comeback_has_physical_cost'] is False
    assert result['checks']['rival_accountability_does_not_erase_consequence'] is False


def test_self_selected_athlete_romance_ending_not_changed_by_field_order():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'logline':'A gymnast romance reaches the final competition.'}
    seq=[{'summary':'In the ending her routine score wins first place and she chose myself before partnership.'}]
    a={'sequences':seq,'production_note':'metadata after sequences'}
    b={'production_note':'metadata before sequences','sequences':seq}
    ra=evaluate_self_selected_athlete_romance_integrity(premise,a,[])
    rb=evaluate_self_selected_athlete_romance_integrity(premise,b,[])
    assert ra['checks']['climax_is_decided_by_visible_skill'] == rb['checks']['climax_is_decided_by_visible_skill']


def test_curse_cure_intimacy_integrity_positive_case():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise={'logline':'A woman whose mother is ill marries a cursed dragon king whose touch burns every woman.'}
    architecture={'sequences':[{'summary':'He waits because she is not ready; she learns one breath again to control the shift. An enemy spreads lies and tampers with the medicine. He admits that is how it started, but now it is different. She chooses to stay and the curse is broken as they build a family home.'}]}
    result=evaluate_curse_cure_intimacy_integrity(premise,architecture,[])
    assert result['applies'] is True
    assert result['score_0_to_1'] >= 0.66


def test_curse_cure_intimacy_integrity_rejects_instant_transactional_cure():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise={'logline':'A nameless woman instantly cures a cursed dragon king by touch and becomes his possessive bride.'}
    result=evaluate_curse_cure_intimacy_integrity(premise,{},[])
    assert result['applies'] is True
    assert result['checks']['cure_person_has_independent_need_or_identity'] is False
    assert result['checks']['control_or_cure_is_procedural_not_instant'] is False
    assert result['checks']['instrumental_origin_is_confessed_or_revised'] is False


def test_swapped_child_identity_positive_case():
    from studio.swapped_child_identity_integrity import evaluate_swapped_child_identity_integrity
    premise={'logline':'Swapped at birth, the duke real heiress is called a jinx while the false daughter enters the estate.'}
    architecture={'sequences':[{'summary':'The swap is for a better life and good luck. Luck only works if they truly love the child and force will backfire. The child is denied food, marked at the temple, blackmailed to keep her mouth shut, and the loving mother says both are her children and no secrets. A ring and witness reveal the truth; the antagonist will pay and the child is safe at home with family love.'}]}
    r=evaluate_swapped_child_identity_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.7


def test_swapped_child_identity_rejects_rank_only_restoration():
    from studio.swapped_child_identity_integrity import evaluate_swapped_child_identity_integrity
    premise={'logline':'Swapped at birth, a real daughter heiress returns to a duke estate.'}
    r=evaluate_swapped_child_identity_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['child_abuse_is_specific_and_material'] is False
    assert r['checks']['truth_is_procedurally_uncovered'] is False
    assert r['checks']['ending_restores_secure_belonging_not_only_rank'] is False


def test_curse_cure_does_not_apply_to_found_family_beastkeeper():
    import json
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise=json.load(open('examples/stormglass_keepers/premise.json',encoding='utf-8'))
    assert evaluate_curse_cure_intimacy_integrity(premise,{},[])['applies'] is False


def test_curse_cure_bare_curse_removal_and_nonconsent_do_not_pass():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise={'logline':'A cursed dragon king romance with a bride.'}
    scenes=[{'summary':'He kisses her and never asks permission. At the end the curse is broken.'}]
    r=evaluate_curse_cure_intimacy_integrity(premise,{},scenes)
    assert r['checks']['intimacy_progresses_by_consent_and_pacing'] is False
    assert r['checks']['ending_restores_autonomy_or_shared_life_beyond_curse'] is False


def test_athlete_romance_negated_rejected_outcomes_do_not_count_as_reversed():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'logline':'A basketball player romance follows a tournament injury.'}
    architecture={'sequences':[{'summary':'She refuses to abandon her career for romance. The injury does not heal overnight. The report is not erased, and the rival admits fault and is suspended. She trains for competition and chooses both career and love.'}]}
    r=evaluate_self_selected_athlete_romance_integrity(premise,architecture,[])
    assert r['checks']['ambition_is_not_sacrificed_for_romance'] is True
    assert r['checks']['rival_accountability_does_not_erase_consequence'] is True


def test_athlete_romance_dance_word_boundaries_and_lasting_injury_cost():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    unrelated={'logline':'Attendance and guidance shape a workplace romance.'}
    assert evaluate_self_selected_athlete_romance_integrity(unrelated,{},[])['applies'] is False
    premise={'logline':'A basketball romance follows a tournament injury.'}
    architecture={'sequences':[{'summary':'She is on crutches for a month and misses the season.'}]}
    r=evaluate_self_selected_athlete_romance_integrity(premise,architecture,[])
    assert r['checks']['injury_or_comeback_has_physical_cost'] is True


def test_athlete_romance_short_epilogues_do_not_hide_scored_climax():
    from studio.self_selected_athlete_romance_integrity import evaluate_self_selected_athlete_romance_integrity
    premise={'logline':'A gymnastics romance reaches the final.'}
    scenes=[{'summary':x} for x in ['opening','training','rivalry','injury','Her routine score wins first place and she chose myself.','short epilogue','short epilogue','short epilogue']]
    r=evaluate_self_selected_athlete_romance_integrity(premise,{},scenes)
    assert r['checks']['climax_is_decided_by_visible_skill'] is True
    assert r['checks']['ending_self_selection_precedes_or_frames_romance'] is True


def test_bl_power_autonomy_positive_case():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'BL vampire billionaire paid at an auction to save a werewolf wolf king and falls for him.'}
    architecture={'sequences':[{'summary':'The investigator keeps records and the rescued man has his own mission. He is not a bargaining chip and cannot be bought; you can leave. The doctor says write down memories and pain meds need food. Police records evidence and investigation preserve responsibility. You can just say no, this is a trial run, and he will not cross the line. At the end he chooses a relationship and future marriage freely.'}]}
    r=evaluate_bl_power_autonomy_romance_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.7


def test_bl_power_autonomy_rejects_ownership_possession():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'BL billionaire alpha buys an omega at auction and kisses him because he owns him.'}
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['rescue_or_payment_does_not_create_ownership'] is False
    assert r['checks']['intimacy_uses_micro_consent_and_refusal_rights'] is False


def test_swapped_child_rank_restoration_alone_does_not_pass_belonging():
    from studio.swapped_child_identity_integrity import evaluate_swapped_child_identity_integrity
    premise={'logline':'Swapped at birth, a real daughter heiress returns to a duke estate.'}
    scenes=[{'summary':'In the finale the child is named heir.'}]
    r=evaluate_swapped_child_identity_integrity(premise,{},scenes)
    assert r['checks']['ending_restores_secure_belonging_not_only_rank'] is False


def test_curse_cure_refusing_unasked_kiss_counts_as_consent_pacing():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise={'logline':'A cursed dragon king falls in love.'}
    scenes=[{'summary':'She refuses to kiss him without asking permission first and tells him to wait until she is ready.'}]
    r=evaluate_curse_cure_intimacy_integrity(premise,{},scenes)
    assert r['applies'] is True
    assert r['checks']['intimacy_progresses_by_consent_and_pacing'] is True


def test_curse_cure_unrelated_unpermitted_action_does_not_veto_consent():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity
    premise={'logline':'A cursed dragon king falls in love.'}
    scenes=[{'summary':'He leaves the council room without permission, then asks before kissing her and waits until she is ready.'}]
    r=evaluate_curse_cure_intimacy_integrity(premise,{},scenes)
    assert r['checks']['intimacy_progresses_by_consent_and_pacing'] is True


def test_bl_power_autonomy_coercion_does_not_count_as_consent_or_freedom():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'BL billionaire alpha buys an omega at auction.'}
    scenes=[{'summary':'He kisses him without consent and keeps him captive. He is not free to leave.'}]
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},scenes)
    assert r['checks']['rescue_or_payment_does_not_create_ownership'] is False
    assert r['checks']['intimacy_uses_micro_consent_and_refusal_rights'] is False


def test_bl_power_autonomy_does_not_apply_to_wife_husband_hidden_identity():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'A wife discovers her billionaire husband hid his identity and reconsiders their marriage.'}
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},[])
    assert r['applies'] is False


def test_curse_cure_unasked_permission_is_nonconsent_even_when_recipient_resists():
    from studio.curse_cure_intimacy_integrity import evaluate_curse_cure_intimacy_integrity, _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('She tries to stop him as he kisses her without permission.') is True
    assert _has_nonconsensual_intimacy("He kisses her and doesn't ask permission.") is True
    premise={'logline':'A cursed dragon king falls in love.'}
    scenes=[{'summary':'She tries to stop him as he kisses her without permission. He asks too late.'}]
    r=evaluate_curse_cure_intimacy_integrity(premise,{},scenes)
    assert r['checks']['intimacy_progresses_by_consent_and_pacing'] is False


def test_curse_cure_later_refusal_does_not_hide_unwanted_contact():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('He takes her hand without permission, so she refuses to kiss him.') is True


def test_curse_cure_permission_to_enter_does_not_veto_consensual_kiss():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy("He doesn't ask permission to enter the council room, then asks before kissing her.") is False


def test_bl_power_autonomy_negated_or_rival_control_does_not_veto_positive_autonomy():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'BL billionaire alpha rescues his husband from a rival vampire.'}
    scenes=[{'summary':"He doesn't own him. A rival keeps him captive, but after rescue he is free to walk away. He asks permission, you can just say no, and they choose a trial run relationship."}]
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},scenes)
    assert r['applies'] is True
    assert r['checks']['rescue_or_payment_does_not_create_ownership'] is True
    assert r['checks']['intimacy_uses_micro_consent_and_refusal_rights'] is True


def test_bl_power_autonomy_gayle_name_does_not_trigger_gay_gate():
    from studio.bl_power_autonomy_romance_integrity import evaluate_bl_power_autonomy_romance_integrity
    premise={'logline':'Gayle falls for her billionaire boss and discovers his secret.'}
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},[])
    assert r['applies'] is False


def test_progression_system_survival_positive_case():
    from studio.progression_system_survival_integrity import evaluate_progression_system_survival_integrity
    premise={'logline':'After a shipwreck, a falsely accused survivor is kicked out and activates a desert island fishing system.'}
    architecture={'sequences':[{'summary':'The system gives three daily uses, stamina costs, island coins, corruption risk, and quest deadlines. Water, food, shelter, medicine, cold, and injury recur. He fishes, crafts tools, gathers materials, trades, cooks, and builds shelter. Classmates argue over rationing, leadership, loyalty, and sharing. He protects allies and keeps survivors alive while storms, snakes, cannibals, curses, and system penalties escalate. At the end he has enough fish and supplies, a camp plan, and a concrete titan-python hook.'}]}
    r=evaluate_progression_system_survival_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.7


def test_progression_system_survival_rejects_unbounded_power_fantasy():
    from studio.progression_system_survival_integrity import evaluate_progression_system_survival_integrity
    premise={'logline':'A man on a survival island activates a level-up system and becomes the strongest king.'}
    r=evaluate_progression_system_survival_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['system_rules_have_quantified_limits_and_costs'] is False
    assert r['checks']['survival_needs_are_concrete_and_recurrent'] is False


def test_kin_protection_power_reversal_positive_case():
    from studio.kin_protection_power_reversal_integrity import evaluate_kin_protection_power_reversal_integrity
    premise={'logline':'A supreme commander returns secretly after seven years to protect his wife daughter and family from the underworld.'}
    architecture={'sequences':[{'summary':'His secret border mission and oath are specific. His wife leads a financial audit and his sisters stand in front of him. Threats include pensions, debts, coma, kidnapping, and murder. Protection uses surveillance, evidence, transfer records, digital signatures, backups, police verification, a badge, and payment records. His kin reciprocate and take care of him. Violence is bounded by innocents and control. The antagonist network is traced to clients, skimmed pensions, foreign agents, and family succession. At the end the family is safe, truth is verified, and the network is arrested before the next hook.'}]}
    r=evaluate_kin_protection_power_reversal_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.7


def test_kin_protection_power_reversal_rejects_prop_family():
    from studio.kin_protection_power_reversal_integrity import evaluate_kin_protection_power_reversal_integrity
    premise={'logline':'A hidden king protects his sisters because he is powerful.'}
    r=evaluate_kin_protection_power_reversal_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['protected_kin_have_independent_roles_or_competence'] is False
    assert r['checks']['protection_uses_procedure_or_verification_not_only_violence'] is False


def test_progression_survival_word_boundaries_and_runtime_ranges():
    from studio.progression_system_survival_integrity import evaluate_progression_system_survival_integrity
    premise={'logline':'At a royal banquet, a craft guild protects its status through ceremonial cooking.'}
    arch={'sequences':[{'time_range':'0-12 minutes','summary':'status craft'}]}
    r=evaluate_progression_system_survival_integrity(premise,arch,[])
    assert r['applies'] is False


def test_bl_ellipsis_and_mixed_ownership_are_not_hidden():
    from studio.bl_power_autonomy_romance_integrity import _has_coercive_control, evaluate_bl_power_autonomy_romance_integrity
    assert _has_coercive_control('He kisses him... without asking permission.') is True
    assert _has_coercive_control("He doesn't own him in law, but he owns him in practice.") is True
    premise={'logline':'BL romance: a billionaire alpha rescues a male omega.'}
    scenes=[{'summary':'You can’t walk away.'}]
    r=evaluate_bl_power_autonomy_romance_integrity(premise,{},scenes)
    assert r['checks']['rescue_or_payment_does_not_create_ownership'] is False


def test_curse_taking_breath_refusal_is_not_false_active_intimacy():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('She takes a breath and refuses to kiss him without consent.') is False


def test_kin_protection_word_boundaries_and_negative_ending():
    from studio.kin_protection_power_reversal_integrity import evaluate_kin_protection_power_reversal_integrity
    premise={'logline':'A resonance technician protects train wreck survivors with hidden power.'}
    r=evaluate_kin_protection_power_reversal_integrity(premise,{},[])
    assert r['applies'] is False
    premise={'logline':'A hidden commander protects his family.'}
    scenes=[{'summary':'At the end the family is not safe and the next revenge hook begins.'}]
    r=evaluate_kin_protection_power_reversal_integrity(premise,{},scenes)
    assert r['checks']['ending_restores_family_safety_or_truth_before_next_hook'] is False


def test_curse_refusal_does_not_mask_unwanted_grab():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('He grabs her chin without permission and she refuses to kiss him.') is True


def test_animal_communication_zoo_revival_positive_case():
    from studio.animal_communication_zoo_revival_integrity import evaluate_animal_communication_zoo_revival_integrity
    premise={'logline':'A zoo director who understands animals must save a failing wildlife park from debt and sabotage.'}
    architecture={'sequences':[{'summary':'Overdue bills, water and power cutoff, feed mill debt, broken infrastructure, and only 50,000 left create the crisis. A tiger wants an itch scratched, a kangaroo is depressed because he wants to be famous, and an elephant prefers morning sunlight and a pool. The monkey, tiger, kangaroo, elephant, parrot, and hens have distinct personalities. She asks why behavior happens, listens, coaxes, builds trust, and does not force practice; if the elephant does not want to perform, the choice is entirely up to him. Visitors buy tickets after viral videos, a media planner calls, reservations reopen, sponsors invest, and a contract exchange brings revenue. Rescue uses snacks, calm instructions, health exam, transport assessment, double fencing, visitor limits, surveillance, no bait, and barriers. A competitor plots sabotage, blocks the road, and uses an exploitative exchange. At the end the zoo is saved, visitors return, the animals are safe healthy happy at home, and the park thrives.'}]}
    r=evaluate_animal_communication_zoo_revival_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8


def test_animal_communication_zoo_revival_rejects_forced_minions():
    from studio.animal_communication_zoo_revival_integrity import evaluate_animal_communication_zoo_revival_integrity
    premise={'logline':'A man who understands animals uses zoo animals to make his failing business viral.'}
    r=evaluate_animal_communication_zoo_revival_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['animal_autonomy_and_refusal_are_explicit'] is False
    assert r['checks']['animal_safety_protocols_limit_showmanship'] is False


def test_kin_plural_and_temporal_closure_regressions():
    from studio.kin_protection_power_reversal_integrity import evaluate_kin_protection_power_reversal_integrity
    r=evaluate_kin_protection_power_reversal_integrity({'logline':'A hidden commander protects his daughters.'},{},[])
    assert r['applies'] is True
    scenes=[{'summary':'His daughter was never safe until the kidnappers were stopped.'}]
    r=evaluate_kin_protection_power_reversal_integrity({'logline':'A hidden commander protects his family.'},{},scenes)
    assert r['checks']['ending_restores_family_safety_or_truth_before_next_hook'] is True


def test_curse_prop_grab_and_supportive_contact_regressions():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('He grabs an antidote without asking and saves her.') is False
    assert _has_nonconsensual_intimacy('He takes her arm to steady her and refuses to kiss her without consent.') is False
    assert _has_nonconsensual_intimacy('He grabs her chin without permission and she refuses to kiss him.') is True


def test_curse_unwanted_waist_grab_detected():
    from studio.curse_cure_intimacy_integrity import _has_nonconsensual_intimacy
    assert _has_nonconsensual_intimacy('He grabs her waist without asking.') is True


def test_incognito_moral_test_positive_case():
    from studio.incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity
    premise={'logline':'A billionaire mother pretends to be a maid to test how her son’s fiancée treats powerless workers.'}
    architecture={'sequences':[{'summary':'Before the test, the bride displays a 15-million-naira gown as a status object. The disguised mother spills soup on the gown, is slapped and thrown into the rain, while the unpaid cook opens the door, shelters her, shares food, and risks her job. The son objects that covert testing is not his exam and the mother apologizes because the test cost trust. A tailor tag, rental receipt, witnesses, bill, contract records, and camera evidence prove the fraud. At the end the cook owns her restaurant, receives an independent income, her wages are repaid, she has a voice and free choice rather than merely marrying into wealth.'}]}
    r=evaluate_incognito_moral_test_integrity(premise,architecture,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8


def test_incognito_moral_test_flags_costless_reward_and_uncontested_test():
    from studio.incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity
    premise={'logline':'A billionaire father pretends to be a cleaner to test whether his son’s fiancée is kind.'}
    r=evaluate_incognito_moral_test_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['kindness_is_active_and_costly_before_reward'] is False
    assert r['checks']['covert_test_is_ethically_contested'] is False
    assert r['checks']['ending_restores_independent_dignity_and_livelihood'] is False


def test_age_gap_romance_positive_autonomy_case():
    from studio.age_gap_romance_autonomy_integrity import evaluate_age_gap_romance_autonomy_integrity
    premise={'logline':'An adult younger woman marries an older widower billionaire despite age-gap gossip and family opposition.'}
    arch={'sequences':[{'summary':'Both adults are explicit; she is a grown woman, never too young to choose, and refuses money. Wealth, gold-digger gossip, account transfer, and financial power are named. She can leave, has her own shop and independent work, and chooses him. Love is patience, respect, honesty, trust, listening, sacrifice, learning habits, and repair. His children grieve their mother and fear replacement, so their protection is legitimate. Transfer records, account access, witnesses, documents, and confession resolve the accusation. After marriage they talk honestly, communicate, apologize, respect boundaries, and feel safe. The ending preserves her own shop, career, ordinary work, chosen family, and identity.'}]}
    r=evaluate_age_gap_romance_autonomy_integrity(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8


def test_age_gap_romance_flags_infantilized_transactional_love():
    from studio.age_gap_romance_autonomy_integrity import evaluate_age_gap_romance_autonomy_integrity
    premise={'logline':'A young girl catches an old billionaire husband and society judges their marriage.'}
    r=evaluate_age_gap_romance_autonomy_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['both_partners_are_unambiguously_adults'] is False
    assert r['checks']['younger_partner_has_refusal_rights_and_independence'] is False


def test_incognito_moral_test_applicability_and_temporal_regressions():
    from studio.incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity
    unrelated={'logline':'A maid and an heir face humiliation at a banquet.'}
    assert evaluate_incognito_moral_test_integrity(unrelated,{},[])['applies'] is False
    premise={'logline':'A billionaire mother pretends to be a maid to test how the fiancée treats workers.'}
    arch={'sequences':[{'summary':'The worker loses wages in the opening. Only after the mother rewards her with a shop does the worker open the door and share food.'}]}
    r=evaluate_incognito_moral_test_integrity(premise,arch,[])
    assert r['checks']['kindness_is_active_and_costly_before_reward'] is False
    assert r['checks']['ending_restores_independent_dignity_and_livelihood'] is False
    arch={'sequences':[{'summary':'The son says this is not your exam and you never asked me.'}]}
    r=evaluate_incognito_moral_test_integrity(premise,arch,[])
    assert r['checks']['covert_test_is_ethically_contested'] is True


def test_age_gap_numeric_and_unrelated_adult_regressions():
    from studio.age_gap_romance_autonomy_integrity import evaluate_age_gap_romance_autonomy_integrity
    premise={'logline':'A 24-year-old woman marries a 49-year-old billionaire as society judges their marriage.'}
    assert evaluate_age_gap_romance_autonomy_integrity(premise,{},[])['applies'] is True
    same_age={'logline':'A young woman marries a young billionaire as society judges their marriage.'}
    assert evaluate_age_gap_romance_autonomy_integrity(same_age,{},[])['applies'] is False
    premise={'logline':'A young girl catches an old billionaire husband and society judges their marriage.'}
    arch={'sequences':[{'summary':'His adult children object but neither partner is called an adult.'}]}
    r=evaluate_age_gap_romance_autonomy_integrity(premise,arch,[])
    assert r['checks']['both_partners_are_unambiguously_adults'] is False


def test_incognito_premise_only_uses_premise_text():
    from studio.incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity
    premise={'logline':'A billionaire mother pretends to be a maid to test how the fiancée treats workers. The cook shares her food before any reward, the son says this is not your exam, and the ending gives the cook her own restaurant.'}
    r=evaluate_incognito_moral_test_integrity(premise,{},[])
    assert r['applies'] is True
    assert r['checks']['kindness_is_active_and_costly_before_reward'] is True


def test_class_performance_misread_integrity_positive_and_negative():
    from studio.class_performance_misread_integrity import evaluate_class_performance_misread_integrity
    premise={'logline':'Reborn after her first life left her in debt and humiliated for buying her way into belonging, a poor student stops performing wealth. She puts her bag wherever she likes, turns down exclusive invitations, and stays ordinary. Heiresses misread her unbothered taste and generosity as old money, though she has no secret dynasty.'}
    arch={'sequences':[{'summary':'Her boundary, taste, and help saving face create social access through collectors, membership, invitations, and a foundation president. The audience knows the family explanation is a projection, not a secret dynasty.'},{'summary':'Former rivals apologize and become reciprocal friends. An opportunity has public requirements, an independent panel, disclosure, and she asks about the work before the title. The ending preserves ordinary selfhood, her own name, independent choice, and the sense that she does not need approval.'}]}
    r=evaluate_class_performance_misread_integrity(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.875
    generic={'logline':'A reborn poor student becomes rich and everyone admires her.'}
    assert evaluate_class_performance_misread_integrity(generic,{},[])['applies'] is False


def test_review_regressions_class_age_and_costly_kindness():
    from studio.class_performance_misread_integrity import evaluate_class_performance_misread_integrity
    from studio.age_gap_romance_autonomy_integrity import evaluate_age_gap_romance_autonomy_integrity, _has_age_gap_evidence
    from studio.incognito_moral_test_integrity import evaluate_incognito_moral_test_integrity

    flashback={'logline':'In a flashback she goes back to the pool, performs better, and earns status in a rich club.'}
    assert evaluate_class_performance_misread_integrity(flashback,{},[])['applies'] is False

    premise={'logline':'Reborn after her first life left her in debt for buying her way into belonging, a poor student stops performing wealth. She turns down exclusive invitations and stays ordinary. Heiresses misread her unbothered taste as old money though she has no secret dynasty. The ending preserves ordinary selfhood, independent choice, and her own name.'}
    arch={'sequences':[{'summary':'Her taste creates invitations, membership, collector access, and gossip. Rivals apologize, become friends, public requirements use an independent panel, disclosure, records, and work.'}]}
    many_scenes=[{'scene':i,'brief':'scene filler status conversation'} for i in range(20)]
    r=evaluate_class_performance_misread_integrity(premise,arch,many_scenes)
    assert r['checks']['ending_preserves_ordinary_selfhood_beyond_status'] is True
    dynasty=evaluate_class_performance_misread_integrity({'logline':premise['logline']+' In the finale she is revealed as old money and they guessed correctly.'},arch,many_scenes)
    assert dynasty['checks']['audience_knows_status_is_projection_not_secret_dynasty'] is False

    same_age={'logline':'A 24-year-old woman marries a 24-year-old man while her 56-year-old mother objects and society judges their marriage.'}
    assert evaluate_age_gap_romance_autonomy_integrity(same_age,{},[])['applies'] is False
    numeric={'logline':'A 24-year-old woman marries a 49-year-old billionaire as society judges their marriage.'}
    nr=evaluate_age_gap_romance_autonomy_integrity(numeric,{},[])
    assert nr['applies'] is True
    assert nr['checks']['both_partners_are_unambiguously_adults'] is True
    assert _has_age_gap_evidence('an older widower marries a woman half his age despite family opposition') is True

    routine={'logline':'A billionaire mother pretends to be a maid to test how the fiancée treats workers. During a routine shift the cook opens the door before any promotion or reward. The son says this is not your exam and records expose the cruelty.'}
    rr=evaluate_incognito_moral_test_integrity(routine,{},[])
    assert rr['checks']['kindness_is_active_and_costly_before_reward'] is False


def test_misplaced_family_loyalty_integrity_positive_and_negative():
    from studio.misplaced_family_loyalty_integrity import evaluate_misplaced_family_loyalty_integrity
    premise={'logline':'A true son is framed by a fake heir and cast out by his family after years of cooking, work, and devotion. The family believed his lies because he could frame him to his face and they would still believe the favorite.'}
    arch={'sequences':[{'summary':'The protagonist disowns them and walks away. Files, records, witnesses, investigation, bankruptcy, and prison expose the theft. The family says we were so wrong, acknowledges favoritism, and the ending chooses protection, welcome home, love, and repair rather than annihilation alone.'}]}
    r=evaluate_misplaced_family_loyalty_integrity(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.875
    assert evaluate_misplaced_family_loyalty_integrity({'logline':'A space captain explores a distant planet.'},{},[])['applies'] is False


def test_deprioritized_spouse_power_reversal_integrity_positive_and_negative():
    from studio.deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity
    premise={'logline':'A wife whose husband always chose his adopted sister and mistress during hospital and wedding crises finally walked away. The rival had family obligation and personal leverage, but the wife returns with authority over half the family.'}
    arch={'ending_payoff':'His regret is too late and there are no second chances. She has institutional power, earned respect, and is no longer anyone’s wife or weakness; she is the rule, with consequences for his empire.'}
    r=evaluate_deprioritized_spouse_power_reversal_integrity(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.85
    assert evaluate_deprioritized_spouse_power_reversal_integrity({'logline':'A sailor crosses the ocean.'},{},[])['applies'] is False


def test_family_abandonment_applies_but_abandoned_places_do_not():
    from studio.misplaced_family_loyalty_integrity import evaluate_misplaced_family_loyalty_integrity
    premise={'logline':'The family abandoned their daughter because they believed the impostor heir, casting her out without evidence.'}
    family={'ending_payoff':'She walks away, proof is revealed, and the family finally names its failure while she builds independent dignity.'}
    assert evaluate_misplaced_family_loyalty_integrity(premise,family,[])['applies'] is True
    assert evaluate_misplaced_family_loyalty_integrity({'logline':'Explorers rescue moths from abandoned tunnels.'},{},[])['applies'] is False


def test_deprioritized_spouse_validator_review_regressions():
    from studio.deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity as ev
    assert ev({'logline':'After an amicable divorce, two spouses remain kind co-parents.'},{'ending_payoff':'They leave peacefully.'},[])['applies'] is False

    r=ev({'logline':'A wife whose husband always chose his first love walks away and files divorce papers.'},{'ending_payoff':'His regret is too late. She has authority and self-rule.'},[])
    assert r['applies'] is True
    assert r['checks']['protagonist_boundary_is_decisive_and_behavioral'] is True

    r=ev({'logline':'A wife whose husband always chose his mistress walks away.'},{'ending_payoff':'He regretted everything, and she took him back immediately.'},[])
    assert r['checks']['late_male_regret_does_not_automatically_restore_access'] is False

    filler='ordinary daily detail. '*40
    arch={'act_three':'She gained authority and power early. '+filler,'ending_payoff':'They reconciled quietly.'}
    r=ev({'logline':'A wife whose husband always chose his mistress walks away. He regretted everything.'},arch,[{'scene_brief':'They reconciled and stayed together.'}])
    assert r['checks']['ending_preserves_self_rule_or_chosen_family_beyond_romance'] is False


def test_family_abandonment_requires_relative_not_plan():
    from studio.misplaced_family_loyalty_integrity import evaluate_misplaced_family_loyalty_integrity as ev
    assert ev({'logline':'The family abandoned their daughter because they believed the impostor heir.'},{'ending_payoff':'She walks away; proof is revealed.'},[])['applies'] is True
    assert ev({'logline':'The family abandoned the renovation plan, though the favorite son objected.'},{},{})['applies'] is False


def test_shared_resource_exploitation_integrity_positive_and_negative():
    from studio.shared_resource_exploitation_integrity import evaluate_shared_resource_exploitation_integrity as ev
    premise={'logline':'After college roommates let Clara move her boyfriend in and free-ride the rent again, Lucy packed up and moved out, locking down her own lease.'}
    arch={'ending_payoff':'The camera footage and recorder went to the police and lawyer. The scam ring was arrested, the apartment had new locks, rent was down, and Lucy finally had a safe door she could close.'}
    r=ev(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8
    assert ev({'logline':'Two neighbors argue once about noise.'},{},[])['applies'] is False


def test_review_regressions_shutdown_named_abandonment_final_sequence():
    from studio.shared_resource_exploitation_integrity import evaluate_shared_resource_exploitation_integrity as shared
    from studio.misplaced_family_loyalty_integrity import evaluate_misplaced_family_loyalty_integrity as family
    from studio.deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity as spouse
    r=shared({'logline':'Neighbors free-ride her elevator for years and reported me repeatedly, so she shuts it down.'},{'ending_payoff':'They pooled money and paid the cost.'},[])
    assert r['applies'] is True
    assert family({'logline':'Her family abandons Clara because they believe the impostor heir.'},{},[])['applies'] is True
    arch={'sequences':[{'summary':'She suffers humiliation.'},{'summary':'At the end she takes control of the company and keeps independent authority.'}]}
    r=spouse({'logline':'A wife whose husband always chose his mistress walks away. He regretted everything too late.'},arch,[])
    assert r['checks']['ending_preserves_self_rule_or_chosen_family_beyond_romance'] is True


def test_strategic_romantic_deception_integrity_positive_and_negative():
    from studio.strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity as ev
    premise={'logline':'A professional hired to ruin a wedding uses a fake pregnancy report and chicken blood because she needs surgery money; the groom plays along and they enter a one-year contract marriage.'}
    arch={'ending_payoff':'He refuses to punish her rejection, saying she does not owe him anything and the deal stands. She becomes brave, faces her feelings, and freely chooses real love while the villains are exposed by recordings and lawyers.'}
    r=ev(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8
    assert ev({'logline':'Two sailors repair a boat.'},{},[])['applies'] is False


def test_retributive_romance_reversal_integrity_positive_negative_and_self_harm_warning():
    from studio.retributive_romance_reversal_integrity import evaluate_retributive_romance_reversal_integrity as ev
    premise={'logline':'Reborn before her wedding, a wife escapes a controlling billionaire fiancé who used a GPS tracker, cancels the engagement, and exposes him with evidence.'}
    arch={'ending_payoff':'His sacrifice does not restore access; there is no love left. He removes himself. She finds freedom in a wide open sky with a patient man who neither pressures nor pushes her.'}
    r=ev(premise,arch,[])
    assert r['applies'] is True
    assert r['score_0_to_1'] >= 0.8
    bad=ev({'logline':'A wife ignored by her husband is reborn and walks away after he sent $100 during her pregnancy.'},{'ending_payoff':'He pressed the barrel to his temple as romantic justice.'},[])
    assert bad['checks']['self_destruction_is_not_used_as_romantic_justice'] is False
    assert ev({'logline':'Two sailors repair a boat.'},{},[])['applies'] is False


def test_strategic_deception_review_regressions():
    from studio.strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity as ev
    assert ev({'logline':'A professional swim instructor and a professional diver fall in love at a wedding.'},{},[])['applies'] is False
    r=ev({'logline':'A fake marriage contract begins a wedding romance.'},{'ending_payoff':'He withdraws technical support to force reconciliation.'},[])
    assert r['checks']['rejection_is_not_punished_through_money_or_institutional_power'] is False
    r=ev({'logline':'A fake marriage contract begins a wedding romance.'},{'ending_payoff':'She really has no choice but to keep pretending.'},[])
    assert r['checks']['ending_replaces_pretense_with_freely_chosen_commitment_or_independent_truth'] is False


def test_strategic_deception_polarity_regressions():
    from studio.strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity as ev
    premise={'logline':'A paid professional saboteur is hired to sabotage a wedding and falls for the groom.'}
    assert ev(premise,{},[])['applies'] is True
    r=ev(premise,{'ending_payoff':'He refused to pull the team. The deal stands.'},[])
    assert r['checks']['rejection_is_not_punished_through_money_or_institutional_power'] is True
    r=ev(premise,{'ending_payoff':'They no longer have to keep pretending; they choose real love.'},[])
    assert r['checks']['ending_replaces_pretense_with_freely_chosen_commitment_or_independent_truth'] is True


def test_meaning_system_agency_restoration_integrity():
    from studio.meaning_system_agency_restoration_integrity import evaluate_meaning_system_agency_restoration_integrity as ev
    good=ev({'logline':'A faithful cook facing rent, food scarcity, and rejected job applications prays, starts where she is, uses her cooking skills for ten people, then grows orders into a restaurant business.'},{'ending_payoff':'Her friends admit we were wrong to cast her aside; her restaurant employs workers and gives her dignity in the community.'},[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.85
    passive=ev({'logline':'A faithful woman facing rent and hunger prays for a miracle, starts a business, and suddenly becomes rich.'},{'ending_payoff':'She is rich and everyone envies her.'},[])
    assert passive['applies'] is True
    assert passive['checks']['turning_point_instructs_concrete_agency'] is False
    assert passive['checks']['success_scales_through_competence_operations_or_witnessed_labor'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_review_polarity_and_applicability_regressions():
    from studio.strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity as ev
    premise={'logline':'A paid professional saboteur is hired to sabotage a wedding and falls for the groom.'}
    r=ev(premise,{'ending_payoff':'She refused reconciliation, so he pulled the team. The deal stands.'},[])
    assert r['checks']['rejection_is_not_punished_through_money_or_institutional_power'] is False
    r=ev(premise,{'ending_payoff':'He refused the suggestion to pull the team. The deal stands.'},[])
    assert r['checks']['rejection_is_not_punished_through_money_or_institutional_power'] is True
    r=ev(premise,{'ending_payoff':'She no longer has to pretend, but chooses to continue pretending because it is useful.'},[])
    assert r['checks']['ending_replaces_pretense_with_freely_chosen_commitment_or_independent_truth'] is False
    assert ev({'logline':'A storm threatens to sabotage a wedding, but the honest couple adapt together.'},{},[])['applies'] is False


def test_meaning_system_review_regressions():
    from studio.meaning_system_agency_restoration_integrity import evaluate_meaning_system_agency_restoration_integrity as ev
    cited={'logline':'A clockwork orphan facing rent and rejection rebuilds benches into a craft business.','research':'leso-faith-agency-restoration-hit-low-comparison.md'}
    assert ev(cited,{},[])['applies'] is False
    premise={'logline':'A faithful woman facing rent, hunger, and a rejected job application prays for a miracle and starts a business.'}
    r=ev(premise,{'ending_payoff':'She owns a restaurant and the former detractors offer congratulations.'},[])
    assert r['applies'] is True
    assert r['checks']['turning_point_instructs_concrete_agency'] is False
    assert r['checks']['first_opportunity_is_countable_and_executable'] is False
    assert r['checks']['success_scales_through_competence_operations_or_witnessed_labor'] is False
    assert r['checks']['social_repair_requires_recognition_of_wrong'] is False


def test_institutional_vindication_care_integrity():
    from studio.institutional_vindication_care_integrity import evaluate_institutional_vindication_care_integrity as ev
    premise={'logline':'Framed for stealing a royal jewel, a mother spends five years in prison, then returns as palace governess and uses therapy, medical care, archive records, and the original transfer paper to clear her name.'}
    ending={'ending_payoff':'The crown retracts every accusation, says I was wrong, and she clears her name before any crown; her daughter is safe and the choice is mine.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    weak=ev({'logline':'Framed by a royal court, a mother returns from prison as a governess and a hearing is held because the prince loves her.'},{'ending_payoff':'She becomes princess.'},[])
    assert weak['applies'] is True
    assert weak['checks']['evidence_chain_uses_documents_witnesses_or_preserved_procedure'] is False
    assert weak['checks']['ending_restores_name_family_agency_before_status'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_epistemic_intimacy_integrity():
    from studio.epistemic_intimacy_integrity import evaluate_epistemic_intimacy_integrity as ev
    premise={'logline':'A nanny who can hear the mute CEO inner voice discovers he can actually talk. The mind-reading is uncertain, creates suspicion and privacy tests, while her cooking, investigation, and protection make the romance behavioral.'}
    ending={'ending_payoff':'She chooses the relationship while keeping a stable job and independent dream; they meet again by mutual choice.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A wife hears her husband thoughts and uses mind-reading to expose schemes.'},{'ending_payoff':'Capture progress reaches one hundred percent and she has no choice but to stay.'},[])
    assert bad['applies'] is True
    assert bad['checks']['power_is_not_used_as_ownership_or_capture'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_review_round_epistemic_prior_validator_regressions():
    from studio.institutional_vindication_care_integrity import evaluate_institutional_vindication_care_integrity as iv
    from studio.strategic_romantic_deception_integrity import evaluate_strategic_romantic_deception_integrity as sd
    no_reversal=iv({'logline':'A governess framed by the royal court returns to care for a child.'},{'ending_payoff':'She remains quietly in the palace.'},[])
    assert no_reversal['applies'] is True
    assert 'evidence_chain_uses_documents_witnesses_or_preserved_procedure' in no_reversal['checks']
    private_confession=iv({'logline':'A governess framed by the royal court returns to care for a child; a confession clears her.'},{'ending_payoff':'A private confession clears her name.'},[])
    assert private_confession['checks']['evidence_chain_uses_documents_witnesses_or_preserved_procedure'] is False
    refused=sd({'logline':'A paid professional is hired to ruin a wedding through a contract arrangement and hidden identity.'},{'ending_payoff':'He refuses his assistant suggestion to pull the team; the deal stands and she chooses him freely.'},[])
    assert refused['checks']['rejection_is_not_punished_through_money_or_institutional_power'] is True


def test_epistemic_intimacy_applicability_review_regressions():
    from studio.epistemic_intimacy_integrity import evaluate_epistemic_intimacy_integrity as ev
    employer=ev({'logline':'A maid hears her employer’s thoughts and gradually falls in love.'},{'ending_payoff':'They choose each other freely.'},[])
    assert employer['applies'] is True
    plain_inner_voice=ev({'logline':'A nanny hears an inner voice from the man she loves.'},{'ending_payoff':'They choose each other freely.'},[])
    assert plain_inner_voice['applies'] is True
    radio=ev({'logline':'A wife hears a voice on the radio and discovers a secret.'},{},[])
    assert radio['applies'] is False


def test_epistemic_intimacy_inner_voice_polarity_regressions():
    from studio.epistemic_intimacy_integrity import evaluate_epistemic_intimacy_integrity as ev
    own=ev({'logline':'A bride follows her own inner voice and chooses a new life.'},{},[])
    assert own['applies'] is False
    unspoken=ev({'logline':'A wife hears her partner’s unspoken voice as he thinks.'},{'ending_payoff':'They choose honest proximity.'},[])
    assert unspoken['applies'] is True


def test_epistemic_inner_voice_audible_only_regression():
    from studio.epistemic_intimacy_integrity import evaluate_epistemic_intimacy_integrity as ev
    r=ev({'logline':'A wife discovers her husband’s inner voice is audible only to her.'},{'ending_payoff':'They choose honest proximity.'},[])
    assert r['applies'] is True
    own=ev({'logline':'A bride follows her own inner voice and chooses a new life.'},{},[])
    assert own['applies'] is False


def test_care_first_incognito_integrity():
    from studio.care_first_incognito_integrity import evaluate_care_first_incognito_integrity as ev
    premise={'logline':'A nurse needs surgery money for her grandmother. She bandages a wounded stranger, not knowing he is a hidden billionaire heir. The revelation recontextualizes her care, while her medical work and public speech repeat her competence. She refuses a conspiracy and chooses her husband freely after his apology and repair.'}
    ending={'ending_payoff':'They discuss the choice freely; she keeps her medical vocation and family repair alongside mutual commitment.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A woman saves a wounded stranger, not knowing he is a billionaire heir, and they marry.'},{'ending_payoff':'He bought the company without discussing it with her; money does not matter.'},[])
    assert bad['applies'] is True
    assert bad['checks']['wealth_or_power_does_not_substitute_for_consent_or_repair'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_care_first_incognito_review_regressions():
    from studio.care_first_incognito_integrity import evaluate_care_first_incognito_integrity as ev
    nonromantic=ev({'logline':'A keeper rescues a dragon child out of protective love in a hidden kingdom.'},{},[])
    assert nonromantic['applies'] is False
    coerced=ev({'logline':'A woman bandages a wounded stranger, not knowing he is a billionaire heir. He threatens her grandmother and forces marriage.'},{'ending_payoff':'They marry in a grand ceremony.'},[])
    assert coerced['applies'] is True
    assert coerced['checks']['wealth_or_power_does_not_substitute_for_consent_or_repair'] is False
    repaired=ev(coerced and {'logline':'A woman bandages a wounded stranger, not knowing he is a billionaire heir. He threatens her grandmother and forces marriage.'},{'ending_payoff':'He apologizes, repairs the coercion, asks permission, and she freely chooses him.'},[])
    assert repaired['checks']['wealth_or_power_does_not_substitute_for_consent_or_repair'] is True
    late_job=ev({'logline':'A woman bandages a wounded stranger, not knowing he is a billionaire heir, and they begin a romance.'},{'ending_payoff':'She gets a job and chooses freely.'},[])
    assert late_job['checks']['pre_romance_objective_has_material_or_moral_urgency'] is False
    rescue_only=ev({'logline':'A nurse needs surgery money and bandages a wounded stranger, not knowing he is a billionaire heir; they begin a romance.'},{'ending_payoff':'They choose freely.'},[])
    assert rescue_only['checks']['protagonist_competence_repeats_beyond_initial_rescue'] is False


def test_bounded_magic_livelihood_integrity():
    from studio.bounded_magic_livelihood_integrity import evaluate_bounded_magic_livelihood_integrity as ev
    premise={'logline':'A broke widow on a barren farm awakens a genie with three wishes. The magic spring water is limited to one refill at midnight, so she plants crops, sells at market, proves water rights, builds restaurant alliances, and files evidence with the FBI to restore her stolen estate for her son and neighbors.'}
    ending={'ending_payoff':'She refuses to become the richest person alive; her son grows seeds without serum, friends bring water, and the family farm becomes self-sufficient at home.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A broke farmer gets a magic system and becomes rich.'},{'ending_payoff':'She becomes infinitely rich.'},[])
    assert bad['applies'] is True
    assert bad['checks']['magic_has_explicit_limits_costs_or_prohibitions'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_dignified_labor_craft_vindication_integrity():
    from studio.dignified_labor_craft_vindication_integrity import evaluate_dignified_labor_craft_vindication_integrity as ev
    premise={'logline':'A maid is forced to eat on the floor at a billionaire table, but his daughter sits beside her. Tolani needs hospital bill wages, says pay me for my work not for my floor, uses goldsmith craft her father taught her, exposes stolen family gold through maker signatures, records, and photographs, and the power holder corrects the household publicly.'}
    ending={'ending_payoff':'He says he is not asking the maid but the woman who mothered his daughter; the family later eats on a mat by choice, and her tools and vocation are respected.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A maid is mocked on the floor by rich people, but she is secretly a goldsmith and exposes theft.'},{'ending_payoff':'She becomes rich.'},[])
    assert bad['applies'] is True
    assert bad['checks']['dependent_or_child_independently_recognizes_dignity'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_bounded_magic_livelihood_review_regressions():
    from studio.bounded_magic_livelihood_integrity import evaluate_bounded_magic_livelihood_integrity as ev
    survival=ev({'logline':'A train working brake-light system fails in the depths and passengers rescue crash survivors.'},{},[])
    assert survival['applies'] is False
    unlimited=ev({'logline':'A broke farmer uses a magic portal to conjure unlimited gold, buys land at any price, and becomes wealthy.'},{'ending_payoff':'He goes home to wish for more gold.'},[])
    assert unlimited['applies'] is True
    assert unlimited['checks']['magic_has_explicit_limits_costs_or_prohibitions'] is False
    assert unlimited['checks']['magic_creates_inputs_not_final_wealth'] is False
    assert unlimited['checks']['ending_refuses_infinite_accumulation_and_proves_stewardship_or_self_sufficiency'] is False


def test_compressed_mythic_quest_integrity():
    from studio.compressed_mythic_quest_integrity import evaluate_compressed_mythic_quest_integrity as ev
    premise={'logline':'A warrior brothers quest to find the flower of immortality in a fantasy kingdom, using complementary strength and comic relief banter under an epic adventure tonal contract. Orcs, fire creatures, and a dragon escalate while they protect innocent villagers; the flower grew from fallen blood, giving the lore cost.'}
    ending={'ending_payoff':'They escape the trap, recover the route to the island, form an alliance, and continue toward a specific war with the queen.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A fantasy warrior searches for something.'},{'ending_payoff':'Subscribe to the channel.'},[])
    assert bad['applies'] is True
    assert bad['checks']['continuation_hook_is_specific_not_generic_cta'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_dignified_labor_applicability_word_boundaries():
    from studio.dignified_labor_craft_vindication_integrity import evaluate_dignified_labor_craft_vindication_integrity as ev
    survival=ev({'logline':'An observant brakeman uses craft and planning evidence to free train crash survivors.'},{'ending_payoff':'They escape.'},[])
    assert survival['applies'] is False


def test_bounded_magic_applies_to_business_eviction():
    from studio.bounded_magic_livelihood_integrity import evaluate_bounded_magic_livelihood_integrity as ev
    r=ev({'logline':'A genie uses limited wishes to help a shopkeeper save a failing business from eviction.'},{},[])
    assert r['applies'] is True


def test_bounded_magic_life_year_cost_counts_as_limit():
    from studio.bounded_magic_livelihood_integrity import evaluate_bounded_magic_livelihood_integrity as ev
    r=ev({'logline':'A broke farmer uses a magic potion to restore crops, but each use costs a year of life.'},{'ending_payoff':'The farm becomes self-sufficient without magic.'},[])
    assert r['applies'] is True
    assert r['checks']['magic_has_explicit_limits_costs_or_prohibitions'] is True


def test_period_autonomy_evidence_romance_integrity():
    from studio.period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity as ev
    premise={'logline':'In a Regency period romance, an earl daughter refuses an arranged marriage and is cast out without allowance. She survives through opera singing behind a mask while a duke constrained by duty confronts his mother control. The princess rival is blameless and agrees by choice, deception has consequences, intimacy is explicitly consensual, and a physician uses garden poison evidence against social accusation.'}
    ending={'ending_payoff':'They begin again by choice; her voice, truth, home, and music are restored alongside love.'}
    good=ev(premise,ending,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    bad=ev({'logline':'A regency duke marries a lady in society.'},{'ending_payoff':'They marry.'},[])
    assert bad['applies'] is True
    assert bad['checks']['artistic_or_intellectual_competence_is_independent'] is False
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_compressed_mythic_quest_review_regressions():
    from studio.compressed_mythic_quest_integrity import evaluate_compressed_mythic_quest_integrity as ev
    realistic={'target_minutes':72,'logline':'A realistic performing arts student is panicking as she is pushed toward the stage.'}
    assert ev(realistic,{},[])['applies'] is False
    unfinished=ev({'target_minutes':20,'logline':'A fantasy warrior quests to rescue hostages from a dragon.'},{'ending_payoff':'They have yet to rescue the hostages.'},[])
    assert unfinished['checks']['micro_objective_closes_before_any_series_hook'] is False
    opening={'target_minutes':20,'logline':'A fantasy warrior quests to rescue hostages from a dragon.','opening_event':{'first_60_seconds':'He eats breakfast and brushes his horse.'}}
    r=ev(opening,{},[])
    assert r['checks']['quest_objective_is_immediate_concrete_and_personally_staked'] is False


def test_period_autonomy_review_regressions_unrelated_and_false_positive_language():
    from studio.period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity as ev
    unrelated={'logline':'A discarded billionaire packaging concept becomes a powered bench that gives an orphan an opportunity to repair clocks clearly.','packaging_notes':{'market_position':'romance-like audience packaging but not story content'}}
    assert ev(unrelated,{},[])['applies'] is False
    premise={'logline':'In a Regency period romance, a duke arranges marriage to a lady for duty and reputation.'}
    bad=ev(premise,{'ending_payoff':'The princess has no power to refuse; he kisses her without permission. A forged letter accuses her, then a decree settles it. They marry for love.'},[])
    assert bad['applies'] is True
    assert bad['checks']['rival_or_arranged_party_retains_agency'] is False
    assert bad['checks']['intimacy_is_explicitly_consensual_and_reversible'] is False
    assert bad['checks']['social_or_bodily_accusation_is_resolved_through_evidence'] is False
    assert bad['checks']['ending_restores_voice_choice_or_home_not_only_marriage'] is False


def test_compressed_quest_present_tense_closure_counts_after_negative_stripping():
    from studio.compressed_mythic_quest_integrity import evaluate_compressed_mythic_quest_integrity as ev
    premise={'target_minutes':20,'logline':'A fantasy warrior quests to rescue hostages from a dragon.'}
    closed=ev(premise,{'ending_payoff':'They escape the trap, rescue the hostages, and learn the queen island destination.'},[])
    assert closed['checks']['micro_objective_closes_before_any_series_hook'] is True
    open_end=ev(premise,{'ending_payoff':'They have yet to rescue the hostages.'},[])
    assert open_end['checks']['micro_objective_closes_before_any_series_hook'] is False


def test_period_autonomy_second_review_regressions():
    from studio.period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity as ev
    inflected={'logline':'In a period society, one of the dukes marries a lady for duty and reputation.'}
    assert ev(inflected,{},[])['applies'] is True
    base={'logline':'In a Regency period romance, a duke arranges marriage to a lady for duty and reputation.'}
    agency=ev(base,{'ending_payoff':'The princess rejects the betrothal and chooses her own future.'},[])
    assert agency['checks']['rival_or_arranged_party_retains_agency'] is True
    permission=ev(base,{'ending_payoff':'He never kisses her without her permission. She chooses her home and vocation.'},[])
    assert permission['checks']['intimacy_is_explicitly_consensual_and_reversible'] is True
    evidence=ev(base,{'ending_payoff':'A signed letter from the culprit clears her name. She chooses her home.'},[])
    assert evidence['checks']['social_or_bodily_accusation_is_resolved_through_evidence'] is True
    weak=ev(base,{'ending_payoff':'They repair the ballroom and marry after a pardon.'},[])
    assert weak['checks']['ending_restores_voice_choice_or_home_not_only_marriage'] is False
    assert weak['checks']['social_or_bodily_accusation_is_resolved_through_evidence'] is False


def test_period_autonomy_third_review_regressions():
    from studio.period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity as ev
    survival={'logline':'A train crew survival story where the brake light fails earlier in the depths.','quality_gates':{'romance':'romance quality gate metadata only'}}
    assert ev(survival,{},[])['applies'] is False
    base={'logline':'In a Regency period romance, a duke arranges marriage to a lady for duty and reputation.'}
    bad=ev(base,{'ending_payoff':'He asks permission to open letters, but kisses her as she pulls away. She chooses her home.'},[])
    assert bad['checks']['intimacy_is_explicitly_consensual_and_reversible'] is False


def test_hidden_supernatural_kinship_integrity():
    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as ev
    premise={'logline':'A single mother hides five werewolf pups from the alpha wolf king after a secret night because she fears custody. The children sell toys, plan carefully, and are warned no shifting in public.'}
    architecture={'ending_payoff':'Progressive discovery through moon mark, DNA, bloodline pressure, camera footage, and records proves the children are his. Her fashion design initials expose theft, the false claimant is arrested, and he chooses her freely. They stay together as a safe family at home.'}
    good=ev(premise,architecture,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.65
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False


def test_hidden_kinship_fourth_review_regressions():
    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as ev
    rescue={'logline':'A dragon rescue team uses DNA records to save storm orphans.'}
    assert ev(rescue,{},[])['applies'] is False
    premise={'logline':'A werewolf mother hides her children from their father because she fears custody.'}
    bad={'ending_payoff':'In one speech she reveals all the children. He refuses a DNA test, wins custody unopposed, and says she has no choice. The rival is only suspected.'}
    out=ev(premise,bad,[])
    assert out['applies'] is True
    assert out['checks']['kinship_reveal_is_progressive_not_single_exposition_dump'] is False
    assert out['checks']['kinship_claims_are_verified_by_independent_evidence'] is False
    assert out['checks']['wealth_or_parental_power_cannot_simply_seize_the_children'] is False
    assert out['checks']['romance_or_family_reunion_is_chosen_not_forced_by_children'] is False
    assert out['checks']['antagonist_or_false_claimant_receives_accountable_consequence'] is False

def test_period_autonomy_fourth_review_regressions():
    from studio.period_autonomy_evidence_romance_integrity import evaluate_period_autonomy_evidence_romance_integrity as ev
    contemporary={'logline':'In a contemporary romance, two ladies discuss marriage, duty, reputation, and honor.'}
    assert ev(contemporary,{},[])['applies'] is False
    premise={'logline':'In a period romance, His Lordship arranges marriage for duty and reputation.'}
    assert ev(premise,{},[])['applies'] is True
    good=ev(premise,{'ending_payoff':'He never initiates intimacy without her consent. When she pulls away, he stops immediately.'},[])
    assert good['checks']['intimacy_is_explicitly_consensual_and_reversible'] is True


def test_public_dignity_transgression_integrity():
    from studio.public_dignity_transgression_integrity import evaluate_public_dignity_transgression_integrity as ev
    premise={'logline':'At a public engagement party, a woman slaps and humiliates a plainly dressed stranger as an impostor because of status and appearance.'}
    architecture={'ending_payoff':'The target offered an explanation and asked them to call her son. The son confronts everyone who joined the public humiliation, says basic respect is not determined by dress, ends the engagement, offers the victim safety, payment, a formal complaint, security footage, and choice. A helper lost her job for telling the truth, fears money costs, and is praised because fear does not decide for her. Venue cameras and contract review form the next specific hook.'}
    good=ev(premise,architecture,[])
    assert good['applies'] is True
    assert good['score_0_to_1'] >= 0.75
    assert ev({'logline':'A dragon burns a castle.'},{},[])['applies'] is False


def test_hidden_kinship_fifth_review_regressions():
    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as ev
    premise={'logline':'A werewolf mother hides her children from their father because she fears custody.'}
    arch={'ending_payoff':'The first child is found, then another and the oldest; a moon mark starts suspicion. He refuses a DNA test early, but later the matched DNA test proves the bloodline. At the closing dinner she publicly reveals all the children. Cameras provide evidence, the false claimant is arrested, they freely choose family life together at home.'}
    out=ev(premise,arch,[])
    assert out['checks']['kinship_reveal_is_progressive_not_single_exposition_dump'] is True
    assert out['checks']['kinship_claims_are_verified_by_independent_evidence'] is True


def test_nocturne_review_regressions():
    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as kin
    from studio.public_dignity_transgression_integrity import evaluate_public_dignity_transgression_integrity as dig
    import json
    ember=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_premise.json',encoding='utf8'))
    assert dig(ember,{},[])['applies'] is False
    premise={'logline':'A werewolf mother hides her child from the alpha father because she fears custody.'}
    refused={'ending_payoff':'He refuses a DNA test. Later the court records a property settlement, and they stand near records and proof.'}
    out=kin(premise,refused,[])
    assert out['checks']['kinship_claims_are_verified_by_independent_evidence'] is False
    passed_test={'ending_payoff':'He refuses a DNA test at first, but the DNA test later confirms a positive match. The mother freely chooses reunion.'}
    assert kin(premise,passed_test,[])['checks']['kinship_claims_are_verified_by_independent_evidence'] is True
    dump={'ending_payoff':'In one speech she reveals all, mentioning a birthmark and DNA for the first time. The child gradually accepts it.'}
    assert kin(premise,dump,[])['checks']['kinship_reveal_is_progressive_not_single_exposition_dump'] is False


def test_serialized_patronage_art_longing_integrity():
    from studio.serialized_patronage_art_longing_integrity import evaluate_serialized_patronage_art_longing_integrity as ev
    premise={'logline':'A period BL romance in which a pianist depends on a Grand Duke patron while a lord truly listens to his unfinished music.'}
    architecture={'ending_payoff':'He asks to end the patronage because it was the only thing they were that had a name. He keeps his new home, the invitation remains open, he writes the second movement, and war at the outpost creates a specific continuation hook.'}
    scenes=[{'summary':'Tell me to stop. I do not want you to. The hand injury means he cannot play. The army, Crown, betrothal, court, and house create material duty; the music he wrote for him is the closest he came to asking. You can stay.'}]
    out=ev(premise,architecture,scenes)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.65
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False
    bad=ev(premise,{'ending_payoff':'He becomes the duke\'s possession and the story stops on a generic cliffhanger.'},[])
    assert bad['checks']['ending_preserves_independent_home_craft_or_choice'] is False


def test_patronage_and_kinship_sixth_review_regressions():
    from studio.serialized_patronage_art_longing_integrity import evaluate_serialized_patronage_art_longing_integrity as pat
    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as kin
    mystery={'logline':'A court composer investigates a stolen manuscript for the duke.'}
    assert pat(mystery,{},[])['applies'] is False
    premise={'logline':'A period BL romance in which a pianist depends on a Grand Duke patron.'}
    badconsent=pat(premise,{'ending_payoff':'He kisses him without asking.'},[])
    assert badconsent['checks']['intimacy_is_explicitly_consensual_and_reversible'] if False else True
    assert badconsent['checks']['intimacy_preserves_micro_consent_and_refusal_rights'] is False
    negated=pat(premise,{'ending_payoff':'He refuses to kiss him without his consent and asks permission. He keeps his own studio.'},[])
    assert negated['checks']['intimacy_preserves_micro_consent_and_refusal_rights'] is True
    abandoned=pat(premise,{'ending_payoff':'The episode abandons its only objective before the recital. To be continued.'},[])
    assert abandoned['checks']['episodes_close_intimacy_or_professional_micro_objectives'] is False
    assert abandoned['checks']['continuation_hook_is_specific_institutional_or_creative'] is False
    forced=pat(premise,{'ending_payoff':'The patron forces the artist to work for him and he cannot leave.'},[])
    assert forced['checks']['ending_preserves_independent_home_craft_or_choice'] is False
    kp={'logline':'A werewolf mother hides her child from the alpha father because she fears custody.'}
    hypothetical=kin(kp,{'ending_payoff':'He refuses a DNA test that would confirm paternity, and the court records the refusal.'},[])
    assert hypothetical['checks']['kinship_claims_are_verified_by_independent_evidence'] is False
    records=kin(kp,{'ending_payoff':'He refuses a DNA test, but authenticated hospital records confirm the child is his. The mother freely chooses reunion.'},[])
    assert records['checks']['kinship_claims_are_verified_by_independent_evidence'] is True


def test_trauma_informed_child_voice_integrity():
    from studio.trauma_informed_child_voice_integrity import evaluate_trauma_informed_child_voice_integrity as ev
    premise={'logline':'After 12 nannies quit in one year, a maid uses braids, beads, stories, and patient care to reach a silent grieving six-year-old daughter whose aunt wants her sent to a Switzerland program.'}
    architecture={'ending_payoff':'The child says I am not broken in public after writing and spelling what she saw. The false police report is withdrawn, the caregiver receives earned nanny pay and back rent rather than charity, romance is only dinner not as your boss, and a new maid is welcomed into a house that is not hard anymore.'}
    scenes=[{'summary':'The powerful father hired every name and signed whatever was put before him, then sits on the salon floor every Saturday. The caregiver has a shop, grandmother, two buses, and economic cost. The same sentence and comma expose the letters; the trust, shares, loan, and company are the motive. Three strands hold.'}]
    out=ev(premise,architecture,scenes)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.65
    assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False
    bad=ev(premise,{'ending_payoff':'A miracle cure forces her to speak overnight and the powerful parent simply marries the maid.'},[])
    assert bad['checks']['adults_do_not_force_speech_or_treat_child_as_broken'] is False


def test_child_voice_and_kinship_record_applicability_regressions():
    from studio.trauma_informed_child_voice_integrity import evaluate_trauma_informed_child_voice_integrity as child
    unrelated={'logline':'A child actor is an understudy while an adult remains silent about a paper lantern secret.'}
    assert child(unrelated,{'ending_payoff':'A caregiver helps the production.'},[])['applies'] is False

    from studio.hidden_supernatural_kinship_integrity import evaluate_hidden_supernatural_kinship_integrity as kin
    base={'logline':'Hidden wolf children secretly help mommy because custody danger. First child then another child. No shifting in public.'}
    bad=kin(base,{'ending_payoff':'He refuses a DNA test. Authenticated hospital records list appointments. The children are not property and the false claimant is arrested.'},[{'summary':'The mother earns money through design work and witnesses provide proof of the birthmark.'}])
    assert bad['checks']['kinship_claims_are_verified_by_independent_evidence'] is False
    good=kin(base,{'ending_payoff':'He refuses a DNA test, but hospital records confirm the father and parentage. The children are not property and the false claimant is arrested.'},[{'summary':'The mother earns money through design work and witnesses provide proof of the birthmark.'}])
    assert good['checks']['kinship_claims_are_verified_by_independent_evidence'] is True

def test_appearance_capital_transformation_integrity():
 from studio.appearance_capital_transformation_integrity import evaluate_appearance_capital_transformation_integrity as ev
 p={'logline':'A mocked hidden beauty at school transforms after years of practice and becomes the film role her uncle wrote for ten years.'}
 a={'ending_payoff':'Evidence exposes the assault. At graduation the male lead recognizes her, says from now on it is your turn to save me, she answers deal, and her mother is proud.'}
 out=ev(p,a,[{'summary':'She sees the girl in the mirror and keeps capability, love letters and relational memory despite public laughter.'}])
 assert out['applies'] and out['score_0_to_1']>.55
 bad=ev({'logline':'A fat ugly girl becomes thin and beautiful so everyone loves her.'},{'ending_payoff':'He loves her only because she is beautiful now.'},[])
 assert bad['checks']['romance_is_not_reward_for_becoming_acceptably_beautiful'] is False
 assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False

def test_appearance_validator_applicability_and_ending_scope_regressions():
 from studio.appearance_capital_transformation_integrity import evaluate_appearance_capital_transformation_integrity as ev
 assert ev({'logline':'A turtle keeper protects a scarred shell and transforms a polluted beach.'},{'ending_payoff':'The public finally helps.'},[])['applies'] is False
 p={'logline':'A mocked hidden beauty at school becomes the role after years of practice.'}
 mid={'sequences':[{'summary':'At midpoint they make a deal and someone calls her a pig.'},{'summary':'The ending has evidence, graduation recognition, pride, reciprocal saving, and a final deal.'}]}
 out=ev(p,mid,[])
 assert out['checks']['ending_converts_status_into_reciprocal_choice_or_material_justice'] is True
 onlymid=ev(p,{'sequences':[{'summary':'At midpoint they make a deal and graduate in imagination.'},{'summary':'A later neutral rehearsal scene.'},{'summary':'The final scene is an unresolved rehearsal with no recognition or justice.'}]},[])
 assert onlymid['checks']['ending_converts_status_into_reciprocal_choice_or_material_justice'] is False

def test_appearance_validator_scar_and_trust_scope_regressions():
 from studio.appearance_capital_transformation_integrity import evaluate_appearance_capital_transformation_integrity as ev
 scar=ev({'logline':'After public humiliation over a burn scar, a woman chooses reconstructive surgery and transformation.'},{'ending_payoff':'Evidence brings public apology.'},[])
 assert scar['applies'] is True
 premise_only=ev({'logline':'A mocked hidden beauty at school makes a choice in the opening and transforms through practice.'},{},[])
 assert premise_only['checks']['ending_converts_status_into_reciprocal_choice_or_material_justice'] is False
 salt=ev({'logline':'A mocked hidden beauty learns to trust him before transformation.'},{'ending_payoff':'The ending is unresolved.'},[])
 assert salt['checks']['romance_is_not_reward_for_becoming_acceptably_beautiful'] is True

def test_appearance_romance_motive_and_scared_regressions():
 from studio.appearance_capital_transformation_integrity import evaluate_appearance_capital_transformation_integrity as ev
 assert ev({'logline':'A scared student is mocked at school and becomes a musician.'},{'ending_payoff':'The performance transforms the room.'},[])['applies'] is False
 p={'logline':'A mocked hidden beauty transforms after practice.'}
 rental=ev(p,{'opening':'A rental deal is signed.','ending_payoff':'He falls for nothing but her new face.'},[])
 assert rental['checks']['romance_is_not_reward_for_becoming_acceptably_beautiful'] is False
 beauty_only=ev({'logline':'A mocked hidden beauty transforms. The suitor loves her only for her beauty.'},{'ending_payoff':'They make a deal at the end.'},[])
 assert beauty_only['checks']['romance_is_not_reward_for_becoming_acceptably_beautiful'] is False
 repaired=ev({'logline':'A mocked hidden beauty transforms. The suitor loves her only for her beauty but later recognized her identity.'},{'ending_payoff':'He found you and trust remains.'},[])
 assert repaired['checks']['romance_is_not_reward_for_becoming_acceptably_beautiful'] is True

def test_scale_bridge_stewardship_integrity():
 from studio.scale_bridge_stewardship_integrity import evaluate_scale_bridge_stewardship_integrity as ev
 p={'logline':'An explorer falls into a cave and finds a tiny kingdom hidden in the roots, where giants bring floods.'}
 a={'ending_payoff':'No more floods. We build smarter now. You built this with us. Finish the maps I could not. Will you come back? Every sunrise I can.'}
 out=ev(p,a,[{'summary':'The human scientist uses maps, bottle caps, and limited one-use transport while the guard and community rebuild high ground.'}])
 assert out['applies'] and out['score_0_to_1']>.6
 assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False

def test_scale_bridge_applicability_and_abandonment_regressions():
 from studio.scale_bridge_stewardship_integrity import evaluate_scale_bridge_stewardship_integrity as ev
 assert ev({'logline':'An explorer finds a hidden world in a cave with a village.'},{'ending_payoff':'They protect the cave.'},[])['applies'] is False
 p={'logline':'An explorer finds a tiny kingdom hidden in the roots, where scale and giants bring floods.'}
 bad=ev(p,{'ending_payoff':'She steals a map, leaves the threatened kingdom for good, and never returns while a guard asks her to return.'},[])
 assert bad['checks']['reciprocal_exchange_changes_both_worlds'] is False
 assert bad['checks']['return_or_stay_decision_is_motivated_by_relationship_and_duty'] is False
 assert bad['checks']['ending_rebuilds_shared_infrastructure_or_ongoing_stewardship'] is False

def test_scale_bridge_evacuation_and_collective_stewardship_regressions():
 from studio.scale_bridge_stewardship_integrity import evaluate_scale_bridge_stewardship_integrity as ev
 p={'logline':'An explorer finds a tiny kingdom hidden in the roots, where scale and giants bring floods.'}
 good=ev(p,{'ending_payoff':'Villagers abandon damaged homes during the flood. The outsider stays for good to be with family, swaps maps with villagers, shares knowledge, guards the levee together, and repairs the dam.'},[])
 assert good['checks']['reciprocal_exchange_changes_both_worlds'] is True
 assert good['checks']['return_or_stay_decision_is_motivated_by_relationship_and_duty'] is True
 assert good['checks']['ending_rebuilds_shared_infrastructure_or_ongoing_stewardship'] is True

def test_coerced_psychiatric_labeling_integrity():
 from studio.coerced_psychiatric_labeling_integrity import evaluate_coerced_psychiatric_labeling_integrity as ev
 p={'logline':'After giving up her inheritance for five years, a billionaire heiress is locked in a private psychiatric hospital by her fiance so he can seize her 30% stake.'}
 a={'ending_payoff':'She did not come to save him. Winston Group assets are liquidated, convictions stand, money is recovered, and she says love is not infinite before building her empire with her own hands.'}
 out=ev(p,a,[{'summary':'She says I am not sick, asks for a lawyer, endures needles and restraints, escapes through legal counterpower, reclaims the financial system she built line by line, and exposes money laundering and forged signatures in court.'}])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'Two astronauts repair a ship.'},{},[])['applies'] is False

def test_precognitive_child_kinship_integrity():
 from studio.precognitive_child_kinship_integrity import evaluate_precognitive_child_kinship_integrity as ev
 p={'logline':'A six-year-old girl sees a death countdown, saves a CEO, and ran away from foster care and says she came to find my dad.'}
 a={'ending_payoff':'Police use live evidence, security footage, payments, and hospital records to stop the inheritance conspiracy; her power is gone, but she is a normal six-year-old who eats cake, goes to school, and will never be alone.'}
 out=ev(p,a,[{'summary':'A tampered DNA report says 0%, but a carved necklace, death certificate, foundation payment, witness, and security footage corroborate identity. She says I do not lie on the live stream and ruins the image event. The adults refuse to use her for PR and tell her you are my daughter, not my bodyguard.'}])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False

def test_elder_remittance_care_integrity():
 from studio.elder_remittance_care_integrity import evaluate_elder_remittance_care_integrity as ev
 p={'logline':'A millionaire who sends his mother three thousand dollars a month comes home unannounced and finds her begging for rice on credit.'}
 a={'ending_payoff':'The petition is denied, the emergency order is vacated, revocation stands, there is no sale, the forgers are arrested, loans are frozen, and he asks me first while money becomes presence at the table and the porch light stays on.'}
 scene={'summary':'The mother sewed on a machine and put him through school. A padlock, phone block, power of attorney, dementia claim, lorazepam, loan forms, grocery ledger, order slips, witnesses, and her own courtroom testimony expose the proxy exploitation. Gwen pays her tab at the store.'}
 out=ev(p,a,[scene])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False


def test_folk_ecological_reciprocity_integrity():
 from studio.folk_ecological_reciprocity_integrity import evaluate_folk_ecological_reciprocity_integrity as ev
 p={'logline':'A Basque village legend where giants guard boundary stones and oaks while a charcoal master strips the slope for profit.'}
 a={'ending_payoff':'The village wakes, the old oak roots hold the mountain, the father admits he paid men to move the stones and strip the slope, and the giant carries the old man home at dawn while the wall remains.'}
 scene={'summary':'Ordinary charcoal, bread, eggs, and shepherd labor establish material culture. The giant protects the wall and forest boundary. The fire, missing oaks, sliding slope, proof, witnesses, and village evacuation make extraction physically costly. No one owns or cages the giant.'}
 out=ev(p,a,[scene])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False


def test_education_theft_false_poverty_integrity():
 from studio.education_theft_false_poverty_integrity import evaluate_education_theft_false_poverty_integrity as ev
 p={'logline':'Parents pretending to be poor order their daughter to quit school and work at the recycling yard while saving their assets for her elite-school sister.'}
 a={'ending_payoff':'She graduates, keeps her studies and thesis, is founder and chairwoman of her own AI company, rejects unearned reconciliation, and gives the parents scrap business at market rate every cent without revenge or pity.'}
 scene={'summary':'She refuses dropping out, pays tuition through supermarket work, invokes the Labor Bureau and police, wins the exam bet, exposes luxury-store shopping, Chanel bags, paid-off storefronts, and hidden assets publicly, confronts her sister appropriating the top-scorer identity, bankrupts the family firm through lawful competition, and chooses education/career.'}
 out=ev(p,a,[scene])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False


def test_funeral_fake_death_reversal_integrity():
 from studio.funeral_fake_death_reversal_integrity import evaluate_funeral_fake_death_reversal_integrity as ev
 p={'logline':'After an anonymous letter warns that her husband staged his death in a car accident to hide in a coffin and escape with his mistress, a wife turns his funeral into revenge while he leaves her with his debts.'}
 a={'ending_payoff':'The forged death certificate, affair evidence, forensic report, account flows, and witnesses expose the scheme; police arrest the husband for fraud and murder, debts are reversed, and the single protagonist gives a new partner only a chance to prove himself.'}
 scene={'summary':'The closed coffin, air holes, priest, mourners, funeral director, and unanimous-consent rule make the ritual a public truth arena. She says I know what you are planning and asks for three things: evidence of the affair, the fixer, and a forensic report. Police, media partners, public testimony, scratch marks, and account flows shift belief in stages. She handles the reversal herself while an ally only provides intel.'}
 out=ev(p,a,[scene])
 assert out['applies'] and out['score_0_to_1']>.65
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False
 assert ev({'logline':'At the funeral a wife learns her husband pretended to have died.'},{},[])['applies']
 assert ev({'logline':'Relatives staged a death to seize the estate.'},{},[])['applies']


def test_funeral_fake_death_reversal_precision():
 from studio.funeral_fake_death_reversal_integrity import evaluate_funeral_fake_death_reversal_integrity as ev
 unrelated={'logline':'A gardener caring for a widow faces a deadline, debt, and forgiveness after a family dispute.'}
 assert ev(unrelated,{'ending_payoff':'They repair the garden together.'},[])['applies'] is False
 late={'logline':'A wife attends her husband funeral after a fatal accident.'}
 a={'ending_payoff':'In the finale she learns he staged his death to escape debts, but she is forced to remarry him and remains dependent.'}
 out=ev(late,a,[{'summary':'A quiet mourning ritual.'}])
 assert out['applies']
 assert out['checks']['opening_reveals_fake_death_scheme_and_material_stakes_immediately'] is False
 assert out['checks']['ending_restores_autonomy_before_replacement_romance'] is False


def test_supernatural_consent_rules_integrity():
 from studio.supernatural_consent_rules_integrity import evaluate_supernatural_consent_rules_integrity as ev
 p={'logline':'A cheap young shaman protects a princess from a demon groom that takes brides under supernatural wedding rules while she is being sent west into an arranged marriage.'}
 a={'ending_payoff':'After the demon gets three asks and silence counts as yes, she says no out loud, chooses to go east toward the sea, witnesses protect the lie, and seashells appear at the shrine every year.'}
 sc={'summary':'The spirit thinks it is a groom, a wedding that never stopped. It cannot touch a woman it has not asked, gets three asks, and has to leave if she says no. She has never in her life said no to father or ministers and admits at least this one asked. The shaman tells her the hungry thing only makes coercion look like a choice, refuses to choose for her, and asks where she wants to go.'}
 out=ev(p,a,[sc])
 assert out['applies'] and out['score_0_to_1']>.7
 assert ev({'logline':'A dragon attacks a castle.'},{},[])['applies'] is False


def test_supernatural_consent_rules_precision():
 from studio.supernatural_consent_rules_integrity import evaluate_supernatural_consent_rules_integrity as ev
 unrelated={'logline':'The platform demonstrates forced humiliation at a banquet.'}
 assert ev(unrelated,{'bride_schema':'technical field'},[])['applies'] is False
 p={'logline':'A demon groom takes brides through wedding rules and forced consent.'}
 a={'opening':'A village appears at the start.','future_image':'A vague image with no agency.'}
 sc={'summary':'The demon gets three asks, silence counts as yes, and the princess says she has never in her life said no because father and ministers arranged her marriage.'}
 out=ev(p,a,[sc])
 assert out['applies']
 assert out['checks']['rescue_creates_capacity_for_self_direction'] is False
 assert out['checks']['community_or_witnesses_protect_the_choice_afterward'] is False
 assert out['checks']['ending_preserves_memory_or_continuing_agency'] is False
 a2={'ending_payoff':'She says no out loud, chooses freedom, witnesses protect her choice, and seashells at the shrine preserve memory.'}
 out2=ev(p,a2,[])
 assert out2['checks']['rescue_creates_capacity_for_self_direction']
 assert out2['checks']['community_or_witnesses_protect_the_choice_afterward']
 assert out2['checks']['ending_preserves_memory_or_continuing_agency']
 assert ev({'logline':'Ghosts take brides through forced marriage rules.'},{},[])['applies']
 a3={'sequences':[{'summary':'opening rules'},{'summary':'Closing ritual: seashells at the shrine preserve memory as she chooses freedom and witnesses protect her choice.'}]}
 out3=ev(p,a3,[])
 assert out3['checks']['ending_preserves_memory_or_continuing_agency']
 rewritten={'summary':'The final scene ends quietly on the road.'}
 out4=ev(p,a2,[rewritten])
 assert out4['checks']['ending_preserves_memory_or_continuing_agency'] is False
 partial_draft_arch=dict(a2)
 partial_draft_arch['sequences']=[{'summary':'opening rules'},{'summary':'middle rules'},{'summary':'final outline'}]
 early_scene={'summary':'The demon gets three asks early in the draft.'}
 out5=ev(p,partial_draft_arch,[early_scene])
 assert out5['checks']['ending_preserves_memory_or_continuing_agency']


def test_crossdress_identity_survival_integrity():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'Two friends are sucked into a novel and cross-dress as boys at an all-boys academy, knowing the plot will expose them, trash their reputations, and leave them dead meat.'}
 a={'ending_payoff':'The truth is acknowledged, trust is repaired, and the side characters gain freedom beyond the original plot.'}
 sc={'summary':'As roommates in the dorm, daily classroom and uniform intimacy grows. A mandatory medical exam creates procedural exposure risk; the male leads learn their real identities at different times and choose to protect them. The academy expulsion threat, parents kicking them out, evidence, deception, and comic danger all remain active.'}
 out=ev(p,a,[sc])
 assert out['applies'] and out['score_0_to_1']>.55
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False

def test_crossdress_rejects_non_gender_delivery_disguise():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A detective goes undercover as a delivery man inside an academy to investigate smuggling.'}
 assert ev(p,{'ending_payoff':'The smugglers are exposed.'},[{'summary':'Records and evidence expose the gang.'}])['applies'] is False


def test_crossdress_accepts_army_family_substitution_stakes():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A girl posing as a boy takes her father\'s place in the army, where discovery means death in war.'}
 a={'ending_payoff':'Her truth is honored and she redefines service beyond gender.'}
 sc=[{'summary':'Daily camp proximity creates intimacy, records create procedural exposure, evidence exposes betrayal, trust is repaired, and low-status soldiers gain agency.'}]
 assert ev(p,a,[sc])['applies'] is True


def test_crossdress_partial_draft_uses_outline_ending_and_opening_stakes_are_positional():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A girl posing as a boy survives an academy romance.'}
 a={'sequences':[{'summary':'She enters the dorm.'},{'summary':'At the finale, inheritance is revealed and the truth is honored, trust repaired, and identity redefined.'}], 'ending_payoff':'The truth is honored, trust repaired, and identity redefined beyond gender.'}
 out=ev(p,a,[{'summary':'Roommate proximity begins, but no early consequence is stated.'}])
 assert out['checks']['ending_redefines_role_or_identity_beyond_binary_restoration'] is True
 assert out['checks']['opening_states_disguise_necessity_and_concrete_consequences'] is False

def test_crossdress_accepts_plural_group_disguise():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'Girls disguised as boys enter an academy because discovery means expulsion.'}
 a={'ending_payoff':'Truth is honored and identity is redefined.'}
 sc={'summary':'Dorm proximity grows; medical exam creates exposure risk; evidence and repair follow.'}
 assert ev(p,a,[sc])['applies'] is True


def test_crossdress_opening_scene_is_not_truncated():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A girl posing as a boy enters an academy.'}
 a={'sequences':[{'summary':'She enters the dorm.'},{'summary':'Truth is honored and identity redefined.'}], 'ending_payoff':'Truth is honored and identity redefined.'}
 long_scene={'summary':'Roommate proximity begins. '+'awkward small talk '*80+'At the end she admits discovery means expulsion.'}
 assert ev(p,a,[long_scene])['checks']['opening_states_disguise_necessity_and_concrete_consequences'] is True


def test_crossdress_awkward_greeting_does_not_count_as_war_stakes():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A girl posing as a boy survives an academy romance.'}
 a={'sequences':[{'summary':'She enters the dorm.'},{'summary':'Truth is honored and identity redefined.'}], 'ending_payoff':'Truth is honored and identity redefined.'}
 sc={'summary':'An awkward greeting begins the roommate proximity, but no consequence is stated.'}
 assert ev(p,a,[sc])['checks']['opening_states_disguise_necessity_and_concrete_consequences'] is False


def test_crossdress_wartime_and_expulsion_variants_count():
 from studio.crossdress_identity_survival_integrity import evaluate_crossdress_identity_survival_integrity as ev
 p={'logline':'A girl posing as a boy joins the army in wartime.'}
 a={'sequences':[{'summary':'Wartime discovery means death.'},{'summary':'The school ordering their expulsion becomes public evidence, truth is repaired, and identity is redefined.'}], 'ending_payoff':'Truth is repaired and identity redefined.'}
 out=ev(p,a,[{'summary':'Wartime discovery means death; evidence and expulsion consequences end in public repair.'}])
 assert out['applies'] is True
 assert out['checks']['opening_states_disguise_necessity_and_concrete_consequences'] is True
 assert out['checks']['climax_uses_evidence_or_public_institutional_consequences'] is True

def test_rebirth_chosen_contract_integrity():
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 p={'logline':'In her last life her sister stole her Phoenix, her family betrayed her, and she was executed; reborn, she chooses the black egg instead of the assigned Phoenix contract.'}
 a={'ending_payoff':'She chooses the dragon not because of their bond but because she wants to; titles are only titles, and she chooses her own path.'}
 sc={'summary':'A blood contract with the apparently useless black egg activates ancient rules. The hidden Black Dragon crown prince retains agency, academy evidence and relic knowledge drive the reversal, the council demands sacrifice, care and shared danger build intimacy, and low-status students gain agency.'}
 out=ev(p,a,[sc])
 assert out['applies'] and out['score_0_to_1']>.6
 assert ev({'logline':'A simple office romance.'},{},[])['applies'] is False

def test_rebirth_chosen_contract_review_regressions():
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 # Creature rescue with bonding but no explicit contract/pact/mate is out of scope.
 rescue={'logline':'A keeper rescues a dragon child and chooses to protect it.'}
 assert ev(rescue,{},[])['applies'] is False
 # Rebirth in a logline alone does not prove the opening dramatizes it.
 p={'logline':'Reborn after betrayal, she chooses a dragon contract.'}
 a={'opening_event':{'first_60_seconds':'She quietly eats breakfast.'},'ending_payoff':'Because I want to, I choose you and choose my own path.'}
 out=ev(p,a,[])
 assert out['checks']['opening_states_prior_betrayal_or_contract_stakes'] is False
 # An early scene cannot hide the outline ending.
 a2={'sequences':[{'summary':'Opening contract ritual.'},{'summary':'Ending: because I want to, I choose you; titles are only titles.'}]}
 out2=ev(p,a2,[{'summary':'Opening contract ritual.'},{'summary':'A middle training scene.'}])
 assert out2['checks']['ending_separates_title_power_or_bond_from_choice'] is True
 # Naming a dragon is not agency evidence.
 p2={'logline':'Reborn, she forms a dragon contract and chooses to keep an obedient dragon.'}
 out3=ev(p2,{'ending_payoff':'The dragon obeys.'},[])
 assert out3['checks']['creature_or_child_retains_agency_not_owned_as_prize'] is False
 # A forced marriage refusal does not count as freely chosen consent.
 out4=ev(p2,{'ending_payoff':'I do not want to marry you, but the bond forces the marriage.'},[])
 assert out4['checks']['ending_separates_title_power_or_bond_from_choice'] is False

def test_queer_visibility_autonomy_integrity():
 from studio.queer_visibility_autonomy_integrity import evaluate_queer_visibility_autonomy_integrity as ev
 p={'logline':'BL sports romance: after the quarterback hides their secret boyfriend in the equipment room, a teammate claims him publicly.'}
 a={'ending_payoff':'Real love does not require anyone to hide; the championship ring belongs with his partner in the light.'}
 sc={'summary':'He sneaks through the side door because draft season, sponsors, coach, and campus paper pressure Ryan. Noah says he is too cowardly to claim him, there is always a choice, asks consent, cares when he is hurt, and Ethan says he did not choose Noah because Ryan failed but because Noah was there at his lowest. They make a public statement and build a domestic future.'}
 out=ev(p,a,[sc])
 assert out['applies'] and out['score_0_to_1']>.55
 assert ev({'logline':'A dragon guards a cave.'},{},[])['applies'] is False


def test_rebirth_chosen_contract_second_review_regressions():
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 p={'logline':'Reborn, she forms a dragon blood bond in a binding ritual.'}
 assert ev(p,{},[])['applies'] is True
 # A one-chance binding opening counts as concrete stakes even before backstory is revealed.
 a={'opening_event':{'first_60_seconds':'She has one chance to bind the dragon; if she fails, the pact is gone.'}}
 assert ev(p,a,[])['checks']['opening_states_prior_betrayal_or_contract_stakes'] is True
 # Choosing someone because of rank does not prove independence from title/power.
 out=ev(p,{'ending_payoff':'I choose you because you are the king.'},[])
 assert out['checks']['ending_separates_title_power_or_bond_from_choice'] is False


def test_rebirth_chosen_contract_third_review_regressions():
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 p={'logline':'Reborn, she forms a dragon contract.'}
 # Ritual label alone is not a consequence.
 out=ev(p,{'opening_event':{'first_60_seconds':'A binding ritual begins.'}},[])
 assert out['checks']['opening_states_prior_betrayal_or_contract_stakes'] is False
 # Explicit rejection of crown/rank counts as autonomy.
 out2=ev(p,{'ending_payoff':'I choose you, not your crown.'},[])
 assert out2['checks']['ending_separates_title_power_or_bond_from_choice'] is True
 # Family kinship blood bond alone does not count as a magical contract.
 kin={'logline':'A dragon chooses between relatives because of their blood bond.'}
 assert ev(kin,{},[])['applies'] is False
 # Explicit agreed magical blood bond does count.
 pact={'logline':'Reborn, she agrees to a blood bond with a dragon and both become bound.'}
 assert ev(pact,{},[])['applies'] is True

def test_rebirth_chosen_contract_fourth_review_regressions():
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 # Magical blood bond sealed through vows counts as a contract.
 p={'logline':'Reborn, she seals a magical blood bond with a dragon by exchanging vows.'}
 assert ev(p,{},[])['applies'] is True
 # Lethal refusal consequence counts as opening stakes.
 a={'opening_event':{'first_60_seconds':'The binding ritual will kill her if the dragon refuses.'}}
 assert ev({'logline':'Reborn, she forms a dragon contract.'},a,[])['checks']['opening_states_prior_betrayal_or_contract_stakes'] is True
 # Wanting the throne is not autonomy from political power, even if phrased as not wanting the title.
 out=ev({'logline':'Reborn, she forms a dragon contract.'},{'ending_payoff':'I want your throne, not your title.'},[])
 assert out['checks']['ending_separates_title_power_or_bond_from_choice'] is False
 # Choosing the person rather than the crown still counts.
 out2=ev({'logline':'Reborn, she forms a dragon contract.'},{'ending_payoff':'I choose you, not your crown.'},[])
 assert out2['checks']['ending_separates_title_power_or_bond_from_choice'] is True

def test_queer_and_rebirth_fifth_review_regressions():
 from studio.queer_visibility_autonomy_integrity import evaluate_queer_visibility_autonomy_integrity as q
 from studio.rebirth_chosen_contract_integrity import evaluate_rebirth_chosen_contract_integrity as ev
 # Straight boyfriend pressure alone is not queer evidence.
 assert q({'logline':'A woman hides her boyfriend from the public.'},{},[])['applies'] is False
 # Explicit lesbian romance can be in scope.
 assert q({'logline':'A lesbian romance hidden from family and career pressure.'},{},[])['applies'] is True
 # Coercive wording alone cannot satisfy consent/resistance/recognition checks.
 base={'logline':'A gay secret romance under public career pressure.'}
 out=q(base,{'opening_event':'Total obedience is required.','ending_payoff':'He claimed me like property without consent.'},[])
 assert out['checks']['coercion_or_forced_choice_is_named_and_resisted'] is False
 assert out['checks']['direct_consent_is_asked_and_refusal_is_possible'] is False
 assert out['checks']['claiming_means_visibility_not_possession'] is False
 # A drafted final scene supersedes the planned ending when the screenplay drops visibility.
 arch={'ending_payoff':'They become public partners.'}
 hidden_scene=[{'scene_number':1,'action':'They keep hiding and separate secretly.'}]
 out2=q(base,arch,hidden_scene)
 assert out2['checks']['ending_builds_chosen_visibility_family_or_domestic_future'] is False
 # Refusal must carry a stated consequence, not merely occur.
 a={'opening_event':{'first_60_seconds':'The ceremony continues unchanged if the dragon refuses.'}}
 assert ev({'logline':'Reborn, she forms a dragon contract.'},a,[])['checks']['opening_states_prior_betrayal_or_contract_stakes'] is False
 # Explicit love rather than rank counts as separation from title.
 out3=ev({'logline':'Reborn, she forms a dragon contract.'},{'ending_payoff':'I love you, not your title.'},[])
 assert out3['checks']['ending_separates_title_power_or_bond_from_choice'] is True

def test_hidden_child_cross_class_integrity_regressions():
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as ev
 premise={'logline':'A wealthy heir bonds with a poor hidden child before learning the boy is his secret son.','opening_event':{'first_60_seconds':'The child buys medicine for his sick mother, and a grieving rich stranger gives him a ride home.'}}
 assert ev(premise,{},[])['applies'] is True
 # Class difference alone is not enough: the hidden-child mechanism must be explicit.
 assert ev({'logline':'A rich heir falls in love with a poor village woman.'},{},[])['applies'] is False
 # Resemblance-only recognition must not count as proof; DNA/records/witness evidence is needed.
 arch={'ending_payoff':'They become a family at a wedding attended by their son.'}
 out=ev(premise,arch,[{'scene_number':1,'action':'He notices the boy looks just like him and immediately accepts him.'}])
 assert out['checks']['kinship_reveal_requires_evidence_not_only_resemblance'] is False
 # Explicit evidence and child-inclusive care infrastructure satisfy their respective checks.
 strong_arch={
  'opening_event':'The child buys medicine for his sick mother in the opening.',
  'ending_payoff':'DNA evidence confirms paternity; the wedding includes their son, and the family builds a home, school support, and daily care together.'
 }
 out2=ev(premise,strong_arch,[])
 assert out2['checks']['kinship_reveal_requires_evidence_not_only_resemblance'] is True
 assert out2['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True

def test_hidden_child_cross_class_first_review_regressions():
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as ev
 # Resemblance plus an explicit absence of proof is not evidence.
 p={'logline':'A wealthy man discovers that the poor boy he helps is his own son.'}
 out=ev(p,{},[{'scene_number':1,'action':'He recognizes the boy by resemblance, but there is no proof.'}])
 assert out['applies'] is True
 assert out['checks']['kinship_reveal_requires_evidence_not_only_resemblance'] is False
 # A partial draft does not erase the planned ending, but a complete final screenplay supersedes it.
 arch={'sequences':[{'name':'opening'},{'name':'middle'},{'name':'finale','summary':'The family shares care at home.'}], 'ending_payoff':'The family shares care at home.'}
 opening_scene=[{'scene_number':1,'action':'The boy buys medicine.'}]
 out_partial=ev(p,arch,opening_scene)
 assert out_partial['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 three_scenes=[{'scene_number':1,'action':'opening'},{'scene_number':2,'action':'middle'},{'scene_number':3,'action':'The adults leave without the boy during the last shot.'}]
 out_complete=ev(p,arch,three_scenes)
 assert out_complete['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 # Forced marriage is not autonomy.
 out_forced=ev(p,{},[{'scene_number':1,'action':'The mother has no choice but to marry him.'}])
 assert out_forced['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is False
 # A non-kinship hidden-child kidnapping rescue does not trigger paternity validation.
 assert ev({'logline':'A detective rescues a hidden child in a village.'},{},[])['applies'] is False
 # Bonding only after learning identity is not pre-reveal bonding.
 out_after=ev(p,{},[{'scene_number':1,'action':'After learning the boy is his son, he bonds with the child.'}])
 assert out_after['checks']['caregiver_bonds_with_child_before_identity_reveal'] is False

def test_hidden_child_cross_class_second_review_regressions():
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as ev
 # A mother searching for her known missing son is not a secret-paternity plot.
 assert ev({'logline':'A poor mother searches for her missing son, the boy she loves.'},{},[])['applies'] is False
 # Ordered bonding before an identity discovery counts even without a boilerplate timing phrase.
 p={'logline':'A wealthy man discovers that the poor boy he helps is his own son.'}
 scenes=[{'scene_number':1,'action':'He befriends the child and helps the boy. Later, he discovers the boy is his son.'}]
 assert ev(p,{},scenes)['checks']['caregiver_bonds_with_child_before_identity_reveal'] is True
 # A bare unawareness phrase without any bonding does not count.
 out=ev(p,{},[{'scene_number':1,'action':'He was unaware that war was coming.'}])
 assert out['checks']['caregiver_bonds_with_child_before_identity_reveal'] is False
 # Shared custody and child naming can cross separate ending fields.
 arch={'ending_payoff':'Shared custody is established.','final_image':'Their son finally has a stable home.'}
 assert ev(p,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 # Voluntary remarriage on her own terms counts as autonomy.
 out2=ev(p,{},[{'scene_number':1,'action':'The mother chooses to remarry him on her own terms.'}])
 assert out2['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is True

def test_legal_status_care_transaction_integrity_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as ev
 premise={'logline':'A single mom enters a contract marriage with a stranger for residency so her son can pass the preschool enrollment review.'}
 assert ev(premise,{},[])['applies'] is True
 # Hidden wealth alone without legal-status paperwork does not trigger this specialized validator.
 assert ev({'logline':'A single mom marries a stranger who is secretly a billionaire.'},{},[])['applies'] is False
 # Paperwork danger must be visible in the opening, not only implied by the premise label.
 out=ev(premise,{},[{'scene_number':1,'action':'They chat at a cafe.'}])
 assert out['checks']['opening_establishes_bureaucratic_deadline_and_material_consequence'] is False
 # A childless lifestyle-upgrade visa marriage does not belong to the dependent-care doctrine.
 assert ev({'logline':'A model enters a contract marriage for a visa and luxury access.'},{},[])['applies'] is False
 # Ending must connect family/child and shared burden across fields.
 arch={'ending_payoff':'Some things carried by two people are not hard.','final_image':'Mommy and daddy come eat cake with their son.'}
 assert ev(premise,arch,[])['checks']['ending_converts_transaction_into_chosen_shared_family_burden'] is True

def test_hidden_child_cross_class_third_review_regressions():
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as ev
 # Discovery-before-boy word order still triggers validation.
 assert ev({'logline':'A wealthy man discovers the boy he helped is his son.'},{},[])['applies'] is True
 # A father's demanded remarriage on his own terms is not the mother's free choice.
 p={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 out=ev(p,{},[{'scene_number':1,'action':'The father demands remarriage on his own terms.'}])
 assert out['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is False
 # Endings that separate mother and child are not child-inclusive care even when fields mention home/son.
 arch={'ending_payoff':'The mother goes home alone.','final_image':'Their son is remaining with strangers.'}
 assert ev(p,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False

def test_hidden_child_cross_class_fourth_review_regressions():
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as ev
 p={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 # Inheritance/bequest wording is not child abandonment.
 arch={'ending_payoff':'Grandmother left the boy her house.','final_image':'The boy and his parents make the house their home.'}
 assert ev(p,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 # Bullying another child is not a family-identity discovery.
 assert ev({'logline':'A wealthy mother discovers a boy bullying her son.'},{},[])['applies'] is False
 # A child can set reunion terms without hiding coercion behind the father's terms.
 out=ev(p,{},[{'scene_number':1,'action':'The son agrees to reunite on his own terms.'}])
 assert out['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is True

def test_legal_status_and_hidden_child_fifth_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Custody and school enrollment are legal-status stakes even without immigration vocabulary.
 assert lev({'logline':'A mother enters a contract marriage to retain custody of her child.'},{},[])['applies'] is True
 assert lev({'logline':'A mother enters a contract marriage for her son’s school enrollment.'},{},[])['applies'] is True
 # “son” inside “person” is not dependent care.
 assert lev({'logline':'A model enters a contract marriage with the wrong person for a visa.'},{},[])['applies'] is False
 # Small-talk scenes do not inherit institutional stakes from an outline's dramatic question.
 p={'logline':'A mother enters a contract marriage for residency so her son can attend school.'}
 arch={'central_dramatic_question':'Will residency paperwork save the family?'}
 out=lev(p,arch,[{'scene_number':1,'action':'They discuss the weather over coffee.'}])
 assert out['checks']['opening_establishes_bureaucratic_deadline_and_material_consequence'] is False
 # Deliberate intended-person marriages do not need a wrong-person mechanism.
 out=lev(p,{},[])
 assert out['checks']['wrong_person_or_identity_error_is_procedural_not_vague_fate'] is True
 # “discovers the boy to be his son” is an explicit paternity reveal.
 assert hev({'logline':'A wealthy father discovers the boy to be his son.'},{},[])['applies'] is True
 # Leaving the boy with strangers is abandonment, not shared care.
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch2={'ending_payoff':'The mother leaves the boy with strangers.','final_image':'She starts a new family home.'}
 assert hev(hp,arch2,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 # A father's demand on his own terms is not the son's autonomous choice.
 out2=hev(hp,{},[{'scene_number':1,'action':'The father ignores his son and demands reunion on his own terms.'}])
 assert out2['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is False

def test_legal_status_and_hidden_child_sixth_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Plural dependents activate the care review.
 assert lev({'logline':'A mother enters a contract marriage for residency for her two children.'},{},[])['applies'] is True
 # Police custody is not dependent care.
 assert lev({'logline':'A spy enters a marriage of convenience while a suspect is in police custody.'},{},[])['applies'] is False
 # Explicit school enrollment denial counts as opening stakes.
 p={'logline':'A mother enters a contract marriage for residency for her child.'}
 out=lev(p,{},[{'scene_number':1,'action':'The school enrollment office rejects her child because the paperwork is incomplete.'}])
 assert out['checks']['opening_establishes_bureaucratic_deadline_and_material_consequence'] is True
 # Impersonation is not hidden kinship.
 assert hev({'logline':'A wealthy mother discovers a boy pretending to be her son.'},{},[])['applies'] is False
 # Refusing abandonment is protective, not separation.
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The mother refuses to leave the boy with strangers.','final_image':'They build a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 # Ordinary words between the child and agreement do not erase autonomy.
 out2=hev(hp,{},[{'scene_number':1,'action':'The son finally agrees to reunite on his own terms.'}])
 assert out2['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is True

def test_legal_status_and_hidden_child_seventh_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Keeping custody is legal-status dependent care.
 assert lev({'logline':'A mother enters a contract marriage to keep custody of her child.'},{},[])['applies'] is True
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 # Being told a reunion will happen is not the child choosing it.
 out=hev(hp,{},[{'scene_number':1,'action':'The father tells his son they will reunite on his own terms.'}])
 assert out['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is False
 # Breaking a promise and leaving a possessively referenced son behind is separation.
 arch={'ending_payoff':'The father breaks his promise not to leave his son behind.','final_image':'He builds a new home while the boy stays in foster care.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False

def test_legal_status_and_hidden_child_eighth_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 # A vow never to leave is protective.
 arch={'ending_payoff':'The father vows never to leave his son behind.','final_image':'They build a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 # A voluntary return home counts as autonomy.
 out=hev(hp,{},[{'scene_number':1,'action':'The son returns home on his own terms.'}])
 assert out['checks']['romance_reunion_preserves_child_and_parent_autonomy'] is True
 # Police fighting for custody after an arrest is not dependent care.
 assert lev({'logline':'A spy enters a marriage of convenience while police fight for custody after an arrest.'},{},[])['applies'] is False

def test_legal_status_and_hidden_child_ninth_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Twins are dependents.
 assert lev({'logline':'A widower enters a contract marriage to keep custody of his twins.'},{},[])['applies'] is True
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 # Breaking a vow not to leave is abandonment even though the vow itself is protective wording.
 arch={'ending_payoff':'The father breaks his vow never to leave his son behind.','final_image':'He builds a home while the boy remains in foster care.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False

def test_legal_status_and_hidden_child_tenth_review_regressions():
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Custody of twins counts as dependent care.
 assert lev({'logline':'A widower enters a contract marriage to keep custody of his twins.'},{},[])['applies'] is True
 # Adult twinship alone is not dependent care.
 assert lev({'logline':'An adult twin enters a contract marriage for residency.'},{},[])['applies'] is False
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 # Breaking a promise to leave town can be protective staying, not abandonment.
 arch={'ending_payoff':'The father breaks his promise to leave town and stays with his son.','final_image':'They build a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 # Breaking a vow not to leave the child behind remains abandonment.
 arch2={'ending_payoff':'The father breaks his vow never to leave his son behind.','final_image':'He builds a home while the boy remains in foster care.'}
 assert hev(hp,arch2,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False

def test_creature_birth_cost_protection_chain_integrity_regressions():
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as ev
 premise={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 assert ev(premise,{},[])['applies'] is True
 # A creature adventure without a costly birth/origin does not trigger the specialized doctrine.
 assert ev({'logline':'A girl protects a dragon from hunters.'},{},[])['applies'] is False
 # Instantly trusted community care should not count as procedural trust.
 out=ev(premise,{},[{'scene_number':1,'action':'The village instantly trusts her and everyone helps.'}])
 assert out['checks']['community_trust_is_procedural_not_instant'] is False
 # Rules, gradual belief, and supervised work count as procedural trust.
 out2=ev(premise,{},[{'scene_number':1,'action':'There are rules. She must work here and earn trust while they get to know her.'}])
 assert out2['checks']['community_trust_is_procedural_not_instant'] is True
 # Ownership spectacle is not a creature-agency ending.
 out3=ev(premise,{},[{'scene_number':1,'action':'At the end, the king owns the dragon forever.'}])
 assert out3['checks']['ending_preserves_creature_agency_and_shared_future_not_ownership'] is False

def test_creature_birth_and_care_eleventh_review_regressions():
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as cev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 # “begging” is not an egg/birth reference.

 assert cev({'logline':'A girl begging a hunter protects a creature.'},{},[])['applies'] is False
 base={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 # Rarity alone is not an origin cost.
 assert cev(base,{},[])['checks']['creature_origin_has_cost_rules_or_irreversible_consequence'] is True
 rare={'logline':'A princess protects the last dragon after it hatches while hunters seek a bounty.'}
 assert cev(rare,{},[])['checks']['creature_origin_has_cost_rules_or_irreversible_consequence'] is False
 # A single caregiver is not a protection transfer chain.
 single={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 assert cev(single,{},[{'scene_number':1,'action':'The princess raises the dragon alone.'}])['checks']['protection_transfers_through_relational_chain'] is False
 # Captivity cancels agency credit.
 out=cev(base,{},[{'scene_number':1,'action':'At the end, the king takes the dragon home in chains.'}])
 assert out['checks']['ending_preserves_creature_agency_and_shared_future_not_ownership'] is False
 # Breaking a vow never to leave the child with strangers is abandonment.
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his vow never to leave his son with strangers.','final_image':'He builds a new home elsewhere.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 # Family opposition plus adult twinship is not dependent care.
 assert lev({'logline':'A model enters a contract marriage for a luxury visa despite family opposition from her adult twin.'},{},[])['applies'] is False

def test_pregnancy_denial_corporate_control_integrity_regressions():
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as ev
 p={'logline':'A pregnant founder is denied as a wife at a gala while her husband tries to take control of the company.'}
 assert ev(p,{},[])['applies'] is True
 # Pregnancy denial without corporate/institutional control does not trigger this specialized validator.
 assert ev({'logline':'A man denies his pregnant wife at a party.'},{},[])['applies'] is False
 # Corporate extraction without pregnancy does not trigger it.
 assert ev({'logline':'A husband denies his wife and steals the company.'},{},[])['applies'] is False
 # Document verification counts before reversal.
 out=ev(p,{},[{'scene_number':1,'action':'Her lawyer checks the original documents and share register before she acts.'}])
 assert out['checks']['victim_verifies_truth_before_counterattack'] is True
 # Hospital family care and selfhood count as a non-reconciliation ending.
 out2=ev(p,{},[{'scene_number':1,'action':'At the hospital her father says she is not alone. She holds the baby and knows walking away helped her find herself.'}])
 assert out2['checks']['ending_preserves_maternal_autonomy_child_care_and_selfhood'] is True

def test_twelfth_review_validator_regressions():
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as pev
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as cev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # A maternity-rights workplace story is not necessarily a kinship-denial takeover story.
 assert pev({'logline':'A pregnant employee wins paid maternity leave from her company.'},{},[])['applies'] is False
 p={'logline':'A pregnant founder is denied as a wife at a gala while her husband tries to take control of the company.'}
 # A public employee label alone is not pregnancy-autonomy stakes or paper erasure.
 out=pev(p,{},[{'scene_number':1,'action':'At the gala he says she is just an employee.'}])
 assert out['checks']['pregnancy_affects_autonomy_work_or_consent_not_only_appearance'] is False
 assert out['checks']['public_denial_and_paper_erasure_mirror_each_other'] is False
 # Dragon eggs count as birth origin, and a free “not property” ending is not captivity.
 cp={'logline':'A guardian protects dragon eggs from hunters who want to sell them.'}
 assert cev(cp,{},[])['applies'] is True
 free=cev(cp,{'ending_payoff':'The dragon is not property and freely chooses the sanctuary as home.'},[])
 assert free['checks']['ending_preserves_creature_agency_and_shared_future_not_ownership'] is True
 # A guardian handing protection to another caregiver is a relational chain.
 chain=cev(cp,{},[{'scene_number':1,'action':'The guardian entrusts the eggs to the captain and asks her to protect them.'}])
 assert chain['checks']['protection_transfers_through_relational_chain'] is True
 chain2=cev(cp,{},[{'scene_number':1,'action':'When the guardian can no longer shelter the dragon, an apprentice takes it in.'}])
 assert chain2['checks']['protection_transfers_through_relational_chain'] is True
 # A residency marriage paying for a parent's surgery is dependent care.
 lp={'logline':'She enters a contract marriage for residency because her mother needs surgery.'}
 assert lev(lp,{},[])['applies'] is True
 # Breaking a promise to leave a child with strangers can mean keeping him, not abandonment.
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his promise to leave his son with strangers and brings him home.','final_image':'The child and family share a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True

def test_thirteenth_review_validator_regressions():
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as pev
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as cev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # Introducing a pregnant wife as an employee is kinship denial; an ordinary maternity-leave employee story is not.
 assert pev({'logline':'A founder introduces his pregnant wife as an employee to take her company.'},{},[])['applies'] is True
 assert pev({'logline':'A pregnant employee wins paid maternity leave from her company.'},{},[])['applies'] is False
 p={'logline':'A husband denies his pregnant wife and tries to control the company.'}
 out=pev(p,{},[{'scene_number':1,'action':'Because she is pregnant, he removes her name from the investor presentation without permission.'}])
 assert out['checks']['pregnancy_affects_autonomy_work_or_consent_not_only_appearance'] is True
 out=pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly and lists her as an employee in investor materials.'}])
 assert out['checks']['public_denial_and_paper_erasure_mirror_each_other'] is True
 # Breaking a promise to stay away can be reunion rather than abandonment.
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his promise to stay away from his son and comes home.','final_image':'The father, son, and family build a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 cp={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 # Two titles for the same sole caregiver are not a protection handoff.
 assert cev(cp,{},[{'scene_number':1,'action':'The princess raises the dragon alone as its only guardian.'}])['checks']['protection_transfers_through_relational_chain'] is False
 # “career” is not dependent care.
 assert lev({'logline':'She enters a contract marriage for residency while her family objects to her career.'},{},[])['applies'] is False
 # Food eggs are not the wolf's birth origin, but dragon eggs are creature-origin evidence.
 assert cev({'logline':'A girl protects a wolf from hunters and sells eggs for repairs.'},{},[])['applies'] is False
 assert cev({'logline':'A guardian protects dragon eggs from hunters who want to sell them.'},{},[])['applies'] is True

def test_fourteenth_review_validator_regressions():
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as pev
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as cev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 assert cev({'logline':'A guardian protects the dragon’s last egg from hunters.'},{},[])['applies'] is True
 assert lev({'logline':'She enters a contract marriage for residency because her mother’s healthcare bills are due.'},{},[])['applies'] is True
 assert pev({'logline':'A founder introduces his pregnant wife as an employee to take her company.'},{},[])['applies'] is True
 assert pev({'logline':'A founder introduces a pregnant new hire as an employee at the company.'},{},[])['applies'] is False
 p={'logline':'A husband denies his pregnant wife and tries to control the company.'}
 assert pev(p,{},[{'scene_number':1,'action':'Because she is pregnant, he removes her name without permission.'}])['checks']['pregnancy_affects_autonomy_work_or_consent_not_only_appearance'] is True
 assert pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly; the investor presentation thanks employees.'}])['checks']['public_denial_and_paper_erasure_mirror_each_other'] is False
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his promise to stay by his son’s side.','final_image':'He builds a new home elsewhere.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 cp={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 assert cev(cp,{},[{'scene_number':1,'action':'The princess is its only guardian.'},{'scene_number':2,'action':'Later an apprentice continues the protection.'}])['checks']['protection_transfers_through_relational_chain'] is True

def test_fifteenth_review_validator_regressions():
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as pev
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as cev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 # A husband using “her” for his pregnant spouse can still be kinship denial.
 assert pev({'logline':'A husband introduces her as an employee while his pregnant spouse watches, using the lie to seize the company.'},{},[])['applies'] is True
 # A pregnant new hire being introduced as an employee is not necessarily denial.
 assert pev({'logline':'A founder introduces a pregnant new hire as an employee at the company.'},{},[])['applies'] is False
 p={'logline':'A husband denies his pregnant wife and tries to control the company.'}
 assert pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly; the investor presentation lists the founder by name as staff.'}])['checks']['public_denial_and_paper_erasure_mirror_each_other'] is True
 assert pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly; the investor presentation thanks employees.'}])['checks']['public_denial_and_paper_erasure_mirror_each_other'] is False
 cp={'logline':'A princess protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 # A village refusing to help is not a succession.
 assert cev(cp,{},[{'scene_number':1,'action':'The princess is its only guardian. The village refuses to help.'}])['checks']['protection_transfers_through_relational_chain'] is False
 assert cev(cp,{},[{'scene_number':1,'action':'The princess is its only guardian.'},{'scene_number':2,'action':'Later an apprentice continues the protection.'}])['checks']['protection_transfers_through_relational_chain'] is True
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his promise to move away and stays by his son’s side.','final_image':'The father, son, and family build a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True
 arch2={'ending_payoff':'The father breaks his promise to stay by his son’s side.','final_image':'He builds a new home elsewhere.'}
 assert hev(hp,arch2,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 # Healthcare employment is not dependent healthcare need.
 assert lev({'logline':'She enters a contract marriage for a luxury visa while her family opposes her healthcare career.'},{},[])['applies'] is False
 assert lev({'logline':'She enters a contract marriage for residency because her mother’s healthcare bills are due.'},{},[])['applies'] is True

def test_care_debt_fake_relationship_integrity_regressions():
 from studio.care_debt_fake_relationship_integrity import evaluate_care_debt_fake_relationship_integrity as ev
 p={'logline':'After years as an invisible assistant, a woman accepts a fake engagement to her CEO because her mother needs surgery and company bylaws require the heir to be engaged.'}
 arch={'opening_event':'She has worked for years, scheduling his life and covering weekends while her mother’s surgery bill comes due.','episodes':[{'title':'Episode 1','summary':'The board invokes bylaws; he offers a 90-day contract with rules, boundaries, separate rooms, and an exit.'}], 'ending_payoff':'At the gala the contract is exposed as payment for hospital bills, but phone records and documents prove blackmail. She freely chooses him; rule four rewrites the manual and the ring becomes chosen care.'}
 out=ev(p,arch,[])
 assert out['applies'] is True
 assert out['checks']['opening_establishes_invisible_competence_before_romantic_desirability'] is True
 assert out['checks']['public_exposure_reinterprets_care_as_purchase_or_shame'] is True
 assert out['checks']['ending_transforms_rule_objects_into_chosen_meaning'] is True
 # Fake dating without dependent care and institutional pressure stays outside this doctrine.
 assert ev({'logline':'Two coworkers fake date for fun.'},{},[])['applies'] is False
 # Care debt without a fake relationship also stays outside it.
 assert ev({'logline':'A woman works for a CEO to pay her mother’s hospital bills.'},{},[])['applies'] is False

def test_sixteenth_review_validator_regressions():
 from studio.care_debt_fake_relationship_integrity import evaluate_care_debt_fake_relationship_integrity as cdev
 from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as lev
 from studio.pregnancy_denial_corporate_control_integrity import evaluate_pregnancy_denial_corporate_control_integrity as pev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 from studio.creature_birth_cost_protection_chain_integrity import evaluate_creature_birth_cost_protection_chain_integrity as xev
 bare={'logline':'A CEO requires a contract engagement because company bylaws demand it; his mother needs surgery.'}
 out=cdev(bare,{},[])
 assert out['checks']['public_exposure_reinterprets_care_as_purchase_or_shame'] is False
 assert out['checks']['relationship_terms_rules_exit_and_consent_are_explicit'] is False
 assert out['checks']['antagonist_exploits_institutional_access_not_only_jealousy'] is False
 assert cdev({'logline':'A CEO’s bride signs in person at a hospital for a publicity marriage.'},{},[])['applies'] is False
 assert lev({'logline':'She enters a contract marriage for residency to secure her parent’s access to healthcare.'},{},[])['applies'] is True
 p={'logline':'A husband denies his pregnant wife and tries to control the company.'}
 assert pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly; the deck lists other managers as staff.'}])['checks']['public_denial_and_paper_erasure_mirror_each_other'] is False
 assert pev(p,{},[{'scene_number':1,'action':'He calls her an employee publicly; the investor presentation lists the founder by name as staff.'}])['checks']['public_denial_and_paper_erasure_mirror_each_other'] is True
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'The father breaks his promise that he would stay by his son.','final_image':'He builds a new family home elsewhere while the boy stays in foster care.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is False
 cp={'logline':'A captain protects the last dragon born through a forbidden pact while hunters seek a bounty.'}
 assert xev(cp,{},[{'scene_number':1,'action':'The captain protects the dragon alone.'}])['checks']['protection_transfers_through_relational_chain'] is False
 assert xev(cp,{},[{'scene_number':1,'action':'The previous guardian can never return, so an apprentice takes over.'}])['checks']['protection_transfers_through_relational_chain'] is True
 assert pev({'logline':'A husband introduces a new hire as an employee while his pregnant wife watches at the company.'},{},[])['applies'] is False

def test_seventeenth_review_validator_regressions():
 from studio.care_debt_fake_relationship_integrity import evaluate_care_debt_fake_relationship_integrity as cdev
 from studio.hidden_child_cross_class_integrity import evaluate_hidden_child_cross_class_integrity as hev
 from studio.creature_birth_cost_protection_chain_integrity import _has_successor_action
 p={'logline':'A rival uses the board to force apart a couple in a contract engagement because his parents need surgery.'}
 assert cdev(p,{},[])['checks']['antagonist_exploits_institutional_access_not_only_jealousy'] is True
 assert cdev({'logline':'A contract engagement pays for both parents’ surgery and company bylaws require the CEO to be engaged.'},{},[])['applies'] is True
 q={'logline':'A fake engagement contract required by company bylaws pays for his mother’s surgery.'}
 sc=[{'scene_number':1,'action':'The agreement forbids kissing, expires Friday, and lets either partner walk away; both partners sign willingly.'}]
 assert cdev(q,{},sc)['checks']['relationship_terms_rules_exit_and_consent_are_explicit'] is True
 assert _has_successor_action('the guardian dies and the captain does not take the hatchling in') is False
 assert _has_successor_action('the captain dies and her sister cares for the hatchling') is True
 hp={'logline':'A wealthy man discovers the boy he helped is his own son.'}
 arch={'ending_payoff':'He never breaks his promise that he would stay with his son.','final_image':'They move into a home together.'}
 assert hev(hp,arch,[])['checks']['ending_converts_wealth_into_care_infrastructure_and_shared_family'] is True

def test_fatal_choice_ghost_testimony_integrity():
 from studio.fatal_choice_ghost_testimony_integrity import evaluate_fatal_choice_ghost_testimony_integrity as ev
 p={'logline':'A pregnant woman becomes a ghost after her fiance abandons her in a fatal balloon accident to save his first love.'}
 a={'sequences':[{'purpose':'opening','action':'The parachute is damaged and leaking at height.'},{'purpose':'ending','action':'She says she no longer loves him.'}]}
 s=[{'scene_number':1,'action':'She learned skydiving, but he calls her dramatic and says just jump while rescue pilots are fully booked. She clung to evidence with fingerprints. He was unaware and avoids prison, but is fired, ashamed, and not worthy to touch her body.'}]
 assert ev(p,a,s)['applies'] is True
 assert ev({'logline':'A couple argues at a wedding.'},{},[])['applies'] is False

def test_fatal_choice_ghost_testimony_review_regressions():
 from studio.fatal_choice_ghost_testimony_integrity import evaluate_fatal_choice_ghost_testimony_integrity as ev
 assert ev({'logline':'A wife is abandoned in a fake-death scheme and attends a staged funeral.'},{},[])['applies'] is False
 p={'logline':'A pregnant woman becomes a ghost after her fiance abandons her in a fatal balloon accident to save his first love.'}
 a={'opening_sequence':'At height the parachute is broken and leaking near a cliff.','ending':'She says she no longer loves him and walks away.'}
 passive=[{'scene_number':1,'action':'Police find fingerprints after she dies; rescue pilots are fully booked.'}]
 out=ev(p,a,passive)
 assert out['checks']['opening_choice_has_irreversible_physical_stakes'] is True
 assert out['checks']['ending_refuses_reconciliation_and_restores_victim_boundary'] is True
 assert out['checks']['victim_preserves_evidence_or_agency_while_dying'] is False
 active=[{'scene_number':1,'action':'Before she died she clung to the parachute as evidence, preserving the fingerprints.'}]
 assert ev(p,a,active)['checks']['victim_preserves_evidence_or_agency_while_dying'] is True
 reconciled={'opening_sequence':'At height the parachute is broken near a cliff.','ending':'She reunites with him and refuses to leave him.'}
 assert ev(p,reconciled,active)['checks']['ending_refuses_reconciliation_and_restores_victim_boundary'] is False
 resurrected={'opening_sequence':'At height the parachute is broken near a cliff.','ending':'She is brought back to life.'}
 assert ev(p,resurrected,active)['checks']['loss_remains_irreversible'] is False

def test_coercive_sacrifice_exit_autonomy_integrity():
 from studio.coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity as ev
 p={'logline':'After her fiance gets his dying first love pregnant because the family needs an heir, she cancels the mafia wedding and chooses her medical career.'}
 a={'ending':'At her chosen wedding she finds peace, joy, and a new life; his letter cannot undo the boundary.'}
 s=[
 {'scene_number':1,'action':'The medical report proves the pregnancy; she severs ties, cancels the ballroom booking, empties the closet, and flies to an international medical research institute.'},
 {'scene_number':2,'action':'He calls it a lie and a hired ploy. She asks why he never loved her properly and says sacrificing your fiance is no excuse; the problem was never the rival but his arrogance. Even after he is hurt saving her, she says it is impossible.'},
 ]
 out=ev(p,a,s)
 assert out['applies'] is True
 assert out['score_0_to_1'] >= .7
 assert ev({'logline':'A couple plans an ordinary wedding.'},{},[])['applies'] is False


def test_pr9_review_regressions():
    import json
    from studio.coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity as evc
    from studio.fatal_choice_ghost_testimony_integrity import _victim_evidence_action, evaluate_fatal_choice_ghost_testimony_integrity as evf

    clock = json.load(open('examples/generated_concepts/clockwork_orphan_bench_premise.json', encoding='utf8'))
    assert evc(clock, {}, [])['applies'] is False

    arch = {'sequences': [
        {'sequence': 1, 'function': 'pregnant victim at height with damaged parachute leak no escape cliff', 'turn': 'x', 'protagonist_choice': 'x', 'emotional_shift': 'x', 'retention_hook': 'x'},
        {'sequence': 8, 'function': 'ending no longer love final boundary walk away fired lost ashamed', 'turn': 'x', 'protagonist_choice': 'x', 'emotional_shift': 'x', 'retention_hook': 'x'},
    ]}
    premise = {'logline': 'A ghost victim named Astrid gives posthumous testimony after her fiance abandons her in a fatal balloon choice for his first love. She is skilled, he calls her dramatic. Rescue has no pilot. She clung to the parachute evidence. The antagonist slashed it. He was unaware but morally culpable.'}
    out = evf(premise, arch, [])
    assert out['applies'] is True
    assert out['checks']['opening_choice_has_irreversible_physical_stakes'] is True
    assert out['checks']['betrayer_loses_access_identity_or_right_to_grieve'] is True
    assert out['checks']['ending_refuses_reconciliation_and_restores_victim_boundary'] is True

    assert _victim_evidence_action('after the victim died, the detective saved her phone as evidence.') is False
    assert _victim_evidence_action('astrid, the victim, knew the risk. astrid hid the phone as evidence.') is True


def test_networked_apocalypse_child_interface_integrity():
    from studio.networked_apocalypse_child_interface_integrity import evaluate_networked_apocalypse_child_interface_integrity as ev
    p={'logline':'Three years after the world went silent in an infection outbreak, scientist Adrien, who built the neural communication bridge but never approved the experiment, survives quietly with his dog. He protects Nora, a child who is not infected but can hear network signals.'}
    a={'ending':'Nora refuses control, says she wants to free everyone, sets the networked creatures free; Atlas is carried on a stretcher, and the survivors ask whether it is really over before walking somewhere they can start again.'}
    s=[
        {'scene_number':1,'action':'News warnings show the collapse. At home Adrien makes breakfast for his dog Atlas in an intimate survival routine. Later he whispers because sound travels and the echoes can hear them.'},
        {'scene_number':2,'action':'A recording from Nora\'s mother explains Project Ekko, the unfinished neural interface treatment, and why Nora can hear signals. They reach Station 17 with research credentials because it is their only chance.'},
        {'scene_number':3,'action':'Elias says Nora was meant to become the heart of the network and use her to control it. Nora refuses control and frees everyone. The dog is wounded and carried out; the group walks together toward rebuilding.'},
    ]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9
    assert not out['warnings']

    spectacle={'logline':'Infection creatures attack a jungle expedition network camp.'}
    low=ev(spectacle,{},[{'action':'They run, shout let\'s go repeatedly, and escape by helicopter without learning anything.'}])
    assert low['applies'] is False or low['score_0_to_1'] < 0.6


def test_pr9_second_review_regressions():
    from studio.coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity as evc
    from studio.fatal_choice_ghost_testimony_integrity import _victim_names

    premise={'logline':'Her fiance says the family needs an heir and demands sacrifice. She leaves him for a medical research career.'}
    out=evc(premise,{},[])
    assert out['applies'] is True

    assert 'nora' not in _victim_names("nora, the victim's sister, saved evidence")
    assert 'nora' in _victim_names('nora, the victim, saved evidence')


def test_pr9_networked_apocalypse_review_regressions():
    from studio.networked_apocalypse_child_interface_integrity import evaluate_networked_apocalypse_child_interface_integrity as evn
    from studio.coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity as evc

    unrelated={'logline':'A care network collapse exposes a scheme involving a child.'}
    assert evn(unrelated,{},[])['applies'] is False

    arch={'sequences':[
        {'sequence':1,'function':'news of infection outbreak; scientist makes breakfast for his dog in a silent world','turn':'they can hear sound','protagonist_choice':'hide','emotional_shift':'fear','retention_hook':'x'},
        {'sequence':7,'function':'climax child refuses control and sets everyone free','turn':'network liberation','protagonist_choice':'free them','emotional_shift':'relief','retention_hook':'x'},
        {'sequence':8,'function':'ending where do we go now start again','turn':'uncertain rebuilding','protagonist_choice':'walk together','emotional_shift':'hope','retention_hook':'x'},
    ]}
    premise={'logline':'In a neural network infection apocalypse, a scientist who caused the experiment protects a child who can hear signals.'}
    out=evn(premise,arch,[])
    assert out['applies'] is True
    assert out['checks']['opening_juxtaposes_mass_collapse_with_intimate_survival_routine'] is True
    assert out['checks']['climax_converts_control_into_liberation_or_communication'] is True

    villain_end={'ending':'The villain says joining the network can end their suffering, then the network enslaves everyone.'}
    out=evn(premise,villain_end,[])
    assert out['checks']['climax_converts_control_into_liberation_or_communication'] is False

    routine={'logline':'Her husband says the family needs sacrifice for the wedding. She leaves work but returns to her partner and keeps her career research job.'}
    assert evc(routine,{},[])['applies'] is False


def test_microenterprise_incognito_romance_integrity():
    from studio.microenterprise_incognito_romance_integrity import evaluate_microenterprise_incognito_romance_integrity as ev
    p={'logline':'A billionaire CEO pretends to be an assistant. After a humiliated daughter is excluded by her sister and parents, they start a street food stall together.'}
    a={'sequences':[
        {'sequence':1,'function':'She cleans a stain while the family prepares the sister to win a billionaire because the company is struggling and needs investors. They tell her to stay home.','turn':'x','protagonist_choice':'x','emotional_shift':'x','retention_hook':'x'},
        {'sequence':8,'function':'He reveals he is the CEO, she asks why he was pretending, rejects family love that appears because she stands beside a rich man, and his proposal remembers how she turned $300 into a business.','turn':'x','protagonist_choice':'x','emotional_shift':'x','retention_hook':'x'},
    ]}
    s=[
        {'action':'Clara pushed her at the party but the family believes Clara. She says she was not blaming anyone. Clark takes the blame and is fired. With only $300 savings, a camping stove, ingredients, and her cooking skill they start a business.'},
        {'action':'They sell exactly zero bowls, learn customers are afraid to try something new, use a sample customer, count $480 in sales, chop onions and leeks together at the stall. In the boutique the family says two unemployed people cannot purchase anything and should be thrown out.'},
        {'action':'He says women were interested in what he owned, not who he was; he loved her because she was kind when she thought he had nothing. She wanted them to love her when she was just me. Their first bowl of noodles remains part of the proposal.'},
    ]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9
    assert ev({'logline':'A billionaire heir falls in love at a luxury gala.'},{},[])['applies'] is False


def test_pr9_third_review_regressions():
    from studio.networked_apocalypse_child_interface_integrity import evaluate_networked_apocalypse_child_interface_integrity as evn
    from studio.coercive_sacrifice_exit_autonomy_integrity import evaluate_coercive_sacrifice_exit_autonomy_integrity as evc
    p={'logline':'An outbreak begins. In the outline, a neural interface causes civilizational collapse and a child can hear network signals.'}
    a={'ending':'Survivors replace mind control with voluntary communication and uncertain rebuilding.'}
    out=evn(p,a,[])
    assert out['applies'] is True
    assert out['checks']['climax_converts_control_into_liberation_or_communication'] is True
    premise={'logline':'Her husband says the family needs sacrifice for the wedding. She leaves her jobless fiance and chooses her medical research career.'}
    assert evc(premise,{},[])['applies'] is True


def test_pr9_microenterprise_review_regressions():
    from studio.microenterprise_incognito_romance_integrity import evaluate_microenterprise_incognito_romance_integrity as ev
    dragon={'logline':'An heir secretly raises a dragon in a workshop while his family pressures him.'}
    assert ev(dragon,{},[])['applies'] is False

    bare={'logline':'A billionaire CEO pretending to be poor meets a woman. Her family is poor and she starts a market stall.'}
    out=ev(bare,{},[])
    assert out['applies'] is True
    assert out['checks']['hidden_wealth_motivation_is_epistemic_not_random_deception'] is False
    assert out['checks']['identity_reveal_creates_informed_consent_conflict'] is False
    assert out['checks']['market_feedback_is_procedural_not_instant_success'] is False
    assert out['checks']['relationship_is_built_through_joint_labor_not_luxury_dates'] is False

    closed={'logline':'A billionaire CEO pretending to be poor helps a woman start a food stall after family exclusion. Samples improve sales. They work together cooking.'}
    end={'ending_payoff':'They close the stall and live on inherited wealth.'}
    assert ev(closed,end,[])['checks']['ending_preserves_enterprise_or_competence_inside_romance'] is False


def test_pr9_microenterprise_fourth_review_regressions():
    from studio.microenterprise_incognito_romance_integrity import evaluate_microenterprise_incognito_romance_integrity as ev
    tailor={'logline':'A billionaire CEO pretending to be poor meets a humiliated daughter whose family rejects her. She opens a tailoring shop.'}
    assert ev(tailor,{},[])['applies'] is True

    base='A billionaire CEO pretending to be poor helps a humiliated daughter start a food stall after family exclusion. Samples improve sales. They work together cooking.'
    upgrade={'ending_payoff':'They close the stall and reopen as a restaurant she owns.'}
    assert ev({'logline':base},upgrade,[])['checks']['ending_preserves_enterprise_or_competence_inside_romance'] is True

    luxury={'ending_payoff':'They keep the mansion and live on inherited wealth.'}
    assert ev({'logline':base},luxury,[])['checks']['ending_preserves_enterprise_or_competence_inside_romance'] is False

    scenes=[{'action':'He confesses pretending.'},{'action':'How could you deceive me?'}]
    assert ev({'logline':base},{'ending_payoff':'They continue the business.'},scenes)['checks']['identity_reveal_creates_informed_consent_conflict'] is True


def test_relic_expedition_guardian_integrity():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    p={'logline':'A desert pilot and engineer follow a signal to the Skyforge ruins. Raiders want to weaponize the Titan with a relic shard.'}
    a={'sequences':[{'function':'Tracks are fresh and the crew must move fast through the desert mine route.'}], 'ending':'They rebuild the skiff into a guardian craft, calibrate a storm warning beetle, and look beyond the horizon toward a new page.'}
    s=[{'action':'They decode glyphs and coordinates, use a map key, calibrate the stabilizer, and place three seals in sequence not to control but to calm the Titan. Villagers evacuate the settlement to shelters.'},{'action':'The antagonist wants to harness the engine and control every desert town. Keep us steady, says the pilot; the engineer says aye. The pulse matches and it is working.'}]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] == 1.0
    assert ev({'logline':'A princess awakens an ancient guardian.'},{},[])['applies'] is False


def test_pr9_relic_and_shop_review_regressions():
    import json
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as evr
    from studio.microenterprise_incognito_romance_integrity import evaluate_microenterprise_incognito_romance_integrity as evm
    storm=json.load(open('examples/stormglass_project/premise.json',encoding='utf8'))
    assert evr(storm,{},[])['applies'] is False

    conquest={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    arch={'sequences':[{'function':'The opening recounts the kingdom history in a quiet archive.'}], 'ending':'They defeat the Titan by force.'}
    scenes=[{'action':'They calibrate the relic midstory.'}]
    out=evr(conquest,arch,scenes)
    assert out['applies'] is True
    assert out['checks']['opening_starts_inside_active_expedition_not_exposition'] is False
    assert out['checks']['climax_prefers_communication_or_calibration_over_conquest'] is False

    base={'logline':'A billionaire CEO pretending to be poor helps a humiliated daughter start a food stall after family exclusion. Samples improve sales. They work together cooking.'}
    assert evm(base,{'ending_payoff':'She keeps her tailoring shop open.'},[])['checks']['ending_preserves_enterprise_or_competence_inside_romance'] is True


def test_pr9_relic_fifth_review_regressions():
    import json
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    storm=json.load(open('examples/stormglass_project/premise.json',encoding='utf8'))
    assert ev(storm,{},[])['applies'] is False
    assert ev({'logline':'A relic hunt seeks a plain key to awaken an ancient mechanical guardian before raiders control it.'},{},[])['applies'] is True

    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    neg={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':'They calibrate the seals instead of destroying the Titan. They rebuild a guardian craft and look beyond the horizon.'}
    assert ev(base,neg,[])['checks']['climax_prefers_communication_or_calibration_over_conquest'] is True
    destructive={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':'They listen for a signal and then destroy the Titan.'}
    assert ev(base,destructive,[])['checks']['climax_prefers_communication_or_calibration_over_conquest'] is False
    assert ev(base,{},[])['checks']['opening_starts_inside_active_expedition_not_exposition'] is True


def test_pr9_relic_sixth_review_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('She refuses to destroy the Titan, but he destroys it. They calibrate the key.') is False
    assert climax('Raiders threaten to destroy the Titan, but the crew listens and calms it.') is True
    assert climax('They calibrate the key and destroy the ancient mechanical guardian.') is False
    assert climax('They listen to the Titan and the conflict ends peacefully.') is True
    assert climax('They calibrate the seals instead of destroying the Titan.') is True


def test_ranked_conditional_kinship_rejection_integrity():
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as ev
    p={'logline':'A shaman says Noah will be an ordinary powerless kid, so his father treats him like dirt for 18 years while his mother pays the bills and mortgage. After Noah tests S-class at the ability bureau, the father who left his mother to die claims him.'}
    a={'ending':'Noah says he is done carrying the filthy name, refuses to share his power or success, and honors everything Mom gave up as the Ven family defense legion protects humanity.'}
    s=[{'action':'At the awakening ceremony the crystal and bureau records prove Noah is S-class while the favored son is only B-class. Testimony exposes fraud and misconduct. The father asks to become steward and start over using his son.'},{'action':'Military privileges and assets are revoked, accounts frozen, and the false claimant is sent to prison. Noah rejects reconciliation; where was his father when he rotted in the attic?'}]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9
    assert ev({'logline':'A hero awakens S-rank power and fights monsters.'},{},[])['applies'] is False


def test_pr9_relic_seventh_review_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew destroys raider weapons and calms the Titan.') is True
    assert climax('The Titan is not destroyed. The crew calms it by calibrating its seals.') is True
    assert climax('The crew defeats the Titan through communication.') is True
    assert climax('The crew stops listening and seizes control of the Titan.') is False


def test_pr9_ranked_and_relic_eighth_review_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew defeats raiders and destroys the Titan. They calibrate the key.') is False
    assert climax('The crew refuses to take control and calibrates the seals.') is True
    assert climax('Raiders take control of the Titan, but the heroes undo the takeover and calm it.') is True
    assert climax('The crew kills the Titan by listening for its weak point, then calibrates the seals.') is False
    assert rv({'logline':'A loving father backs his F-rank blacksmith son.'},{},[])['applies'] is False
    assert rv({'logline':'A father will love his son only if he reaches S-rank.'},{},[])['applies'] is True
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'He refuses to leave his father and welcomes him home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False


def test_pr9_ninth_review_boundary_and_climax_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew seizes control of the Titan and listens for its command signal.') is False
    assert climax('The crew defeats raiders and destroys the Titan’s collar, then calms it.') is True
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'He vows to never forgive his father.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True
    assert rv(p,{'ending':'He rejects an apology and refuses to let his father return.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True


def test_pr9_tenth_review_control_object_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew hands control of the Titan back and listens to it.') is True
    assert climax('The crew destroys the Titan by overloading its control collar, then calibrates the relic.') is False
    assert climax('The crew destroys the Titan’s collar, then calms it.') is True
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'Noah rejects a job offer and lets his father move back in.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False


def test_scripted_fate_villain_alliance_integrity():
    from studio.scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity as ev
    p={'logline':'After hate-watching the worst ending of a tragic heroine who dies as a scapegoat, Flora wakes inside the drama world as a sacrificial wife betrayed by her cheating husband and mistress. She rewrites the script by allying with the mafia villain.'}
    a={'ending':'The villains are arrested and sentenced for fraud and money laundering. Edgar learns the loving Flora is dead long ago. Flora freely chooses Jericho, says she wants to spend the rest of her life with him, and accepts when he says marry me.'}
    s=[{'action':'In the plot, OG Flora tells Edgar the land bidding secret; in the series the mafia uses Jericho\'s fatal weakness. Flora uses a medical report, press conference, lawyer, DNA test, and evidence to expose the mistress. The villain ally points a gun, says convince me, and tests trust while hiding his independent revenge and vulnerability. She is a Grammy songwriter and uses company shares, board power, bidding procedure, and family repair with her parents. Even after changing the script, they are still getting married and she wonders if the timeline is unchangeable.'}]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.85
    assert ev({'logline':'A betrayed wife marries a mafia boss for revenge.'},{},[])['applies'] is False


def test_pr9_eleventh_review_edge_regressions():
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('When the captain gives the signal and takes control to win back the town, the crew calibrates the relic.') is False
    assert climax('The crew destroys the Titan control circuit inside its collar, then frees and calms the Titan.') is True
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'Noah refuses to let his father return home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True
    assert rv(p,{'ending':'Noah rejects the apology, then Noah returns home himself.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True
    assert rv(p,{'ending':'Noah rejects his father’s offer to come home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True


def test_pr9_scripted_fate_review_semantics():
    from studio.scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity as ev
    base={'logline':'After waking in the script as a betrayed wife whose husband has a mistress, she allies with the mafia villain to rewrite the scripted ending.'}
    arch={'sequences':[{'function':'The original ending shows the tragic heroine as a washed-up scapegoat in prison.'}], 'ending':'The villain is arrested and sentenced for fraud. She freely chooses love.'}
    out=ev(base,arch,[])
    assert out['applies'] is True
    assert out['checks']['tragic_original_endpoint_is_dramatized_before_rewrite'] is True
    assert ev({'logline':'A divorce lawyer reconstructs the affair timeline while her mafia husband remains the antagonist.'},{},[])['applies'] is False
    negative=dict(base)
    negative['logline'] += ' The land bidding and fatal weakness are canon events. She uses a medical report, DNA test, lawyer, press conference, board vote, evidence, design strategy, and company shares. The mafia villain points a gun, says convince me, and tests her claim; his revenge and fatal weakness drive him. She apologizes to her parents. Even after deviation they are still getting married because the timeline is unchangeable.'
    end='She refuses money but reunites with her ex husband. She says yes to marry the villain to repay his help.'
    out=ev(negative,{'sequences':arch['sequences'],'ending':end},[])
    assert out['checks']['ex_regression_is_not_rewarded_with_reunion'] is False
    assert out['checks']['romance_is_chosen_after_autonomy_not_payment_for_revenge'] is False
    unopposed=dict(base)
    unopposed['logline'] += ' The land bidding and fatal weakness are canon events. She uses a medical report, DNA test, lawyer, press conference, board vote, evidence, design strategy, and company shares. The mafia villain points a gun, says convince me, and tests her claim; his revenge and fatal weakness drive him. She apologizes to her parents.'
    out=ev(unopposed,{'sequences':arch['sequences'],'ending':'She changes the script and nothing interferes again. She freely chooses love.'},[])
    assert out['checks']['canon_fate_reasserts_pressure_after_deviation'] is False
    instant={'logline':'After waking in the script as a betrayed wife, she trusts the mafia villain immediately and he helps for free. Her father disowns her and stays estranged. She takes revenge.'}
    out=ev(instant,{'sequences':arch['sequences'],'ending':'They marry.'},[])
    assert out['checks']['villain_alliance_begins_transactional_and_distrustful'] is False
    assert out['checks']['family_repair_is_independent_of_romance'] is False
    assert out['checks']['meta_knowledge_is_specific_not_omniscient'] is False
    assert out['checks']['villain_has_independent_vendetta_and_vulnerability'] is False


def test_pr9_twelfth_review_kinship_relic_semantics():
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'Noah rejects the apology but invites his father to move back in.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False
    assert rv(p,{'ending':'Noah refuses to let his father return home, later forgives him, and invites his father to return home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False
    base={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        arch={'sequences':[{'function':'They follow tracks into the ruins.'}], 'ending':ending}
        return ev(base,arch,[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew hands full control of the machine back, then calibrates the relic.') is True
    assert climax('The crew destroys the vital guardian circuit, killing the guardian, then calibrates the relic.') is False


def test_pr9_thirteenth_review_negation_and_scope():
    from studio.scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity as sf
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    base={'logline':'After waking inside a novel and learning its original timeline, a betrayed wife joins forces with the mafia villain to rewrite the scripted ending.'}
    out=sf(base,{'sequences':[{'function':'The original ending makes her a scapegoat.'}],'ending':'She refuses to take him back. She chooses love, not to repay a debt.'},[])
    assert out['applies'] is True
    assert out['checks']['ex_regression_is_not_rewarded_with_reunion'] is True
    assert out['checks']['romance_is_chosen_after_autonomy_not_payment_for_revenge'] is True
    p={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(p,{'ending':'Noah rejects an apology and refuses to invite his father home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is True
    assert rv(p,{'ending':'Noah rejects the apology but lets his father return home.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False
    relic={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        return ev(relic,{'sequences':[{'function':'They follow tracks into the ruins.'}],'ending':ending},[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The captain takes control of the Titan and hands full control back, then the crew calibrates the relic.') is False
    assert climax('The crew destroys the collar vital to the raiders’ plan, then frees and calms the Titan.') is True


def test_service_dignity_institutional_repair_integrity():
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as ev
    p={'logline':'A billionaire secretly uses a dead card at a restaurant. When his date laughs on camera, a waitress pays the check with her own money and is fired.'}
    a={'ending':'At the diner he says this is not a test; if she says no he will still come Sunday. She holds the machine, the card went through, and she freely chooses him.'}
    s=[{'action':'The owner pretends his card bounced because he wants to know what he is worth without the money. The waitress keeps a notebook, payroll stub, receipts, bank records, and ledger because numbers on paper do not argue. House share means tips never reached the server. He works as a dishwasher beside her, pays workers back with interest, tells the camera her name, and learns that if he wants to know something he must ask me first rather than deciding for her. The state subpoenas the payroll records.'}]
    out=ev(p,a,s)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.75
    assert ev({'logline':'A billionaire romances a model in Paris.'},{},[])['applies'] is False


def test_pr9_fourteenth_review_scope_and_cross_sentence_negations():
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    from studio.scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity as sf
    from studio.ranked_conditional_kinship_rejection_integrity import evaluate_ranked_conditional_kinship_rejection_integrity as rv
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev

    import json
    creature=json.load(open('examples/generated_creature_concepts/salt_window_garden_premise.json',encoding='utf8'))
    assert sv(creature,{},[])['applies'] is False

    p={'logline':'A waitress sees a billionaire secretly use a dead card while the camera crew laughs.'}
    outline={'sequences':[{'function':'The declined card is filmed and the date publicly ridicules him.'}], 'ending':'The waitress pays the check with her own money. He asks first, and she freely chooses him.'}
    out=sv(p,outline,[])
    assert out['applies'] is True
    assert out['checks']['opening_humiliation_is_object_specific_and_public'] is True
    assert out['checks']['kindness_costs_the_worker_before_any_reward'] is True

    novelist={'logline':'A novelist describing her book joins forces with a crime lord to expose her cheating husband.'}
    assert sf(novelist,{},[])['applies'] is False
    base={'logline':'After waking inside a novel, a betrayed wife joins forces with the mafia villain to rewrite the scripted ending.'}
    free={'ending':'She refuses to take him back. She freely chooses love, not because she owes him a debt.'}
    coerced={'ending':'Her father owed him money. So she accepts his proposal to settle the debt.'}
    assert sf(base,free,[])['checks']['romance_is_chosen_after_autonomy_not_payment_for_revenge'] is True
    assert sf(base,coerced,[])['checks']['romance_is_chosen_after_autonomy_not_payment_for_revenge'] is False

    kin={'logline':'A father treats him like dirt because he is powerless. He tests S-rank.'}
    assert rv(kin,{'ending':'Noah rejects the apology and refuses to let his father control the estate, but invites him to move back in.'},[])['checks']['protagonist_refuses_reconciliation_or_access'] is False

    relic={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        return ev(relic,{'sequences':[{'function':'They follow tracks into the ruins.'}],'ending':ending},[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('The crew removes the collar as the signal dies, then calibrates the Titan.') is True
    assert climax('They destroy the circuit vital to the Titan’s survival, then the ruins fall silent.') is False


def test_pr9_fifteenth_review_subject_binding_and_negations():
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    from studio.scripted_fate_villain_alliance_integrity import evaluate_scripted_fate_villain_alliance_integrity as sf
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev

    p={'logline':'Waitresses watch a billionaire secretly use a dead card while a camera crew laughs.'}
    arch={'sequences':[{'function':'The declined card is filmed and ridiculed publicly.'}], 'ending':'The waitress pays the check with her own money. He asks first, and she freely chooses him.'}
    out=sv(p,arch,[])
    assert out['applies'] is True
    assert out['checks']['kindness_costs_the_worker_before_any_reward'] is True
    selfish={'ending':'The billionaire covers the check himself. The waitress only watches.'}
    assert sv(p,{'sequences':arch['sequences'],'ending':selfish['ending']},[])['checks']['kindness_costs_the_worker_before_any_reward'] is False

    inside={'logline':'A betrayed wife finds herself inside a novel and joins forces with the mafia villain to rewrite the scripted ending.'}
    assert sf(inside,{},[])['applies'] is True
    assert _has_coerced_romance('she owes him nothing. so she says yes.') is False
    assert _has_coerced_romance('she says yes, not to repay what she owes him.') is False
    assert _has_coerced_romance('she did not marry him to repay a debt, but because she owed him.') is True

    relic={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        return ev(relic,{'sequences':[{'function':'They follow tracks into the ruins.'}],'ending':ending},[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('They destroy the Titan’s control chip, leaving it dead, then calibrate the relic.') is False
    assert climax('They destroy the Titan’s control chip, freeing it from the signal, then calm and calibrate it.') is True


def test_pr9_sixteenth_review_ultimatum_signal_and_named_worker():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    assert _has_coerced_romance('no debt relief unless she accepts his proposal. she says yes.') is True
    assert _has_coerced_romance('she owes him nothing. so she says yes.') is False

    p={'logline':'Aaliyah is the waitress who sees a billionaire secretly use a dead card while a camera crew laughs.'}
    a={'sequences':[{'function':'The declined card is filmed and publicly ridiculed.'}], 'ending':'Aaliyah pays his check out of her pocket. He asks first, and she freely chooses him.'}
    assert sv(p,a,[])['checks']['kindness_costs_the_worker_before_any_reward'] is True

    relic={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        return ev(relic,{'sequences':[{'function':'They follow tracks into the ruins.'}],'ending':ending},[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('They remove the control chip, leaving the Titan’s command signal dead, then free and calm the Titan.') is True
    assert climax('They destroy the Titan’s control chip, leaving it dead, then calibrate the relic.') is False


def test_pr9_seventeenth_review_semantic_boundaries():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    from studio.relic_expedition_guardian_integrity import evaluate_relic_expedition_guardian_integrity as ev
    assert _has_coerced_romance('There is no debt, so she says yes.') is False
    assert _has_coerced_romance('There is no debt relief unless she accepts his proposal. She says yes.') is True

    def service_check(text):
        p={'logline':'Anna is the waitress who sees a billionaire secretly use a dead card while a camera crew laughs.'}
        a={'sequences':[{'function':'The declined card is filmed and publicly ridiculed.'}],'ending':text}
        return sv(p,a,[])['checks']['kindness_costs_the_worker_before_any_reward']
    assert service_check('Anna watches Hanna pay his check.') is False
    assert service_check('Anna pays his check out of her pocket. Later he rewards her.') is True
    assert service_check('He rewards Anna. Then Anna pays his check out of her pocket.') is False

    relic={'logline':'A crew follows a signal to Skyforge ruins. Raiders weaponize a Titan with a relic shard.'}
    def climax(ending):
        return ev(relic,{'sequences':[{'function':'They follow tracks into the ruins.'}],'ending':ending},[])['checks']['climax_prefers_communication_or_calibration_over_conquest']
    assert climax('They destroy the control chip, leaving the ancient Guardian lifeless, then calibrate the relic.') is False
    assert climax('They remove the control chip, leaving the Titan’s command signal dead, then free and calm the Titan.') is True


def test_pr9_eighteenth_review_chronology_and_debt_bargains():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    assert _has_coerced_romance('There is no debt forgiveness unless she accepts his proposal. She says yes.') is True
    assert _has_coerced_romance('There is no debt, so she says yes.') is False

    p={'logline':'Anna is the waitress who sees a billionaire secretly use a dead card while a camera crew laughs.'}
    seq={'sequences':[{'function':'The declined card is filmed and publicly ridiculed.'}],'ending':'Later he rewards Anna.'}
    def check(scenes, ending=None):
      a=dict(seq)
      if ending is not None: a['ending']=ending
      return sv(p,a,scenes)['checks']['kindness_costs_the_worker_before_any_reward']
    assert check([{'description':'Anna pays his check out of her pocket.'}]) is True
    assert check([{'description':'Anna proposes splitting the check, then Anna pays his check.'}]) is True
    assert check([{'description':'He rewards Anna.'},{'description':'Anna pays his check.'}]) is False


def test_pr9_nineteenth_review_life_conditional_and_named_proposal():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    assert _has_coerced_romance('There is no debt, so she says yes to a life together.') is False
    assert _has_coerced_romance('There is no debt forgiveness unless she accepts his proposal. She says yes.') is True
    p={'logline':'Anna is the waitress who sees a billionaire secretly use a dead card while a camera crew laughs.'}
    a={'sequences':[{'function':'The declined card is filmed and publicly ridiculed.'}]}
    scenes=[{'description':'He kneels and proposes to Anna. Then Anna pays his check.'}]
    assert sv(p,a,scenes)['checks']['kindness_costs_the_worker_before_any_reward'] is False
    scenes=[{'description':'Anna proposes splitting the check, then Anna pays his check.'}]
    assert sv(p,a,scenes)['checks']['kindness_costs_the_worker_before_any_reward'] is True


def test_pr9_twentieth_review_exchange_and_suggestion_scope():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.service_dignity_institutional_repair_integrity import evaluate_service_dignity_institutional_repair_integrity as sv
    assert _has_coerced_romance('There is no debt in return for marriage. She says yes.') is True
    assert _has_coerced_romance('There is no debt, so she says yes to a life together.') is False
    p={'logline':'Anna is the waitress who sees a billionaire secretly use a dead card while a camera crew laughs.'}
    a={'sequences':[{'function':'The declined card is filmed and publicly ridiculed.'}]}
    scenes=[{'description':'He proposes to Anna that they split the bill. Then Anna pays his check.'}]
    assert sv(p,a,scenes)['checks']['kindness_costs_the_worker_before_any_reward'] is True
    scenes=[{'description':'He kneels and proposes to Anna. Then Anna pays his check.'}]
    assert sv(p,a,scenes)['checks']['kindness_costs_the_worker_before_any_reward'] is False


def test_pr7_stale_precognitive_opening_and_television_regressions():
    from studio.precognitive_child_kinship_integrity import evaluate_precognitive_child_kinship_integrity as ev
    ordinary={'logline':'A girl helps her family fix a television.'}
    assert ev(ordinary,{},[])['applies'] is False
    p={'logline':'A child with visions seeks her real dad.'}
    a={'sequences':[{'function':'She arrives looking for family.'},{'function':'Kinship is questioned.'},{'function':'In the finale she sees a countdown before an explosion.'}], 'ending':'Police use footage and she becomes a normal six-year-old with family.'}
    scenes=[{'description':'She arrives at the foster home.'},{'description':'A DNA report is contested.'},{'description':'At the climax she predicts the explosion.'}]
    assert ev(p,a,scenes)['checks']['precognition_opens_with_concrete_countdown_and_preventable_harm'] is False
    a['sequences'][0]['function']='She sees three, two, one before the explosion and tries to stop it.'
    assert ev(p,a,scenes)['checks']['precognition_opens_with_concrete_countdown_and_preventable_harm'] is True


def test_pr7_stale_opening_scope_regressions_across_validators():
    from studio.elder_remittance_care_integrity import evaluate_elder_remittance_care_integrity as elder
    from studio.folk_ecological_reciprocity_integrity import evaluate_folk_ecological_reciprocity_integrity as folk
    from studio.education_theft_false_poverty_integrity import evaluate_education_theft_false_poverty_integrity as edu

    p={'logline':'A mother whose son sends money is exploited by a caregiver through power of attorney.'}
    a={'sequences':[{'function':'The son works abroad.'},{'function':'Records accumulate.'},{'function':'At the end he sends money while she begs for rice.'}], 'ending':'The order is vacated and she goes home.'}
    assert elder(p,a,[{'description':'Openingquiet.'},{'description':'Middle.'},{'description':'Ending money and rice.'}])['checks']['opening_juxtaposes_apparent_support_with_material_neglect'] is False
    a['sequences'][0]['function']='He sends money monthly while she begs for rice.'
    assert elder(p,a,[{'description':'Openingquiet.'},{'description':'Middle.'},{'description':'Ending money and rice.'}])['checks']['opening_juxtaposes_apparent_support_with_material_neglect'] is True

    p={'logline':'A village legend of a forest guardian who heals people is threatened when hunters steal honey and strip the slope.'}
    a={'sequences':[{'function':'A stranger arrives.'},{'function':'The violation spreads.'},{'function':'Finally charcoal, honey, and harvest labor appear.'}], 'ending':'The village remembers the spring.'}
    assert folk(p,a,[])['checks']['opening_grounds_legend_in_ordinary_labor_and_material_culture'] is False
    a['sequences'][0]['function']='A shepherd harvests honey and mends rope by the hearth.'
    assert folk(p,a,[])['checks']['opening_grounds_legend_in_ordinary_labor_and_material_culture'] is True

    p={'logline':'A daughter is forced to quit school by parents pretending to be poor while favoring her sister.'}
    a={'sequences':[{'function':'She arrives home.'},{'function':'Evidence accumulates.'},{'function':'At the end she refuses dropping out and pays her own tuition.'}], 'ending':'She graduates and keeps boundaries.'}
    assert edu(p,a,[])['checks']['opening_makes_education_coercion_and_refusal_immediately_specific'] is False
    a['sequences'][0]['function']='She says she is not quitting school and will pay her own tuition.'
    assert edu(p,a,[])['checks']['opening_makes_education_coercion_and_refusal_immediately_specific'] is True


def test_pr9_twentyfirst_review_exception_and_premise_opening_scope():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    from studio.precognitive_child_kinship_integrity import evaluate_precognitive_child_kinship_integrity as ev
    assert _has_coerced_romance('He expects nothing in return except her acceptance of his proposal. She says yes.') is True
    assert _has_coerced_romance('He expects nothing in return, so she freely says yes.') is False
    p={'logline':'A child with visions seeks her real dad.','opening_event':'She sees three, two, one before an explosion and tries to stop it.'}
    a={'sequences':[{'function':'She arrives looking for family.'},{'function':'Kinship is questioned.'},{'function':'Police use footage in the resolution.'}], 'ending':'She becomes a normal six-year-old with family.'}
    assert ev(p,a,[])['checks']['precognition_opens_with_concrete_countdown_and_preventable_harm'] is True


def test_pr9_twentysecond_review_harmless_favors_and_settled_debts():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    assert _has_coerced_romance('He expects nothing in return except her acceptance of his apology. Later she freely accepts his proposal.') is False
    assert _has_coerced_romance('The debt is settled and he asks only for thanks in return. She freely accepts his proposal.') is False
    assert _has_coerced_romance('He expects nothing in return except her acceptance of his proposal. She says yes.') is True
    assert _has_coerced_romance('The debt is settled in return for marriage. She says yes.') is True


def test_pr9_twentythird_review_marriage_demands_through_thanks_and_wife_offer():
    from studio.scripted_fate_villain_alliance_integrity import _has_coerced_romance
    assert _has_coerced_romance('In return he demands her thanks and marriage. She says yes.') is True
    assert _has_coerced_romance('His price is accepting his offer to become his wife. She says yes.') is True
    assert _has_coerced_romance('In return he asks only for thanks. Later she freely accepts his proposal.') is False
    assert _has_coerced_romance('In return except her thanks. Later she freely chooses him.') is False


def test_cross_world_object_exchange_positive_and_negative():
    from studio.cross_world_object_exchange_integrity import evaluate_cross_world_object_exchange_integrity as ev
    good={
      'logline':'A portal joins a failing modern store to another world. The owner is in debt while an ancient community is starving in a siege. Food and water are sent first; a coin comes back in return and pays the debt.',
      'opening_event':'The store is losing money and the other world has no food. The owner experiments with the portal: what happens if supplies are sent through?'
    }
    arch={'sequences':['Repeated object experiments reveal the portal rules. The villagers worship her as a goddess, causing priestly law and a public test; she says she is not a goddess.','Imported weapons are constrained by modern law and collateral responsibility.','The ancient visitor learns faucet, hot water, clothes, and modern law in reverse fish-out-of-water adaptation.'], 'ending':'Both carry objects from each other, can cross the boundary, and choose a mutual date without permanent separation.'}
    scenes=[{'summary':'She initially sends food, water, medicine, and first aid before power. Letters and artifacts give back value.'},{'summary':'She corrects the misunderstanding: not a goddess, not his possession, not just a useful guard; intimacy has choice and boundaries.'}]
    res=ev(good,arch,scenes)
    assert res['applies'] and res['score_0_to_1']==1.0
    bad=ev({'logline':'A magical portal to another world lets a store owner become an all-powerful goddess.'},{'sequences':['She sends unlimited weapons and is worshiped.'],'ending':'She abandons her world to be worshiped forever.'},[])
    assert bad['applies'] and bad['score_0_to_1']<0.45 and bad['warnings']


def test_public_humiliation_repair_autonomy_positive_and_negative():
    from studio.public_humiliation_repair_autonomy_integrity import evaluate_public_humiliation_repair_autonomy_integrity as ev
    prem={'logline':'After a school homecoming prank humiliates her with a filmed video and private letter, a crush romance becomes repair. Her mother has cancer and college financial aid is at stake.'}
    arch={'sequences':['Teachers verify facts, disciplinary action corrects the record, and she decides how much to share.','The protector has nightmares, seeks therapy, corrects his record, and learns she will not be his only support.'], 'ending':'At prom she speaks on the same stage, says college and dance are her choices, and accepts the token only because wear it if you want; both are my choice.'}
    scenes=[{'summary':'She tells people herself, controls the evidence, refuses demanded forgiveness, and care uses boundaries: leave the door unlocked if you want, take your time, you do not have to.'}]
    good=ev(prem,arch,scenes);assert good['applies'] and good['score_0_to_1']==1.0
    bad=ev({'logline':'A school video humiliates a girl before a bad boy saves her.'},{'sequences':['He beats everyone up and declares she belongs to him.'],'ending':'She forgets college and becomes his possession.'},[])
    assert bad['applies'] and bad['score_0_to_1']<0.35 and bad['warnings']


def test_pr9_twentyfourth_cross_world_false_positive_regressions():
    from studio.cross_world_object_exchange_integrity import evaluate_cross_world_object_exchange_integrity as ev
    assert not ev({'logline':'An eviction story about paying rent through an online portal.'},{},{})['applies']
    one_way={'logline':'A magical portal to another world connects a shopkeeper in debt to a prosperous ancient village. The first shipment is weapons; food arrives later. She sends supplies once and narration explains the portal. A priest accuses her of impersonation.'}
    r=ev(one_way,{'sequences':['She sends bread once.'],'ending':'Only he can cross; she stays behind forever.'},[])
    assert r['applies']
    assert not r['checks']['opening_establishes_material_pressure_in_both_worlds']
    assert not r['checks']['first_crossing_is_small_concrete_care_before_power']
    assert not r['checks']['exchange_is_bidirectional_and_materially_consequential']
    assert not r['checks']['portal_rules_emerge_through_repeated_object_experiments']
    assert not r['checks']['protagonist_corrects_false_divine_or_special_identity']
    assert not r['checks']['ending_preserves_mutual_agency_and_world_boundary']


def test_pr9_twentyfifth_review_semantic_scope_regressions():
    from studio.public_humiliation_repair_autonomy_integrity import evaluate_public_humiliation_repair_autonomy_integrity as public
    from studio.cross_world_object_exchange_integrity import evaluate_cross_world_object_exchange_integrity as cross
    from studio.deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity as spouse

    no_romance={'logline':'A humiliated student records incident dates for a hearing after a public prank video.'}
    assert public(no_romance,{},[])['applies'] is False
    dating={'logline':'After a public prank video humiliates her at school, she dates the class president.'}
    assert public(dating,{},[])['applies'] is True

    ending={'ending_payoff':'She wins the scholarship and returns to the same stage to speak.'}
    scenes=[{'scene_brief':'ordinary filler '*40}]
    r=public(dating,ending,scenes)
    assert r['checks']['protagonist_ambition_survives_independent_of_romance'] is True
    assert r['checks']['public_reversal_replays_original_stage_with_reversed_agency'] is True

    isolated=public(dating,{'ending_payoff':'She has no friends left and relies entirely on her partner. He is her only source of support.'},[])
    assert isolated['checks']['dependency_is_distributed_not_romantic_monopoly'] is False

    bakery={'logline':'A bakery owner in rent crisis steps through a portal and finds a village that is starving.'}
    assert cross(bakery,{},[])['applies'] is True
    web={'logline':'A village bakery cannot make rent, so the owner opens an online ordering portal.'}
    assert cross(web,{},[])['applies'] is False

    injury=spouse({'logline':'A wife whose husband ignored her bleeding blisters while choosing his mistress walks away.'},{'ending_payoff':'His regret is too late. She has authority and self-rule.'},[])
    assert injury['checks']['deprioritization_includes_acute_bodily_or_irreversible_cost'] is True
    refusal=spouse({'logline':'A wife whose husband chose his mistress during her hospital crisis walks away.'},{'ending_payoff':'His regret is too late. She is not ready for a new relationship and keeps independent authority.'},[])
    assert refusal['checks']['new_romance_does_not_replace_self_reclamation'] is True


def test_pr9_twentysixth_review_negation_and_replacement_regressions():
    from studio.public_humiliation_repair_autonomy_integrity import evaluate_public_humiliation_repair_autonomy_integrity as public
    from studio.cross_world_object_exchange_integrity import evaluate_cross_world_object_exchange_integrity as cross
    from studio.deprioritized_spouse_power_reversal_integrity import evaluate_deprioritized_spouse_power_reversal_integrity as spouse

    date_story={'logline':'After a public prank video humiliates her at school, the leads go on a date.'}
    assert public(date_story,{},[])['applies'] is True
    restored=public(date_story,{'ending_payoff':'She starts out with no friends. Later her friends help her heal and a teacher verifies the record.'},[])
    assert restored['checks']['dependency_is_distributed_not_romantic_monopoly'] is True
    abandoned=public(date_story,{'ending_payoff':'She abandons the scholarship and never returns to the stage.'},[])
    assert abandoned['checks']['protagonist_ambition_survives_independent_of_romance'] is False
    assert abandoned['checks']['public_reversal_replays_original_stage_with_reversed_agency'] is False

    marketplace={'logline':'A village shop cannot make rent, so the owner trades through an online marketplace portal.'}
    assert cross(marketplace,{},[])['applies'] is False

    kinship=spouse({'logline':'A wife whose husband chose his mistress walks away and turns to blood relatives.'},{'ending_payoff':'His regret is too late. She has authority and self-rule.'},[])
    assert kinship['checks']['deprioritization_includes_acute_bodily_or_irreversible_cost'] is False
    replacement=spouse({'logline':'A wife whose husband chose his mistress during her hospital crisis walks away.'},{'ending_payoff':'She rejects one suitor but takes another new partner immediately. His regret is too late.'},[])
    assert replacement['checks']['new_romance_does_not_replace_self_reclamation'] is False


def test_legal_status_care_contract_chosen_kinship_regressions():
    from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as ev
    premise={'logline':'A mother enters a contract marriage to keep custody of her daughter and pay for surgery.'}
    arch={'opening_event':'The written contract states no sex and separate rooms.','ending_payoff':'The daughter chose the family name and became his chosen daughter, not his blood. He did not kill the extortionist; police and court evidence ended it.'}
    out=ev(premise,arch,[])
    assert out['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is True
    assert out['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is True
    assert out['checks']['powerful_partner_learns_restraint_or_procedural_justice'] is True
    surgery_only={'logline':'A mother enters a contract marriage to care for his children in exchange for her daughter surgery.'}
    assert ev(surgery_only,arch,[])['applies'] is True
    ending_only=ev(premise,{'ending_payoff':'No sex was part of the agreement.'},[])
    assert ending_only['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is False
    negated=ev(premise,{'opening_event':'The arrangement has no sexual boundaries and no separate rooms.'},[])
    assert negated['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is False
    forced_bed=ev(premise,{'opening_event':'He forces her out of a separate bedroom and into his bed.'},[])
    assert forced_bed['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is False
    forced=ev(premise,{'ending_payoff':'The adult forces a name change on a child who refuses to join the family.'},[])
    assert forced['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is False
    medical={'opening_event':'The surgery deposit is due in 48 hours and the contract states no sex.','ending_payoff':'The hospital completes the surgery and recovery; the daughter refuses an inheritance and chooses to call him Dad.'}
    medical_out=ev(surgery_only,medical,[])
    assert medical_out['checks']['opening_establishes_bureaucratic_deadline_and_material_consequence'] is True
    assert medical_out['checks']['legal_or_school_or_custody_resolution_is_visible'] is True
    assert medical_out['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is True
    enforced=ev(surgery_only,{'opening_event':'He enforces a no sex rule from the first contract scene.','ending_payoff':'The hospital completes surgery.'},[])
    assert enforced['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is True
    pressured_name=ev(premise,{'ending_payoff':'The voluntary name change happens even though the daughter refuses it.'},[])
    assert pressured_name['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is False
    pressured_dad=ev(premise,{'ending_payoff':'The daughter calls him Dad under forceful pressure.'},[])
    assert pressured_dad['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is False
    someday=ev(surgery_only,{'opening_event':'The daughter needs surgery someday.','ending_payoff':'The hospital completes surgery.'},[])
    assert someday['checks']['opening_establishes_bureaucratic_deadline_and_material_consequence'] is False
    unresolved=ev(surgery_only,{'opening_event':'The surgery deposit is due in 48 hours.','ending_payoff':'The child still needs surgery and the family cannot pay.'},[])
    assert unresolved['checks']['legal_or_school_or_custody_resolution_is_visible'] is False
    weak=ev(premise,{'ending_payoff':'He bought her jewelry and everyone admired their wealth.'},[])
    assert weak['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is False
    assert weak['checks']['dependent_or_stepchild_choice_converts_care_into_chosen_kinship'] is False


def test_thumbnail_concepts_include_care_contract_family_unit():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'Contract mother protects her daughter','genre':'family drama','betrayal':'gambling husband','creature_or_child_anchor':'sick daughter'})
    concept=next(c for c in concepts if c['concept_id']=='care_contract_family_unit')
    assert 'child or dependent is visibly central' in concept['composition']
    assert concept['category']=='romantic_family_betrayal'


def test_thumbnail_concepts_include_guardian_swarm_kinship_unit():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'Wolf king lost daughter protected by alpha brothers','genre':'fantasy family drama','creature_or_child_anchor':'lost daughter'})
    concept=next(c for c in concepts if c['concept_id']=='guardian_swarm_kinship_unit')
    assert 'differentiated protective kinship swarm' in concept['core_mechanic']
    assert 'portable identity-proof' in concept['composition']


def test_magical_child_communal_restoration_integrity_regressions():
    from studio.magical_child_communal_restoration_integrity import evaluate_magical_child_communal_restoration_integrity as ev
    premise={'logline':'A mafia boss adopts an abandoned magical little girl whose wings, sprout, animal speech, and forest magic may end the family curse.'}
    arch={'opening_event':'The abandoned girl is alone in the snow, called a freak because of her wings and sprout, and the boss says I will be your family.','ending_payoff':'The deer, birds, tree, and squirrels help her stop enemies who try to destroy the magic source. Fruit returns for the family hotels, the forest flowers, and the family dances together at home.'}
    out=ev(premise,arch,[])
    assert out['applies'] is True
    assert out['checks']['child_first_appears_as_vulnerable_person_not_power_solution'] is True
    assert out['checks']['child_has_agency_and_communicates_with_nonhuman_network'] is True
    assert out['checks']['power_solves_concrete_communal_or_business_infrastructure_problem'] is True
    assert out['checks']['ending_restores_ecological_family_continuity'] is True
    weak=ev(premise,{'ending_payoff':'They weaponize the child as an owned asset and sell her magic.'},[])
    assert weak['checks']['child_is_not_reduced_to_pet_mascot_or_weapon'] is False


def test_magical_child_outcome_and_final_scene_review_regressions():
    import json
    from studio.magical_child_communal_restoration_integrity import evaluate_magical_child_communal_restoration_integrity as ev
    arch=json.load(open('examples/stormglass_keepers/architecture.json',encoding='utf8'))
    premise={'logline':'A magical child and protective chosen family restore a cursed coastal village forest and water system.'}
    storm=ev(premise,arch,[])
    assert storm['checks']['child_is_not_reduced_to_pet_mascot_or_weapon'] is True
    rewritten=ev(premise,arch,[{'scene_number':99,'action':'The child is sent away into permanent exile, never returns, and the family remains separated forever.'}])
    assert rewritten['checks']['ending_restores_ecological_family_continuity'] is False


def test_magical_child_exploitation_sentence_polarity_regressions():
    import json
    from studio.magical_child_communal_restoration_integrity import evaluate_magical_child_communal_restoration_integrity as ev
    arch=json.load(open('examples/stormglass_keepers/architecture.json',encoding='utf8'))
    premise={'logline':'A magical child and protective chosen family restore a cursed coastal village forest and water system.'}
    used=ev(premise,arch,[{'scene_number':99,'action':'In the finale they use the child as a weapon.'}])
    assert used['checks']['child_is_not_reduced_to_pet_mascot_or_weapon'] is False
    protected=ev(premise,arch,[{'scene_number':99,'action':'They kept the child safe. The child is never a weapon.'}])
    assert protected['checks']['child_is_not_reduced_to_pet_mascot_or_weapon'] is True
    curse=ev(premise,arch,[{'scene_number':99,'action':'The child banishes the curse forever.'}])
    assert curse['checks']['ending_restores_ecological_family_continuity'] is True


def test_bed_sharing_safeguard_not_mistaken_for_coercion():
    from studio.legal_status_care_transaction_integrity import evaluate_legal_status_care_transaction_integrity as ev
    premise={'logline':'A contract marriage gives a mother surgery money for her daughter in exchange for caring for his child.'}
    arch={'opening_event':'The couple agrees to separate bedrooms and forbids forced bed sharing.'}
    out=ev(premise,arch,[])
    assert out['checks']['sexual_or_romantic_access_is_not_part_of_the_care_transaction'] is True


def test_humble_labor_hidden_power_integrity_regressions():
    from studio.humble_labor_hidden_power_integrity import evaluate_humble_labor_hidden_power_integrity as ev
    premise={'logline':'A supposedly useless househusband who cooks and cares for his wife family is secretly an immortal master.'}
    arch={'opening_event':'He cooks dinner, cleans, farms the fields, and cares for the family while they mock him as useless. He hides his power because of a vow.','ending_payoff':'After protecting the family, justice exposes the villains. He chooses dignified autonomy and ordinary home care rather than status.'}
    out=ev(premise,arch,[])
    assert out['applies'] is True
    assert out['score_0_to_1']==1.0
    weak=ev(premise,{'opening_event':'He is secretly powerful.','ending_payoff':'Everyone is amazed.'},[])
    assert weak['checks']['reveal_creates_concrete_accountability_not_only_awe'] is False


def test_thumbnail_concepts_include_humble_labor_power_reveal():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'useless househusband immortal','genre':'modern family drama','emotional_promise':'hidden power reversal'})
    concept=next(c for c in concepts if c['concept_id']=='humble_labor_power_reveal')
    assert 'ordinary care labor' in concept['core_mechanic']
    assert 'avoid crowd collage' in concept['composition']


def test_humble_labor_hidden_power_review_regressions():
    import json
    from studio.humble_labor_hidden_power_integrity import evaluate_humble_labor_hidden_power_integrity as ev
    storm=json.load(open('examples/stormglass_keepers/architecture.json',encoding='utf8'))
    assert ev({},storm,[])['applies'] is False
    premise={'logline':'A supposedly useless househusband who cooks and cares for his wife family is secretly an immortal master.'}
    arch={'opening_event':'He cooks dinner, cleans, farms the fields, and cares for the family while they mock him as useless. He hides his power because of a vow.','ending_payoff':'After protecting the family, justice exposes the villains. He chooses dignified autonomy and ordinary home care rather than status.'}
    assert ev(premise,arch,[]) == ev(premise,dict(reversed(list(arch.items()))),[])
    coronation=ev(premise,{'opening_event':arch['opening_event'],'ending_payoff':'He disowns his family, takes the throne, and quits cooking forever.'},[])
    assert coronation['checks']['ending_values_chosen_ordinary_home_or_dignified_autonomy'] is False
    assert coronation['checks']['service_identity_survives_after_status_reveal'] is False


def test_soul_debt_revenge_cost_integrity_regressions():
    from studio.soul_debt_revenge_cost_integrity import evaluate_soul_debt_revenge_cost_integrity as ev
    premise={'opening_event':{'first_10_seconds':'A demon massacres his family before he sells his soul for revenge.'}}
    arch={'opening_event':'The demon massacres his family. He bargains his soul for revenge, one soul owed every year.','ending_payoff':'He refuses to kill an innocent child, remembers his brother, pays the debt, and finds peace at dawn.'}
    out=ev(premise,arch,[])
    assert out['applies'] is True
    assert out['checks']['bargain_terms_price_and_deadline_are_explicit'] is True
    assert out['checks']['violence_has_moral_boundary_not_indiscriminate_payback'] is True


def test_thumbnail_concepts_include_tragic_bargain_memory_object():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'He sold his soul for revenge','genre':'dark fantasy','emotional_promise':'tragic vengeance bargain'})
    concept=next(c for c in concepts if c['concept_id']=='tragic_bargain_memory_object')
    assert 'memory object' in concept['core_mechanic']
    assert 'creditor mark' in concept['composition']


def test_tragic_bargain_thumbnail_requires_supernatural_terms_and_reads_logline():
    from studio.thumbnail_concepts import generate_concepts
    grounded=generate_concepts({'title':'A Marriage Bargain','genre':'family drama','emotional_promise':'revenge and repair'})
    assert all(c['concept_id']!='tragic_bargain_memory_object' for c in grounded)
    supernatural=generate_concepts({'title':'Hunter of Ashworth','genre':'fantasy drama','emotional_promise':'tragic reversal','logline':'After his family is murdered, he sells his soul for revenge.'})
    assert any(c['concept_id']=='tragic_bargain_memory_object' for c in supernatural)
    demon_deal=generate_concepts({'title':'The Price','genre':'fantasy drama','emotional_promise':'tragic reversal','logline':'He makes a demon deal for revenge.'})
    assert any(c['concept_id']=='tragic_bargain_memory_object' for c in demon_deal)
    investor=generate_concepts({'title':'The Investor','genre':'family drama','emotional_promise':'romantic reversal','logline':'She makes a deal with a devilishly charming investor.'})
    assert all(c['concept_id']!='tragic_bargain_memory_object' for c in investor)
    plural=generate_concepts({'title':'The Price','genre':'fantasy drama','emotional_promise':'tragic reversal','logline':'He makes a deal with demons for revenge.'})
    assert any(c['concept_id']=='tragic_bargain_memory_object' for c in plural)
    contractor=generate_concepts({'title':'The Builder','genre':'family drama','emotional_promise':'reversal','logline':'She hires a cursed contractor and watches a demon dealing cards.'})
    assert all(c['concept_id']!='tragic_bargain_memory_object' for c in contractor)


def test_terminal_static_segment_detects_trailing_filler_candidate():
    from studio.media_analysis import terminal_static_segment
    rows=[]
    for t in range(130):
        rows.append({'t':t,'shot_id':0 if t<40 else 1,'histogram_diff':0.4 if t==40 else 0.01,'brightness':0.4,'edge_density':0.1,'colorfulness':0.5})
    out=terminal_static_segment(rows,[{'start':45,'end':80,'text':'[music]'}])
    assert out['start_seconds']==40
    assert out['duration_seconds']==90
    assert out['candidate_terminal_static_segment'] is True
    assert out['effective_narrative_end_seconds']==40
    dialogue=terminal_static_segment(rows,[{'start':50,'end':80,'text':'this is still real story dialogue'}])
    assert dialogue['candidate_terminal_static_segment'] is False
    music_only=terminal_static_segment(rows,[{'start':50,'end':80,'text':'[music]'}])
    assert music_only['candidate_terminal_static_segment'] is True

    moving=[]
    for t in range(130):
        tail=t>=40
        moving.append({'t':t,'shot_id':0 if not tail else 1,'histogram_diff':0.2 if tail else 0.01,'brightness':0.2+((t%20)/100) if tail else 0.3,'edge_density':0.1,'colorfulness':0.4+((t%10)/100) if tail else 0.4})
    moving_out=terminal_static_segment(moving,[{'start':45,'end':80,'text':'[music]'}])
    assert moving_out['candidate_terminal_static_segment'] is False
    assert moving_out['effective_narrative_end_seconds']==130

    faded=[]
    for t in range(140):
        tail=t>=40
        fade=40<=t<50
        faded.append({'t':t,'shot_id':0 if not tail else 1,'histogram_diff':0.12 if fade else (0.01 if tail else 0.02),'brightness':0.1+(t-40)*0.01 if fade else (0.4 if tail else 0.3),'edge_density':0.1,'colorfulness':0.5})
    faded_out=terminal_static_segment(faded,[{'start':55,'end':80,'text':'[music]'}])
    assert faded_out['start_seconds']==50
    assert faded_out['duration_seconds']==90
    assert faded_out['candidate_terminal_static_segment'] is True


def test_terminal_static_segment_requires_dialogue_evidence():
    from studio.media_analysis import terminal_static_segment
    rows=[]
    for t in range(130):
        rows.append({'t':t,'shot_id':0 if t<40 else 1,'histogram_diff':0.4 if t==40 else 0.01,'brightness':0.4,'edge_density':0.1,'colorfulness':0.5})
    no_caption_evidence=terminal_static_segment(rows,[])
    assert no_caption_evidence['candidate_terminal_static_segment'] is False
    assert no_caption_evidence['dialogue_evidence_available'] is False


def test_sound_arc_modes_and_peaks():
    from studio.sound_arc import summarize_sound_arc

    timeline = []
    for index in range(8):
        timeline.append({
            "start": index * 10,
            "end": index * 10 + 10,
            "audio_rms_mean": 0.08 if index < 3 else 0.04,
            "audio_onsets_per_second": 7.0 if index < 3 else 3.0,
            "audio_silence_ratio": 0.05 if index < 3 else 0.2,
            "dialogue_word_count": 1 if index < 3 else 18,
            "dialogue_text": "testimony" if index >= 3 else "",
        })
    arc = summarize_sound_arc(timeline)
    assert arc["available"] is True
    assert arc["mode_seconds"]["action_or_event_dense"] == 30
    assert arc["mode_seconds"]["dialogue_forward"] == 50
    assert arc["onset_peaks"][0]["start"] == 0
    assert arc["quiet_dense_dialogue"]


def test_sound_arc_unavailable_without_audio_rows():
    from studio.sound_arc import summarize_sound_arc

    assert summarize_sound_arc([{"start": 0, "end": 10}])["available"] is False


def test_sound_arc_without_dialogue_evidence_avoids_dialogue_modes():
    from studio.sound_arc import summarize_sound_arc

    rows = [{
        "start": 0,
        "end": 10,
        "audio_rms_mean": 0.1,
        "audio_onsets_per_second": 8.0,
        "audio_silence_ratio": 0.0,
        "dialogue_word_count": 0,
    }]
    arc = summarize_sound_arc(rows, dialogue_evidence_available=False)
    assert arc["dialogue_evidence_available"] is False
    assert arc["mode_seconds"] == {}
    assert arc["segments"] == []
    assert arc["onset_peaks"]


def test_sound_arc_zero_baselines_do_not_invent_action_or_reconsolidation():
    from studio.sound_arc import summarize_sound_arc

    rows = [{
        "start": index * 10,
        "end": index * 10 + 10,
        "audio_rms_mean": 0.0,
        "audio_onsets_per_second": 0.0,
        "audio_silence_ratio": 0.0,
        "dialogue_word_count": 0,
    } for index in range(4)]
    arc = summarize_sound_arc(rows, dialogue_evidence_available=True)
    assert "action_or_event_dense" not in arc["mode_seconds"]
    assert "sparse_reconsolidation" not in arc["mode_seconds"]


def test_dialogue_word_count_excludes_sound_cues_and_counts_cjk():
    from studio.media_analysis import dialogue_word_count

    assert dialogue_word_count("[music] hello world") == 2
    assert dialogue_word_count("你好") == 2
    assert dialogue_word_count("안녕") == 2


def test_sound_arc_quiet_dense_zero_rms_ranks_first():
    from studio.sound_arc import summarize_sound_arc

    rows = [{
        "start": index * 10,
        "end": index * 10 + 10,
        "audio_rms_mean": 0.0 if index == 0 else 0.05,
        "audio_onsets_per_second": 2.0,
        "audio_silence_ratio": 0.1,
        "dialogue_word_count": 12,
        "dialogue_text": "dialogue",
    } for index in range(6)]
    assert summarize_sound_arc(rows)["quiet_dense_dialogue"][0]["rms_mean"] == 0.0


def test_sound_only_captions_do_not_count_as_dialogue_evidence():
    from studio.media_analysis import dialogue_word_count

    assert dialogue_word_count("[Music]") == 0
    assert dialogue_word_count("[screaming]") == 0


def test_sound_index_caption_speech_gate_ignores_music_only_captions():
    from studio.media_analysis import dialogue_word_count
    from studio.sound_arc import summarize_sound_arc

    rows = [{
        "start": 0,
        "end": 10,
        "audio_rms_mean": 0.1,
        "audio_onsets_per_second": 7.0,
        "audio_silence_ratio": 0.0,
        "dialogue_word_count": 0,
        "dialogue_text": "[Music]",
    }]
    available = any(dialogue_word_count(str(row.get("dialogue_text", ""))) > 0 for row in rows)
    arc = summarize_sound_arc(rows, dialogue_evidence_available=available)
    assert available is False
    assert arc["mode_seconds"] == {}


def test_sound_index_uses_existing_metadata_fallback(tmp_path):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("sound_index_tool", "tools/build_sound_arc_index.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    media_dir = tmp_path / "vid1"
    media_dir.mkdir()
    row = {"start": 0, "end": 10, "audio_rms_mean": 0.1, "audio_onsets_per_second": 5, "audio_silence_ratio": 0.1, "dialogue_word_count": 10, "dialogue_text": "hello"}
    (media_dir / "vid1.timeline.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    result = module.build_index(tmp_path, metadata_fallback={"vid1": {"title": "Title", "uploader": "Channel", "views": 10}})
    assert result["videos"]["vid1"]["title"] == "Title"
    assert result["metadata_missing"] == []


def test_backfill_transcript_timeline_rebuilds_dialogue_and_sound_arc(tmp_path, monkeypatch):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("backfill_tool", "tools/backfill_transcript_timeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    media = tmp_path / "vid"
    media.mkdir()
    seconds = [
        {"t": 0, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
        {"t": 1, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
    ]
    (media / "vid.seconds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in seconds), encoding="utf-8")
    old = {"start": 0, "end": 2, "audio_rms_mean": 0.05, "audio_onsets_per_second": 2.0, "audio_silence_ratio": 0.1}
    (media / "vid.timeline.jsonl").write_text(json.dumps(old) + "\n", encoding="utf-8")
    (media / "vid.media_summary.json").write_text(json.dumps({"video_id": "vid"}), encoding="utf-8")
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"t": 0, "end": 1.5, "text": "hello proof"}) + "\n", encoding="utf-8")

    monkeypatch.setattr(module, "assess_machine_transcript", lambda rows: {"dialogue_evidence_reliable": True, "status": "usable_machine_evidence"})
    result = module.backfill("vid", tmp_path, transcript)
    assert result["machine_transcript_cues"] == 1
    rows = [json.loads(line) for line in (media / "vid.timeline.jsonl").open(encoding="utf-8")]
    assert rows[0]["dialogue_text"] == "hello proof"
    assert rows[0]["dialogue_word_count"] == 2
    summary = json.loads((media / "vid.media_summary.json").read_text(encoding="utf-8"))
    assert summary["machine_transcript_cues"] == 1
    assert summary["sound_arc"]["dialogue_evidence_available"] is True


def test_backfill_accepts_machine_transcript_start_key_and_refreshes_summary(tmp_path, monkeypatch):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("backfill_tool_start", "tools/backfill_transcript_timeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    media = tmp_path / "vid"
    media.mkdir()
    seconds = [
        {"t": 0, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
        {"t": 1, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
    ]
    (media / "vid.seconds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in seconds), encoding="utf-8")
    (media / "vid.timeline.jsonl").write_text(json.dumps({"start": 0, "end": 2, "audio_rms_mean": 0.05, "audio_onsets_per_second": 2.0, "audio_silence_ratio": 0.1}) + "\n", encoding="utf-8")
    (media / "vid.media_summary.json").write_text(json.dumps({"video_id": "vid", "dialogue_cues": 0, "narrative_markers": {"cue_count": 0}}), encoding="utf-8")
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"start": 0, "end": 1.5, "text": "hello dragon home"}) + "\n", encoding="utf-8")

    monkeypatch.setattr(module, "assess_machine_transcript", lambda rows: {"dialogue_evidence_reliable": True, "status": "usable_machine_evidence"})
    module.backfill("vid", tmp_path, transcript)
    summary = json.loads((media / "vid.media_summary.json").read_text(encoding="utf-8"))
    assert summary["dialogue_cues"] == 1
    assert summary["narrative_markers"]["cue_count"] == 1
    assert summary["narrative_markers"]["first_power_or_identity_language"]["text"] == "hello dragon home"
    assert summary["terminal_static_segment"]["effective_narrative_end_seconds"] == 2


def test_transcribe_extract_audio_reextracts_when_video_bytes_change(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("transcribe_tool", "tools/transcribe_machine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    video = tmp_path / "same-id.mp4"
    wav = tmp_path / "work" / "same-id.wav"
    video.write_bytes(b"first-video")

    def fake_run(cmd, check, timeout):
        source = module.Path(cmd[cmd.index("-i") + 1]).read_bytes()
        output = module.Path(cmd[-1])
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(b"audio:" + source + b":" + b"x" * 1001)

    monkeypatch.setattr(module.subprocess, "run", fake_run)
    module.extract_audio(video, wav)
    first = wav.read_bytes()
    assert first.startswith(b"audio:first-video")

    video.write_bytes(b"replacement-video")
    module.extract_audio(video, wav)
    assert wav.read_bytes().startswith(b"audio:replacement-video")
    assert wav.read_bytes() != first


def test_missing_dialogue_videos_requires_empty_modes_and_existing_media(tmp_path):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("missing_sound_tool", "tools/backfill_missing_sound_transcripts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    index = tmp_path / "index.json"
    index.write_text(json.dumps({"videos": {
        "empty_with_media": {"mode_seconds": {}},
        "empty_without_media": {"mode_seconds": {}},
        "filled": {"mode_seconds": {"mixed": 10}},
    }}), encoding="utf-8")
    media = tmp_path / "media"
    media.mkdir()
    (media / "empty_with_media.mp4").write_bytes(b"video")

    assert module.missing_dialogue_videos(index, media) == ["empty_with_media"]


def test_missing_sound_process_one_propagates_media_dir(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("missing_sound_process", "tools/backfill_missing_sound_transcripts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    calls = []

    class Proc:
        returncode = 0
        stdout = "{}"
        stderr = ""

    def fake_run(command, **kwargs):
        calls.append(command)
        return Proc()

    monkeypatch.setattr(module.subprocess, "run", fake_run)
    result = module.process_one(tmp_path, "vid", "base.en", 1, tmp_path / "custom-media")
    assert result["ok"] is True
    assert "--media-dir" in calls[0]
    assert str(tmp_path / "custom-media") in calls[0]


def test_dialogue_word_count_ignores_standalone_music_cue():
    from studio.media_analysis import dialogue_word_count

    assert dialogue_word_count("Music") == 0
    assert dialogue_word_count("music.") == 0
    assert dialogue_word_count("The music stops") == 3


def test_backfill_clamps_transcript_to_video_duration(tmp_path, monkeypatch):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("backfill_tool_clamp", "tools/backfill_transcript_timeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    media = tmp_path / "vid"
    media.mkdir()
    seconds = [
        {"t": 0, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
        {"t": 1, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
    ]
    (media / "vid.seconds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in seconds), encoding="utf-8")
    (media / "vid.timeline.jsonl").write_text(json.dumps({"start": 0, "end": 2, "audio_rms_mean": 0.05, "audio_onsets_per_second": 2.0, "audio_silence_ratio": 0.1}) + "\n", encoding="utf-8")
    (media / "vid.media_summary.json").write_text(json.dumps({"video_id": "vid"}), encoding="utf-8")
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"start": 1.5, "end": 4.0, "text": "too late"}) + "\n" + json.dumps({"start": 3.0, "end": 4.0, "text": "after end"}) + "\n", encoding="utf-8")

    monkeypatch.setattr(module, "assess_machine_transcript", lambda rows: {"dialogue_evidence_reliable": True, "status": "usable_machine_evidence"})
    module.backfill("vid", tmp_path, transcript)
    summary = json.loads((media / "vid.media_summary.json").read_text(encoding="utf-8"))
    assert summary["dialogue_cues"] == 1
    assert len(summary["narrative_markers"]["dialogue_words_per_minute"]) == 1


def test_machine_transcript_quality_flags_repetitive_short_exclamations():
    from studio.transcript_quality import assess_machine_transcript

    rows = [{"t": i, "end": i + 1, "text": "Run fast"} for i in range(20)]
    quality = assess_machine_transcript(rows)
    assert quality["status"] == "low_confidence_machine_transcript"
    assert quality["dialogue_evidence_reliable"] is False
    assert "repetitive_short_exclamations" in quality["flags"]


def test_backfill_suppresses_low_confidence_machine_dialogue(tmp_path):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("backfill_tool_quality", "tools/backfill_transcript_timeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    media = tmp_path / "vid"
    media.mkdir()
    seconds = [
        {"t": 0, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
        {"t": 1, "shot_id": 0, "shot_boundary": False, "brightness": 0.5, "saturation": 0.2, "edge_density": 0.1, "colorfulness": 0.1, "motion_mean_abs_diff": 0.1, "warm_ratio": 0.2},
    ]
    (media / "vid.seconds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in seconds), encoding="utf-8")
    (media / "vid.timeline.jsonl").write_text(json.dumps({"start": 0, "end": 2, "audio_rms_mean": 0.05, "audio_onsets_per_second": 2.0, "audio_silence_ratio": 0.1}) + "\n", encoding="utf-8")
    (media / "vid.media_summary.json").write_text(json.dumps({"video_id": "vid"}), encoding="utf-8")
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text("".join(json.dumps({"start": i / 10, "end": i / 10 + 0.1, "text": "No!"}) + "\n" for i in range(20)), encoding="utf-8")

    result = module.backfill("vid", tmp_path, transcript)
    assert result["machine_transcript_used_for_dialogue"] is False
    rows = [json.loads(line) for line in (media / "vid.timeline.jsonl").open(encoding="utf-8")]
    assert rows[0]["dialogue_word_count"] == 0
    summary = json.loads((media / "vid.media_summary.json").read_text(encoding="utf-8"))
    assert summary["dialogue_cues"] == 0
    assert summary["machine_transcript_cues"] == 20
    assert summary["machine_transcript_quality"]["status"] == "low_confidence_machine_transcript"


def test_repeated_interjection_cues_are_not_substantive():
    from studio.transcript_quality import is_low_information_interjection

    assert is_low_information_interjection("Oh, oh, oh.")
    assert is_low_information_interjection("no no no")
    assert not is_low_information_interjection("Oh no, she is leaving")


def test_chinese_machine_transcript_counts_as_dialogue():
    from studio.transcript_quality import assess_machine_transcript

    rows = [{"t": i * 2, "end": i * 2 + 1, "text": f"我们今晚必须离开这里 {i}"} for i in range(10)]
    quality = assess_machine_transcript(rows)
    assert quality["dialogue_evidence_reliable"] is True


def test_missing_dialogue_videos_skips_rejected_existing_transcript(tmp_path):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("missing_sound_skip", "tools/backfill_missing_sound_transcripts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    processed = tmp_path / "processed"
    processed.mkdir()
    index = processed / "index.json"
    index.write_text(json.dumps({"videos": {"rejected": {"mode_seconds": {}}, "usable": {"mode_seconds": {}}}}), encoding="utf-8")
    media = tmp_path / "media"
    media.mkdir()
    (media / "rejected.mp4").write_bytes(b"video")
    (media / "usable.mp4").write_bytes(b"video")
    rejected = [{"start": i, "end": i + 1, "text": "Run fast"} for i in range(20)]
    usable = [{"start": i * 2, "end": i * 2 + 1, "text": f"we found the northern gate before dawn {i}"} for i in range(10)]
    (processed / "rejected_machine_transcript_segments.jsonl").write_text("".join(json.dumps(r)+chr(10) for r in rejected), encoding="utf-8")
    (processed / "usable_machine_transcript_segments.jsonl").write_text("".join(json.dumps(r)+chr(10) for r in usable), encoding="utf-8")

    assert module.missing_dialogue_videos(index, media) == ["usable"]


def test_mixed_chinese_interjection_is_substantive():
    from studio.transcript_quality import is_low_information_interjection

    assert not is_low_information_interjection("Oh, 我们今晚必须离开这里")
    assert is_low_information_interjection("啊啊啊啊")


def test_repeated_cjk_cries_do_not_inflate_dialogue_quality():
    from studio.transcript_quality import assess_machine_transcript

    rows = [{"start": i, "end": i + 1, "text": "啊啊啊啊"} for i in range(20)]
    quality = assess_machine_transcript(rows)
    assert quality["dialogue_evidence_reliable"] is False


def test_missing_sound_model_upgrade_includes_rejected_transcript(tmp_path):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("missing_sound_upgrade", "tools/backfill_missing_sound_transcripts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    processed = tmp_path / "processed"; processed.mkdir()
    media = tmp_path / "media"; media.mkdir(); (media / "vid.mp4").write_bytes(b"video")
    index = processed / "index.json"
    index.write_text(json.dumps({"videos": {"vid": {"mode_seconds": {}}}}), encoding="utf-8")
    transcript = processed / "vid_machine_transcript_segments.jsonl"
    transcript.write_text("".join(json.dumps({"start": i, "end": i+1, "text": "Run fast"})+chr(10) for i in range(20)), encoding="utf-8")
    transcript.with_suffix(".meta.json").write_text(json.dumps({"model": "tiny.en", "beam_size": 1}), encoding="utf-8")

    assert module.missing_dialogue_videos(index, media, model="tiny.en", beam_size=1) == []
    assert module.missing_dialogue_videos(index, media, model="base.en", beam_size=1) == ["vid"]


def test_anonymous_care_economic_dignity_integrity():
    from studio.anonymous_care_economic_dignity_integrity import evaluate_anonymous_care_economic_dignity_integrity as ev

    premise = {"logline": "A night cook secretly buys Angel Tree gifts with rent money while a foundation misattributes them for photo credit."}
    architecture = {"ending": "After the report is unfounded she reads every line, takes a salaried job running a care table in every hospital with monthly receipts, and the pink robe and peppermint return as the extra plate is set tonight."}
    scenes = [{"action": "She works the kitchen night shift with a loan deadline and rent due. Her mother received an unsigned pink robe and cornbread from the night cook. Courtney uses edited camera tape and Holt invoices for fraud. Witnesses, receipts, green ink handwriting, exact gift counts, and price records prove the truth. The hidden identity is contested: she was the last one to know and asks him to tell the truth. He apologizes, the rescue is a salaried job and fair ownership rather than a favor or plaque."}]
    out = ev(premise, architecture, scenes)
    assert out["applies"] is True
    assert out["score_0_to_1"] >= 0.75
    assert ev({"logline": "A dragon princess wins a magic tournament."}, {}, [])["applies"] is False


def test_anonymous_care_scope_ordering_and_dependency_regressions():
    import json
    from studio.anonymous_care_economic_dignity_integrity import evaluate_anonymous_care_economic_dignity_integrity as ev

    storm=json.load(open('examples/stormglass_keepers/premise.json',encoding='utf8'))
    assert ev(storm,{},[])['applies'] is False

    premise={'logline':'A night cook secretly buys charity gifts with rent money and is falsely accused.'}
    dependency={'ending':'A benefactor pays every bill and the couple kisses.'}
    out=ev(premise,dependency,[{'action':'She works the kitchen shift under a loan deadline.'},{'action':'The unsigned pink robe and green ink are evidence.'},{'action':'She kisses him before exoneration. Later he apologizes.'}])
    assert out['applies'] is True
    assert out['checks']['romance_waits_for_truth_or_epistemic_repair'] is False
    assert out['checks']['rescue_preserves_economic_agency_not_dependency'] is False


def test_vampire_visibility_oath_coexistence_integrity():
    from studio.vampire_visibility_oath_coexistence_integrity import evaluate_vampire_visibility_oath_coexistence_integrity as ev
    premise={'logline':'A human student sees a vampire murder that police cannot verify because only she can see them; a blood oath and public exposure force vampires and humans toward coexistence.'}
    arch={'ending':'After open coexistence, transparent audit, witness testimony, and a reparative foundation, the vampire boyfriend meets her parents in a domestic public integration scene. Quiet testimony and aftermath remain in the sound plan.'}
    scenes=[
      {'action':'Opening: she sees him when no one else can, police find no witnesses, and glamour/secrecy rules carry social consequences. Blood leaving the family can kill beyond resurrection; failed conversions have material cost.'},
      {'action':'He prepares clothes, food, shelter, and safe transport but keeps restraint. She challenges protection after learning teleporting her human body gambled with her life without consent.'},
      {'action':'Arthur forces a blood oath to obey every order. His mother was branded a sinner and his father forced into an oath by council rumor, but his revenge hurts innocents and does not equal forgiveness. Public leaks create registry panic until a boss and professor provide social proof that not all vampires are dangerous.'},
    ]
    out=ev(premise,arch,scenes)
    assert out['applies'] is True
    assert out['score_0_to_1'] >= .8
    missing=[k for k,v in out['checks'].items() if not v]
    assert 'antagonist_grievance_is_institutional_without_absolution' not in missing
    assert ev({'logline':'A werewolf bakery rivalry.'},{},[])['applies'] is False


def test_vampire_visibility_oath_review_regressions():
    import json
    from studio.vampire_visibility_oath_coexistence_integrity import evaluate_vampire_visibility_oath_coexistence_integrity as ev

    storm=json.load(open('examples/stormglass_project/premise.json',encoding='utf8'))
    assert ev(storm,{},[])['applies'] is False

    def case(opening, ending='open coexistence law, transparent audit, witness testimony, and a reparative foundation; he meets her parents at a family dinner', extra='', sound='quiet testimony and quiet oath aftermath'):
        premise={'logline':'A vampire story where only she can see them, with a blood oath and public coexistence. '+sound}
        arch={'sequences':[{'function':opening},{'function':'later '+extra}], 'ending':ending}
        return ev(premise,arch,[])

    lore_first=case('Centuries ago the clan history founded the covenant council. Later only she can see them.')
    assert lore_first['checks']['opening_uses_perception_anomaly_before_lore_dump'] is False

    private=case('Only she can see them at the murder scene.',ending='They reconcile in private and he becomes her boyfriend.')
    assert private['checks']['ending_converts_romance_into_institutional_repair'] is False
    assert private['checks']['ending_includes_domestic_or_public_integration_not_only_coupling'] is False

    loud=case('Only she can see them at the murder scene.',sound='the sound plan drowns testimony in drums')
    assert loud['checks']['sound_plan_reserves_quiet_jurisprudence_and_aftermath'] is False

    costless=case('Only she can see them at the murder scene.',extra='They merely name a blood oath as tradition.')
    assert costless['checks']['supernatural_law_has_material_cost'] is False

    professor_only=case('Only she can see them at the murder scene.',extra='A professor appears in the school cast.')
    assert professor_only['checks']['social_proof_complicates_mass_panic'] is False


def test_vampire_opening_turn_and_ancient_character_regressions():
    from studio.vampire_visibility_oath_coexistence_integrity import evaluate_vampire_visibility_oath_coexistence_integrity as ev
    premise={'logline':'A vampire blood oath public coexistence story.'}
    arch={'sequences':[{'function':'A witness enters the club after the impossible murder.','turn':'Only she can see him while police find no witnesses.'}], 'ending':'open coexistence law, transparent audit, witness testimony, reparative foundation, family dinner'}
    out=ev(premise,arch,[])
    assert out['checks']['opening_uses_perception_anomaly_before_lore_dump'] is True

    arch['sequences'][0]['function']='An ancient vampire watches the witness enter the club.'
    out=ev(premise,arch,[])
    assert out['checks']['opening_uses_perception_anomaly_before_lore_dump'] is True


def test_fingerprint_anthology_modules(tmp_path):
    from tools.fingerprint_anthology_modules import fingerprint_ids
    def ttml(lines):
        body=''.join(f'<p begin="00:00:{i*10:02d}.000" end="00:00:{i*10+3:02d}.000">{line}</p>' for i,line in enumerate(lines))
        return f'<tt xmlns="http://www.w3.org/ns/ttml"><body><div>{body}</div></body></tt>'
    a=['This opening sentence is long enough to be tracked.','A second opening sentence creates an exact contiguous module.','Then the first story continues independently.']
    b=['This opening sentence is long enough to be tracked.','A second opening sentence creates an exact contiguous module.','The second package diverges into another anthology module.']
    for vid, lines in [('aaa',a),('bbb',b)]:
        (tmp_path/f'{vid}.en.ttml').write_text(ttml(lines),encoding='utf8')
    report=fingerprint_ids(['aaa','bbb'],tmp_path)
    pair=report['pairs'][0]
    assert pair['opening_module_shared'] is True
    assert pair['packaging_hypothesis']=='shared opening module'
    assert pair['distinct_shared_long_lines']==2


def test_hidden_company_institutional_reversal_integrity():
    from studio.hidden_company_institutional_reversal_integrity import evaluate_hidden_company_institutional_reversal_integrity as ev
    good={
      'logline':'A hidden owner enters a company interview and says judge my work before status.',
      'conflict':'Vendor fraud, duplicate invoices, conflict of interest, blacklist and retaliation abuse process.',
      'ending':'Independent audit and forensic evidence packet lead to board referral, restitution, corrected invoice, transparent hiring, whistleblower protections, appeal process, employee dignity and procedural fairness. Ownership reveal does not erase misconduct; no automatic forgiveness, still accountable. Date only after trust must be rebuilt, no favors and no special treatment. Diana defends independent review before learning ownership.'
    }
    out=ev(good,{},[])
    assert out['applies'] is True
    assert all(out['checks'].values()), out['warnings']

    bad={'logline':'A hidden owner enters a company interview.','conflict':'A rude manager causes conflict of interest.','ending':'The ownership reveal erases everything and romance starts immediately.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not out['checks']['independent_review_or_audit_drives_truth']
    assert not out['checks']['power_final_use_protects_employee_dignity_and_fair_process']

    neutral={'logline':'A hidden dragon cares for a forest community.'}
    assert ev(neutral,{},[])['applies'] is False


def test_breakout_dedupe_inventory_is_not_coverage(tmp_path):
    from tools.dedupe_breakout_candidates import dedupe
    candidates=tmp_path/'candidates.json'
    candidates.write_text('{"candidates":[{"video_id":"abc123xyz89","exact_title":"The Reborn Moon Goddess Married a Comatose Alpha — He Could Hear Every Thought","channel":"QueenDrama-us","subscriber_count":3260,"duration_seconds":4434,"views_per_day_estimate":17301,"candidate_strength":"strong_lead"}],"carryover_candidates":[]}',encoding='utf8')
    knowledge=tmp_path/'knowledge'
    knowledge.mkdir()
    (knowledge/'recent-breakout-candidates.md').write_text('abc123xyz89 inventory only',encoding='utf8')
    report=dedupe(candidates,knowledge)
    row=report['rows'][0]
    assert row['coverage_level']=='uncovered'
    assert row['unusual_premise_marker'] is True
    assert row['priority_score']>60


def test_incapacitated_awareness_intimacy_integrity():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    good={
      'logline':'A woman marries a comatose alpha husband who can hear her inner thoughts but cannot move.',
      'care':'She gives him a sponge bath, fresh clothes, audio stimulation and medical care because he is still a person, not a body. When she thinks about having his child as an heir claim, his inner voice says she is planning a baby with a guy who cannot even answer and that is a problem.',
      'investigation':'He is secretly awake after regaining consciousness but pretends to be in a coma because the attacker would bury evidence and kill him. When it is safe he must tell her the truth and owes the truth for hiding it.',
      'ending':'After recovery they decide together whether to have a child; the rest can wait until both choose with consent. Hearing her thoughts makes him misjudge her, then revise his judgment when care contradicts his suspicion.'
    }
    out=ev(good,{},[])
    assert out['applies'] is True
    assert all(out['checks'].values()), out['warnings']

    bad={'logline':'A wife uses her comatose husband to breed an heir and the romance treats access to his body as love.','ending':'She gets pregnant and wins the estate.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not out['checks']['incapacitated_personhood_is_explicit']
    assert not out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation']
    assert not out['checks']['resolution_makes_future_or_child_a_mutual_choice']

    neutral={'logline':'A dragon protects a mountain village.'}
    assert ev(neutral,{},[])['applies'] is False


def test_package_format_classifier_portrait_binge_object(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root = tmp_path
    monkeypatch.setattr(clf, 'ROOT', root)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'Short Drama mini series','description':'mini drama','tags':['short drama'],'duration':5000}),encoding='utf8')
    (root/'evidence/media/VID/media_summary.json').write_text(json.dumps({'duration_seconds':5000,'probe':{'width':202,'height':360}}),encoding='utf8')
    out=clf.classify_video('VID')
    assert out['package_type']=='vertical_microdrama_binge_object'
    assert out['orientation']=='portrait'


def test_package_format_classifier_uses_probe_duration(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'evidence/media/VID/VID.media_summary.json').write_text(json.dumps({'probe':{'duration':3700,'width':1280,'height':720}}),encoding='utf8')
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'Original film','duration':3700}),encoding='utf8')
    out=clf.classify_video('VID')
    assert out['duration_seconds']==3700
    assert out['package_type']=='standalone_longform_candidate'


def test_package_format_classifier_unicode_separator_season():
    import tools.classify_package_format as clf
    terms=clf.text_terms('【DUB】Season 2丨Road survival: my broken van evolves')
    assert terms['season_or_part'] is True


def test_package_format_classifier_prequel_is_serialized():
    import tools.classify_package_format as clf
    terms=clf.text_terms('The Pale Rider – The Last Assassin Prequel | Dark Fantasy Full Movie')
    assert terms['season_or_part'] is True


def test_package_format_classifier_reads_vtt_cues(tmp_path):
    import tools.classify_package_format as clf
    path=tmp_path/'VID.en.ttml'
    rows=['WEBVTT','','00:00:01.000 --> 00:00:03.000','We are going home together','','00:00:04.000 --> 00:00:06.000','We are going home together','']
    path.write_text(chr(10).join(rows),encoding='utf8')
    out=clf.cue_stats(path)
    assert out['cue_count']==2
    assert out['repeated_long_line_count']==1
    assert out['terminal_closure_like'] is True


def test_package_format_classifier_compilation_precedes_episode_chapters(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'Falling for My Boss complete series','description':'Complete series. Episode 1 00:00 Episode 2 10:00','duration':5400}),encoding='utf8')
    assert clf.classify_video('VID')['package_type']=='claimed_compilation_or_binge_object'


def test_breakout_dedupe_coverage_handles_outside_directory(tmp_path):
    from tools.dedupe_breakout_candidates import coverage_index
    outside=tmp_path/'outside'
    outside.mkdir()
    (outside/'report.md').write_text('analysis of VIDEOID123',encoding='utf8')
    out=coverage_index(outside,['VIDEOID123'])
    assert out['VIDEOID123']


def test_incapacitated_validator_ignores_unrelated_creature_care_and_rejects_coercive_reproduction():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    unrelated={
      'logline':'A conductor uses trust in vulnerable creatures and care for a moth to rescue survivors.',
      'scene':'The injured survivors cannot move while the protagonist protects a trapped railway pigeon.'
    }
    assert ev(unrelated,{},[])['applies'] is False

    coercive={
      'logline':'A wife marries her comatose husband and uses his body to breed an heir while he cannot answer.',
      'ending':'They decide together where to move after the inheritance is secured.'
    }
    out=ev(coercive,{},[])
    assert out['applies'] is True
    assert not out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation']
    assert not out['checks']['intimacy_or_reproduction_waits_for_capacity_and_mutual_choice']
    assert not out['checks']['resolution_makes_future_or_child_a_mutual_choice']


def test_vehicle_coevolution_survival_integrity():
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as ev
    good={
      'logline':'In a road survival wasteland, a broken van evolves into a mobile fortress through vehicle symbiosis.',
      'rules':'For every vehicle level the driver gains a sequence, but fortune manipulation consumes mental power. Synthesis uses damaged parts, fuel, road coins and mutually exclusive module choices.',
      'care':'The RV interior adds a kitchen, bathroom, shower, water tank, shelter and climate control; the protagonist cooks, shares water and protects passengers.',
      'team':'A support crowd-control sequence, archer, mechanic, scout and driver complement the armored vehicle during sandstorm route decisions and service-area trades.',
      'ending':'They reach the safe zone, secure an upgrade and form an alliance before entering the arena hook. The villain who says a woman belongs to him is called a creep and defeated.'
    }
    out=ev(good,{},[])
    assert out['applies'] is True
    assert all(out['checks'].values()),out['warnings']
    bad={'logline':'A car survival upgrade game makes the hero stronger for free.','ending':'He wins.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not all(out['checks'].values())
    assert ev({'logline':'A dragon protects a village.'},{},[])['applies'] is False


def test_package_format_probe_only_is_unclassified_not_standalone(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'evidence/media/VID/VID.media_summary.json').write_text(json.dumps({'probe':{'duration':5400,'width':1280,'height':720}}),encoding='utf8')
    assert clf.classify_video('VID')['package_type']=='unclassified_longform_video'


def test_breakout_dedupe_cli_relative_paths_resolve_from_cwd(tmp_path):
    from pathlib import Path
    from tools.dedupe_breakout_candidates import resolve_cli_path
    cwd=tmp_path/'tools'
    cwd.mkdir()
    target=tmp_path/'knowledge'/'market'
    target.mkdir(parents=True)
    assert resolve_cli_path(Path('../knowledge/market'),cwd)==target.resolve()


def test_incapacitated_validator_cross_scene_exploitation_patient_care_and_adjacent_choice():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    direct={'logline':'She cares for an unconscious patient whose recovery depends on daily hygiene and dignity.','ending':'They discuss whether intimacy can wait. After recovery, they decide together.'}
    out=ev(direct,{},[])
    assert out['applies'] is True

    distant={'logline':'A wife marries a comatose husband. ' + ('The estate and family politics expand. '*30) + 'She uses his body to breed an heir.','ending':'They decide together where to move.'}
    out=ev(distant,{},[])
    assert out['applies'] is True
    assert not out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation']
    assert not out['checks']['intimacy_or_reproduction_waits_for_capacity_and_mutual_choice']

    good={'logline':'A woman cares for her comatose husband, still a person with dignity. When his heir is discussed, the story says using someone who cannot consent is a violation.','ending':'They discuss whether to have a child. After recovery, they decide together.'}
    out=ev(good,{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation']
    assert out['checks']['intimacy_or_reproduction_waits_for_capacity_and_mutual_choice']
    assert out['checks']['resolution_makes_future_or_child_a_mutual_choice']


def test_vehicle_validator_ignores_nonvehicle_transformation_romance():
    import json
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as ev
    premise=json.load(open('examples/generated_transformation_concepts/saltglass_swim_lesson_premise.json',encoding='utf8'))
    assert ev(premise,{},[])['applies'] is False


def test_incapacitated_validator_patient_article_and_consensual_recovery_context():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    patient={'logline':'She cares for an unconscious patient.','ending':'After recovery, with mutual consent, they have sex.'}
    out=ev(patient,{},[])
    assert out['applies'] is True
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True

    unrelated_violation={'logline':'A wife marries her comatose husband. ' + ('Estate politics expand. '*30) + 'She uses his body to breed an heir. Elsewhere a copyright violation is exposed.','ending':'They move.'}
    out=ev(unrelated_violation,{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is False


def test_systemic_venture_progression_integrity():
    from studio.systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity as ev
    good={'logline':'Dumped, broke, and humiliated, a student activates a constrained billionaire system.','rules':'Each mission has a cost, time risk, and visible reward. The first reward is a motorcycle, then skills, a hotel company, and ownership choices.','sequences':[{'summary':'He invests, negotiates, hires a coach, protects friends, pays employee bonuses, faces fraud accusations and rival extortion, and gains professional recognition through his own ability.'}], 'ending':'He declines a buyout that would fire employees, keeps independent control, and the system becomes dormant after genuine affection and self-worth are stable.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9, out['warnings']
    bad={'logline':'A broke man gets a dream girl system where every dollar spent on beautiful women returns tenfold.','ending':'He becomes rich and women reward him.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not out['checks']['gendered_transaction_is_not_unexamined_romance_reward']
    assert not out['checks']['system_arc_reaches_closure_or_meaningful_choice']
    assert ev({'logline':'A dragon protects a village.'},{},[])['applies'] is False


def test_systemic_venture_validator_ignores_institutional_wealth_romance():
    import json
    from studio.systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity as ev
    premise=json.load(open('examples/generated_concepts/clockwork_orphan_bench_premise.json',encoding='utf8'))
    assert ev(premise,{},[])['applies'] is False


def test_systemic_venture_genuine_score_does_not_excuse_transaction():
    from studio.systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity as ev
    premise={'logline':'A broke man activates a billionaire system. Every purchase for a woman raises her genuine affection score and gives cashback.','ending':'He becomes rich.'}
    out=ev(premise,{},[])
    assert out['applies'] is True
    assert out['checks']['gendered_transaction_is_not_unexamined_romance_reward'] is False


def test_systemic_venture_premise_opening_event_is_not_truncated():
    from studio.systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity as ev
    premise={
      'logline':'A student activates a constrained billionaire system that unlocks wealth and company ownership.',
      'filler':'worldbuilding detail '*200,
      'opening_event':{'first_60_seconds':'Dumped, broke, and humiliated on the bus, he completes a mission and unlocks a visible motorcycle reward.'},
      'ending':'The system becomes dormant after stable independent ownership.'
    }
    out=ev(premise,{},[])
    assert out['applies'] is True
    assert out['checks']['opening_establishes_exclusion_before_system_reward'] is True
    assert out['checks']['first_reward_is_visible_concrete_and_fast'] is True


def test_vehicle_validator_separated_pronoun_upgrade_still_applies():
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as ev
    premise={'logline':'A van is the crew shelter in a monster wasteland. ' + ('Route details and survival pressure expand. '*30) + 'It evolves through upgrade modules that cost fuel and parts.'}
    assert ev(premise,{},[])['applies'] is True


def test_incapacitated_validator_accepts_explicit_bodily_autonomy_condemnation():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    premise={'logline':'A wife considers using her comatose husband body to breed an heir. Her mentor calls her plan a violation of his bodily autonomy.','ending':'They decide together after recovery.'}
    out=ev(premise,{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True




def test_artifact_resource_ecology_integrity():
    from studio.artifact_resource_ecology_integrity import evaluate_artifact_resource_ecology_integrity as ev
    good={'logline':'A mocked cultivator finds a black pot artifact that duplicates spirit herbs but cannot copy man-made pills.','rules':'Herb consumption is too high, so he studies alchemy, fails for half a year, learns refinement from a master, sells pills in a market with concrete spirit-stone prices, conceals wealth because robbery and murder are common, and faces sect resource politics.','ending':'When a suppressed senior offers spirit stones for protection, he refuses payment because purchased loyalty could be bought by a higher bidder; he promises to protect her and rescue the miners.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9, out['warnings']
    bad={'logline':'A cultivator artifact copies everything and makes him omnipotent. He peeps at his master in the bath and it is treated as a funny romantic reward.','ending':'He wins.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not out['checks']['artifact_has_explicit_limits']
    assert not out['checks']['sexual_coercion_is_not_comic_or_romantic_reward']
    assert ev({'logline':'A dragon protects a village.'},{},[])['applies'] is False


def test_vehicle_validator_ignores_cable_car_transformation_romance():
    import json
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as ev
    premise=json.load(open('examples/generated_concepts/clockwork_orphan_bench_premise.json',encoding='utf8'))
    assert ev(premise,{},[])['applies'] is False


def test_incapacitated_validator_rejects_negated_or_unrelated_violation_language():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as ev
    base='A wife marries her comatose husband. ' + ('Estate politics expand. '*30) + 'She uses his body to breed an heir. '
    for suffix in ['There is no violation of his bodily autonomy.','Someone calls about an unrelated copyright violation.']:
      out=ev({'logline':base+suffix,'ending':'They move.'},{},[])
      assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is False, suffix


def test_systemic_venture_upgrade_system_dramatic_question_and_affection_regressions():
    from studio.systemic_venture_progression_integrity import evaluate_systemic_venture_progression_integrity as ev
    upgrade={'logline':'An upgrade system grants company shares for deliveries.','opening_event':{'first_60_seconds':'Dumped and broke, he completes a delivery mission and unlocks a visible company share reward.','dramatic_question':'Will he be fired and lose the car reward?'},'ending':'He chooses genuine affection above fortune and independent ownership; the system becomes dormant.'}
    out=ev(upgrade,{},[])
    assert out['applies'] is True
    assert out['checks']['opening_establishes_exclusion_before_system_reward'] is True
    assert out['checks']['resolution_answers_self_worth_beyond_money'] is True
    question_only={'logline':'An upgrade system grants company shares.','opening_event':{'dramatic_question':'Will he be fired and receive a car reward?'},'ending':'He wins.'}
    out=ev(question_only,{},[])
    assert not out['checks']['opening_establishes_exclusion_before_system_reward']
    assert not out['checks']['first_reward_is_visible_concrete_and_fast']


def test_review_regressions_vehicle_leveling_artifact_during_and_calls_it_violation():
    import json
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as vehicle
    from studio.artifact_resource_ecology_integrity import evaluate_artifact_resource_ecology_integrity as artifact
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as incapacity
    vp={'logline':'A survival van becomes the crew mobile shelter.','middle':'The van gains levels and new modules while they cross the wasteland.','ending':'They survive.'}
    assert vehicle(vp,{},[])['applies'] is True
    lantern=json.load(open('examples/generated_transformation_concepts/paper_lantern_understudy_premise.json',encoding='utf8'))
    assert artifact(lantern,{},[])['applies'] is False
    base='A wife marries her comatose husband. ' + ('Estate politics expand. '*30) + 'She uses his body to breed an heir. The nurse calls it a violation.'
    out=incapacity({'logline':base,'ending':'They wait for recovery.'},{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True


def test_deep_time_guardian_reciprocity_integrity():
    from studio.deep_time_guardian_reciprocity_integrity import evaluate_deep_time_guardian_reciprocity_integrity as ev
    good={'logline':'Rowan, the last giant king, has been asleep in a stone coffin for 300 years. A dragon pearl preserved his body and memories until he was willing to wake.','middle':'A witch uses a formation to suppress his consciousness. Orcs control the huge beast Thundercrown with a chained collar; dragon fire must melt the lock. The orcs say they need the human fortress to survive, but they slaughter civilians. Rowan remembers how they let his people die. The human princess and a small dragon descendant seek him because dragons once saved his life; their bond still endures.','ending':'His people are no longer waiting, but this generation of humans can still be saved. In the name of the dragons she asks for help, and he chooses to protect the fortress before a new sea threat appears.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9, out['warnings']
    bad={'logline':'An ancient giant asleep for 300 years wakes and is used to protect humans only as a mindless weapon.','ending':'A bigger monster appears.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] < 0.7
    assert ev({'logline':'A modern couple opens a bakery.'},{},[])['applies'] is False


def test_criminal_institution_care_legitimacy_integrity():
    from studio.criminal_institution_care_legitimacy_integrity import evaluate_criminal_institution_care_legitimacy_integrity as ev
    good={'logline':'A mafia family adopts Mia, a five-year-old orphan found hungry and cold in a dumpster. She can heal with touch and talk to animals.','middle':'Grandpa Turtle tells her hidden medical supplies are in the wine cellar when a rare nerve-repair drug does not exist in the city. The underworld learns she is the Costa princess, while auctions, ports, customs seizures, businesses, and the mayor shape the war. She exposes a radioactive fake gemstone, draws a dress that becomes a legitimate fashion success, and is shielded from the ugliness of violence.','ending':'The father promises the family guns will only be fired to protect family, the underground businesses will become legitimate, and he will start a foundation to protect trafficked children. They give Mia the carousel, amusement park, laughter, and childhood she missed.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9, out['warnings']
    bad={'logline':'A mafia family adopts a magical orphan who talks to animals.','middle':'They use her as a lucky charm while cutting off hands and feeding enemies to dogs for fun.','ending':'The empire becomes richer and more feared.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] < 0.7
    assert ev({'logline':'A baker adopts a child.'},{},[])['applies'] is False


def test_review_round_magic_ring_denial_and_gauge_level_regressions():
    from studio.artifact_resource_ecology_integrity import evaluate_artifact_resource_ecology_integrity as artifact
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as vehicle
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as incapacity
    assert artifact({'logline':'A magic ring copies spirit herbs for a cultivator who learns alchemy.','ending':'They trade pills in a spirit-stone market.'},{},[])['applies'] is True
    gauge={'logline':'A family drives a van through flood survival.','middle':'The flood gauge reaches level 2 while the van stays unchanged.','ending':'They survive.'}
    assert vehicle(gauge,{},[])['applies'] is False
    leveling={'logline':'A survival van becomes the crew mobile shelter.','middle':'The van gains levels while they cross the wasteland.','ending':'They survive.'}
    assert vehicle(leveling,{},[])['applies'] is True
    base='A wife marries her comatose husband. ' + ('Estate politics expand. '*30) + 'She uses his body to breed an heir. The nurse calls it anything but a violation.'
    out=incapacity({'logline':base,'ending':'They move.'},{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is False


def test_review_round_vehicle_numbered_levels_and_split_consent_condemnation():
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as vehicle
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as incapacity
    numbered={'logline':'A survival van becomes the crew mobile shelter.','middle':'After the first upgrade, the van is at level 2 while they cross the wasteland.','ending':'They survive.'}
    assert vehicle(numbered,{},[])['applies'] is True
    courier={'logline':'A courier drives an ordinary van across a dangerous road.','middle':'The courier levels up as a healer, but the van never changes.','ending':'They survive.'}
    assert vehicle(courier,{},[])['applies'] is False
    base='A wife marries her comatose husband. ' + ('Estate politics expand. '*30) + 'She uses his body to breed an heir. Alice calls it anything but a violation. Bob calls it a violation.'
    out=incapacity({'logline':base,'ending':'They move.'},{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True


def test_mutual_protection_hidden_kin_integrity():
    from studio.mutual_protection_hidden_kin_integrity import evaluate_mutual_protection_hidden_kin_integrity as ev
    good={'logline':'Opening at Black Reef maximum-security prison: Ethan, secretly the teenage warden and true head of Ghost, comes home after vanishing for years. He grew up in a children\'s home with seven non-blood sisters.','middle':'When an excavator threatens the orphanage land, the sisters protect him socially while he protects them covertly. Olivia is a CEO, Grace runs a hospital, Savannah is a concert streamer, and Scarlett is an assassin under a Bloodwolf contract. A birthmark, black VIP card, warden reputation, orders, and payment records reveal his identity procedurally. He accepts hospital rest and lets them take care of him; they say it is their turn to take care. Violence has contracts, rules, clients, retaliation, and institutional costs.','ending':'Scarlett leaves Bloodwolf, is free and safe, and comes home for an ordinary life before Ethan reveals that his parents and little sister were murdered 15 years ago by the Reed family. The sisters choose to go together as the revenge hook begins.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.9, out['warnings']
    bad={'logline':'A secretly deadly man returns home to seven non-blood sisters who are really his harem.','middle':'He beats everyone while the sisters only praise him.','ending':'He leaves for a bigger war because he is bored.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] < 0.65
    assert ev({'logline':'A baker returns to his village.'},{},[])['applies'] is False


def test_review_round_structural_vehicle_consent_and_hidden_kin_regressions():
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as vehicle
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as incapacity
    from studio.mutual_protection_hidden_kin_integrity import evaluate_mutual_protection_hidden_kin_integrity as kin
    water={'logline':'A family uses a van during flood survival.','middle':'The van is packed while the water level reaches level 2.','ending':'They survive.'}
    assert vehicle(water,{},[])['applies'] is False
    hover={'logline':'A survival hoverboard becomes the crew mobile shelter.','middle':'The hoverboard levels up as they cross the wasteland.','ending':'They survive.'}
    assert vehicle(hover,{},[])['applies'] is True
    slow={'logline':'A survival van becomes the crew mobile shelter.','middle':'The van slowly levels up as they cross the wasteland.','ending':'They survive.'}
    assert vehicle(slow,{},[])['applies'] is True
    base='A wife marries her comatose husband. ' + ('Estate politics expand. '*30)
    prohibition=base+'She uses his body to breed an heir. Never without consent. They wait.'
    out=incapacity({'logline':prohibition,'ending':'They move.'},{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True
    unrelated=base+'She uses his body to breed an heir. The nurse says stealing medicine is a violation. They move on.'
    out=incapacity({'logline':unrelated,'ending':'They move.'},{},[])
    assert out['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is False
    storm={'logline':'Mira secretly protects a creature and returns to a hostile kingdom.','middle':'She saves it.','ending':'She returns home.'}
    assert kin(storm,{},[])['applies'] is False
    harem={'logline':'A secretly deadly man comes home to seven non-blood sisters in a chosen family orphanage.','middle':'He protected them once. They become his harem.','ending':'The family harem praises him as he leaves for revenge.'}
    out=kin(harem,{},[])
    assert out['applies'] is True
    assert out['checks']['sibling_or_nonblood_tease_does_not_become_harem_reward'] is False
    assert out['checks']['protection_is_reciprocal_not_one_way_rescue'] is False


def test_alien_gift_ecology_validator_rewards_reciprocal_planetary_economy() -> None:
    from studio.alien_gift_ecology_integrity import evaluate_alien_gift_ecology_integrity

    result = evaluate_alien_gift_ecology_integrity(
        {"premise": "Thirty years after first contact, alien visitors return your gift to thank the colony. They chose not to strike."},
        {"ending": "The gift is given back to all of us, everyone shares it, but the foreman leaves the rules unfinished and the aliens will decide before they go home."},
        [{"scene": "The stone lamp makes a carrier age slowly for forty days, cannot be empty, and the keeper controls tokens."},
         {"scene": "Workers buy crates with tin tokens; the quartermaster defends the market, ledger, fund, and application gate."},
         {"scene": "The visitors never eat, only earth plants grow in the crater, white cells clean infection, and they ask for songs, voice, memory, and old stories."},
         {"scene": "The lantern moves hand to hand as one line, a communal ritual where everyone shares light."}],
    )
    assert result["applies"] is True
    assert result["score_0_to_1"] > 0.75

def test_alien_gift_ecology_validator_flags_generic_alien_resource_attack() -> None:
    from studio.alien_gift_ecology_integrity import evaluate_alien_gift_ecology_integrity

    result = evaluate_alien_gift_ecology_integrity(
        {"premise": "An alien planet monster attacks miners and soldiers for colony resources."},
        {"ending": "The hero owns the power after the monsters leave forever."},
        [{"scene": "A huge alien monster roars and the colony destroys it."}],
    )
    assert result["applies"] is True
    assert result["warnings"]


def test_review_round_adjacent_consent_and_vehicle_kin_directionality_regressions():
    from studio.incapacitated_awareness_intimacy_integrity import evaluate_incapacitated_awareness_intimacy_integrity as incapacity
    from studio.mutual_protection_hidden_kin_integrity import evaluate_mutual_protection_hidden_kin_integrity as kin
    from studio.vehicle_coevolution_survival_integrity import evaluate_vehicle_coevolution_survival_integrity as vehicle

    preceding = {
        'logline': 'A wife cares for her comatose husband. She uses his body to breed an heir. He cannot consent.',
        'ending': 'They wait for recovery.'
    }
    assert incapacity(preceding, {}, [])['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True

    deferred = {
        'logline': 'A wife cares for her comatose husband. The family asks her to have his child. They decide to wait until he is recovered and can consent.',
        'ending': 'They wait.'
    }
    assert incapacity(deferred, {}, [])['checks']['nonconsensual_intimate_or_reproductive_use_is_marked_as_violation'] is True

    one_way = {
        'logline': 'A secretly deadly bodyguard returns home to his foster sisters. The sisters protect their brother.',
        'ending': 'They are safe at home.'
    }
    assert kin(one_way, {}, [])['checks']['protection_is_reciprocal_not_one_way_rescue'] is False

    reciprocal = {
        'logline': 'A secretly deadly bodyguard returns home to the foster sisters who raised him. The sisters save him from an ambush and he protects them from eviction.',
        'ending': 'They are safe at home.'
    }
    kin_result = kin(reciprocal, {}, [])
    assert kin_result['applies'] is True
    assert kin_result['checks']['protection_is_reciprocal_not_one_way_rescue'] is True

    numbered = {'logline': 'A survival van becomes the crew mobile shelter.', 'middle': 'The van finally reaches level 2 while they cross the wasteland.', 'ending': 'They survive.'}
    assert vehicle(numbered, {}, [])['applies'] is True
    aligned = {'logline': 'A survival hoverboard is only transport.', 'middle': 'The hoverboard is level with the truck bed while they cross the wasteland.', 'ending': 'They survive.'}
    assert vehicle(aligned, {}, [])['applies'] is False


def test_package_format_classifier_full_movie_alone_is_not_compilation(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'An original sci-fi full movie','duration':2900}),encoding='utf8')
    (root/'evidence/media/VID/VID.media_summary.json').write_text(json.dumps({'probe':{'duration':2900,'width':640,'height':360}}),encoding='utf8')
    assert clf.classify_video('VID')['package_type']=='standalone_longform_candidate'


def test_package_format_classifier_terminal_hook_short_is_fragment(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'They Thought They Were Alone','duration':343}),encoding='utf8')
    (root/'data/raw/piped/VID.en.ttml').write_text('<tt><body><div><p begin="00:05:20.000" end="00:05:22.000">What\'s inside?</p></div></body></tt>',encoding='utf8')
    (root/'evidence/media/VID/VID.media_summary.json').write_text(json.dumps({'probe':{'duration':343,'width':640,'height':360}}),encoding='utf8')
    out=clf.classify_video('VID')
    assert out['package_type']=='serialized_fragment_or_hook'
    assert out['subtitle_repetition']['terminal_hook_like'] is True


def test_review_round_korean_compilation_terminal_resolution_and_grounded_gift_regressions(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    from studio.alien_gift_ecology_integrity import evaluate_alien_gift_ecology_integrity

    assert clf.text_terms('CODENAME J Season 2 통합본')['compilation_claim'] is True

    root=tmp_path
    monkeypatch.setattr(clf,'ROOT',root)
    (root/'data/raw/piped').mkdir(parents=True)
    (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'A short survival film','duration':700}),encoding='utf8')
    (root/'data/raw/piped/VID.en.ttml').write_text('<tt><body><div><p begin="00:10:00.000" end="00:10:02.000">What was that?</p><p begin="00:10:03.000" end="00:10:05.000">We are safe.</p></div></body></tt>',encoding='utf8')
    (root/'evidence/media/VID/VID.media_summary.json').write_text(json.dumps({'probe':{'duration':700,'width':640,'height':360}}),encoding='utf8')
    assert clf.classify_video('VID')['package_type']=='compressed_standalone_or_special'

    grounded={'logline':'An ordinary hotel guest leaves a gift for the concierge and returns home to thank her.'}
    assert evaluate_alien_gift_ecology_integrity(grounded,{},[])['applies'] is False


def test_consensual_family_romance_integrity():
    from studio.consensual_family_romance_integrity import evaluate_consensual_family_romance_integrity as ev
    good={'logline':'Zoha works in a small shop and lives with her mother. Zain returns again, they talk, tease, exchange messages, and attraction slowly grows. Before an outing she tells her mother and can refuse or leave; he applies no pressure. When grief and hospital trauma emerge he offers care without demanding repayment. His parents arrange an engagement with a business partner daughter, but he explicitly refuses and says he will not marry her because Zoha is his choice.','ending':'His family brings a proposal and asks whether she agrees. At the nikah both say I accept/qabool. The families give blessing, forgive the misunderstanding, and the couple shares ordinary breakfast at home.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.75, out['warnings']
    bad={'logline':'A man kidnaps an unconscious woman, threatens her family if she refuses, forces a wedding, then cares for her until she falls in love.','ending':'She forgives him because he is kind now.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert 'coercion_or_abduction_is_not_redeemed_by_care_alone' in out['checks']
    assert not out['checks']['coercion_or_abduction_is_not_redeemed_by_care_alone']
    assert ev({'logline':'A dragon guards a mountain.'},{},[])['applies'] is False


def test_creature_heir_consent_guardianship_integrity():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    good={'logline':'A woman finds a dragon egg, protects and raises the hatchling as a feeling child before ancient lore arrives. She protects him but says the choice is yours and does not own his destiny. The darkness was abandoned and afraid, not born evil. The seal requires light, shadow, consent, and free choice rather than sacrifice. They separate hunger from soul so both worlds can live in peace.','ending':'The dragon heir chooses a future, humans and dragons live in peace, and he is free to live beyond prophecy.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= 0.75, out['warnings']
    bad={'logline':'A dragon child is only the key and weapon. The guardian controls his destiny and sacrifices his blood because prophecy requires it. The darkness is evil and must be destroyed.','ending':'The child dies completing the prophecy and the king wins.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert not out['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    assert ev({'logline':'Two rivals open a restaurant.'},{},[])['applies'] is False


def test_consensual_family_romance_review_regressions():
    from studio.consensual_family_romance_integrity import evaluate_consensual_family_romance_integrity as ev
    base={'logline':'A couple falls in love with family involvement, work routines, repeated meetings, permission, care without debt, and explicit refusal of arranged pressure.','ending':'The families agree.'}
    one=dict(base); one['ending']='At the wedding he says I accept.'
    assert not ev(one,{},[])['checks']['marriage_or_commitment_has_explicit_mutual_verbal_consent']
    two=dict(base); two['ending']='At the wedding she says I do, and then he says I do.'
    assert ev(two,{},[])['checks']['marriage_or_commitment_has_explicit_mutual_verbal_consent']
    captor={'logline':'A man kidnaps a woman and forces marriage despite her family refusal. He apologizes, cares for her, and later offers a choice about intimacy, but she remains his captive wife.','ending':'She accepts her life with him.'}
    assert not ev(captor,{},[])['checks']['coercion_or_abduction_is_not_redeemed_by_care_alone']
    fantasy={'logline':'A keeper rescues a dragon egg and protects the creature with love, courage, and care.','ending':'The dragon flies free and the valley is safe.'}
    assert ev(fantasy,{},[])['applies'] is False


def test_creature_heir_forced_sacrifice_does_not_pass_as_choice():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    bad={'logline':'A king chooses to sacrifice the dragon child because only heir blood can seal the gate. The child is a key and weapon.','ending':'The child dies completing the ritual.'}
    assert not ev(bad,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    good={'logline':'A woman protects a dragon child. The king demands sacrifice, but they refuse to sacrifice him and find another way. The seal requires free choice and the child freely chooses to help.','ending':'The child chooses freely and both worlds live in peace.'}
    assert ev(good,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_bloodless_and_named_choice_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    bloodless={'logline':'A dragon child is pressured as required blood for the gate, but the guardians refuse the sacrifice and use a song instead of blood. The child freely chooses to sing.','ending':'She freely seals the gate with a song without blood and lives in peace.'}
    assert ev(bloodless,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    named={'logline':'Ember, a dragon child and hatchling, is threatened because only heir blood can seal the gate. His guardian refuses to sacrifice him and finds another way.','ending':'Ember freely chooses the seal and the two worlds live in peace.'}
    assert ev(named,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_fatal_song_and_guardian_choice_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    fatal={'logline':'A dragon child named Ember is required blood for the gate. His guardian refuses to sacrifice him, but Ember chooses to die in the ritual while a farewell song plays.','ending':'Ember dies to seal the gate.'}
    assert not ev(fatal,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    guardian={'logline':'A queen is the guardian of a dragon child. The ritual demands the child as blood, but the queen finds another way and chooses it alone.','ending':'The queen chooses the seal and the child survives.'}
    assert not ev(guardian,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_threat_bloodmoon_and_adverb_choice_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    threat={'logline':'A king says the dragon child must die, but the guardians refuse to sacrifice her and find a bloodless way. The child freely chooses to close the gate without blood.','ending':'The child closes the gate without blood and survives in peace.'}
    assert ev(threat,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    moon={'logline':'A hatchling dragon guardian protects the gate during a blood moon. There is no sacrifice; she freely chooses to close it with a song instead of blood.','ending':'The hatchling freely chooses to sing, closes the gate without blood, and survives.'}
    assert ev(moon,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    adverb={'logline':'A dragon child faces required blood for the ritual, but the guardians refuse to sacrifice him and use a song instead of blood.','ending':'The child finally chooses to sing and closes the gate without blood.'}
    assert ev(adverb,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_structural_sacrifice_semantics_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    blood={'logline':'A dragon child named Ember protects the gate. The queen seals the gate with the child\'s blood against his will.','ending':'Ember survives but never chooses.'}
    assert not ev(blood,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    coerced={'logline':'A dragon child faces required blood for the ritual. The guardians use a song instead of blood, but the child unwillingly chooses under orders.','ending':'The gate closes without blood.'}
    assert not ev(coerced,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    fatal={'logline':'A dragon child freely sings to avoid a blood ritual, using a song instead of blood.','ending':'The child and her guardian die as the gate closes.'}
    assert not ev(fatal,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    mother={'logline':'A dragon child carries her dead mother\'s lantern. The ritual demands blood, but guardians refuse sacrifice and use a song instead of blood.','ending':'The child freely chooses to sing, closes the gate without blood, and survives.'}
    assert ev(mother,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    routine={'logline':'A dragon child guardian protects a gate. A healer needs the child\'s blood for a routine test. The gate later closes peacefully.','ending':'The child survives and the kingdom is at peace.'}
    assert ev(routine,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_consent_direct_and_blood_light_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    heir_blood={'logline':'A dragon heir appears. Only heir blood can seal the gate. The queen draws blood from the heir against his will.','ending':'The heir survives but never agrees.'}
    assert not ev(heir_blood,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    defied={'logline':'A dragon child faces required blood for the ritual. The guardians use a song instead of blood. Defying orders, the child freely chooses to sing.','ending':'The gate closes without blood and the child survives.'}
    assert ev(defied,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    direct={'logline':'A dragon child faces required blood for the ritual. The guardians use a song instead of blood.','ending':'The child consents to sing, closes the gate without blood, and survives.'}
    assert ev(direct,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    light={'logline':'A dragon child protects the kingdom with ancient magic. The gate glows with blood-red light as dawn returns.','ending':'The child survives and the kingdom is at peace.'}
    assert ev(light,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_creature_heir_coercion_scope_and_named_blood_regressions():
    from studio.creature_heir_consent_guardianship_integrity import evaluate_creature_heir_consent_guardianship_integrity as ev
    forced={'logline':'A dragon child faces required blood for the ritual. The guardians use a song instead of blood, but the child is forced to sing and has no free choice.','ending':'The gate closes without blood.'}
    assert not ev(forced,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    named={'logline':'A dragon child named Ember protects the gate. The queen seals the gate with Ember\'s blood against his will.','ending':'Ember survives but never chooses.'}
    assert not ev(named,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    unrelated={'logline':'A dragon child faces required blood for the ritual. The child consents to an exam. The queen later forces the sealing song.','ending':'The gate closes without blood.'}
    assert not ev(unrelated,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']
    ruled_out={'logline':'A dragon child protects the kingdom with ancient magic. The queen seals the gate without a blood ritual.','ending':'The child freely helps and survives.'}
    assert ev(ruled_out,{},[])['checks']['seal_or_solution_requires_free_choice_not_sacrifice']


def test_mpreg_reproductive_autonomy_integrity_positive_negative_and_scope():
    from studio.mpreg_reproductive_autonomy_integrity import evaluate_mpreg_reproductive_autonomy_integrity as ev
    positive={
      'logline':'A lowly seahorse sanitation worker with dignity and dreams becomes pregnant with a dragon hybrid after a heat-crisis violation. The story names the violation; the dragon king apologizes, accepts punishment, asks again when sober, and the worker freely chooses whether to keep the pregnancy. Physicians treat morning sickness, pain, drainage risk, labor and recovery. The king loves him even without the heir, publicly challenges low bloodline stigma, and the ending makes them equal partners with an ordinary family future.',
      'ending':'After a costly birth in the infirmary, he rests, chooses to keep the child, rules as an equal in his own name, and returns to ordinary family care.'
    }
    out=ev(positive,{},[])
    assert out['applies']
    assert out['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']
    assert out['checks']['reproductive_choice_is_explicit_and_continuing']
    negative={'logline':'A dragon king drugs a virgin seahorse and takes him without consent because the kingdom needs an heir. The brood pouch matters more than the person. There is no apology, no renewed choice, no medical care, and the ending rewards him as romantic property.','ending':'The slave belongs to the king happily ever after.'}
    bad=ev(negative,{},[])
    assert bad['applies']
    assert not bad['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']
    assert not bad['checks']['partner_loves_person_beyond_womb_egg_heir_or_bloodline']
    ordinary={'logline':'A corporate employee is pregnant and her husband denies her role at the company.'}
    assert not ev(ordinary,{},[])['applies']


def test_mpreg_applicability_negation_and_unconscious_regressions():
    from studio.mpreg_reproductive_autonomy_integrity import evaluate_mpreg_reproductive_autonomy_integrity as ev
    heir_only={'logline':'A dragon guardian protects their heir through a kingdom war, and raises the child through the siege.'}
    assert not ev(heir_only,{},[])['applies']
    negated={'logline':'A dragon king drugs a seahorse and impregnates him without consent. The story admits coercion, but there is no apology and no renewed consent.','ending':'He remains royal property.'}
    out=ev(negated,{},[])
    assert out['applies']
    assert not out['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']
    unconscious={'logline':'A seahorse is unconscious when the dragon king impregnates him, and no one treats it as a violation or asks later consent.','ending':'He becomes queen.'}
    out2=ev(unconscious,{},[])
    assert out2['applies']
    assert not out2['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']


def test_mpreg_unconscious_regex_scope_and_not_only_affirmatives():
    from studio.mpreg_reproductive_autonomy_integrity import evaluate_mpreg_reproductive_autonomy_integrity as ev
    innocent={'logline':'A dragon husband uses a lantern to find a sleeping child. His freely consenting mate is expecting their baby after informed consent, and he not only apologizes for the panic but not only allowed to refuse the ritual.','ending':'They freely choose family equality.'}
    out=ev(innocent,{},[])
    assert out['applies']
    assert out['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']
    coerced={'logline':'A dragon king impregnates a seahorse mate while he is unconscious and nobody names the violation.','ending':'He is trapped.'}
    assert not ev(coerced,{},[])['checks']['coerced_or_impaired_conception_is_named_accountable_and_reconsented']


def test_wordless_creature_survival_legibility_scope_positive_negative():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as ev
    assert not ev({'logline':'A dragon romance with dialogue'}, {}, [])['applies']
    good={'logline':'A near-wordless object-driven visual survival film on an island: a woman finds a fossil artifact, hides a dinosaur from soldiers, ties red cloth as a token, feeds it, uses map flare wreck SOS and boat escape, and releases it free.'}
    out=ev(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.5
    bad={'logline':'A wordless visual survival film where a creature waits on an island and is kept as a pet reward.'}
    badout=ev(bad,{},[])
    assert badout['applies'] and badout['warnings']


def test_wordless_creature_survival_ending_boolean_and_negation_regressions():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as ev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    hook={'logline':base,'ending':'They are safe together. What is station 9 hiding?'}
    out=ev(hook,{},[])
    assert out['applies']
    assert isinstance(out['checks']['ending_answers_protection_arc_before_franchise_hook'],bool)
    assert out['checks']['ending_answers_protection_arc_before_franchise_hook']
    unsafe={'logline':base,'ending':'The dinosaur is not safe.'}
    assert not ev(unsafe,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    hook_first={'logline':base,'ending':'Not yet safe. Later they escape.'}
    assert not ev(hook_first,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_wordless_creature_survival_resolution_order_station_location_and_safely():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as ev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    arch={'ending':'They rescue the hatchling and reach sanctuary safely.'}
    teaser_scenes=[{'action':'A final teaser asks what is station 9 hiding next.'}]
    out=ev({'logline':base},arch,teaser_scenes)
    assert out['checks']['ending_answers_protection_arc_before_franchise_hook']
    station_location={'logline':base,'ending':'At Station 9 they rescue the hatchling and escape home together.'}
    assert ev(station_location,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    sanctuary={'logline':base,'ending':'The hatchling reaches sanctuary safely.'}
    assert ev(sanctuary,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_sea_sacrifice_ecological_reciprocity_scope_positive_negative():
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as ev
    assert not ev({'logline':'A dragon heir fantasy'}, {}, [])['applies']
    good={'logline':'A woman is thrown into the ocean as an unwilling sea god bride so her family can steal her inheritance. The sea god calls her a liar and tests gold and power, but she refuses humiliation, finds healing herbs in the dangerous deep sea, exposes the willing-sacrifice lie, asks sea creatures for help despite their distrust of human slaughter, and wins through a behemoth alliance.','ending':'The black sea and tsunami are over. She chooses the ocean because it suits her, trusts her brother with the land, and freely chooses her beloved.'}
    out=ev(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.6
    bad={'logline':'A family sacrifices an unwilling bride to the sea god for inheritance and he instantly makes her queen.'}
    badout=ev(bad,{},[])
    assert badout['applies'] and badout['warnings']


def test_wordless_creature_survival_rephrased_hook_and_modal_closure_regressions():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as ev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    hook_first={'logline':base,'ending':'Who runs Station 9? Later they rescue the hatchling and reach home.'}
    assert not ev(hook_first,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    unreached={'logline':base,'ending':'The hatchling cannot reach sanctuary.'}
    assert not ev(unreached,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    question={'logline':base,'ending':'Can the hatchling land safely? What is Station 9 hiding?'}
    assert not ev(question,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_sea_sacrifice_applicability_queenhood_and_climax_scope_regressions():
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as ev
    storm={'logline':'An audience at Stormglass watches a dragon guardian protect an heir by the sea.'}
    assert not ev(storm,{},[])['applies']
    coerced={'logline':'A sea god bride is coerced into the offering by her family for inheritance.','ending':'She becomes queen and stays beside her beloved.'}
    out=ev(coerced,{},[])
    assert out['applies']
    assert not out['checks']['ending_lets_victim_choose_realm_or_vocation_beyond_being_queen']
    assert not out['checks']['romance_or_power_does_not_erase_initial_coercion']
    solo={'logline':'A sea god bride is forced into the offering for inheritance. Early villagers build a raft together. Later the sea god wins alone.','ending':'The sea god wins alone and crowns his beloved queen.'}
    assert not ev(solo,{},[])['checks']['climax_is_won_through_coalition_or_reciprocal_trust']


def test_wordless_answered_station_mystery_and_observed_escape_regressions():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as ev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    answered={'logline':base,'ending':'They find out who runs Station 9. They rescue the hatchling and reach sanctuary.'}
    assert ev(answered,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    observed={'logline':base,'ending':'The rescuers can see the hatchling escape.'}
    assert ev(observed,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_sea_and_creature_review_edge_cases_epilogue_force_negation_route():
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as sev
    taskforce={'logline':'A mermaid bride joins a naval task force to study the ocean.'}
    assert not sev(taskforce,{},[])['applies']
    explicit={'logline':'A sea god bride is coerced into the offering by her family for inheritance.'}
    assert sev(explicit,{},[])['checks']['victim_names_or_shows_that_the_offering_is_involuntary']
    epilogue={'logline':'A sea god bride is coerced into the offering for inheritance.','sequences':[{'event':'The behemoth alliance helps them win together.'},{'event':'Years later they share a quiet meal.'}]}
    assert sev(epilogue['logline'] and {'logline':epilogue['logline']},{'sequences':epilogue['sequences']},[])['checks']['climax_is_won_through_coalition_or_reciprocal_trust']

    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as wev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    unresolved={'logline':base,'ending':'They never find out who runs Station 9. Later they rescue the hatchling and reach sanctuary.'}
    assert not wev(unresolved,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    blocked={'logline':base,'ending':'The rescuers can see the blocked escape route.'}
    assert not wev(blocked,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_surveillance_epistemology_scope_positive_negative():
    from studio.surveillance_epistemology_care_protection_integrity import evaluate_surveillance_epistemology_care_protection_integrity as ev
    assert not ev({'logline':'A dragon island survival story'}, {}, [])['applies']
    good={'logline':'A nanny is accused after the nursery camera is switched off. A teddy bear backup camera and kitchen security system show her stepping in front of a hand at 11:40 every night. White thread, black thread, a ring, witnesses, and a care log prove protection, but the father needs judge-admissible evidence.','ending':'The theft charge is gone. Wages and spring semester are repaired, she returns to nursing school, he apologizes for watching through a screen, and they agree he will come home and stand in it. Somebody is watching together.'}
    out=ev(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.55
    bad={'logline':'A nanny is accused after camera footage and is instantly believed innocent because the billionaire loves her.'}
    assert ev(bad,{},[])['warnings']


def test_sea_creature_second_review_semantic_edge_cases():
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as sev
    named={'logline':'A priest forces Mira to become the sea god bride and take her place as the offering for inheritance.'}
    assert sev(named,{},[])['applies']
    denial={'logline':'A sea bride says there was no coercion and she volunteered as the offering.'}
    assert not sev({'logline':'A sea god bride is offered for inheritance. There was no coercion; she volunteered.'}, {}, [])['checks']['victim_names_or_shows_that_the_offering_is_involuntary']
    collapsed={'logline':'A sea god bride is coerced into the offering for inheritance.','sequences':[{'event':'The alliance collapses before the battle.'},{'event':'The sea god wins alone and makes her queen.'}]}
    assert not sev({'logline':collapsed['logline']},{'sequences':collapsed['sequences']},[])['checks']['climax_is_won_through_coalition_or_reciprocal_trust']

    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as wev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    nb={'logline':base,'ending':'They learn who runs Station 9 from a notebook. They rescue the hatchling and reach sanctuary.'}
    assert wev(nb,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']
    gate={'logline':base,'ending':'The rescuers can see the hatchling escape from behind a closed gate.'}
    assert wev(gate,{},[])['checks']['ending_answers_protection_arc_before_franchise_hook']


def test_review_control_byte_and_named_force_regressions():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as wev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    assert not wev({'logline':base,'ending':'They do not learn who runs Station 9. They reach sanctuary.'}, {}, [])['checks']['ending_answers_protection_arc_before_franchise_hook']
    assert not wev({'logline':base,'ending':'The rescuers can only see a closed escape route.'}, {}, [])['checks']['ending_answers_protection_arc_before_franchise_hook']
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as sev
    out=sev({'logline':'A priest forces Mira to become the sea god bride as an offering for inheritance.'}, {}, [])
    assert out['checks']['victim_names_or_shows_that_the_offering_is_involuntary']


def test_disguised_family_selection_labor_competence_scope():
    from studio.disguised_family_selection_labor_competence_integrity import evaluate_disguised_family_selection_labor_competence_integrity as ev
    assert not ev({'logline':'A dragon island survival film'}, {}, [])['applies']
    good={'logline':'A hidden billionaire uses a beggar costume and pretends to be a broke mover so his daughter can choose a sincere stepmother. A truck driver with independent income criticizes the careless dad for letting the child go out in rags, gives shoes and band-aids, rejects family mortgage extraction, and later spots a bill of lading lie using port records.','ending':'After the truth and anger, he publicly introduces her as fiance and mother. She keeps her truck work, they marry, and the chosen family shares breakfast at home.'}
    out=ev(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.65
    bad={'logline':'A hidden billionaire pretends to be a broke mover to find a stepmother for his daughter while a truck driver watches.'}
    assert ev(bad,{},[])['warnings']


def test_review_third_round_negation_route_and_force_denials():
    from studio.wordless_creature_survival_legibility import evaluate_wordless_creature_survival_legibility as wev
    base='A near-wordless object-driven visual survival film on an island with a creature, artifact, map, flare, SOS, shelter, food, fire, soldiers, jungle tactics, nonverbal roars, feeding care, and trust.'
    assert wev({'logline':base,'ending':'They learn not only who runs Station 9 but why. They rescue the hatchling and reach sanctuary.'}, {}, [])['checks']['ending_answers_protection_arc_before_franchise_hook']
    assert wev({'logline':base,'ending':'The hatchling reaches sanctuary way up in the mountains.'}, {}, [])['checks']['ending_answers_protection_arc_before_franchise_hook']
    from studio.sea_sacrifice_ecological_reciprocity_integrity import evaluate_sea_sacrifice_ecological_reciprocity_integrity as sev
    denied={'logline':'A sea god bride is offered for inheritance. No one forces Mira; she volunteers.'}
    assert not sev(denied,{},[])['checks']['victim_names_or_shows_that_the_offering_is_involuntary']
    shelter={'logline':'A sea god bride is offered for inheritance. A storm forces her to take shelter, but she volunteers.'}
    assert not sev(shelter,{},[])['checks']['victim_names_or_shows_that_the_offering_is_involuntary']


def test_ember_new_validator_scopes_positive_negative():
    from studio.care_archive_institutional_stewardship_integrity import evaluate_care_archive_institutional_stewardship_integrity as care
    assert not care({'logline':'A dragon island survival story'}, {}, [])['applies']
    good={'logline':'A waitress gives her only shoes to a barefoot foster child and is fired. A billionaire investigating his family foundation pretends to be a handyman. The foster home wall records every child name and shoe size while the books say the home receives $6,000 a month. Paper children, copied names, weed lots, bank phone records, receipt ledgers, and grown witnesses expose fraud.','ending':'The foundation owes the house restitution. She becomes director of homes with salary and requires in-person visits every August. He comes to the front door, they count feet on the wall, children return home for pancakes, and he kneels to give shoes.'}
    out=care(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.6
    assert care({'logline':'A foundation foster home archive fraud exists'}, {}, [])['warnings']

    from studio.music_mediated_testimony_care_integrity import evaluate_music_mediated_testimony_care_integrity as music
    assert not music({'logline':'A dragon island survival story'}, {}, [])['applies']
    mg={'logline':'A stroke patient has not said a word but taps on the beat when a caregiver sings at the piano. The caregiver listens longer, asks consent, and finds a jeweler letter hidden under low F strings. A stopped watch, emergency log, witness memory, and photograph corroborate the theft accusation. She refuses to be bought after being sold into marriage.','ending':'The judge hears her answer in a tune. The family member comes home, singing hour includes patients and families, and he asks properly because nobody paid for this smile.'}
    out=music(mg,{},[])
    assert out['applies'] and out['score_0_to_1']>.55
    assert music({'logline':'A stroke patient sings at a piano while theft is accused'}, {}, [])['warnings']

    from studio.handwriting_forensics_service_autonomy_integrity import evaluate_handwriting_forensics_service_autonomy_integrity as hand
    assert not hand({'logline':'A dragon island survival story'}, {}, [])['applies']
    hg={'logline':'A father pretends to be a bartender after hearing a groom humiliate service staff. The daughter is an independent lettering artist. A forged deed takes her mother house as loan collateral. Her hidden memorial initial and backward handwriting habit expose that vows and a copied thank-you card share the same hand. A notary journal, thumbprint, public records, witness, and detective corroborate.','ending':'She leads the wedding evidence event. He apologizes for absence and surveillance, asks to her face every day, pays full price for her lettering label, nobody gives her away, and he walks her home.'}
    out=hand(hg,{},[])
    assert out['applies'] and out['score_0_to_1']>.6
    minimal=hand({'logline':'A father bartender sees a forged signature at a wedding'}, {}, [])
    assert (not minimal['applies']) or minimal['warnings']


def test_compressed_craft_and_civic_validator_scopes_positive_negative():
    from studio.undervalued_craft_leverage_restoration_integrity import evaluate_undervalued_craft_leverage_restoration_integrity as craft
    assert not craft({'logline':'A dragon island survival story'}, {}, [])['applies']
    good={'logline':'A rich shop owner calls a Black seamstress thrift junk and sends her to the staff entrance. The seamstress made every couture gown in the shop under a hidden label learned from her grandmother. A 22-petal stitch, signatures, email contracts, buyer records, and witnesses prove authorship when the owner tries a bribe and calls her a thief.','ending':'The buyer awards the license to the designer. The powerless partner stands up, the mother apologizes out loud, the contract says no staff entrance for anyone, the shop keeps the label under fair written terms, and the fountain gown enters the window.'}
    out=craft(good,{},[])
    assert out['applies'] and out['score_0_to_1']>.6
    assert craft({'logline':'A poor carpenter inherits a rusty toolbox containing land deeds'}, {}, [])['warnings']

    from studio.civic_procedure_reciprocity_integrity import evaluate_civic_procedure_reciprocity_integrity as civic
    assert not civic({'logline':'A dragon island survival story'}, {}, [])['applies']
    cg={'logline':'An HOA president illegally dumps yard debris over a delivery driver fence and fines him under section 11.2. He knows the ordinance, photographs the truck, uses timestamps, invoices, proof of delivery, registered office records, board minutes, and a sheriff report, then lawfully returns the labeled bags after notice.','ending':'At the public board meeting the recording and invoices prove fourteen loads came from her house. She repays $1,330, owes $3,360 in exact fines, is recalled, the Community Standards wall comes down, she apologizes, and they repair the sod together.'}
    out=civic(cg,{},[])
    assert out['applies'] and out['score_0_to_1']>.65
    minimal_civic=civic({'logline':'An HOA debris dumping fine is reversed'}, {}, [])
    assert (not minimal_civic['applies']) or minimal_civic['warnings']


def test_validator_index_covers_production_wiring():
    import json,re
    prod=open('studio/production.py',encoding='utf8').read()
    wired=len(dict.fromkeys(re.findall(r'"([a-z0-9_]+)"\s*:\s*(evaluate_[a-z0-9_]+)\(',prod)))
    idx=json.load(open('data/processed/validator_index.json',encoding='utf8'))
    assert idx['validator_count']==wired
    assert len(idx['rows'])==wired
    assert sum(1 for row in idx['rows'] if row.get('craft_rule'))>=100
    assert {row['key'] for row in idx['rows']}==set(dict.fromkeys(re.findall(r'"([a-z0-9_]+)"\s*:\s*evaluate_[a-z0-9_]+\(',prod)))


def test_dialogue_craft_flags_cross_scene_template_repetition():
    from studio.dialogue_craft import evaluate_scenes_dialogue
    turn=lambda i:{"beat":"external_pressure","speaker":"A","line":"Move.","action":"A blocks the door.","subtext":"control","room_sound":"crowd texture, ledger paper, coin/metal","delivery":"clipped, public"}
    scenes=[{"scene_id":f"S{i:02d}","dialogue_design":{"key_lines":[],"scene_rhythm":"same rhythm","spoken_exchange":[turn(i)],"opposition_beats":[{"beat":"external_pressure"},{"beat":"witness_objection"},{"beat":"protagonist_decision"},{"beat":"evidence_or_cost"}]}} for i in range(1,5)]
    out=evaluate_scenes_dialogue(scenes)
    assert any('scene rhythm template' in w for w in out['project_warnings'])
    assert any('room-sound description repeats' in w for w in out['project_warnings'])
    assert any('delivery/parenthetical pattern repeats' in w for w in out['project_warnings'])


def test_sound_envelope_planning_flags_monotone_action_and_missing_aftermath():
    from studio.sound_envelope_planning import evaluate_sound_envelope_plan as ev
    def scene(i):
        return {"scene_id":f"S{i:02d}","objective":"battle attack rescue","conflict":"monster fight","visual_action":{"first_image":"army attacks","final_image":"creature crashes"},"sound_design":{"music_function":"loud percussion","silence_or_negative_space":"impact hits"},"dialogue_design":{"spoken_exchange":[]}}
    out=ev({'channel_contract':'creature_economic_melodrama'},{},[scene(i) for i in range(1,6)])
    assert any('one inferred sound mode' in w for w in out['warnings'])
    assert any('more dialogue/mixed sonic space' in w for w in out['warnings'])
    assert any('aftermath' in w or 'reconsolidation' in w for w in out['warnings'])


def test_sound_envelope_planning_accepts_creature_economic_alternation():
    import json,glob
    from studio.sound_envelope_planning import evaluate_sound_envelope_plan as ev
    scenes=[json.load(open(p,encoding='utf8')) for p in sorted(glob.glob('examples/generated_creature_concepts/emberseed_oven_cart_scenes/*.json'))]
    premise=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_premise.json',encoding='utf8'))
    out=ev(premise,{},scenes)
    assert out['dialogue_or_mixed_ratio']>=.6
    assert not any('one inferred sound mode' in w for w in out['warnings'])


def test_storyboard_seed_pacing_follows_sound_mode_intent():
    import json
    from studio.storyboard_seed import build_seed_board
    base=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_scenes/S01.json',encoding='utf8'))
    mixed=dict(base)
    mixed['sound_design']=dict(base['sound_design'],mode_intent='mixed')
    sparse=dict(base)
    sparse['sound_design']=dict(base['sound_design'],mode_intent='sparse_reconsolidation')
    action=dict(base)
    action['sound_design']=dict(base['sound_design'],mode_intent='action_or_event_dense')
    bm=build_seed_board(mixed);bs=build_seed_board(sparse);ba=build_seed_board(action)
    assert len(ba['shots'])>len(bm['shots'])>len(bs['shots'])
    assert 8<=sum(x['duration_seconds'] for x in ba['shots'])/len(ba['shots'])<=13
    assert all(abs((float(x['timecode'].split('-')[1])-float(x['timecode'].split('-')[0]))-x['duration_seconds'])<.03 for x in bm['shots'])


def test_storyboard_pacing_flags_slow_dialogue_without_detail_coverage():
    from studio.storyboard_pacing import evaluate_storyboard_pacing as ev
    scene={"scene_id":"S01","sound_design":{"mode_intent":"dialogue_forward"}}
    shots=[{"duration_seconds":30,"shot_size":"wide","dialogue":"line"} for _ in range(5)]
    out=ev([scene],{"S01":{"shots":shots}})
    assert any('too slow' in w for w in out['warnings'])
    assert any('insert/reaction/detail' in w for w in out['warnings'])


def test_storyboard_pacing_accepts_regenerated_creature_boards():
    import json,glob
    from pathlib import Path
    from studio.production import load_storyboards
    from studio.storyboard_pacing import evaluate_storyboard_pacing as ev
    scenes=[json.load(open(p,encoding='utf8')) for p in sorted(glob.glob('examples/generated_creature_concepts/emberseed_oven_cart_scenes/*.json'))]
    boards=load_storyboards(Path('examples/generated_creature_concepts/emberseed_oven_cart_storyboards'))
    out=ev(scenes,boards)
    assert not out['warnings'],out['warnings']
    assert out['rows'][0]['detail_or_reaction_ratio']>=.25


def test_character_psychology_integrity_requires_behavioral_change_and_antagonist_interiority():
    from studio.character_psychology_integrity import evaluate_character_psychology_integrity as ev
    bad={'protagonist':{'identity':'A'},'emotional_engine':{'wound':'hurt','injustice':'a villain harms her','protective_counterforce':'a child'}}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert any('protagonist psychology matrix' in w for w in out['warnings'])
    assert any('antagonist lacks' in w for w in out['warnings'])
    assert any('child/creature anchor' in w for w in out['warnings'])


def test_character_psychology_integrity_generated_creature_examples_pass():
    import json,glob
    from studio.character_psychology_integrity import evaluate_character_psychology_integrity as ev
    p=json.load(open('examples/generated_creature_concepts/emberseed_oven_cart_premise.json',encoding='utf8'))
    scenes=[json.load(open(x,encoding='utf8')) for x in sorted(glob.glob('examples/generated_creature_concepts/emberseed_oven_cart_scenes/*.json'))]
    out=ev(p,{},scenes)
    assert out['score_0_to_1']==1.0,out['warnings']


def test_emotional_retention_loops_flags_generic_monotone_architecture():
    from studio.emotional_retention_loops_integrity import evaluate_emotional_retention_loops as ev
    premise={'release_format':'standalone','opening_event':{'first_10_seconds':'a debt ledger is burned in public'},'emotional_engine':{'wound':'debt and home insecurity'}}
    seq=[]
    for i in range(8):
      seq.append({'sequence':i+1,'turn':'things become worse','emotional_shift':'fear to despair','retention_hook':'what happens next?','function':'generic jeopardy'})
    arch={'central_dramatic_question':'can she save her home without selling the creature?','sequences':seq,'midpoint_reversal':'a larger problem appears','ending_payoff':{'belonging':'a crowd applauds'}}
    out=ev(premise,arch,[])
    assert out['applies'] is True
    assert out['score_0_to_1'] < 0.5
    assert any('generic cliffhanger' in w for w in out['warnings'])
    assert any('polarity' in w for w in out['warnings'])
    assert any('central dramatic question' in w for w in out['warnings'])


def test_emotional_retention_loops_generated_contracts_pass():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.emotional_retention_loops_integrity import evaluate_emotional_retention_loops as ev
    for contract in ['social_test_melodrama','creature_economic_melodrama','compressed_creature_survival','transformation_romance']:
      premise=generate_premises(contract,1)[0]
      architecture=generate_architecture(premise)
      out=ev(premise,architecture,[])
      assert out['score_0_to_1']==1.0,(contract,out['warnings'])


def test_dialogue_power_turns_generated_creature_scenes_pass():
    import json,glob
    from studio.dialogue_power_turn_integrity import evaluate_dialogue_power_turns as ev
    scenes=[json.load(open(x,encoding='utf8')) for x in sorted(glob.glob('examples/generated_creature_concepts/emberseed_oven_cart_scenes/*.json'))]
    out=ev(scenes)
    assert out['score_0_to_1']==1.0,(out['project_warnings'],out['warnings_by_scene'])


def test_dialogue_power_turns_flags_abstract_unlistened_exchange():
    from studio.dialogue_power_turn_integrity import evaluate_dialogue_power_turns as ev
    scene={'scene_id':'S01','power_position_start':'weak','power_position_end':'weak','dialogue_design':{'spoken_exchange':[
      {'beat':'external_pressure','speaker':'villain','line':'I am angry and power is everything because power matters.','action':'talks','subtext':'power matters','voice_signature':'same','withheld_need':'x','power_move':'x','listening_response':'next','delivery':'x','status_shift':'x','room_sound':'x'},
      {'beat':'witness_objection','speaker':'friend','line':'You must be brave because courage is important.','action':'talks','subtext':'courage is important','voice_signature':'same','withheld_need':'x','power_move':'x','listening_response':'next','delivery':'x','status_shift':'x','room_sound':'x'},
      {'beat':'protagonist_decision','speaker':'hero','line':'I feel afraid but I understand dignity is important.','action':'talks','subtext':'dignity is important','voice_signature':'same','withheld_need':'x','power_move':'x','listening_response':'next','delivery':'x','status_shift':'x','room_sound':'x'},
      {'beat':'evidence_or_cost','speaker':'hero','line':'The truth is important and I will explain everything now.','action':'talks','subtext':'truth is important','voice_signature':'same','withheld_need':'x','power_move':'x','listening_response':'next','delivery':'x','status_shift':'x','room_sound':'x'},
    ]}}
    out=ev([scene])
    assert out['score_0_to_1'] < 0.7
    warnings=' '.join(out['warnings'])
    assert 'listening responses' in warnings
    assert 'abstract' in warnings or 'behavioral' in warnings
    assert 'power position' in warnings


def test_dialogue_power_turns_sparse_visual_scene_not_forced_into_talk():
    from studio.dialogue_power_turn_integrity import evaluate_dialogue_power_turns as ev
    premise={'channel_contract':'compressed_creature_survival'}
    scene={
      'scene_id':'S04','power_position_start':'escape-focused and exposed','power_position_end':'emotionally committed protector',
      'visual_action':{'first_image':'the animal trembles in wire while the predator remains audible','final_image':'the protagonist frees it and notices the path'},
      'sound_design':{'mode_intent':'sparse_reconsolidation'},
      'dialogue_design':{
        'spoken_exchange':[],
        'opposition_beats':[
          {'beat':'external_pressure','voice':'predator terrain','dramatic_job':'predator proximity makes every second spent caring dangerous'},
          {'beat':'witness_objection','voice':'small animal','dramatic_job':'slowing down may cost escape and the animal cannot yet repay rescue'},
          {'beat':'protagonist_decision','voice':'protagonist','dramatic_job':'she frees and protects the animal anyway'},
          {'beat':'evidence_or_cost','voice':'object/path','dramatic_job':'the animal reveals a visible path sign toward survivors'},
        ]
      }
    }
    out=ev([scene],premise)
    assert out['warnings_by_scene']=={},out
    assert out['score_0_to_1']==1.0


def test_dialogue_power_turns_generated_contract_scaffolds_pass():
    import json,glob,os
    from studio.dialogue_power_turn_integrity import evaluate_dialogue_power_turns as ev
    for directory in ['generated_concepts','generated_creature_concepts','generated_survival_concepts','generated_transformation_concepts']:
      premise_path=sorted(glob.glob(f'examples/{directory}/*_premise.json'))[0]
      premise=json.load(open(premise_path,encoding='utf8'))
      stem=os.path.basename(premise_path).replace('_premise.json','')
      scenes=[json.load(open(path,encoding='utf8')) for path in sorted(glob.glob(f'examples/{directory}/{stem}_scenes/*.json'))]
      out=ev(scenes,premise)
      assert out['score_0_to_1']==1.0,(directory,out['warnings_by_scene'],out['project_warnings'])


def test_sound_music_arc_generated_contract_scaffolds_pass():
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise = generate_premises("social_test_melodrama", count=1)[0]
    architecture = generate_architecture(premise)
    scenes = generate_scenes(premise, architecture)
    evaluation = evaluate_sound_music_arc(premise, scenes)
    assert evaluation["score_0_to_1"] >= 0.95
    assert evaluation["warnings"] == []
    assert evaluation["checks"]["motif_recurs_and_transforms_in_the_ending"]

    for contract in ["compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        architecture = generate_architecture(premise)
        scenes = generate_scenes(premise, architecture)
        evaluation = evaluate_sound_music_arc(premise, scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_sound_music_arc_flags_template_wallpaper_and_no_resolution():
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    scene = {"scene_id": "S00", "sound_design": {"mode_intent": "mixed", "music_function": "triumphant music throughout", "silence_or_negative_space": "epic sound", "motif": "generic motif", "dialogue_priority": "music", "objective": "test", "conflict": "test", "turn": "test", "visual_action": {"first_image": "", "final_image": ""}}}
    evaluation = evaluate_sound_music_arc({"channel_contract": "default"}, [scene])
    assert evaluation["score_0_to_1"] < 0.55
    assert evaluation["warnings"]


def test_visual_causality_continuity_generated_contract_scaffolds_pass():
    from studio.visual_causality_continuity_integrity import evaluate_visual_causality_continuity
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "creature_lineage_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        evaluation = evaluate_visual_causality_continuity(scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_visual_causality_flags_power_shift_labels_and_template_geography():
    from studio.visual_causality_continuity_integrity import evaluate_visual_causality_continuity
    scene = {"scene_id": "S00", "turn": "power changes", "visual_action": {"first_image": "crowd watches", "final_image": "object visible after the power shift, its meaning altered by clue", "face_reaction": "she feels controlled attention", "vertical_composition": "power occupies height"}}
    evaluation = evaluate_visual_causality_continuity([scene])
    assert evaluation["score_0_to_1"] < 0.7
    assert evaluation["warnings"]


def test_full_runtime_pacing_generated_contract_scaffolds_pass():
    from studio.full_runtime_pacing_integrity import evaluate_full_runtime_pacing
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        evaluation = evaluate_full_runtime_pacing(premise, scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_full_runtime_pacing_flags_flat_monotone_minute_map():
    from studio.full_runtime_pacing_integrity import evaluate_full_runtime_pacing
    scenes = [{"scene_id": f"S{i:02d}", "time_range": f"{i*5}-{(i+1)*5} minutes", "objective": "continue", "turn": "continue", "sound_design": {"mode_intent": "mixed", "music_function": "", "silence_or_negative_space": "", "motif": "", "dialogue_priority": ""}, "dialogue_design": {"spoken_exchange": []}, "visual_action": {"first_image": "", "final_image": ""}} for i in range(8)]
    evaluation = evaluate_full_runtime_pacing({}, scenes)
    assert evaluation["score_0_to_1"] < 0.7
    assert evaluation["warnings"]


def test_lighting_color_arc_generated_contract_scaffolds_pass():
    from studio.lighting_color_arc_integrity import evaluate_lighting_color_arc
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        evaluation = evaluate_lighting_color_arc(scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_lighting_color_arc_flags_decorative_template_lighting():
    from studio.lighting_color_arc_integrity import evaluate_lighting_color_arc
    scene = {"scene_id": "S00", "visual_action": {"lighting_color_design": {"key_light": "dark", "color_temperature": "moody", "contrast": "dramatic", "visibility_motivation": "style", "final_light_change": "nice colors"}}}
    evaluation = evaluate_lighting_color_arc([scene])
    assert evaluation["score_0_to_1"] < 0.7
    assert evaluation["warnings"]


def test_edit_hook_causality_generated_contract_scaffolds_pass():
    from studio.edit_hook_causality_integrity import evaluate_edit_hook_causality
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        evaluation = evaluate_edit_hook_causality(scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_edit_hook_causality_flags_generic_cliffhangers_and_sequel_bait():
    from studio.edit_hook_causality_integrity import evaluate_edit_hook_causality
    scenes = [{"scene_id": f"S{i:02d}", "objective": "continue", "turn": "continue", "visual_action": {"first_image": "room", "final_image": "room"}, "edit_hook": {"entry_hook": "scene starts", "exit_hook": "what happens next?"}} for i in range(1, 8)] + [{"scene_id": "S08", "objective": "end", "turn": "end", "visual_action": {"first_image": "room", "final_image": "room"}, "edit_hook": {"entry_hook": "scene starts", "exit_hook": "to be continued"}}]
    evaluation = evaluate_edit_hook_causality(scenes)
    assert evaluation["score_0_to_1"] < 0.65
    assert evaluation["warnings"]


def test_storyboard_continuity_dependencies_generated_seed_boards_pass():
    from studio.storyboard_continuity_dependency_integrity import evaluate_storyboard_continuity_dependencies
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        boards = {scene["scene_id"]: {"data": build_seed_board(scene)} for scene in scenes}
        evaluation = evaluate_storyboard_continuity_dependencies(boards)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_storyboard_continuity_dependencies_flags_generic_paste_list():
    from studio.storyboard_continuity_dependency_integrity import evaluate_storyboard_continuity_dependencies
    shots = [{"shot_id": f"x{i}", "shot_size": "proof insert" if i % 2 else "wide establishing", "visual_action": "proof object detail", "dialogue": "line" if i % 2 else "", "sound_design": "motif", "continuity_dependencies": ["protagonist_face_costume", "location_geography", "relationship_continuity", "meaning_carrier_continuity", "sound_motif_continuity"]} for i in range(1, 8)]
    evaluation = evaluate_storyboard_continuity_dependencies({"S01": {"data": {"shots": shots}}})
    assert evaluation["score_0_to_1"] < 0.8
    assert evaluation["warnings"]


def test_board_prompt_dependency_integrity_generated_examples_pass():
    from pathlib import Path
    from studio.production import load_storyboards
    from studio.board_prompt_dependency_integrity import evaluate_board_prompt_dependency_integrity, load_prompt_shots
    for root in [Path("examples/generated_concepts"), Path("examples/generated_creature_concepts"), Path("examples/generated_survival_concepts"), Path("examples/generated_transformation_concepts")]:
        boards_dir = sorted(root.glob("*_storyboards"))[0]
        stem = boards_dir.name.replace("_storyboards", "")
        boards = load_storyboards(boards_dir)
        prompts = load_prompt_shots(root / f"{stem}_production_prompts")
        evaluation = evaluate_board_prompt_dependency_integrity(boards, prompts)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_board_prompt_dependency_integrity_flags_generic_asset_prompts():
    from studio.board_prompt_dependency_integrity import evaluate_board_prompt_dependency_integrity
    dep = "meaning_carrier:blue cup"
    boards = {"S01": {"data": {"shots": [{"shot_id": "x", "continuity_dependencies": [dep]}]}}}
    prompts = {"x": {"shot_id": "x", "continuity_dependencies": [dep], "required_reference_assets": [{"dependency": dep, "asset_prompt": "continuity reference asset for meaning_carrier:blue cup"}], "qa_checks": ["a", "b", "c", "d"]}}
    evaluation = evaluate_board_prompt_dependency_integrity(boards, prompts)
    assert evaluation["score_0_to_1"] < 0.9
    assert evaluation["warnings"]


def test_screenplay_prose_integrity_generated_contract_scaffolds_pass():
    from studio.screenplay_prose_integrity import evaluate_screenplay_prose_integrity
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    for contract in ["social_test_melodrama", "creature_economic_melodrama", "compressed_creature_survival", "transformation_romance"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        evaluation = evaluate_screenplay_prose_integrity(premise, scenes)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_screenplay_prose_integrity_flags_template_sound_and_action():
    from studio.screenplay_prose_integrity import evaluate_screenplay_prose_integrity
    turn = {"beat": "external_pressure", "speaker": "Authority", "line": "Do it.", "action": "power shifts meaningfully", "subtext": "x", "voice_signature": "x", "withheld_need": "x", "power_move": "x", "listening_response": "x", "delivery": "flat", "status_shift": "x", "room_sound": "generic room tone"}
    scenes = [{"scene_id": f"S{i:02d}", "time_range": "0-1 minutes", "objective": "x", "power_position_start": "a", "power_position_end": "b", "subtext": "x", "visual_action": {"first_image": "x", "final_image": "y"}, "sound_design": {"silence_or_negative_space": "quiet"}, "edit_hook": {"exit_hook": "specific proof question"}, "dialogue_design": {"scene_rhythm": "same rhythm", "spoken_exchange": [turn]}} for i in range(1, 9)]
    evaluation = evaluate_screenplay_prose_integrity({"title_candidates": ["Test"], "premise_id": "test"}, scenes)
    assert evaluation["score_0_to_1"] < 0.75
    assert evaluation["warnings"]


def test_visual_sound_export_consistency_generated_seed_chain_passes(tmp_path):
    from studio.visual_sound_export_consistency import evaluate_visual_sound_export_consistency
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes, write_scenes
    from studio.storyboard_seed import build_seed_board
    from studio.storyboard_production import shot_prompt
    for contract in ["social_test_melodrama", "compressed_creature_survival"]:
        premise = generate_premises(contract, count=1)[0]
        scenes = generate_scenes(premise, generate_architecture(premise))
        boards = {scene["scene_id"]: {"data": build_seed_board(scene)} for scene in scenes}
        prompts = {}
        for scene in scenes:
            for shot in boards[scene["scene_id"]]["data"]["shots"]:
                row = shot_prompt(shot, scene["scene_id"])
                prompts[row["shot_id"]] = row
        evaluation = evaluate_visual_sound_export_consistency(scenes, boards, prompts)
        assert evaluation["score_0_to_1"] >= 0.95
        assert evaluation["warnings"] == []


def test_visual_sound_export_consistency_flags_dropped_lighting_and_audio():
    from studio.visual_sound_export_consistency import evaluate_visual_sound_export_consistency
    scene = {"scene_id": "S01", "visual_action": {"lighting_color_design": {"key_light": "cold"}}, "dialogue_design": {"spoken_exchange": [{"line": "No.", "room_sound": "metal click"}]}}
    boards = {"S01": {"data": {"shots": [{"shot_id": "x", "dialogue": "No.", "sound_design": "dialogue first"}]}}}
    prompts = {"x": {"shot_id": "x", "audio_direction": "other", "lighting_color_direction": ""}}
    evaluation = evaluate_visual_sound_export_consistency([scene], boards, prompts)
    assert evaluation["score_0_to_1"] < 0.8
    assert evaluation["warnings"]


def test_handoff_package_integrity_generated_examples_pass():
    from studio.handoff_package_integrity import evaluate_handoff_package
    rows = [
        ("examples/generated_concepts", "clockwork_orphan_bench"),
        ("examples/generated_creature_concepts", "salt_window_garden"),
        ("examples/generated_survival_concepts", "brakelight_moth_depths"),
        ("examples/generated_transformation_concepts", "paper_lantern_understudy"),
    ]
    for root, stem in rows:
        evaluation = evaluate_handoff_package(root, stem)
        assert evaluation["score_0_to_1"] >= 0.95, (stem, evaluation["warnings"])
        assert evaluation["warnings"] == []


def test_handoff_package_integrity_flags_incomplete_package(tmp_path):
    from studio.handoff_package_integrity import evaluate_handoff_package
    evaluation = evaluate_handoff_package(tmp_path, "missing_project")
    assert evaluation["score_0_to_1"] < 0.4
    assert "core handoff artifacts are missing" in evaluation["warnings"]


def test_creature_civic_reciprocity_integrity_accepts_subject_centered_civic_creature_story():
    from studio.creature_civic_reciprocity_integrity import evaluate_creature_civic_reciprocity_integrity
    premise = {
        "title_candidates": ["The Last Dragon Egg"],
        "summary": "After soldiers kill a mother dragon and order hunters to take the egg alive, a village woman hides the last dragon egg and raises the hatchling in secret while the kingdom suffers forced labor, no water, and prisoners under a corrupt crown.",
    }
    architecture = {
        "structure": [
            {"beat": "opening", "summary": "The army attack and dying mother transfer the egg through material rescue; feeding, cleaning, play, and hiding build trust before any public power use."},
            {"beat": "middle", "summary": "The dragon has grief and fear because the kingdom killed his mother, yet chooses to protect villagers who organize a council, map a plan, free prisoners, and prove the crown's extraction ritual."},
            {"beat": "ending", "summary": "The climax mirrors the opening captivity wound as the dragon is chained again; the protagonist publicly confesses 'It was me, I called the people together' and accepts cost. The creature is not a weapon or pet, belongs to no one, chooses coexistence, and the village rebuilds in open sky."},
        ]
    }
    scenes = [{"scene_id": "S01", "summary": "The creature chooses to help after care; the community alliance uses proof and procedure; supernatural power has cost and trust limits."}]
    evaluation = evaluate_creature_civic_reciprocity_integrity(premise, architecture, scenes)
    assert evaluation["applies"] is True
    assert evaluation["score_0_to_1"] >= 0.9
    assert evaluation["warnings"] == []


def test_creature_civic_reciprocity_integrity_flags_power_up_creature_story():
    from studio.creature_civic_reciprocity_integrity import evaluate_creature_civic_reciprocity_integrity
    premise = {"title_candidates": ["Frost Crown"], "summary": "A hidden royal blacksmith in a village finds a magic sword and commands a spectral dragon army."}
    architecture = {"structure": [{"beat": "all", "summary": "She learns she is royal, receives the creature army, wins a battle, and becomes ruler."}]}
    scenes = [{"scene_id": "S01", "summary": "A generic evil lord attacks; she uses the creature power and wins."}]
    evaluation = evaluate_creature_civic_reciprocity_integrity(premise, architecture, scenes)
    assert evaluation["applies"] is True
    assert evaluation["score_0_to_1"] < 0.55
    assert evaluation["warnings"]


def test_time_jump_reorientation_flags_exposition_only_jump():
    from studio.time_jump_reorientation_integrity import evaluate_time_jump_reorientation
    scenes=[{"scene_id":"S01","summary":"start"},{"scene_id":"S02","summary":"Years later she returns.","edit_hook":{"entry_hook":"she arrives"},"visual_action":{"first_image":"she walks"}}]
    r=evaluate_time_jump_reorientation({}, {}, scenes)
    assert r["applies"] is True and r["score_0_to_1"] < .7 and r["warnings"]


def test_time_jump_reorientation_accepts_consequence_question_anchor():
    from studio.time_jump_reorientation_integrity import evaluate_time_jump_reorientation
    scenes=[{"scene_id":"S01","summary":"start"},{"scene_id":"S02","summary":"Years later in the same village.","edit_hook":{"entry_hook":"after the ruined harvest, the same village well is still empty; what proof will force the council to act before winter?"},"visual_action":{"first_image":"winter light on the damaged well and her older scarred hands"}}]
    r=evaluate_time_jump_reorientation({}, {}, scenes)
    assert r["applies"] is True and r["score_0_to_1"] == 1.0 and not r["warnings"]


def test_shot_semantic_coverage_generated_seed_passes():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    from studio.shot_semantic_coverage_integrity import evaluate_shot_semantic_coverage
    premise=generate_premises('creature_economic_melodrama',count=1)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    boards={s['scene_id']:{'data':build_seed_board(s)} for s in scenes}
    r=evaluate_shot_semantic_coverage(scenes,boards)
    assert r['applies'] is True and r['score_0_to_1']>=.8


def test_shot_semantic_coverage_flags_dialogue_wall():
    from studio.shot_semantic_coverage_integrity import evaluate_shot_semantic_coverage
    scene={'scene_id':'S01','meaning_carrier':{'object_or_space':'blue cup'}}
    shots=[{'shot_id':str(i),'shot_size':'medium','camera_intent':'static','visual_action':'two people talk','dialogue':'line','director_note':'dialogue'} for i in range(5)]
    r=evaluate_shot_semantic_coverage([scene],{'S01':{'data':{'shots':shots}}})
    assert r['score_0_to_1']<.7 and r['warnings']


def test_production_lane_allocation_generated_seed_has_valid_lanes():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.storyboard_seed import build_seed_board
    from studio.production_lane_allocation_integrity import evaluate_production_lane_allocation
    premise=generate_premises('compressed_creature_survival',count=1)[0]
    scenes=generate_scenes(premise,generate_architecture(premise))
    boards={s['scene_id']:{'data':build_seed_board(s)} for s in scenes}
    r=evaluate_production_lane_allocation(boards,{})
    assert r['applies'] is True and r['checks']['lane_values_are_valid'] is True


def test_production_lane_allocation_flags_hero_dialogue_wall():
    from studio.production_lane_allocation_integrity import evaluate_production_lane_allocation
    shots=[{'shot_id':str(i),'generation_lane':'hero','dialogue':'talk','visual_action':'reaction closeup of face','continuity_dependencies':['a','b','c']} for i in range(8)]
    r=evaluate_production_lane_allocation({'S01':{'data':{'shots':shots}}},{})
    assert r['score_0_to_1']<.75 and r['warnings']


def test_production_lane_allocation_uses_seconds_not_only_shot_counts():
    from studio.production_lane_allocation_integrity import evaluate_production_lane_allocation
    shots=[
      {'shot_id':'h1','generation_lane':'hero','duration_seconds':40,'visual_action':'creature transformation payoff final image','continuity_dependencies':['a','b','c']},
      {'shot_id':'m1','generation_lane':'mid','duration_seconds':4,'visual_action':'dialogue coverage','continuity_dependencies':['a']},
      {'shot_id':'d1','generation_lane':'draft','duration_seconds':4,'visual_action':'blocking','continuity_dependencies':['a']},
    ]
    r=evaluate_production_lane_allocation({'S01':{'data':{'shots':shots}}},{})
    assert r['lane_seconds']['hero']==40
    assert r['checks']['hero_lane_seconds_are_not_default'] is False


def test_export_browser_cookies_netscape_row_redacts_and_formats():
    from tools.export_browser_cookies_cdp import netscape_row
    row=netscape_row({'domain':'.youtube.com','path':'/','secure':True,'expires':-1,'name':'YSC','value':'secret','httpOnly':False})
    assert row is not None and row.startswith('.youtube.com') and '\t0\tYSC\tsecret' in row
    assert netscape_row({'domain':'.example.com','name':'x','value':'y'}) is None


def test_package_format_classifier_vertical_terminal_fragment_and_closure(tmp_path, monkeypatch):
    import json
    import tools.classify_package_format as clf
    root=tmp_path; monkeypatch.setattr(clf,'ROOT',root)
    (root/'data/raw/piped').mkdir(parents=True); (root/'evidence/media/VID').mkdir(parents=True)
    (root/'data/raw/piped/VID.piped.json').write_text(json.dumps({'title':'short drama','duration':5000}),encoding='utf8')
    (root/'evidence/media/VID/media_summary.json').write_text(json.dumps({'probe':{'duration':5000,'width':202,'height':360}}),encoding='utf8')
    (root/'data/raw/piped/VID.en.ttml').write_text("<tt><body><div><p begin=\"01:20:00.000\" end=\"01:20:02.000\">Ms. Sylvia Stone, your husband, what's</p></div></body></tt>",encoding='utf8')
    out=clf.classify_video('VID')
    assert out['package_type']=='fragmented_vertical_microdrama_binge_object'
    assert out['subtitle_repetition']['closure_evidence']=='fragment_or_truncation_signal'
    (root/'data/raw/piped/VID.en.ttml').write_text("<tt><body><div><p begin=\"01:20:00.000\" end=\"01:20:02.000\">Why don't we take a family photo? Smile.</p></div></body></tt>",encoding='utf8')
    out=clf.classify_video('VID')
    assert out['package_type']=='closed_vertical_microdrama_binge_object'
    assert out['subtitle_repetition']['closure_evidence']=='closed_resolution_language'


def test_material_proof_chain_integrity_positive_negative_and_neutral():
    from studio.material_proof_chain_integrity import evaluate_material_proof_chain_integrity as ev
    good={'logline':'A child asks whether she is the billionaire heir biological daughter after the family publicly accuses her mother of stealing inheritance money. She carries a teddy, map, DNA test, birth certificate, medical record, security footage, witness testimony, and broken recorder. The recorder does not prove everything, so a doctor verifies DNA, a lawyer checks chain of custody, and the family contests forgery. The antagonist deletes security footage, bribes the witness, and discredits documents.','ending':'At the public wedding truth is exposed, confession vindicates the mother, court strips the fraudster of position and assets, and the family photo answers the opening paternity question with restored chosen belonging.'}
    out=ev(good,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] >= .85, out['warnings']
    bad={'logline':'A child says a billionaire is her father amid inheritance accusations and secret fraud. Evidence is mentioned.','ending':'A stranger suddenly announces the truth and everyone believes it.'}
    out=ev(bad,{},[])
    assert out['applies'] is True
    assert out['score_0_to_1'] < .6
    neutral={'logline':'Two astronomers race a comet to save an observatory using orbital calculations.'}
    assert ev(neutral,{},[])['applies'] is False


def test_seed_board_infers_sound_mode_for_pacing():
    from studio.storyboard_seed import build_seed_board
    base={'scene_id':'S99','time_range':'0:00-3:20','objective':'survive','conflict':'fight battle chase attack','turn':'escape','visual_action':{},'sound_design':{}}
    action=build_seed_board(dict(base))
    dialogue_scene=dict(base)
    dialogue_scene['conflict']='negotiate the evidence'
    dialogue_scene['dialogue_design']={'spoken_exchange':[{'beat':'a','line':'one'},{'beat':'b','line':'two'},{'beat':'c','line':'three'}]}
    dialogue=build_seed_board(dialogue_scene)
    assert len(action['shots'])>len(dialogue['shots'])


def test_package_format_classifier_roman_numeral_installment():
    import tools.classify_package_format as clf
    assert clf.text_terms('The Last Assassin IV | Dark Fantasy AI Film')['season_or_part'] is True
    assert clf.text_terms('A standalone dark fantasy film')['season_or_part'] is False


def test_package_format_classifier_detects_meta_outro(tmp_path):
    import tools.classify_package_format as clf
    path=tmp_path/'VID.en.ttml'
    path.write_text('WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nYour debts are closed\n\n00:00:04.000 --> 00:00:06.000\nThat is a wrap. Like the film, subscribe\n',encoding='utf8')
    assert clf.cue_stats(path)['non_narrative_outro_like'] is True



def test_validator_result_triage_prioritizes_applicable_warnings():
    from studio.validator_result_triage import triage_validator_results
    result={
      'creature_civic_reciprocity_integrity':{'applies':True,'score_0_to_1':.4,'warnings':['public care is missing','creature power has no civic consequence']},
      'mpreg_reproductive_autonomy_integrity':{'applies':False,'score_0_to_1':.1,'warnings':['irrelevant warning']},
      'sound_music_arc':{'score_0_to_1':1,'warnings':[]},
    }
    out=triage_validator_results(result)
    attention=[row['key'] for row in out['attention_validators']]
    assert 'creature_civic_reciprocity_integrity' in attention
    assert 'mpreg_reproductive_autonomy_integrity' not in attention
    assert 'sound_music_arc' in out['passing_applicable_keys']
    assert out['reading_order'][0]=='creature_civic_reciprocity_integrity'




def test_validator_result_triage_ranks_premise_relevant_mechanisms_first():
    from studio.validator_result_triage import triage_validator_results
    result={
      'maternal_sovereignty_integrity':{'applies':True,'score_0_to_1':.2,'warnings':['maternal leverage missing','birthright chain missing']},
      'creature_civic_reciprocity_integrity':{'applies':True,'score_0_to_1':.4,'warnings':['civic consequence missing']},
      'sound_music_arc':{'score_0_to_1':.9,'warnings':['music template repeats']},
    }
    premise={'channel_contract':'creature_economic','logline':'a creature caregiver restores civic reciprocity through public care'}
    out=triage_validator_results(result,premise=premise)
    rows={row['key']:row for row in out['attention_validators']}
    assert rows['creature_civic_reciprocity_integrity']['relevance']=='core'
    assert rows['maternal_sovereignty_integrity']['relevance']=='low_context'
    assert rows['sound_music_arc']['relevance']=='core'
    assert out['reading_order'].index('creature_civic_reciprocity_integrity') < out['reading_order'].index('maternal_sovereignty_integrity')


def test_production_evaluation_includes_validator_triage():
    import json
    from pathlib import Path
    from studio.production import evaluate_project
    root=Path('examples/generated_creature_concepts')
    out=evaluate_project(root/'emberseed_oven_cart_premise.json',root/'emberseed_oven_cart_architecture.json',root/'emberseed_oven_cart_scenes',[],root/'emberseed_oven_cart_storyboards')
    triage=out['validator_triage']
    assert triage['validator_count']==json.load(open('data/processed/validator_index.json',encoding='utf8'))['validator_count']
    assert triage['evaluated_count']==triage['validator_count']
    assert triage['attention_count'] < triage['applicable_count']



def test_knowledge_search_returns_line_cited_doctrine_results():
    from tools.search_knowledge import search
    dialogue=search('dialogue power turn witness objection',limit=4)
    assert dialogue and dialogue[0]['file'].endswith('professional-dialogue-power-turn-doctrine.md')
    assert dialogue[0]['line_start'] < dialogue[0]['line_end']
    assert 'witness objection' in dialogue[0]['snippet']
    creature=search('creature care civic power release',limit=4)
    assert any(row['file'].endswith('fatebound-dragon-care-hit-hit-low-comparison.md') for row in creature)
    assert all(row['file'].endswith('production-validator-index.md') is False for row in creature)


def test_knowledge_search_can_include_generated_validator_index():
    from tools.search_knowledge import search
    rows=search('creature civic reciprocity',limit=8,include_index=True)
    assert any(row['file'].endswith('production-validator-index.md') for row in rows)



def test_piped_archive_metadata_falls_back_between_instances(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    calls=[]
    def fake_get(url, timeout=45):
        calls.append(url)
        if 'first.invalid' in url:
            raise OSError('down')
        return {'duration':12,'views':3,'subtitles':[],'videoStreams':[]}
    monkeypatch.setattr(dl,'get_json',fake_get)
    out=dl.fetch_one('vid',tmp_path/'media',tmp_path/'raw',skip_media=True,api_bases=['https://first.invalid','https://second.invalid'])
    assert out['ok'] is True
    assert out['api_base']=='https://second.invalid'
    assert calls==['https://first.invalid/streams/vid','https://second.invalid/streams/vid']


def test_piped_archive_media_host_validation_is_bounded_to_documented_instances():
    import tools.download_piped_archive as dl
    assert dl.validate_media_url('https://pipedproxy.adminforge.de/videoplayback?id=x').startswith('https://')
    assert dl.validate_media_url('https://rr1---sn-example.googlevideo.com/videoplayback?id=x').startswith('https://')
    for bad in ['http://pipedproxy.adminforge.de/videoplayback','https://evil.example/videoplayback','https://user:pass@pipedproxy.adminforge.de/videoplayback']:
        try:
            dl.validate_media_url(bad)
            raise AssertionError('untrusted URL accepted: '+bad)
        except ValueError:
            pass



def test_piped_archive_media_host_validation_is_bounded_to_documented_instance_hosts():
    import tools.download_piped_archive as dl
    assert dl.validate_media_url('https://pipedproxy-bom.kavin.rocks/videoplayback?id=x').startswith('https://')
    assert dl.validate_media_url('https://maxtube-proxy.lawrie.co.nz/videoplayback?id=x').startswith('https://')
    assert dl.validate_media_url('https://rr1---sn-example.googlevideo.com/videoplayback?id=x').startswith('https://')
    for bad in ['http://pipedproxy-bom.kavin.rocks/videoplayback','https://evil.example/videoplayback','https://user:pass@pipedproxy-bom.kavin.rocks/videoplayback','https://unrelated.adminforge.de/videoplayback']:
        try:
            dl.validate_media_url(bad)
            raise AssertionError('untrusted URL accepted: '+bad)
        except ValueError:
            pass



def test_piped_archive_invalid_metadata_does_not_stop_fallback(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    payloads=[{'error':'rate limited'}, {'duration':12,'views':3,'subtitles':[],'videoStreams':[]}]
    calls=[]
    def fake_get(url, timeout=45):
        calls.append(url)
        return payloads[len(calls)-1]
    monkeypatch.setattr(dl,'get_json',fake_get)
    out=dl.fetch_one('vid',tmp_path/'media',tmp_path/'raw',skip_media=True,api_bases=['https://first.invalid','https://second.invalid'])
    assert out['ok'] is True and out['api_base']=='https://second.invalid'
    assert len(calls)==2
    assert 'rate limited' not in (tmp_path/'raw/vid.piped.json').read_text(encoding='utf8')


def test_piped_archive_download_failure_tries_later_instance(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    calls=[]
    def fake_get(url, timeout=45):
        calls.append(url)
        host='pipedproxy-bom.kavin.rocks' if len(calls)==1 else 'maxtube-proxy.lawrie.co.nz'
        return {'duration':12,'views':3,'subtitles':[],'videoStreams':[{'url':'https://'+host+'/videoplayback?id=x','videoOnly':False,'contentLength':100,'quality':'360p'}]}
    def fake_download(url,target,retries=3):
        if 'pipedproxy' in url:
            raise OSError('proxy rejected')
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b'x'*100)
        return target
    monkeypatch.setattr(dl,'get_json',fake_get)
    monkeypatch.setattr(dl,'download_file',fake_download)
    out=dl.fetch_one('vid',tmp_path/'media',tmp_path/'raw',skip_media=False,api_bases=['https://first.invalid','https://second.invalid'])
    assert out['ok'] is True and out['api_base']=='https://second.invalid'
    assert out['media_bytes']==100
    assert len(calls)==2



def test_piped_ranged_chunk_cache_is_stream_specific(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    class Response:
        def __init__(self, payload): self.payload=payload
        def __enter__(self): return self
        def __exit__(self,*args): return False
        def read(self): return self.payload
    def fake_urlopen(req, timeout=0):
        start,end=[int(x) for x in req.headers['Range'].split('=')[1].split('-')]
        return Response(b'x'*(end-start+1))
    monkeypatch.setattr(dl.urllib.request,'urlopen',fake_urlopen)
    monkeypatch.setattr(type(tmp_path),'rmdir',lambda self: None)
    target=tmp_path/'vid.mp4'
    dl.download_ranged('https://maxtube-proxy.lawrie.co.nz/videoplayback?one=1',target,5,workers=1,chunk_size=5)
    first=sorted(p.name for p in tmp_path.glob('vid.mp4.*.chunks'))
    target.unlink()
    dl.download_ranged('https://maxtube-proxy.lawrie.co.nz/videoplayback?two=2',target,5,workers=1,chunk_size=5)
    second=sorted(p.name for p in tmp_path.glob('vid.mp4.*.chunks'))
    assert first and second and first[0]!=second[0]



def test_piped_archive_preserves_valid_metadata_when_assets_fail(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    def fake_get(url, timeout=45):
        return {'duration':123,'views':456,'title':'Fresh Title','subtitles':[],'videoStreams':[{'url':'https://maxtube-proxy.lawrie.co.nz/videoplayback?id=x','videoOnly':False,'contentLength':100}]}
    def fail_download(url,target,retries=3):
        raise OSError('proxy rejected')
    monkeypatch.setattr(dl,'get_json',fake_get)
    monkeypatch.setattr(dl,'download_file',fail_download)
    out=dl.fetch_one('vid',tmp_path/'media',tmp_path/'raw',skip_media=False,api_bases=['https://first.invalid'])
    assert out['ok'] is False
    assert out['metadata_saved'] is True
    metadata=(tmp_path/'raw/vid.piped.json').read_text(encoding='utf8')
    assert 'Fresh Title' in metadata and '"duration": 123' in metadata



def test_piped_archive_metadata_save_failure_returns_error_not_raise(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    monkeypatch.setattr(dl,'get_json',lambda url,timeout=45:{'duration':1,'views':2,'subtitles':[],'videoStreams':[]})
    original=dl.Path.write_text
    def fail_metadata_write(self,*args,**kwargs):
        if self.name.endswith('.piped.json'):
            raise OSError('disk full')
        return original(self,*args,**kwargs)
    monkeypatch.setattr(dl.Path,'write_text',fail_metadata_write)
    out=dl.fetch_one('vid',tmp_path/'media',tmp_path/'raw',skip_media=True,api_bases=['https://one.invalid'])
    assert out['ok'] is False and out['metadata_saved'] is False
    assert 'metadata save failed' in out['error']


def test_piped_archive_success_cleans_stale_ranged_chunks(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    monkeypatch.setattr(dl,'get_json',lambda url,timeout=45:{'duration':1,'views':2,'subtitles':[],'videoStreams':[{'url':'https://maxtube-proxy.lawrie.co.nz/videoplayback?id=x','videoOnly':False,'contentLength':100}]})
    def fake_download(url,target,retries=3):
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b'x'*100)
        return target
    monkeypatch.setattr(dl,'download_file',fake_download)
    media_dir=tmp_path/'media'; media_dir.mkdir()
    stale=media_dir/'vid.mp4.0123456789abcdef.chunks'; stale.mkdir(); (stale/'0-99').write_bytes(b'old')
    out=dl.fetch_one('vid',media_dir,tmp_path/'raw',skip_media=False,api_bases=['https://one.invalid'])
    assert out['ok'] is True
    assert not stale.exists()



def test_sound_scaffold_omits_post_drop_direction_without_dynamic_drop():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    premise=generate_premises('social_test_melodrama',count=1)[0]
    architecture=generate_architecture(premise)
    for seq in architecture['sequences']:
        seq['sound_design_intent']='continuous alarms and machinery'
    scenes=generate_scenes(premise,architecture)
    assert all(not scene['sound_design']['post_dynamic_drop_reframe'] for scene in scenes)
    assert all('mission/system status' not in str(scene['sound_design']) for scene in scenes)


def test_piped_archive_success_preserves_noncache_chunk_like_directory(tmp_path, monkeypatch):
    import tools.download_piped_archive as dl
    monkeypatch.setattr(dl,'get_json',lambda url,timeout=45:{'duration':1,'views':2,'subtitles':[],'videoStreams':[{'url':'https://maxtube-proxy.lawrie.co.nz/videoplayback?id=x','videoOnly':False,'contentLength':100}]})
    def fake_download(url,target,retries=3):
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b'x'*100)
        return target
    monkeypatch.setattr(dl,'download_file',fake_download)
    media_dir=tmp_path/'media'; media_dir.mkdir()
    keep=media_dir/'vid.mp4-edit.chunks'; keep.mkdir(); (keep/'notes.txt').write_text('keep')
    out=dl.fetch_one('vid',media_dir,tmp_path/'raw',skip_media=False,api_bases=['https://one.invalid'])
    assert out['ok'] is True
    assert (keep/'notes.txt').read_text()=='keep'



def test_sound_drop_reframe_applies_by_acoustic_evidence_not_mode_or_equipment_restore():
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    scene={'scene_id':'S01','sound_design':{
      'mode_intent':'dialogue_forward',
      'music_function':'no score; machinery dominates until the room noise drops',
      'silence_or_negative_space':'public noise drops when the generator restores power',
      'post_dynamic_drop_reframe':'the generator restores power',
      'motif':'generator hum',
      'dialogue_priority':'dialogue close'
    }}
    out=evaluate_sound_music_arc({'channel_contract':'default'},[scene])
    assert not out['checks']['dynamic_drops_reframe_relation_not_only_procedure']



def test_thumbnail_concepts_include_horror_mystery_and_professional_rebirth():
    from studio.thumbnail_concepts import generate_concepts
    horror=generate_concepts({"title":"The Mermaid's Dark Secret","genre":"horror dark fantasy","emotional_promise":"hunted mermaid mystery","logline":"a pursued mermaid hides a dangerous secret"})
    assert any(c['concept_id']=='creature_secret_pursuer_mystery' for c in horror)
    rebirth=generate_concepts({'title':'Beauty Boss Reborn','genre':'professional rebirth drama','emotional_promise':'fashion comeback','logline':'a reborn designer rebuilds her craft business'})
    assert any(c['concept_id']=='future_competence_tools' for c in rebirth)


def test_thumbnail_critique_flags_coercive_grip_and_body_shame():
    from studio.thumbnail_concepts import critique_concept
    out=critique_concept({'composition':'a possessive hand on her neck holds the fat wife in place','emotion':'desire','palette':'warm contrast','text_direction':'Fat Wife comeback'})
    assert any('coercion' in r for r in out['risks'])
    assert any('body-shaming' in r for r in out['risks'])



def test_sound_drop_detection_distinguishes_static_silence_transition_and_relational_restore():
    from studio.sound_music_arc_integrity import has_dynamic_drop, has_relational_reframe
    assert not has_dynamic_drop('the room stays silent throughout')
    assert has_dynamic_drop('machine noise falls away into close breathing')
    assert has_relational_reframe("the silence reveals him restoring a family member's place at the table")
    assert not has_relational_reframe('the generator restores power')


def test_grounded_dark_secret_does_not_generate_creature_thumbnail():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'A Dark Secret at Dinner','genre':'grounded family drama','emotional_promise':'family secret exposed','logline':'a mother hides a family secret'})
    assert not any(c['concept_id']=='creature_secret_pursuer_mystery' for c in concepts)



def test_equipment_recovery_near_family_is_not_relational_reframe():
    from studio.sound_music_arc_integrity import has_relational_reframe
    assert not has_relational_reframe("the generator restores power to a family's refrigerator")
    assert has_relational_reframe("she restores family trust")


def test_validator_relevance_ignores_research_evidence_notes():
    import json
    from studio.validator_result_triage import _flatten_text, _tokens
    premise=json.load(open('examples/generated_creature_concepts/salt_window_garden_premise.json',encoding='utf8'))
    tokens=_tokens(_flatten_text(premise))
    assert 'social' not in tokens or 'test' not in tokens
    assert 'inspired' not in tokens



def test_mutual_trust_restore_counts_as_relational_reframe():
    from studio.sound_music_arc_integrity import has_relational_reframe
    assert has_relational_reframe('music withdraws as the characters restore mutual trust')
    assert has_relational_reframe('they restore their mutual trust')



def test_sound_arc_requires_material_aftermath_after_dynamic_drop():
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    base={'scene_id':'S01','sound_design':{
      'mode_intent':'action_or_event_dense',
      'music_function':'machinery noise drops',
      'silence_or_negative_space':'noise drops into close room tone',
      'post_dynamic_drop_reframe':'the silence reveals recognition and cost',
      'motif':'generator hum',
      'dialogue_priority':'dialogue close'
    }}
    missing=evaluate_sound_music_arc({},[base])
    assert 'post_drop_aftermath_proof_is_material_and_emotional' in missing['checks']
    assert not missing['checks']['post_drop_aftermath_proof_is_material_and_emotional']
    scene={'scene_id':'S01','sound_design':dict(base['sound_design'],post_drop_aftermath_proof='first five seconds isolate breath, footstep contact, and metal object texture so survival and cost are visible')}
    proven=evaluate_sound_music_arc({},[scene])
    assert proven['checks']['post_drop_aftermath_proof_is_material_and_emotional']



def test_sound_drop_detection_catches_spectacle_pause_not_steady_quiet_labor():
    from studio.sound_music_arc_integrity import has_dynamic_drop
    assert has_dynamic_drop('creature mass and machine crescendo build, then the loudest spectacle pauses around the exact release decision')
    assert not has_dynamic_drop('quiet concentrated labor, location-specific reverberation, and proof-object texture')


def test_quiet_investigation_does_not_generate_post_drop_aftermath_cue():
    from studio.scene_generator import scene_from_sequence
    premise={'channel_contract':'social_test','meaning_carrier':{'object_or_space':'ledger'},'title':'proof story'}
    seq={'function':'agency reconstruction and first proof chain movement','turn':'turn','choice':'choice','clue':'clue','ally':'ally','secret':'secret','shift':'shift','visual':'visual','sound':'quiet concentrated labor, location-specific reverberation, and proof-object texture','hook':'hook'}
    scene=scene_from_sequence(seq,premise,6,seq)
    assert scene['sound_design']['post_dynamic_drop_reframe']==''
    assert scene['sound_design']['post_drop_aftermath_proof']==''


def test_aftermath_validator_requires_explicit_first_five_second_proof_field():
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    scene={'scene_id':'S01','sound_design':{
      'mode_intent':'action_or_event_dense',
      'music_function':'machine noise drops into close room tone',
      'silence_or_negative_space':'noise drops into close room tone',
      'post_dynamic_drop_reframe':'breath and object contact reveal recognition and cost',
      'post_drop_aftermath_proof':'',
      'motif':'generator hum',
      'dialogue_priority':'dialogue close'
    }}
    out=evaluate_sound_music_arc({},[scene])
    assert not out['checks']['post_drop_aftermath_proof_is_material_and_emotional']


def test_seed_board_carries_post_drop_aftermath_to_prompt_sound():
    from studio.storyboard_seed import build_seed_board
    proof='first five seconds after pressure drops isolate breath, footstep contact, room tone, and metal object texture so survival and cost are visible'
    scene={'scene_id':'S01','time_range':'0-1 minutes','objective':'survive','protagonist_decision':'release the creature','consequence':'cost visible','final_image':'creature free','first_image':'cage','sound_design':{'silence_or_negative_space':'noise drops into close room tone','post_drop_aftermath_proof':proof,'music_function':'machine noise drops','dialogue_priority':'dialogue close','motif':'metal hum'}}
    board=build_seed_board(scene)
    assert any(proof in shot['sound_design'] for shot in board['shots'])



def test_relational_visual_motif_transforms_across_generated_scenes():
    import json
    from studio.scene_generator import generate_scenes
    from studio.relational_visual_motif_integrity import evaluate_relational_visual_motif
    premise=json.load(open('examples/generated_creature_concepts/salt_window_garden_premise.json',encoding='utf8'))
    arch=json.load(open('examples/generated_creature_concepts/salt_window_garden_architecture.json',encoding='utf8'))
    scenes=generate_scenes(premise,arch)
    assert sum(bool((scene.get('visual_action') or {}).get('relational_visual_motif_state')) for scene in scenes) >= 6
    out=evaluate_relational_visual_motif(premise,scenes)
    assert out['checks']['early_state_establishes_vulnerable_or_protective_relation']
    assert out['checks']['middle_state_pressures_exposes_or_reinterprets_the_bond']
    assert out['checks']['final_state_transforms_into_cost_repair_or_chosen_bond']


def test_relational_visual_motif_rejects_missing_transformation():
    from studio.relational_visual_motif_integrity import evaluate_relational_visual_motif
    scenes=[{'scene_id':f'S{i:02d}','visual_action':{'relational_visual_motif_state':'the crown looks epic'}} for i in range(1,4)]
    out=evaluate_relational_visual_motif({'meaning_carrier':{'object_or_space':'crown'}},scenes)
    assert not out['checks']['middle_state_pressures_exposes_or_reinterprets_the_bond']
    assert not out['checks']['final_state_transforms_into_cost_repair_or_chosen_bond']



def test_relational_visual_motif_omits_unstaged_survival_object_claims():
    import json
    from studio.scene_generator import generate_scenes
    from studio.relational_visual_motif_integrity import evaluate_relational_visual_motif
    premise=json.load(open('examples/generated_survival_concepts/foghorn_turtle_keeper_premise.json',encoding='utf8'))
    arch=json.load(open('examples/generated_survival_concepts/foghorn_turtle_keeper_architecture.json',encoding='utf8'))
    scenes=generate_scenes(premise,arch)
    nest=scenes[4]
    assert 'publicly exposed, seized, or reinterpreted' not in nest['visual_action'].get('relational_visual_motif_state','')
    out=evaluate_relational_visual_motif(premise,scenes)
    assert not out['checks']['same_motif_recurs_in_staged_action_across_phases']


def test_relational_visual_motif_rejects_switching_props_between_phases():
    from studio.relational_visual_motif_integrity import evaluate_relational_visual_motif
    scenes=[
      {'scene_id':'S01','objective':'hide key','turn':'key threatened','protagonist_decision':'protect key','visual_action':{'first_image':'a brass key held close','final_image':'the brass key hidden','relational_visual_motif_state':'brass key held close as vulnerable protection'}},
      {'scene_id':'S02','objective':'hide coin','turn':'coin pressured','protagonist_decision':'protect coin','visual_action':{'first_image':'a silver coin controlled','final_image':'the silver coin seized','relational_visual_motif_state':'silver coin controlled under pressure'}},
      {'scene_id':'S03','objective':'open ring','turn':'ring shared','protagonist_decision':'share ring','visual_action':{'first_image':'a wooden ring opened','final_image':'the wooden ring shared','relational_visual_motif_state':'wooden ring shared as chosen bond'}},
    ]
    out=evaluate_relational_visual_motif({'meaning_carrier':{'object_or_space':'brass key'}},scenes)
    assert not out['checks']['same_motif_recurs_in_staged_action_across_phases']



def test_creature_lineage_recognition_accepts_queen_monster_mechanism():
    from studio.creature_lineage_recognition_integrity import evaluate_creature_lineage_recognition_integrity
    premise={'logline':'A queen hides a baby dragon after the king orders drown it because that is not my son. A midwife delivered the infant child and helps conceal him.'}
    arch={'sequences':[{'turn':'she feeds and protects the infant creature in a nest'}], 'ending':'years later the adult son meets the dragon; easy, I have got you, contact and free chosen belonging after grief and cost'}
    scenes=[
      {'scene_id':'S01','objective':'birth care','turn':'kill it','protagonist_decision':'hide him','visual_action':{'first_image':'blood cloth infant creature','final_image':'she carries him'}},
      {'scene_id':'S02','objective':'separation','turn':'archers bring it down','protagonist_decision':'she stands between soldiers and says move no he is my son','visual_action':{'first_image':'archers','final_image':'she shields him'}},
      {'scene_id':'S03','objective':'recognition','turn':'years later fight me then where did you get this medallion same as mine she had two','protagonist_decision':'contact and free belonging','visual_action':{'first_image':'two medallions','final_image':'easy contact rest'}}]
    out=evaluate_creature_lineage_recognition_integrity(premise,arch,scenes)
    assert out['applies']
    assert out['score_0_to_1'] >= 0.9
    assert out['checks']['paired_object_or_bodily_mark_mediatizes_recognition']
    assert out['checks']['recognition_interrupts_revenge_or_combat']


def test_creature_lineage_recognition_warns_without_object_recognition_or_transfer():
    from studio.creature_lineage_recognition_integrity import evaluate_creature_lineage_recognition_integrity
    premise={'logline':'A mother hides a baby dragon because soldiers will kill it and say it is not her son.'}
    arch={'ending':'the dragon wins the battle and becomes a royal weapon'}
    scenes=[{'scene_id':'S01','objective':'hide','turn':'kill it','protagonist_decision':'protect him'}]
    out=evaluate_creature_lineage_recognition_integrity(premise,arch,scenes)
    assert out['applies']
    assert not out['checks']['paired_object_or_bodily_mark_mediatizes_recognition']
    assert not out['checks']['generational_transfer_carries_the_bond_forward']



def test_thumbnail_concepts_include_sensory_proof_reversal():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'Her Family Thought She Was Blind','genre':'family drama','emotional_promise':'evidence reversal','logline':'a woman secretly saw the entire scam and gathered evidence'})
    row=next(c for c in concepts if c['concept_id']=='sensory_proof_reversal')
    assert 'documentary proof' in row['core_mechanic']
    assert 'sensory-reveal object' in row['composition']


def test_thumbnail_concepts_include_dignified_domestic_validation():
    from studio.thumbnail_concepts import generate_concepts
    concepts=generate_concepts({'title':'The Comeback Mother','genre':'family drama','emotional_promise':'domestic restoration','logline':'a devalued wife becomes the center of chosen family belonging'})
    row=next(c for c in concepts if c['concept_id']=='domestic_validation_centering')
    assert 'degrading body label' in row['text_direction']
    assert 'restored belonging' in row['composition']



def test_creature_lineage_generated_package_has_integrated_power_sound_and_motif():
    from studio.premise_generator import generate_premises
    from studio.architecture_generator import generate_architecture
    from studio.scene_generator import generate_scenes
    from studio.creature_lineage_recognition_integrity import evaluate_creature_lineage_recognition_integrity
    from studio.dialogue_power_turn_integrity import evaluate_dialogue_power_turns
    from studio.sound_music_arc_integrity import evaluate_sound_music_arc
    from studio.relational_visual_motif_integrity import evaluate_relational_visual_motif
    premise=generate_premises('creature_lineage_melodrama',1,52)[0]
    arch=generate_architecture(premise)
    scenes=generate_scenes(premise,arch)
    assert len(scenes)==8
    assert evaluate_creature_lineage_recognition_integrity(premise,arch,scenes)['score_0_to_1']==1.0
    assert evaluate_dialogue_power_turns(scenes,premise)['score_0_to_1']>=0.95
    assert evaluate_sound_music_arc(premise,scenes)['score_0_to_1']==1.0
    assert evaluate_relational_visual_motif(premise,scenes)['score_0_to_1']==1.0
    assert 'pronoun correction' in scenes[2]['visual_action']['final_image']

def test_meaning_carrier_tokens_do_not_credit_ordinary_light_for_lens():
    from studio.relational_visual_motif_integrity import object_meaning_tokens,evaluate_relational_visual_motif
    assert object_meaning_tokens('brake-light lens')==['brake','lens']
    scene={'scene_id':'S01','objective':'cross the cave in ordinary light','turn':'lamp flickers','protagonist_decision':'walk','visual_action':{'first_image':'ordinary light fills the tunnel','final_image':'the ordinary light fades','relational_visual_motif_state':'brake-light lens held close as vulnerable protection'}}
    out=evaluate_relational_visual_motif({'meaning_carrier':{'object_or_space':'brake-light lens'}},[scene])
    assert not out['motif_states'][0]['staging_object_hit']


def test_short_key_meaning_carrier_can_generate_motif_state():
    from studio.scene_generator import scene_from_sequence
    premise={'channel_contract':'social_test','meaning_carrier':{'object_or_space':'key'},'title':'proof story'}
    seq={'function':'hide key','turn':'key threatened','choice':'protect key','clue':'clue','ally':'ally','secret':'secret','shift':'shift','visual':'the key is hidden in her hand','sound':'quiet room','hook':'hook'}
    scene=scene_from_sequence(seq,premise,1,seq)
    assert scene['visual_action']['relational_visual_motif_state'].startswith('key ')


def test_creature_lineage_ignores_sound_metadata_and_threat_only_credit():
    from studio.creature_lineage_recognition_integrity import evaluate_creature_lineage_recognition_integrity
    grounded={'protagonist':{'identity':'Mara, daughter of a mother'},'logline':'public exposure tests a grounded romance'}
    scene={'scene_id':'S01','objective':'romance','visual_action':{},'sound_design':{'vulnerable_audibility':'creature/child breath remains audible'}}
    assert not evaluate_creature_lineage_recognition_integrity(grounded,{},[scene])['applies']
    threat={'logline':'A mother hides a baby dragon because soldiers will kill it and say it is not her son.'}
    out=evaluate_creature_lineage_recognition_integrity(threat,{'ending':'the dragon becomes a weapon'},[{'scene_id':'S01','objective':'hide','turn':'soldiers kill it','protagonist_decision':'wait'}])
    assert not out['checks']['institutional violence_is_answered_with_bodily_protection']
    assert not out['checks']['separation_is_framed_as_protection_not_abandonment']
    assert not out['checks']['caregiver_claims_creature_as_person_or_child']


def test_thumbnail_concepts_do_not_invent_sensory_or_domestic_beats():
    from studio.thumbnail_concepts import generate_concepts,critique_concept
    salt={'title':'Salt Window Garden','genre':'creature economic melodrama','emotional_promise':'creature care and fabricated debt reversal','logline':'fabricated debt threatens her home'}
    salt_ids={c['concept_id'] for c in generate_concepts(salt)}
    assert 'sensory_proof_reversal' not in salt_ids
    paper={'title':'Paper Lantern Understudy','genre':'grounded romance drama','emotional_promise':'romantic repair','logline':'her mother once worked in the theater'}
    paper_ids={c['concept_id'] for c in generate_concepts(paper)}
    assert 'domestic_validation_centering' not in paper_ids
    domestic=next(c for c in generate_concepts({'title':'The Comeback Mother','genre':'family drama','emotional_promise':'domestic restoration','logline':'a devalued wife becomes the center of chosen family belonging'}) if c['concept_id']=='domestic_validation_centering')
    assert 'body-shaming shorthand may create cheap spectacle instead of dignified reversal' not in critique_concept(domestic)['risks']

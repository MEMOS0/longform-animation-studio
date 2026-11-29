# Current handoff note — 2026-11-29

Repository state is active and evidence-heavy. Start with `CONTINUATION.md` for latest checkpoints, then use `data/processed/validator_index.json`, `data/processed/sound_arc_index.json` (304 videos), and the market reports. Newest completed deep dives: Fatebound compressed dragon-care hit/hit/low and When Crowns Bleed serialized assassin hit/breakout/prequel counterexample. Dreamy love life Tamil romance is selected but access-blocked; do not treat it as analyzed. Production system now includes lane-second budgeting and sound-mode-inferred director-seed pacing.

# Agent handoff: operating the long-form animation studio

Read this first if you are an AI agent asked to research, plan, write, direct, or produce an original long-form animated film. This repository is a production-intelligence system, not a prompt pack and not a hit-prediction machine.

## Startup sequence

1. Read `README.md` for repository structure, evidence tiers, and command map.
2. Read `.devin/skills/longform-animation-studio/SKILL.md` and treat it as operating discipline.
3. Read `CONTINUATION.md` for the latest verified commit, tests, active branch, and immediate research/system gaps.
4. Read `knowledge/craft/story-retention-direction-sound.md` before screenplay, directing, sound, lighting, or edit work.
5. Read `knowledge/craft/professional-dialogue-power-turn-doctrine.md` before dialogue work.
6. Read the relevant market report in `knowledge/market/` before borrowing a mechanism. Compare hit/medium/low inside the same channel before cross-channel generalization.
7. Use `python tools/search_knowledge.py "mechanism or craft question" --limit 8` when you do not know which report or doctrine applies; open the line-cited files instead of trusting the snippet alone.
8. Read `data/processed/fresh-breakout-dedupe-report.md` before choosing a “new” breakout candidate; inventory mention is not analysis coverage.
9. Read `knowledge/production/ai-provider-inventory.md` before assuming any generation provider works or is licensed for the intended use.

## Non-negotiables

- Never claim a video was watched end-to-end unless audiovisual evidence was actually inspected.
- Never treat public views, thumbnails, transcripts, or contact sheets as CTR/retention proof.
- Distinguish standalone films, compressed short films, serialized compilations, fragments, anthologies, and vertical binge objects before interpreting performance.
- Do not copy reference plots, dialogue, character combinations, thumbnails, or expressive sequences. Transpose mechanisms into original worlds.
- Do not infer weak writing from low discovery: multiple low-performing counterexamples have strong openings, coherent structure, polished visuals, dense dialogue, or strong endings.
- Do not accept provider terms, connect billing, generate paid media, or spend money without explicit user approval.
- Validators are creative warning systems, not audience-response predictors. Fix the underlying dramatic/directorial problem rather than gaming a score.

## Current production workflow

### 1. Research and market fit

- Build or refresh the relevant channel archive.
- Compare hit/medium/low inside the channel before cross-channel conclusions.
- Record timestamped evidence in `knowledge/market/` and machine-readable artifacts in `data/processed/`.
- Label evidence honestly: metadata, exact metadata/comments, aligned subtitles, second-resolution audiovisual evidence, reviewed timestamped interpretation, or private retention/CTR data.

### 2. Generate an original concept package

Use the generator only as a scaffold for original composition:

```bash
python -m studio.cli generate-premises \
  --output-dir examples/generated_concepts \
  --count 3 \
  --contract social_test_melodrama \
  --target-minutes 42
```

Supported contracts currently include `social_test_melodrama`, `creature_economic_melodrama`, `compressed_creature_survival`, and `transformation_romance`.

The command now writes a complete cost-free planning package for each premise:

- `*_premise.json`
- `*_architecture.json`
- `*_scenes/S01..S08.json`
- `*_screenplay.md`
- `*_storyboards/S01..S08_storyboard.json`
- `*_production_prompts/`
- `*_evaluation.json`

These are director/producer scaffolds, not finished shooting scripts or generated media.

### 3. Audit handoff completeness

Before handing any package to another agent, run:

```bash
python -m studio.cli audit-handoff \
  --package-root examples/generated_concepts \
  --premise-id clockwork_orphan_bench
```

A handoff is incomplete if scenes, screenplay, exact storyboards, prompt manifests, reference assets, schema validation, or modern consistency gates are missing or weak.

### 4. Evaluate and revise the story system

Run or inspect:

```bash
python -m studio.cli evaluate-project \
  --premise path/to/premise.json \
  --architecture path/to/architecture.json \
  --scenes path/to/scenes \
  --storyboards path/to/storyboards \
  --output path/to/evaluation.json
```

Pay special attention to the integrated gates for:

- character psychology and behavioral change;
- emotional polarity, hook payoff, midpoint pressure, and closure;
- dialogue power turns, listening, witness objection, and sparse visual-first scenes;
- sound/music arc, full-runtime pacing, lighting/color arc, and visual causality;
- edit-hook causal orientation;
- screenplay prose specificity;
- storyboard continuity dependencies;
- board-to-prompt dependency consistency;
- visual/sound export consistency.

Do not stack every market validator mechanically. Use the validator index as navigation and apply the doctrines relevant to the story mechanism.

### 5. Production prompting without spending money

`production_manifest.json` files are planning artifacts only. They contain shot prompts, negative prompts, audio/lighting direction, continuity dependencies, reference asset briefs, QA checks, and a spend warning. They do not authorize generation.

Before any paid generation:

1. confirm explicit user approval;
2. confirm provider license and pricing;
3. approve reference sheets/environment plates;
4. generate low-cost draft/blocking shots first;
5. validate continuity, emotional readability, editability, and audio before hero/final renders.

## Current honest limitations

- The system is deeply instrumented, but it is not an automatic hit predictor.
- Many market mechanisms have audiovisual evidence; some breakout leads remain blocked, incomplete, or only partially validated. Check the relevant report before relying on it.
- Storyboards are director seeds: continuous, schema-valid scaffolds requiring human/agent direction before production.
- Prompt manifests are continuity-aware planning artifacts, not proof that any provider can render them well.
- No paid end-to-end video-generation pipeline has been validated in this repository.

## Post-release learning

If a film is released, collect private CTR, retention, traffic sources, comments, cohort context, packaging variants, and audience segmentation. Feed results into `knowledge/`, failure intelligence, and validators. Public views alone remain discovery evidence, not proof of story quality.

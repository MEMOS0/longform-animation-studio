# Sound-mode format archetypes

Evidence class: Tier 3 machine audiovisual craft evidence across the checked-in `data/processed/sound_arc_index.json` (245 videos at generation). Mode percentages are **relative within each video**, not genre prevalence, emotional truth, CTR evidence, retention evidence, or causal audience-response data. Coverage is uneven: some videos lack reliable dialogue evidence. Treat these archetypes as production planning heuristics that must be tested against scene intent.

## Observed cross-format patterns

| Format / channel evidence | Representative mode pattern | Working interpretation | Production use |
|---|---|---|---|
| Contemporary caregiving/class melodrama — Hushfall | Hit `4m3u8UMUgDg`: 66.8% dialogue-forward, 29.6% mixed, 3.6% sparse, 0% action. Channel aggregate about 65.4% dialogue-forward | Social revelation, consent, labor dignity, and status confrontation are carried almost entirely by speech | Let dialogue dominate. Use sound intensity for public exposure and relational consequence, not decorative action. Preserve quiet dense scenes for consent/recognition |
| Fatal-choice / institutional chamber drama — Drama Spotlight | Hit `itNnFyAXKPs`: 57.7% dialogue-forward; comparator `NytJWQA-cb0`: 65.1% | Testimony, confession, coercion, and moral choice are dialogue systems | Keep evidentiary turns controlled enough for exact wording; loudness should mark irreversible public consequence rather than constant tension |
| Folk ecological legend — Gilded Myth hits | `JGJqirpmMyI`: 40.2% mixed, 27.8% dialogue-forward, 19.5% action; `kKyxvpnKnHw`: 46.8% mixed, 30.5% dialogue-forward, 15.2% action | Hits are not action-forward; communal boundary/proof/extraction procedure occupies most sonic time | Alternate environmental spectacle with testimony and causal explanation. Quiet dense dialogue should carry land rules, proof, reciprocity, and ecological consequence |
| Guardian-bond cinematic fantasy — Artilleon | Storm hit `r0HRn1bJ2hA`: 34.3% dialogue-forward, 28.2% mixed, 26.7% action, 10.9% sparse. Orphanage hit `QaHCJFg8HLs`: 44.3% action, 25.6% dialogue-forward | Strong hits can be action-heavy, but the protection oath and stakes remain dialogue-carried | Use loud action for threat/rescue scale; reserve quiet or dialogue-forward windows for oath, home stakes, restraint, kinship, sacrifice, and aftermath |
| Mecha/creature action — HUACE | Main films about 41–49% action/event-dense, with only 13–26% dialogue-forward | Kinetic spectacle is the dominant contract | Do not copy this envelope into melodrama. In action formats, insert dialogue islands before/after combat so mechanical scale has human/procedural stakes |
| Constructive sci-fi serial — NEXORA | Original 112m film: 41.9% action, 20.4% dialogue-forward. Mechanic 2 episodes: 21.9–26.3% action, 37.9–46.2% dialogue-forward | Franchise continuation shifts from survival/event density toward mystery, consent, migration, and integration | Evolve the sound envelope when the dramatic question changes. Preserve action peaks for genuine anomalies, but let later episodes sound more social/procedural |

## Anti-overfit evidence

Hushfall's low-discovery short comparator `JuqUukcOJBY` is **more** dialogue-forward (82.1%) than the hit. Artilleon's low shaman comparator `1olqdVhhRWk` still has substantial action (33.4%) plus strong quiet autonomy dialogue. Therefore a sound envelope alone cannot explain discovery. Low views do not mean weak sonic craft, and high-action percentage does not mean poor writing.

## Production checklist

Before writing or directing a scene plan, choose the sonic contract explicitly:

1. **What is the dominant evidence system?** dialogue/testimony, labor/care, creature action, ecological procedure, procedural investigation, or serial migration.
2. **Which scenes are allowed to be loud?** threat, rescue, public exposure, extraction consequence, irreversible confrontation.
3. **Which scenes must become quieter?** consent, recognition, confession, boundary testimony, moral choice, care knowledge, aftermath.
4. **Where is reconsolidation?** after the loudest irreversible event, allocate sonic room for consequence rather than immediately escalating again.
5. **What evidence is missing?** if subtitles or machine transcripts are absent, suppress dialogue-dependent conclusions rather than inventing a sound profile.

Do not use these percentages as targets. Use them as reference envelopes: the correct distribution follows the story's evidence system and emotional cost.

## Production planning integration (2026-11-29)

`studio/sound_envelope_planning.py` now converts these reference envelopes into advisory project checks. It does not use observed percentages as targets. Instead it asks:

- whether the project explicitly chooses which scenes may be loud;
- whether consent, recognition, proof, confession, care knowledge, and aftermath receive controlled quiet;
- whether action/event density is followed by reconsolidation or testimony;
- whether the final scene leaves sonic room for relational/institutional consequence;
- whether the mode distribution fits the contract's evidence system.

Creature-economic generated scenes now carry explicit `sound_design.mode_intent` values rather than leaving the machine to infer everything from dialogue count. The current 8-scene envelope is mixed → dialogue-forward → mixed → dialogue-forward → dialogue-forward → mixed → sparse reconsolidation → mixed. This is a planning scaffold, not a universal formula: visual-first survival may legitimately be more action/event-dense, while contemporary caregiving melodrama may be overwhelmingly dialogue-forward.

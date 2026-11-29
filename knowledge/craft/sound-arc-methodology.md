# Descriptive sound-arc methodology and benchmark

Evidence tier: 3. This note defines how the repository summarizes machine audio evidence. It does not claim audience emotion, retention, or CTR causality.

Implementation: `studio/sound_arc.py`; integrated output key: `sound_arc` in future `media_summary.json` files. Benchmark artifact: `data/processed/sound_arc_benchmark.json`.

## Inputs

The analyzer reads existing 10-second timeline rows containing:

- `audio_rms_mean` — relative loudness/energy;
- `audio_onsets_per_second` — attack/event density;
- `audio_silence_ratio` — proportion of low-energy frames;
- `audio_spectral_centroid_mean` — brightness of the sound spectrum;
- `dialogue_word_count` and `dialogue_text` — subtitle/dialogue density.

## Relative mode classification

Each window is compared with the same video's median values. Classes are descriptive, not psychological labels:

- `action_or_event_dense`: low dialogue plus relatively high loudness or onset density;
- `dialogue_forward`: dense dialogue without unusually high loudness;
- `sparse_reconsolidation`: sparse dialogue and relatively high silence;
- `mixed`: none of the above dominates.

The classifier also emits consecutive segments, onset peaks, loudness peaks, and quiet dense-dialogue windows. These are inspection leads: an analyst must still inspect the underlying subtitle/contact-sheet evidence before interpreting them.

## Benchmark observations

### Mermaid packaging pair

Danush `lrl8KyAFDhk` and Bill `urn7J81yp_Q` share the underlying serial but diverge terminally.

- Danush 108–116m: mean rms .020, onset 3.31/s, silence .418, dialogue 3.4 words/window. In the final 4 minutes the dialogue almost disappears; residual sparse game audio includes “Oh, first blood” and “Restore EP for everybody.”
- Bill 108–116m: mean rms .0951, onset 4.97/s, silence .195, dialogue 10.8 words/window. After story closure the separate end card becomes loud music, with rms around .24–.28 in the final minute.

This supports the packaging distinction already documented visually: Danush truncates into unrelated low-density gameplay, while Bill completes the story and then uses a loud musical subscribe/end-card segment. Neither terminal pattern is inherently good; they are different kinds of non-story material.

### Lennard cinematic fantasy pair

`P6y6bITmn08` distributes time across action/event-dense, mixed, dialogue-forward, and sparse reconsolidation modes. Its creature attack has high onset density with little dialogue, while Bracken Ford/Aldamir testimony is quieter and dialogue-dense.

`6D4_ZMnPx7I` is mostly dialogue-forward/mixed but sustains loudness into the ending. Its loudest peak is the capture sequence around 4.5m, supporting the proof-of-concept interpretation: escalation does not resolve into a quieter reconsolidation phase.

### SeoulFate procedural romance triad

All three SeoulFate films are dominated by mixed/dialogue-forward sound rather than action/event-dense sound. Their loudness/onset peaks align with procedural evidence landing: reused hinge photographs, false allegations, access logs, receipts, and boardroom reversals. The low upload `mLKolnzGaU0` has especially strong receipt/acceptance peaks, reinforcing that low discovery is not weak-writing evidence.

## Usage rules

1. Never interpret a loudness or onset peak as a retention cause.
2. Always pair sound-arc peaks with subtitle/contact-sheet inspection.
3. Compare within the same video first, then within channel/format, then cross-channel.
4. Treat terminal music, gameplay, ads, and subscribe cards as packaging material, not narrative sound design.
5. Use sound arcs to ask better questions: where does information land, where does action replace dialogue, and where does the film make room for consequence?

## Corpus-wide index

`tools/build_sound_arc_index.py` builds `data/processed/sound_arc_index.json` from committed media timelines. Current generation covers 304 videos with zero processing errors. Across those per-video relative classifications, the machine index contains approximately 13.3 hours of action/event-dense windows, 95.6 hours dialogue-forward, 100.2 hours mixed, and 35.8 hours sparse-reconsolidation.

Do not treat those aggregate hours as genre prevalence or audience-response evidence: each video is normalized against itself, and the corpus is intentionally biased toward breakouts/failure counterexamples. Use the index as a navigation layer to find windows worth inspecting, not as a ranking of films.

## Machine-transcript backfill

Some fantasy/animation uploads expose no usable platform subtitles through Piped even though dialogue is present. In those cases, dialogue-dependent sound modes must initially be suppressed. A stronger workflow is:

1. machine-transcribe the downloaded audio with `tools/transcribe_machine.py`;
2. persist the timestamped JSONL and model metadata beside other derived evidence;
3. backfill the transcript into the existing 10-second timeline with `tools/backfill_transcript_timeline.py`;
4. regenerate `sound_arc` and label the evidence as machine-assisted, not independently verified verbatim.

Do not silently mix platform-subtitle and machine-transcript evidence. Platform captions, uploaded TTML, ASR captions, and local machine transcription have different error profiles. When machine transcription quality is uncertain, use it to locate windows for human/model inspection rather than as exact quotation evidence.

## Machine-transcript quality gate

Machine transcription can hallucinate dense short exclamations over near-wordless action, wind, music, creature vocals, or combat noise. Never merge machine transcripts into dialogue timelines solely because a file exists. The pipeline now removes pure non-speech/interjection rows from dialogue consideration, computes repetition/diversity/substance metrics, and suppresses low-confidence transcripts from `dialogue_text`, narrative markers, and dialogue-dependent sound modes.

This means an empty dialogue-dependent sound mode can be the correct result for a genuinely near-wordless film. Preserve the transcript as an inspection artifact, but do not treat hallucinated “oh/no/ha/run” loops as screenplay evidence. When a transcript is suppressed, use contact sheets, visual objects, action rhythm, and any reliable manual review instead.


## QueenDrama-us vertical microdrama envelopes

QueenDrama hit/fresh/low vertical binge uploads are all dialogue-dense rather than quiet cinematic films: hit `buWgk4uZvvs` is 52.5% dialogue-forward/37.2% mixed/10.2% sparse; fresh `VNM1hFkfCgg` is 42.3% dialogue-forward/44.5% mixed; low `rAOQMLIZqeA` is 55.1% dialogue-forward with the highest motion/action share. These are within-format reference envelopes only. The low upload is not sparse or underwritten; discovery differences cannot be reduced to dialogue density or craft weakness.


## Star Anime vehicle-survival envelopes

The road-survival hit `_K4ULtrzNus` is 47.8% dialogue-forward, 36.0% mixed, 15.2% sparse, with occasional action/event-dense windows; Season 2 `PurOUAP0EXo` shifts to 55.4% dialogue-forward, 36.7% mixed, 7.2% sparse and higher visual motion; low comparator `_A5R61n3R-I` is 52.2% dialogue-forward, 27.2% mixed, 18.4% sparse. These are within-format descriptive envelopes only. The low film is not sparse or weakly written; it spends more time in conversational commerce/service spaces, while the hit distributes more energy through mixed vehicle-action and synthesis sequences.

## Legendary Story House systemic-venture envelopes

The hit `Fu-5XeIlHyM` uses 33.1% dialogue-forward, 46.0% mixed, 19.9% sparse/reconsolidation, and 1.0% action/event-dense sound windows. The medium `ZQW8y-m81uA` is denser at 41.0% dialogue-forward and 41.6% mixed; the low `uNHfmpFmEd4` sits between them at 34.7% dialogue-forward and 47.5% mixed. This falsifies dialogue density as a simple success predictor inside the systemic-venture lane. The useful pattern is alternation: public confrontation/reward proof, then sparse reaction or visual closure. The low film's final minute drops to about 20 words/minute because the motorcycle/self-acceptance resolution becomes visual rather than expository; that is a useful long-form ending model.

## Grand Drama Hub artifact-economy envelopes

Machine sound segmentation, not audience response: hit `5ZXVo_BsGVM` had 2,840s sparse reconsolidation, 4,220s mixed, 2,979s dialogue-forward, and only 20s action/event-dense; medium had 805/2,450/3,270/450s; low had 1,072/3,290/2,780/210s. This falsifies simple density rules again. The artifact-economy hit alternates procedural bargaining/instruction with quiet spatial and social consequence; action density alone does not explain discovery.

## Dark Age Datacore deep-time fantasy envelopes

Machine sound segmentation, not audience response: hit `SXzu-VMzSIc` was dialogue-forward for 1,460s with 760s action/event-dense; target `YtY8xJvu3-k` was action/event-dense for 1,060s with only 738s dialogue-forward; low `DJTCxmEPxzs` sat between at 520/628s. The target's useful rhythm is not constant dialogue but alternation between siege procedure, extraction logistics, sparse awe, and relational scale tableaux.

## Drama Darling criminal-care machine sound envelopes

Machine sound envelopes only, not causal retention data. Target `PNhEiu1CtQM`: mixed 1,760s, dialogue-forward 1,450s, sparse reconsolidation 999s. Hit `HpbAlTCYp7w`: mixed 2,000s, dialogue-forward 1,680s, sparse 993s, action/event-dense 70s. Low `VAeFSCzvA2o`: mixed 1,960s, dialogue-forward 1,230s, sparse 1,202s, action/event-dense 90s. Hit and target allocate more dialogue-forward time than low; low has the most sparse reconsolidation despite coherent spectacle. Treat this as a packaging/rhythm hypothesis requiring within-channel repetition, not proof.

## Emotional Story Theater hidden-kin machine sound envelopes

Machine sound envelopes only, not causal retention data. Target `pGDIoxXE9EM`: dialogue-forward 2,770s, mixed 2,005s, sparse reconsolidation 560s, action/event-dense 150s. Hit `MqW7_BOUahk`: dialogue-forward 1,410s, mixed 2,130s, sparse 1,117s, action/event-dense 40s. Low `L7GW5P2heVw`: dialogue-forward 710s, mixed 2,170s, sparse 1,300s, action/event-dense 150s. Target is unusually dialogue-forward and rarely sparse; hit is more mixed/fast-cut; low has much less dialogue-forward time despite polished action. Treat as rhythm/package evidence only.


## Sound/music arc integration (2026-11-29)

Sound design is now evaluated as a cross-scene directed arc rather than a per-scene decoration layer. A professional plan should explicitly choose scene sound modes, vary pressure/testimony/action/reconsolidation, make music evolve with power/proof/recognition, assign distinct negative-space jobs, protect dialogue intelligibility in dialogue-forward scenes, use decisive silence or breath/click/pause in action causality, follow the loud peak with quieter consequence space, and transform a recurring sonic motif into the ending's changed relational/material meaning. This is a creative warning system, not a mix-quality or retention predictor. Machine gate: `sound_music_arc` / `studio/sound_music_arc_integrity.py`; generated scene scaffolds now carry explicit sonic subject, vulnerable audibility, and post-dynamic-drop relational reframe fields.

## Fatebound compressed dragon-cinema sound envelopes (2026-11-29)

Evidence tier: sampled audio review plus machine sound summaries, not continuous second-by-second sound annotation or audience response data. The mega hit `s1TMcBAQzJg` moves from wind/snow footsteps, distressed breathing, whimpering, and mournful orchestral foreboding into bittersweet departure music; the breakout hit `2yJJpxgOat0` uses combat noise, metal strikes, creature breathing/whimper, then the quiet intimate line “I've got you,” later returning to percussion-heavy battle and triumphant/reflective strings; the low `1Vt8l9-WJl8` opens with chaotic bridge-collapse commands and creature roars but closes with quiet autonomy dialogue. The useful lesson is transformation, not loudness: creature vocals and music should move from fear/misjudgment toward protection, recognition, release, or coexistence. Do not infer that more action sound causes discovery; the low film is sonic/visually polished despite low views.

## When Crowns Bleed assassin-serial sound envelopes (2026-11-29)

Evidence tier: sampled audio review plus machine sound summaries, not continuous sound annotation or audience-response data. The Last Assassin II opens without score: water, exhausted breathing, crowd noise, and metallic struggle carry the public bounty threat before later orchestral escalation. The Last Assassin IV moves from tense low-frequency punishment/violence into dark ambient strategy, water/door/foley texture, battle percussion, then melancholic vocal closure and a separate meta-outro. The Pale Rider uses animal/foley intimacy (footsteps, dog barking, horse sounds, wind) before violent attack and operatic revenge catharsis. Useful doctrine: in assassin serials, silence/foley/public crowd noise can establish institutional pressure before music; animal and domestic sound are not filler when they encode attachment; and non-story meta-outros must be analyzed separately from narrative sound closure.

## When Crowns Bleed machine rhythm windows (2026-11-29)

Machine 10-second window aggregation only, not audience-response evidence. The Last Assassin II rises from opening/mid loudness rms .041/.050 and motion .082/.096 to late-act rms .061 and motion .118 while dialogue also peaks around 43 words/minute; intensity and information rise together before the circular cliffhanger. The Last Assassin IV is consistently denser verbally (52-87 words/minute through much of the first two-thirds) but its late act drops to 41 words/minute while motion rises, then terminal loudness falls from .085 to .064 for resolution/meta-outro. The Pale Rider has no platform dialogue alignment; machine audio shows quiet pastoral/opening rms .023, late-act escalation rms .052/onsets 5.39/motion .104, then terminal rms .050. This supports the doctrine that professional sound arcs transform intensity and information density rather than merely becoming loud.



## Epicverse creature-hit vs subterranean-war-low qualitative sound evidence (2026-11-29)

Evidence tier: machine-assisted audio review of extracted opening/ending clips, not continuous full-runtime annotation, verified verbatim transcription, private retention data, or mix measurement. Timestamps are relative to the analyzed clip windows and should be treated as approximate when the source model emitted inconsistent minute/second formatting.

### Hit: `no72LZAVvZQ` creature/maternal-peril lane

Opening clip: no continuous musical score was detected. The sequence instead uses layered footsteps through leaves/twigs, ragged breathing, creature screeches, impacts, and recovery air. A strained maternal plea around 00:27-00:29 (“Please, spare my baby” — machine-assisted wording, not verified verbatim) turns the soundscape from monster action into vulnerable-body testimony. Loud attacks alternate with subdued recovery rather than maintaining one uniform intensity. Negative space around roughly 01:23-01:33 lets exhaustion and threat read; faint infant crying around roughly 02:40-02:56 makes the protected bond audible before spectacle resolves it.

Ending clip: heavy exertion/grappling dominates the early physical struggle, then the mix drops into close, intelligible relational dialogue with breath/fabric/pause negative space. Later crowd/battle commotion returns as an outside-world layer rather than swallowing the intimate scene. The sonic subject changes from body-versus-creature survival to vulnerable recognition and social consequence.

### Low-discovery counterexample: `iIRlJpJE7XM` subterranean-war lane

Opening clip: radio/comm-filtered dialogue sits over sub-bass drones, industrial machinery, metallic scraping, alarms, and explosions. Machine-assisted lines include “Commander, the outer line is gone” around 00:15-00:17, “something's moving below the surface” around 00:35-00:38, “Multiple subterranean contacts...” around 00:56-01:01, and “Too many” around 01:25-01:26. The sound design is technically polished and intelligible, but there is virtually no true silence: low-frequency dread and war machinery remain the dominant sonic subject.

Ending clip: dense combat occupies roughly the first 45 seconds, then an abrupt dynamic drop moves into quieter strings/drones/wind. Machine-assisted lines include “The Sovereign is down...” around 00:50, “Ares, Colossus Seven, report...” around 01:00, and “Mission complete” around 01:20. The ending resolves a military mission and devastation, not a relational belonging/care transformation.

### Comparative doctrine

Do not describe the low film as badly mixed or sonically amateur. It is polished, layered, and intelligible. The difference is what the sound makes audible: the hit repeatedly isolates vulnerable bodies, breath, infant/creature vocalization, and close relational speech; the low film prioritizes systems, machinery, command traffic, and mission status. This is anti-overfit evidence: sonic polish alone does not create attachment, and low discovery does not imply weak craft.

Production rules extracted:

1. Negative space is valuable only when it reveals changed emotional information — breath, crying, cloth/contact, room tone, hesitation, or a voice that could not be heard under pressure.
2. Dialogue intelligibility is necessary but insufficient; the audience must also know whose vulnerable body or bond the mix is listening to.
3. Wall-to-wall drones/alarms can sustain panic but flatten hierarchy. Reserve them for system/machine dominance, then break them with human/creature-scale sound when the dramatic object changes.
4. Dynamic drops after violence should reframe the moral/emotional plane (recognition, care, cost, belonging), not merely signal that combat or mission procedure ended.
5. Creature vocals, infant cries, breath, footsteps, fabric, water, and environmental material are narrative evidence, not filler. They can carry attachment when dialogue would be too explicit.
6. Music should enter or transform after behavior proves the change; do not use it to command emotion that the foley/dialogue/negative-space chain has not earned.
7. In endings, exterior crowd/battle/world noise may remain, but it should become context around the intimate resolution rather than replacing it.

### Scene-direction checklist

For each key scene, specify the sonic subject (whose body/bond/system we are listening to), the vulnerable sound that must remain audible, the exact negative-space job, whether exterior system noise is foreground or context, and what changes after the dynamic drop. A plan that only says “tense drones,” “epic percussion,” or “emotional strings” is not yet directed sound.


## Cross-channel hit/low sound evidence index

Detailed machine-assisted qualitative evidence is in `knowledge/craft/second-pass-hitlow-sound-evidence.md`; use it as anti-overfit evidence that polished low-discovery sound can still lack relational sonic-subject transformation.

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

# Continuation checkpoint — 2026-11-29

Current branch: `devin/1795869000-drama-spotlight-exit-autonomy`  
Current PR: https://github.com/MEMOS0/longform-animation-studio/pull/9  
Latest verified pushed commit: `a8f9ecd8c961cecbac1acc3013009b8faf4352f9` — `Complete missing-dialogue sound transcript coverage`  
Latest verified tests: `737 passed`

## Standing user instructions

- Continue working; do not stop or wait for routine answers.
- Quality over speed; do not finish the research shallowly.
- Do not use subagents.
- Do not treat inventory mentions as coverage; grep dedicated reports/validators before choosing a “new” candidate.
- Distinguish standalone films, serialized compilations, fragments, duplicates, and repackaged uploads before interpreting performance.
- Rotate/open new context well before context exhaustion.

## Just completed

1. **Cross-format sound-envelope doctrine**
   - New report: `knowledge/craft/sound-mode-format-archetypes.md`.
   - Skill updated with cross-format sound-envelope planning doctrine.
   - Key finding: sound envelopes must follow the story's evidence system. Contemporary caregiving melodrama can be overwhelmingly dialogue-forward; folk ecological hits are mostly mixed/dialogue-forward; guardian fantasy alternates loud action with quiet oath/sacrifice/aftermath; constructive sci-fi sequels can shift from survival action toward procedural mystery/integration.
   - These are descriptive within-video reference envelopes, not retention targets or causal evidence.

2. **Machine-transcript backfill system**
   - New tools: `tools/transcribe_machine.py` and `tools/backfill_transcript_timeline.py`.
   - Machine transcripts are persisted as timestamped JSONL plus model metadata, then backfilled into 10-second media timelines.
   - Backfill now refreshes dialogue counts, narrative markers, terminal-static analysis, and sound arcs.
   - Transcription now hashes source media and re-extracts audio when same-ID media bytes change.
   - Machine transcription is machine-assisted evidence, not independently verified verbatim.

3. **Guardian/folk sound evidence backfilled**
   - Gilded hits `JGJqirpmMyI` and `kKyxvpnKnHw` now have machine transcript evidence and sound arcs.
   - Artilleon hit `r0HRn1bJ2hA` now has machine transcript evidence and sound arcs.
   - Reports updated:
     - `knowledge/market/gilded-myth-folk-ecological-reciprocity-hit-low-comparison.md`
     - `knowledge/market/artilleon-guardian-bond-consent-rules-hit-low-comparison.md`
     - `knowledge/market/hushfall-longform-caregiving-autonomy-hit-low-comparison.md`
   - `data/processed/sound_arc_index.json` regenerated: 245 videos, zero errors.

## Review state

- Review findings on `cb3b5b1` were fixed and triaged:
  - stale dialogue analysis after backfill — fixed in `a4f19ee86217aa223e8729b576633210a40bbdea`;
  - stale audio after media replacement — fixed in `9c679e8`;
  - transcript rows using `start` rejected — fixed in `a4f19ee86217aa223e8729b576633210a40bbdea`.
- `end_triage` was called; PR triage state became idle.
- A new review was started on `d79237406648348e31db403ef0826c7ea984d3a8`; before applying any findings, verify current PR HEAD. Findings may be stale because `3dd4d96568de3549cab2592f8b8235037eb85683` is now pushed.

## Completed background work

The 11-video missing-dialogue transcription batch completed successfully. All 245 indexed videos now have non-empty sound-mode data; `sound_arc_index.json` reports zero errors and zero empty mode profiles. New machine transcripts and backfilled timelines were committed in `a8f9ecd8c961cecbac1acc3013009b8faf4352f9`. Machine transcripts remain machine-assisted evidence, not verbatim truth.

## Immediate next work

1. If Devin Review findings arrive, triage/fix first.
2. Use the newly completed transcript/sound coverage to update channel reports where evidence materially changes interpretation.
3. Prioritize report updates for already-covered channels before new downloads:
   - Veylora soul-debt/revenge hit-low comparison;
   - Dragonveil witch/dragon serial comparison;
   - Ghibli cozy survival comparison;
   - NEXORA fragment/continuation comparison.
4. Continue deduping fresh low-subscriber breakout scan. Many scan rows are already covered. Use exact-ID grep in dedicated `knowledge/market` reports before selecting.
5. Consider encoding packaging-integrity/fingerprinting into production tooling. Do not regex-patch semantic validators unless representation is structural.

## Environment/tooling reminders

- Local repo: `C:/Users/Administrator/repos/longform-animation-studio`
- Piped host: `https://maxtube-api.lawrie.co.nz`; use `User-Agent: Mozilla/5.0`.
- Download: `python tools/download_piped_archive.py --ids=ID1,ID2 --media-dir /c/Users/Administrator/evidence_tmp/media_queue --workers 2`
- Analyze: `studio.media_analysis.analyze_video(Path('C:/...mp4'), Path('data/raw/piped/ID.en.ttml'), Path('evidence/media/ID'), 'ID')`
- Transcribe: `python tools/transcribe_machine.py --video-id ID --model base.en --beam-size 1`
- Backfill: `python tools/backfill_transcript_timeline.py --video-id ID --transcript data/processed/ID_machine_transcript_segments.jsonl`
- Rebuild sound index: `python tools/build_sound_arc_index.py --output data/processed/sound_arc_index.json`
- On Windows use `C:/...` paths, not `/c/...`, inside Python/ffmpeg.
- Remove `audio_16k.wav` before committing evidence.
- `data/raw/thumbnails` and `data/raw/piped` may be gitignored; use `git add -f`.
- After rotation, Windows git loose refs can become zero-filled/corrupt; verify with `git cat-file` and rewrite broken refs non-destructively.

## Uncommitted scan state

`data/processed/recent_breakout_candidates.json` and `knowledge/market/recent-breakout-candidates.md` remain locally modified from a scan refresh. They are not yet committed because dedupe is incomplete.

## Rotation checkpoint 2026-11-29 02:45 UTC

Latest pushed review-fix commit: `df96200503973a25738df0a86f2a18fcf187f4a4`; tests 744 passed. Devin Review findings on repeated rejected transcription, Chinese tokenization, and repeated interjections were fixed, triaged resolved, and triage ended. A new review is running.

IMPORTANT unfinished local work: Prime Movie Studio analysis is partially written in `knowledge/market/prime-movie-anonymous-care-economic-dignity-comparison.md`, but the shell heredoc failed and the report is currently truncated/malformed near the hospital-film romance section. Do not trust/commit it as final. Full evidence is already downloaded/analyzed in `evidence/media/rm8C0KsAG8o` and `evidence/media/5ueSuCd0b-o`; thumbnails/channel inventory are committed. Rebuild the report cleanly from the analysis in the prior conversation/summary, then commit evidence files (excluding audio wav), skill integration, and continuation update.

Uncommitted scan files remain modified. Prime media evidence is uncommitted. Latest sound index includes 247 videos.

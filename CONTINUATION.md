# Continuation checkpoint — 2026-11-29

Current branch: `devin/1795869000-drama-spotlight-exit-autonomy`  
Current PR: https://github.com/MEMOS0/longform-animation-studio/pull/9  
Latest verified pushed commit: `3dd4d96568de3549cab2592f8b8235037eb85683` — `Add cross-format sound envelope doctrine`  
Latest verified tests: `735 passed`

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

## Active background work at checkpoint

A batch transcription job was started for 11 videos that had empty sound modes because dialogue evidence was missing:

`6JGkPoF7gKE`, `ALZnZ1jl_sY`, `b90gB-DdNjM`, `DE3HEG5gwxE`, `EDjgVgD0V5I`, `Fmc1I4MhL5U`, `icsZH4sDwTM`, `NHc0KVHtfQo`, `nXgxtduBGUc`, `XJcsQxFtAQs`, `Y3gjfUSTNHE`

It uses faster-whisper `base.en`, beam size 1, max 3 workers. First completed item before checkpoint: `b90gB-DdNjM` (28 cues). After rotation, background shells may be dead; inspect output files under `data/processed/*_machine_transcript_segments.jsonl` and rerun missing IDs as needed.

## Immediate next work

1. If Devin Review findings arrive, triage/fix first.
2. Finish/backfill the 11 missing-dialogue videos:
   - transcribe missing IDs with `tools/transcribe_machine.py`;
   - backfill with `tools/backfill_transcript_timeline.py`;
   - regenerate `data/processed/sound_arc_index.json`;
   - update channel reports only where transcript evidence materially changes interpretation.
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

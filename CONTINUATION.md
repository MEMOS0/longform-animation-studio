# Continuation checkpoint — 2026-11-29

Current branch: `devin/1795869000-drama-spotlight-exit-autonomy`  
Current PR: https://github.com/MEMOS0/longform-animation-studio/pull/9  
Latest verified pushed commit: `d984302b9a1fe30dfd53a2f30190072c2912b023` — `Add SeoulFate procedural romance comparison`  
Latest verified tests: `723 passed`

## Standing user instructions

- Continue working; do not stop or wait for routine answers.
- Quality over speed; do not finish the research shallowly.
- Do not use subagents.
- Do not treat inventory mentions as coverage; grep dedicated reports/validators before choosing a “new” candidate.
- Distinguish standalone films, serialized compilations, fragments, duplicates, and repackaged uploads before interpreting performance.
- Rotate/open new context well before context exhaustion.

## Just completed

1. **Danush/Bill Mermaid packaging-integrity comparison**
   - Report: `knowledge/market/mermaids-tear-cross-channel-packaging-integrity.md`
   - Skill doctrine appended: packaging integrity vs packaging attractiveness.
   - Key finding: Danush `lrl8KyAFDhk` is a re-edit/repackage of the same underlying *Mermaid's Tear* serial as Bill `urn7J81yp_Q`.
   - Danush uses aggressive “full series” packaging but truncates the final question mid-line around 109.17–109.33m and inserts unrelated battle-royale/mobile-game footage from about 109.4m through the end.
   - Bill continues through emotional closure around 112.2m before separate static subscribe filler.
   - Important anti-overfit lesson: higher discovery can coexist with severely degraded packaging and false completeness claims; do not treat high-view reuploads as independent validation.

2. **Lennard Smith filmmaker-led AI fantasy comparison**
   - Report: `knowledge/market/lennard-institutional-truth-proof-of-concept-comparison.md`
   - Skill doctrine appended: witness-chain institutional corruption.
   - Corpus: `P6y6bITmn08` *In Service of the Realm* 15.8m/324k/12d; `6D4_ZMnPx7I` *BONE THRONE* 5m/432k/9mo.
   - Key mechanism: institutional corruption revealed through victim, witnesses, cover-up labor, falsified record, and beneficiary; accused person remains morally implicated rather than purely innocent.
   - BONE THRONE is visually strong but functions as compressed proof-of-concept/franchise opening rather than complete moral closure.

## Evidence committed in latest commits

- Danush media/subtitle/thumbnail/channel evidence for `lrl8KyAFDhk`.
- Lennard media/subtitle/thumbnail/channel evidence for `P6y6bITmn08` and `6D4_ZMnPx7I`.
- Highest-resolution thumbnails in `data/raw/thumbnails/danush/` and `data/raw/thumbnails/lennard/`.
- Contact sheets in `evidence/media/lrl8KyAFDhk/`, `evidence/media/P6y6bITmn08/`, `evidence/media/6D4_ZMnPx7I/`.
- Full media remains outside repo in `C:/Users/Administrator/evidence_tmp/media_queue/`; do not commit full videos or `audio_16k.wav`.

## Review state

- Devin Review started on PR #9 at commit `dc440b5f870bff988c3673555b5878425de2a8d7`; no findings had arrived before the next Lennard commit. If findings arrive, retrieve/triage them first and verify PR HEAD before changing code.

## Immediate next work

1. If review findings arrive, triage/fix first.
2. Continue deduping fresh low-subscriber breakout scan. Current scan has 288 candidates / 186 strong, but many are already covered. Use exact-ID grep in dedicated `knowledge/market` reports before selecting.
3. Strong genuinely novel or underexplored leads visible in the scan include:
   - `OrHIALkIwFQ` — Hellish Marriage, 3.98k subs, about 90k/day, hidden-company/job-interview inversion.
   - `Hfi9waXALmw` — SeoulFate Studios, 1.21k subs, about 24.7k/day, interracial workplace/romance drama.
   - `rm8C0KsAG8o` — Prime Movie Studio and 5 more, 2.41k subs, about 50k/day, Christmas homeless-man kindness drama.
   - `P6y6bITmn08` is now covered by Lennard report.
   - Avoid dragon/creature leads unless a genuinely new mechanism appears; creature/baby-dragon space is heavily saturated.
4. Consider encoding packaging-integrity/fingerprinting into production tooling. Do not regex-patch semantic validators unless representation is structural.
5. Continue market/format analysis and integrate only evidence-backed mechanisms into skill/validators.

## Environment/tooling reminders

- Local repo: `C:/Users/Administrator/repos/longform-animation-studio`
- Piped host: `https://maxtube-api.lawrie.co.nz`; use `User-Agent: Mozilla/5.0`.
- Download: `python tools/download_piped_archive.py --ids=ID1,ID2 --media-dir /c/Users/Administrator/evidence_tmp/media_queue --workers 2`
- Analyze: `studio.media_analysis.analyze_video(Path('C:/...mp4'), Path('data/raw/piped/ID.en.ttml'), Path('evidence/media/ID'), 'ID')`
- On Windows use `C:/...` paths, not `/c/...`, inside Python/ffmpeg.
- Remove `audio_16k.wav` before committing evidence.
- `data/raw/thumbnails` and `data/raw/piped` may be gitignored; use `git add -f`.
- After rotation, verify git refs and background processes. Do not assume pre-rotation shells survived.

## Post-checkpoint addition — SeoulFate

Committed in `d984302b9a1fe30dfd53a2f30190072c2912b023`: SeoulFate procedural-evidence romance hit/medium/low comparison.
- Report: `knowledge/market/seoulfate-procedural-evidence-romance-hit-medium-low-comparison.md`
- Videos analyzed end-to-end with contact sheets/subtitles: hit `1CWrxsVxfUM`, medium `mDwMmlc0yJk`, low `mLKolnzGaU0`.
- Key doctrine: procedural-evidence romance. Low upload is strong writing/procedural craft despite low views; do not treat low discovery as weak-writing evidence.
- Evidence artifacts are committed under `evidence/media/`, `data/processed/`, `data/raw/piped/`, `data/raw/thumbnails/seoulfate/`.

## Additional priority after SeoulFate

Latest verified pushed commit: `2ee9e91b43efcb4034651763b35816795cb4b1d9` plus pending sound-index commit; check `git log -1` after push. After rotation, Windows loose refs for the branch and remote branch were zero-filled again; both were repaired non-destructively to `d984302b9a1fe30dfd53a2f30190072c2912b023` before committing. Always verify with `git cat-file` and rewrite broken refs non-destructively.

Next high-value research direction: deepen sound-design and audiovisual rhythm analysis. Current media profiles cover visual/contact-sheet/dialogue evidence, but the user explicitly asked for exceptional depth in sound design and retention. Prioritize building or extending audio-event analysis: music presence/energy shifts, silence, dialogue density, emotional transitions, loudness contour, and synchronization with reveals/reversals. Use already-downloaded hit/low pairs before downloading more videos.


Sound-design integration completed in `95e5c5e`: SeoulFate report now includes machine loudness/onset/silence evidence and the skill has the epistemic sound-envelope doctrine. Tests remained `723 passed` before commit.


Additional sound integration in `e15a62f`: Lennard report now distinguishes testimony/action/reconsolidation sonic modes; skill has cinematic fantasy sound-mode doctrine. Next: generalize sound-arc extraction/reporting across existing hit/low pairs before further downloads.


Sound-arc tooling implemented locally: `studio/sound_arc.py` summarizes relative action/event-dense, dialogue-forward, sparse-reconsolidation, mixed modes plus onset/loudness/quiet-dense peaks; integrated into `media_analysis` summaries and covered by tests. Validate/commit before continuing.


Sound corpus index generated locally: `data/processed/sound_arc_index.json`, 245 videos, zero errors, built by `tools/build_sound_arc_index.py`. Commit this tool/index and continue using it as a navigation layer before deeper manual sound inspection.

#!/usr/bin/env python3
"""Backfill machine-transcript dialogue into an existing media timeline."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from studio.media_analysis import dialogue_word_count, merge_timeline, summarize
from studio.sound_arc import summarize_sound_arc
from studio.transcript_quality import assess_machine_transcript, substantive_transcript_rows


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def backfill(video_id: str, evidence_root: Path, transcript_path: Path) -> dict:
    media_dir = evidence_root / video_id
    seconds_path = media_dir / f"{video_id}.seconds.jsonl"
    timeline_path = media_dir / f"{video_id}.timeline.jsonl"
    summary_path = media_dir / f"{video_id}.media_summary.json"
    visual_rows = load_jsonl(seconds_path)
    old_timeline = load_jsonl(timeline_path)
    transcript_rows = load_jsonl(transcript_path)

    duration = float(len(visual_rows))
    cues = []
    for row in transcript_rows:
        start = max(0.0, float(row.get("t", row.get("start"))))
        end = min(duration, float(row["end"]))
        if end > start:
            cues.append({"start": start, "end": end, "text": row["text"]})
    audio = {}
    for row in old_timeline:
        audio[int(row["start"])] = {
            key.removeprefix("audio_"): value
            for key, value in row.items()
            if key.startswith("audio_")
        }
    quality = assess_machine_transcript(cues)
    dialogue_cues = substantive_transcript_rows(cues) if quality["dialogue_evidence_reliable"] else []
    timeline = merge_timeline(visual_rows, audio, dialogue_cues)
    write_jsonl(timeline_path, timeline)

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    has_speech = any(dialogue_word_count(row.get("text", "")) > 0 for row in dialogue_cues)
    summary.update(summarize(timeline, visual_rows, dialogue_cues))
    summary["machine_transcript_cues"] = len(cues)
    summary["machine_transcript_used_for_dialogue"] = bool(dialogue_cues)
    summary["machine_transcript_quality"] = quality
    summary["machine_transcript_evidence"] = "machine-assisted audio transcription; not independently verified verbatim"
    summary["sound_arc"] = summarize_sound_arc(timeline, dialogue_evidence_available=has_speech)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "video_id": video_id,
        "timeline_rows": len(timeline),
        "machine_transcript_cues": len(cues),
        "has_speech": has_speech,
        "machine_transcript_used_for_dialogue": bool(dialogue_cues),
        "machine_transcript_quality_status": quality["status"],
        "mode_seconds": summary["sound_arc"].get("mode_seconds", {}),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video-id", required=True)
    parser.add_argument("--evidence-root", default="evidence/media")
    parser.add_argument("--transcript", required=True)
    args = parser.parse_args()
    result = backfill(
        args.video_id,
        Path(args.evidence_root),
        Path(args.transcript),
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

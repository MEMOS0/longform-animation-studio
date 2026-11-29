#!/usr/bin/env python3
"""Build a compact sound-arc index across all committed media timelines."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from studio.media_analysis import dialogue_word_count
from studio.sound_arc import summarize_sound_arc


def compact_peak(row: dict) -> dict:
    return {
        "start": row.get("start"),
        "end": row.get("end"),
        "rms_mean": row.get("rms_mean"),
        "onsets_per_second": row.get("onsets_per_second"),
        "silence_ratio": row.get("silence_ratio"),
        "dialogue_word_count": row.get("dialogue_word_count"),
        "dialogue_excerpt": row.get("dialogue_excerpt", "")[:100],
    }


def build_index(evidence_root: Path) -> dict:
    videos = {}
    errors = {}
    for timeline_path in sorted(evidence_root.glob("*/*.timeline.jsonl")):
        video_id = timeline_path.parent.name
        try:
            rows = [json.loads(line) for line in timeline_path.open(encoding="utf-8")]
            dialogue_available = any(dialogue_word_count(str(row.get("dialogue_text", ""))) > 0 for row in rows)
            arc = summarize_sound_arc(rows, dialogue_evidence_available=dialogue_available)
            if not arc.get("available"):
                continue
            total = sum(arc.get("mode_seconds", {}).values()) or 1
            metadata = {}
            piped_path = Path("data/raw/piped") / f"{video_id}.piped.json"
            if piped_path.exists():
                try:
                    piped = json.loads(piped_path.read_text(encoding="utf-8"))
                    metadata = {
                        "title": piped.get("title"),
                        "uploader": piped.get("uploader"),
                        "duration_seconds": piped.get("duration"),
                        "views": piped.get("views"),
                        "likes": piped.get("likes"),
                        "upload_date": piped.get("uploadDate"),
                        "category": piped.get("category"),
                    }
                except Exception:
                    metadata = {}
            videos[video_id] = {
                "timeline_path": timeline_path.as_posix(),
                **metadata,
                "window_count": arc.get("window_count"),
                "mode_seconds": arc.get("mode_seconds", {}),
                "mode_percent": {key: round(value * 100 / total, 2) for key, value in arc.get("mode_seconds", {}).items()},
                "segment_count": len(arc.get("segments", [])),
                "onset_peaks": [compact_peak(row) for row in arc.get("onset_peaks", [])[:3]],
                "loudness_peaks": [compact_peak(row) for row in arc.get("loudness_peaks", [])[:3]],
                "quiet_dense_dialogue": [compact_peak(row) for row in arc.get("quiet_dense_dialogue", [])[:3]],
                "classification_note": arc.get("classification_note"),
            }
        except Exception as exc:  # keep index generation inspectable rather than silently lossless
            errors[video_id] = str(exc)
    return {
        "generated_by": "tools/build_sound_arc_index.py",
        "interpretation_warning": "Relative descriptive machine audio evidence only; not retention, emotion, CTR, or audience-response causality.",
        "video_count": len(videos),
        "videos": videos,
        "errors": errors,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-root", default="evidence/media")
    parser.add_argument("--output", default="data/processed/sound_arc_index.json")
    args = parser.parse_args()
    result = build_index(Path(args.evidence_root))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(output), "video_count": result["video_count"], "error_count": len(result["errors"])}))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Transcribe and backfill videos whose sound arcs lack dialogue evidence."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from studio.transcript_quality import assess_machine_transcript


def missing_dialogue_videos(index_path: Path, media_dir: Path) -> list[str]:
    index = json.loads(index_path.read_text(encoding="utf-8"))
    result = []
    for video_id, row in index.get("videos", {}).items():
        if row.get("mode_seconds"):
            continue
        if not (media_dir / f"{video_id}.mp4").exists():
            continue
        transcript = index_path.parent / f"{video_id}_machine_transcript_segments.jsonl"
        if transcript.exists():
            try:
                rows = [json.loads(line) for line in transcript.read_text(encoding="utf-8").splitlines() if line.strip()]
            except json.JSONDecodeError:
                rows = []
            if rows and not assess_machine_transcript(rows)["dialogue_evidence_reliable"]:
                continue
        result.append(video_id)
    return result


def process_one(repo: Path, video_id: str, model: str, beam_size: int, media_dir: Path | None = None) -> dict:
    transcript = repo / "data" / "processed" / f"{video_id}_machine_transcript_segments.jsonl"
    commands = []
    if not transcript.exists():
        commands.append([sys.executable, "tools/transcribe_machine.py", "--video-id", video_id, "--model", model, "--beam-size", str(beam_size)] + (["--media-dir", str(media_dir)] if media_dir else []))
    commands.append([sys.executable, "tools/backfill_transcript_timeline.py", "--video-id", video_id, "--transcript", str(transcript)])
    outputs = []
    for command in commands:
        proc = subprocess.run(command, cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
        outputs.append((proc.stdout or proc.stderr).strip()[-500:])
        if proc.returncode != 0:
            return {"video_id": video_id, "ok": False, "output": outputs[-1]}
    return {"video_id": video_id, "ok": True, "output": outputs[-1]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", default="data/processed/sound_arc_index.json")
    parser.add_argument("--media-dir", default="C:/Users/Administrator/evidence_tmp/media_queue")
    parser.add_argument("--model", default="base.en")
    parser.add_argument("--beam-size", type=int, default=1)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    ids = missing_dialogue_videos(repo / args.index, Path(args.media_dir))
    if args.limit:
        ids = ids[: args.limit]
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(process_one, repo, video_id, args.model, args.beam_size, Path(args.media_dir)) for video_id in ids]
        for future in as_completed(futures):
            result = future.result()
            print(json.dumps(result, ensure_ascii=False), flush=True)
            results.append(result)
    print(json.dumps({"requested": len(ids), "ok": sum(row["ok"] for row in results), "failed": sum(not row["ok"] for row in results)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

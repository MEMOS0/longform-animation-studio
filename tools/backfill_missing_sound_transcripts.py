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


def transcript_rows(path: Path) -> list[dict]:
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, json.JSONDecodeError):
        return []


def generation_matches(transcript: Path, model: str | None, beam_size: int | None) -> bool:
    meta_path = transcript.with_suffix(".meta.json")
    if not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    return (model is None or meta.get("model") == model) and (beam_size is None or meta.get("beam_size") == beam_size)


def missing_dialogue_videos(index_path: Path, media_dir: Path, model: str | None = None, beam_size: int | None = None) -> list[str]:
    index = json.loads(index_path.read_text(encoding="utf-8"))
    result = []
    for video_id, row in index.get("videos", {}).items():
        if row.get("mode_seconds"):
            continue
        if not (media_dir / f"{video_id}.mp4").exists():
            continue
        transcript = index_path.parent / f"{video_id}_machine_transcript_segments.jsonl"
        if transcript.exists():
            rows = transcript_rows(transcript)
            if rows and not assess_machine_transcript(rows)["dialogue_evidence_reliable"] and (model is None or generation_matches(transcript, model, beam_size)):
                continue
        result.append(video_id)
    return result


def process_one(repo: Path, video_id: str, model: str, beam_size: int, media_dir: Path | None = None) -> dict:
    transcript = repo / "data" / "processed" / f"{video_id}_machine_transcript_segments.jsonl"
    rows = transcript_rows(transcript) if transcript.exists() else []
    rejected_existing = bool(rows) and not assess_machine_transcript(rows)["dialogue_evidence_reliable"]
    regenerate = not transcript.exists() or (rejected_existing and not generation_matches(transcript, model, beam_size))
    commands = []
    if regenerate:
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
    ids = missing_dialogue_videos(repo / args.index, Path(args.media_dir), model=args.model, beam_size=args.beam_size)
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

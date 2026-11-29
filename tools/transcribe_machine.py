#!/usr/bin/env python3
"""Machine-transcribe downloaded media into timestamped JSONL evidence.

Machine transcription is evidence for inspection, not independently verified verbatim.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import subprocess
import sys
import time
from pathlib import Path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_audio(video: Path, wav: Path) -> None:
    wav.parent.mkdir(parents=True, exist_ok=True)
    source_hash = file_sha256(video)
    source_meta = wav.with_suffix(".source.json")
    if wav.exists() and wav.stat().st_size > 1000 and source_meta.exists():
        try:
            if json.loads(source_meta.read_text(encoding="utf-8")).get("video_sha256") == source_hash:
                return
        except json.JSONDecodeError:
            pass
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)
    ], check=True, timeout=600)
    source_meta.write_text(json.dumps({"video_sha256": source_hash}), encoding="utf-8")


def transcribe(video: Path, output_jsonl: Path, work_dir: Path, model_name: str, beam_size: int) -> dict:
    import soundfile as sf
    from faster_whisper import WhisperModel

    wav = work_dir / f"{video.stem}.wav"
    extract_audio(video, wav)
    audio, sample_rate = sf.read(str(wav), dtype="float32")
    if getattr(audio, "ndim", 1) > 1:
        audio = audio.mean(axis=1)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    started = time.time()
    segments, info = model.transcribe(audio, beam_size=beam_size, vad_filter=False)
    rows = []
    for segment in segments:
        rows.append({
            "t": float(segment.start),
            "end": float(segment.end),
            "text": " ".join(segment.text.split()),
        })
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    output_jsonl.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    meta = {
        "video_id": video.stem,
        "source_media": str(video),
        "output": str(output_jsonl),
        "model": model_name,
        "beam_size": beam_size,
        "segment_count": len(rows),
        "language": getattr(info, "language", None),
        "language_probability": getattr(info, "language_probability", None),
        "duration_seconds": getattr(info, "duration", None),
        "elapsed_seconds": round(time.time() - started, 3),
        "evidence_warning": "Machine-assisted audio transcription; not independently verified verbatim.",
    }
    meta_path = output_jsonl.with_suffix(".meta.json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video-id", required=True)
    parser.add_argument("--media-dir", default="C:/Users/Administrator/evidence_tmp/media_queue")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument("--work-dir", default="C:/Users/Administrator/evidence_tmp/transcription_work")
    parser.add_argument("--model", default="base.en")
    parser.add_argument("--beam-size", type=int, default=1)
    args = parser.parse_args()

    video = Path(args.media_dir) / f"{args.video_id}.mp4"
    if not video.exists():
        raise SystemExit(f"missing media: {video}")
    output = Path(args.output_dir) / f"{args.video_id}_machine_transcript_segments.jsonl"
    meta = transcribe(video, output, Path(args.work_dir), args.model, args.beam_size)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())

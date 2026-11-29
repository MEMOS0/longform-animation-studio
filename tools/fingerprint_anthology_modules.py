#!/usr/bin/env python3
"""Fingerprint shared anthology/repackaged modules across subtitle tracks.

This is a packaging-integrity aid, not a performance predictor. It identifies exact
line reuse and contiguous shared cue blocks so uploads are not mistaken for
independent validation or continuous standalone films.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from studio.media_analysis import parse_ttml


def normalize_line(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return " ".join(text.split())


def substantive_cues(video_id: str, piped_dir: Path) -> list[dict[str, Any]]:
    path = piped_dir / f"{video_id}.en.ttml"
    cues = parse_ttml(path) if path.exists() else []
    output = []
    for cue in cues:
        normalized = normalize_line(str(cue.get("text", "")))
        if len(normalized) < 18:
            continue
        output.append({**cue, "normalized": normalized})
    return output


def pairwise_fingerprint(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    a_lines = [cue["normalized"] for cue in a["cues"]]
    b_lines = [cue["normalized"] for cue in b["cues"]]
    a_counts = {line: a_lines.count(line) for line in set(a_lines)}
    b_counts = {line: b_lines.count(line) for line in set(b_lines)}
    shared = sorted(set(a_lines) & set(b_lines))
    shared_instances = sum(min(a_counts[line], b_counts[line]) for line in shared)
    matcher = difflib.SequenceMatcher(None, a_lines, b_lines, autojunk=False)
    blocks = [block for block in matcher.get_matching_blocks() if block.size]
    blocks.sort(key=lambda block: block.size, reverse=True)
    top = []
    for block in blocks[:5]:
        first_a = a["cues"][block.a]
        first_b = b["cues"][block.b]
        last_a = a["cues"][block.a + block.size - 1]
        last_b = b["cues"][block.b + block.size - 1]
        top.append({
            "cue_count": block.size,
            "a_start": first_a["start"],
            "a_end": last_a["end"],
            "b_start": first_b["start"],
            "b_end": last_b["end"],
            "time_offset_seconds": round(first_b["start"] - first_a["start"], 2),
            "sample_line": first_a["normalized"][:180],
        })
    opening_shared = bool(top and top[0]["a_start"] < 45 and top[0]["b_start"] < 90 and top[0]["cue_count"] >= 2)
    return {
        "a": a["video_id"],
        "b": b["video_id"],
        "shared_long_line_instances": shared_instances,
        "distinct_shared_long_lines": len(shared),
        "largest_exact_cue_blocks": top,
        "opening_module_shared": opening_shared,
        "packaging_hypothesis": (
            "shared opening module" if opening_shared else
            "reused module/fragment" if shared_instances >= 8 else
            "no strong exact module overlap"
        ),
    }


def fingerprint_ids(ids: list[str], piped_dir: Path) -> dict[str, Any]:
    videos = []
    for video_id in ids:
        cues = substantive_cues(video_id, piped_dir)
        videos.append({"video_id": video_id, "cue_count": len(cues), "cues": cues})
    pairs = []
    for i, a in enumerate(videos):
        for b in videos[i + 1:]:
            pairs.append(pairwise_fingerprint(a, b))
    return {
        "evidence_tier": 2,
        "evidence_warning": "Subtitle-derived exact-text packaging evidence; inspect media before treating a package/module split as confirmed.",
        "videos": [{k: v for k, v in video.items() if k != "cues"} for video in videos],
        "pairs": pairs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", required=True, help="Comma-separated video ids")
    parser.add_argument("--piped-dir", type=Path, default=Path("data/raw/piped"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids = [item.strip() for item in args.ids.split(",") if item.strip()]
    report = fingerprint_ids(ids, args.piped_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "pairs": report["pairs"]}, indent=2))


if __name__ == "__main__":
    main()

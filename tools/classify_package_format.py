"""Classify long-video packaging format before interpreting performance.

This is packaging evidence, not audience-response proof. It combines public
metadata, media probe dimensions, terminal-static detection, and lightweight
subtitle repetition signals so hit/low comparisons do not accidentally treat
vertical binge objects, sequels, compilations, or fragments as standalone films.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def text_terms(text: str) -> dict[str, bool]:
    low = text.lower()
    return {
        "season_or_part": bool(re.search(r"(?<![A-Za-z0-9_])season\s*\d+(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])part\s*\d+(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])episode\s*\d+(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])ep\.?\s*\d+(?![A-Za-z0-9_])|\bprequel\b|\bsequel\b|\bchapter\s*\d+|\b(?:ii|iii|iv|v|vi|vii|viii|ix|x)\s*(?:[|—–-])", low)),
        "compilation_claim": bool(re.search(r"complete series|all episodes?|collection|compilation|marathon|binge|merged|combined|통합본", low)),
        "full_movie_claim": bool(re.search(r"full movie", low)),
        "microdrama_terms": bool(re.search(r"short drama|mini drama|micro drama|short series|vertical drama", low)),
        "anime_terms": bool(re.search(r"#anime\b|\banime\b|\bdub\b", low)),
    }


def cue_stats(ttml_path: Path) -> dict[str, Any]:
    if not ttml_path.exists():
        return {"cue_count": 0, "repeated_long_line_count": 0, "repetition_ratio": 0.0, "opening_recap_like": False}
    text = ttml_path.read_text(encoding="utf-8", errors="ignore")
    lines: list[tuple[float, str]] = []
    if text.lstrip().startswith("WEBVTT"):
        for block in re.split(r"\n\s*\n", text):
            block_lines = [line.strip() for line in block.splitlines() if line.strip()]
            time_index = next((i for i, line in enumerate(block_lines) if "-->" in line), None)
            if time_index is None or time_index + 1 >= len(block_lines):
                continue
            begin = block_lines[time_index].split("-->", 1)[0].strip().split()[0].replace(",", ".")
            try:
                parts = begin.split(":")
                if len(parts) == 3:
                    start = int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                else:
                    start = int(parts[0]) * 60 + float(parts[1])
            except Exception:
                start = 0.0
            clean = " ".join(block_lines[time_index + 1:])
            clean = re.sub(r"<\d{2}:\d{2}:\d{2}\.\d{3}>", " ", clean)
            clean = html.unescape(re.sub(r"<[^>]+>", " ", clean))
            clean = re.sub(r"[^a-z0-9 ]+", " ", clean.lower()).strip()
            if clean:
                lines.append((start, clean))
    else:
        bodies = re.findall(r"<p[^>]*begin=\"([^\"]+)\"[^>]*>(.*?)</p>", text, re.S)
        for begin, body in bodies:
            try:
                h, m, rest = begin.split(":")
                start = int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))
            except Exception:
                start = 0.0
            clean = html.unescape(re.sub(r"<[^>]+>", " ", body))
            clean = re.sub(r"[^a-z0-9 ]+", " ", clean.lower()).strip()
            if clean:
                lines.append((start, clean))
    lines.sort(key=lambda item: item[0])
    counts: dict[str, int] = {}
    for _, line in lines:
        if len(line.split()) >= 5:
            counts[line] = counts.get(line, 0) + 1
    repeated = sum(n - 1 for n in counts.values() if n > 1)
    opening = [line for start, line in lines if start < 180]
    opening_recap_like = len(opening) > 12 and sum(1 for line in opening if re.search(r"previously|last time|recap|as you know", line)) >= 2
    total = len(lines)
    terminal_text = " ".join(line for _, line in lines[-4:])
    closure_match = re.search(r"\b(?:safe|saved|free|home|future|ends?|over|resolved|together|family photo|smile|wedding|rebuilt|chosen|forgiven)\b", terminal_text)
    terminal_hook_like = bool(
        terminal_text
        and re.search(
            r"to be continued|continued in part|next episode|next part|what s inside|what is inside|what was that|who are you|did you see that",
            terminal_text,
        )
        and not closure_match
    )
    terminal_closure_like = bool(terminal_text and closure_match)
    last_line = lines[-1][1] if lines else ""
    terminal_incomplete_like = bool(
        last_line
        and re.search(
            r"(?:\b(?:what|who|whom|when|where|why|how) s$|\b(?:what|who|whom|when|where|why|how|is|are|was|were|do|does|did|can|could|will|would|should|shall|the|a|an|to|and|but|or|if|because)$)",
            last_line,
        )
    )
    if terminal_incomplete_like:
        closure_evidence = "fragment_or_truncation_signal"
    elif terminal_closure_like:
        closure_evidence = "closed_resolution_language"
    elif terminal_hook_like:
        closure_evidence = "continuation_hook_signal"
    elif terminal_text:
        closure_evidence = "inconclusive_terminal_language"
    else:
        closure_evidence = "no_terminal_dialogue_evidence"
    non_narrative_outro_like = bool(
        terminal_text
        and re.search(r"that s a wrap|behind the scenes|like the film|subscribe|is that thing still recording", terminal_text)
    )
    return {
        "cue_count": total,
        "repeated_long_line_count": repeated,
        "repetition_ratio": round(repeated / total, 4) if total else 0.0,
        "opening_recap_like": opening_recap_like,
        "terminal_hook_like": terminal_hook_like,
        "terminal_closure_like": terminal_closure_like,
        "terminal_incomplete_like": terminal_incomplete_like,
        "non_narrative_outro_like": non_narrative_outro_like,
        "closure_evidence": closure_evidence,
        "terminal_lines": terminal_text[-500:],
    }


def classify_video(video_id: str) -> dict[str, Any]:
    piped = load_json(ROOT / "data" / "raw" / "piped" / f"{video_id}.piped.json") or {}
    summary = load_json(ROOT / "evidence" / "media" / video_id / "media_summary.json") or load_json(ROOT / "evidence" / "media" / video_id / f"{video_id}.media_summary.json") or load_json(ROOT / "data" / "processed" / "media_batch" / video_id / f"{video_id}.media_summary.json") or {}
    probe = summary.get("probe") if isinstance(summary.get("probe"), dict) else {}
    width = int(probe.get("width") or 0)
    height = int(probe.get("height") or 0)
    orientation = "unknown"
    if width and height:
        orientation = "portrait" if height > width * 1.15 else "landscape" if width > height * 1.15 else "square"
    duration = float(summary.get("duration_seconds") or probe.get("duration") or piped.get("duration") or 0)
    title = piped.get("title") or ""
    description = piped.get("description") or ""
    tags = " ".join(str(x) for x in piped.get("tags") or [])
    terms = text_terms("\n".join([title, description, tags]))
    cues = cue_stats(ROOT / "data" / "raw" / "piped" / f"{video_id}.en.ttml")
    terminal = summary.get("terminal_static_packaging") or summary.get("terminal_static_segment") or {}
    terminal_static = bool(terminal.get("is_terminal_static"))

    reasons: list[str] = []
    if orientation == "portrait" and (terms["microdrama_terms"] or duration >= 45 * 60):
        package_type = "vertical_microdrama_binge_object"
        reasons.append("portrait frame plus explicit short/mini-drama packaging" if terms["microdrama_terms"] else "portrait frame plus long binge-scale runtime")
        if cues.get("terminal_incomplete_like"):
            package_type = "fragmented_vertical_microdrama_binge_object"
            reasons.append("terminal subtitle ends in an incomplete/function-word fragment")
        elif cues.get("terminal_closure_like"):
            package_type = "closed_vertical_microdrama_binge_object"
            reasons.append("terminal subtitle contains resolution/family closure language")
    elif terms["compilation_claim"] and duration >= 45 * 60:
        package_type = "claimed_compilation_or_binge_object"
        reasons.append("compilation/full-series language plus long container runtime")
    elif terms["season_or_part"]:
        package_type = "serialized_installment"
        reasons.append("explicit season/part/episode marker")
    elif cues["opening_recap_like"] and duration >= 45 * 60:
        package_type = "probable_serialized_or_compilation_object"
        reasons.append("dense repeated/recap-like opening lines")
    elif duration and duration < 15 * 60 and cues.get("terminal_hook_like"):
        package_type = "serialized_fragment_or_hook"
        reasons.append("short runtime plus terminal unresolved/continuation-like dialogue")
    elif duration and duration < 35 * 60:
        package_type = "compressed_standalone_or_special"
        reasons.append("short runtime relative to 60-120 minute features")
    elif duration and (title or description or tags or cues["cue_count"]):
        package_type = "standalone_longform_candidate"
        reasons.append("no compilation or serial marker detected")
    elif duration:
        package_type = "unclassified_longform_video"
        reasons.append("probe runtime exists, but metadata/subtitle evidence is insufficient to distinguish standalone film from compilation")
    else:
        package_type = "insufficient_evidence"
        reasons.append("missing duration and media analysis")

    if terminal_static:
        reasons.append("terminal static subscribe/end-card packaging detected")
    if cues.get("non_narrative_outro_like"):
        reasons.append("terminal non-narrative/meta outro detected; assess story closure before the outro")
    if cues["repetition_ratio"] >= 0.08:
        reasons.append("elevated repeated subtitle-line ratio; check recap/reuse before comparing")

    return {
        "video_id": video_id,
        "package_type": package_type,
        "orientation": orientation,
        "width": width,
        "height": height,
        "duration_seconds": duration,
        "title": title,
        "metadata_terms": terms,
        "subtitle_repetition": cues,
        "terminal_static_packaging": terminal_static,
        "classification_basis": reasons,
        "comparison_warning": "Do not interpret retention, pacing, ending closure, or hit/low discovery against a different package type without explicit format-aware comparison.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    rows = [classify_video(vid.strip()) for vid in args.ids.split(",") if vid.strip()]
    output = {"rows": rows}
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

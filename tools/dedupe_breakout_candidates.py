#!/usr/bin/env python3
"""Deduplicate recent breakout candidates against completed repository coverage.

Inventory mention is not coverage. This tool separates unanalyzed leads from leads
already present in comparative/deep market reports, while keeping the evidence
limits explicit. It is a prioritization aid, not a performance predictor.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INVENTORY_FILES = {
    "recent-breakout-candidates.md",
    "fresh-breakout-dedupe-report.md",
    "breakout-priority-queue.md",
    "fresh-breakout-priority-queue.md",
    "channel_contracts.json",
    "fresh-breakout-scan.json",
    "fresh_breakout_scan.json",
}
INVENTORY_NAME_PARTS = ("candidate", "scan", "queue", "dedupe", "inventory")


def is_inventory_file(path: Path) -> bool:
    name = path.name.lower()
    return path.name in INVENTORY_FILES or any(part in name for part in INVENTORY_NAME_PARTS)

LOW_TARGET_PATTERNS = re.compile(
    r"hollywood english full hd|full action thriller movie in english|free movie|movie library|lifetime|"
    r"based on a true story|true story cinema|christmas movies|how to make studio-quality|best of the best sci-fi movie|"
    r"waves break down a pier|skid kids",
    re.I,
)
UNUSUAL_PREMISE = re.compile(
    r"comatose|hear every thought|stole her body|future knowledge|hid 5 adults|invention|mobile fortress|"
    r"pill-duplicating artifact|unlocks a system|seven sisters|foolish brother|talk to animals|mermaid's tear|sea god|"
    r"300 years|tiny kingdom|wine cellar|black egg|steam?y knight|predicted a ceo",
    re.I,
)
SATURATED_PATTERNS = {
    "hidden_status_identity": r"hidden (?:identity|heir|heiress|princess)|secret billionaire|billionaire heir|poor mechanic|maid.*princess|true identity",
    "rebirth_revenge": r"\breborn\b|dumped|betray|regret|revenge|payback|made him pay|made them beg",
    "fated_werewolf_romance": r"alpha|werewolf|wolf king|lycan|fated|mate",
    "creature_caregiving": r"baby dragon|dragon mother|wolf cubs|abandoned monster|giant.*father|dragon dad|protected.*creature",
    "service_dignity": r"waitress|maid|shoes|barefoot|mocked|humiliated|insulted",
    "contract_hidden_marriage": r"contract marriage|paid.*marry|married.*billionaire|hidden.*wife",
}


def load_candidates(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = list(payload.get("candidates", [])) + list(payload.get("carryover_candidates", []))
    by_id = {}
    for row in rows:
        vid = row.get("video_id")
        if vid:
            by_id[vid] = row
    return list(by_id.values())


def _display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(resolved).replace("\\", "/")


def coverage_index(knowledge_dir: Path, video_ids: list[str]) -> dict[str, list[str]]:
    wanted = set(video_ids)
    coverage = {vid: [] for vid in video_ids}
    for path in sorted(knowledge_dir.rglob("*.md")) + sorted(knowledge_dir.rglob("*.json")):
        if is_inventory_file(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for vid in wanted:
            if vid in text:
                coverage[vid].append(_display_path(path))
    return coverage


def channel_coverage_index(knowledge_dir: Path, channels: list[str]) -> dict[str, list[str]]:
    wanted = {c for c in channels if c and len(c.strip()) > 5}
    coverage = {c: [] for c in wanted}
    for path in sorted(knowledge_dir.rglob("*.md")) + sorted(knowledge_dir.rglob("*.json")):
        if is_inventory_file(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue
        for channel in wanted:
            if channel.lower() in text:
                coverage[channel].append(_display_path(path))
    return coverage


def classify(row: dict[str, Any]) -> dict[str, Any]:
    text = " ".join(str(row.get(key) or "") for key in ("exact_title", "search_title", "channel"))
    low_target = bool(LOW_TARGET_PATTERNS.search(text))
    saturated = [name for name, pattern in SATURATED_PATTERNS.items() if re.search(pattern, text, re.I)]
    unusual = bool(UNUSUAL_PREMISE.search(text))
    duration = row.get("duration_seconds") or row.get("duration_seconds_search") or 0
    views_per_day = float(row.get("views_per_day_estimate") or 0)
    subs = row.get("subscriber_count")
    novelty = 3.0
    if unusual:
        novelty += 2.0
    if re.search(r"system|artifact|cultivation|mobile fortress|infinite evolution", text, re.I):
        novelty += 1.0
    novelty -= min(2.0, len(saturated) * 0.7)
    if low_target:
        novelty -= 2.0
    novelty = max(0.0, min(6.0, novelty))
    sub_bonus = 15 if (subs is not None and subs < 5000) else 10 if (subs is not None and subs < 30000) else 5 if (subs is not None and subs < 100000) else 0
    duration_bonus = 5 if 900 <= duration <= 7200 else 2 if duration >= 300 else 0
    discovery = math.log10(max(views_per_day, 1)) * 10
    priority = discovery + sub_bonus + duration_bonus + novelty * 6 - (12 if low_target else 0)
    return {
        "target_fit": "low" if low_target else "unclear_or_ai_animation",
        "saturated_mechanisms": saturated,
        "unusual_premise_marker": unusual,
        "novelty_heuristic_0_to_6": round(novelty, 2),
        "priority_score": round(priority, 1),
    }


def dedupe(candidates_path: Path, knowledge_dir: Path) -> dict[str, Any]:
    rows = load_candidates(candidates_path)
    ids = [row["video_id"] for row in rows]
    coverage = coverage_index(knowledge_dir, ids)
    channel_coverage = channel_coverage_index(knowledge_dir, [str(row.get("channel") or "") for row in rows])
    output_rows = []
    for row in rows:
        vid = row["video_id"]
        paths = coverage.get(vid, [])
        media_evidence = (ROOT / "evidence" / "media" / vid / f"{vid}.media_summary.json").exists()
        channel = str(row.get("channel") or "")
        channel_paths = channel_coverage.get(channel, [])
        if paths:
            level = "dedicated_or_comparative_report"
        elif media_evidence:
            level = "partial_media_evidence_only"
        elif channel_paths:
            level = "channel_covered_exact_video_uncovered"
        else:
            level = "uncovered"
        classified = classify(row)
        if level == "channel_covered_exact_video_uncovered":
            classified["priority_score"] = round(classified["priority_score"] - 8.0, 1)
        record = {
            "video_id": vid,
            "title": row.get("exact_title") or row.get("search_title"),
            "channel": row.get("channel"),
            "channel_id": row.get("channel_id"),
            "subscriber_count": row.get("subscriber_count"),
            "upload_date": row.get("upload_date"),
            "duration_seconds": row.get("duration_seconds") or row.get("duration_seconds_search"),
            "views": row.get("total_views") or row.get("search_views"),
            "views_per_day_estimate": row.get("views_per_day_estimate"),
            "candidate_strength": row.get("candidate_strength"),
            "coverage_level": level,
            "coverage_paths": paths,
            "channel_coverage_paths": channel_paths[:8],
            **classified,
        }
        output_rows.append(record)
    output_rows.sort(key=lambda row: (-row["priority_score"], -(row.get("views_per_day_estimate") or 0)))
    return {
        "evidence_warning": "Public discovery metadata and repository-coverage dedupe only; not CTR, retention, or creative-quality causality.",
        "inventory_rule": "Mention in recent-breakout-candidates or queue/inventory files is not treated as coverage.",
        "total_candidates": len(output_rows),
        "uncovered_count": sum(row["coverage_level"] == "uncovered" for row in output_rows),
        "rows": output_rows,
    }


def resolve_cli_path(path: Path, cwd: Path | None = None) -> Path:
    if path.is_absolute():
        return path
    base = cwd or Path.cwd()
    return (base / path).resolve()


def write_markdown(report: dict[str, Any], path: Path) -> None:
    lines = [
        "# Fresh breakout dedupe report",
        "",
        report["evidence_warning"],
        "",
        "Inventory/queue mentions are excluded from coverage. `dedicated_or_comparative_report` means the exact video ID appears in a non-inventory market report; it does not prove exhaustive minute-by-minute coverage.",
        "",
        "## Highest-priority uncovered leads",
        "",
        "| priority | video | channel | subs | views/day | duration | novelty | saturated | title |",
        "|---:|---|---|---:|---:|---:|---:|---|---|",
    ]
    uncovered = [row for row in report["rows"] if row["coverage_level"] == "uncovered" and row.get("candidate_strength") == "strong_lead"]
    for row in uncovered[:60]:
        duration = (row.get("duration_seconds") or 0) / 60
        title = str(row.get("title") or "").replace("|", "/")
        lines.append(
            f"| {row['priority_score']:.1f} | `{row['video_id']}` | {row.get('channel') or ''} | {row.get('subscriber_count')} | "
            f"{row.get('views_per_day_estimate') or 0:.0f} | {duration:.0f}m | {row['novelty_heuristic_0_to_6']:.1f} | "
            f"{', '.join(row['saturated_mechanisms']) or '—'} | {title} |"
        )
    channel_covered = [row for row in report["rows"] if row["coverage_level"] == "channel_covered_exact_video_uncovered"]
    if channel_covered:
        lines.extend(["", "## Exact-video uncovered, channel already covered", "", "These are not clean uncovered mechanisms. They may still be useful as within-channel comparators, but they should not outrank genuinely new channels/mechanisms.", "", "| priority | video | channel | views/day | title |", "|---:|---|---|---:|---|"])
        for row in channel_covered[:30]:
            title = str(row.get("title") or "").replace("|", "/")
            lines.append(f"| {row['priority_score']:.1f} | `{row['video_id']}` | {row.get('channel') or ''} | {row.get('views_per_day_estimate') or 0:.0f} | {title} |")
    lines.extend(["", "## Coverage counts", "", "| level | count |", "|---|---:|"])
    counts = {}
    for row in report["rows"]:
        counts[row["coverage_level"]] = counts.get(row["coverage_level"], 0) + 1
    for key, count in sorted(counts.items()):
        lines.append(f"| {key} | {count} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=ROOT / "data/processed/recent_breakout_candidates.json")
    parser.add_argument("--knowledge-dir", type=Path, default=ROOT / "knowledge/market")
    parser.add_argument("--output", type=Path, default=ROOT / "data/processed/fresh_breakout_dedupe_report.json")
    parser.add_argument("--markdown", type=Path, default=ROOT / "knowledge/market/fresh-breakout-dedupe-report.md")
    args = parser.parse_args()
    knowledge_dir = resolve_cli_path(args.knowledge_dir)
    report = dedupe(args.candidates, knowledge_dir)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(report, args.markdown)
    top = [row for row in report["rows"] if row["coverage_level"] == "uncovered" and row.get("candidate_strength") == "strong_lead"][:12]
    print(json.dumps({
        "total": report["total_candidates"],
        "uncovered": report["uncovered_count"],
        "top": [{"video_id": row["video_id"], "priority_score": row["priority_score"], "channel": row["channel"], "title": row["title"]} for row in top],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

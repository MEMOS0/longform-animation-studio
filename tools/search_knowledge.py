#!/usr/bin/env python3
"""Search the repository's production-intelligence knowledge base.

This is a navigation aid for agents, not a replacement for reading the linked evidence. Results are
line-cited chunks from market/craft/thumbnail doctrine and the operating skill.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_-]{2,}")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "when", "then", "than", "are", "not",
    "use", "used", "using", "story", "stories", "film", "movie", "video", "works", "work", "must", "should",
    "evidence", "validator", "doctrine", "integrity", "before", "after", "rather", "through", "their", "they",
}


def tokens(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def knowledge_files(root: Path = ROOT, include_index: bool = False) -> list[Path]:
    patterns = [
        "knowledge/market/*.md",
        "knowledge/craft/*.md",
        "knowledge/thumbnails/*.md",
        ".devin/skills/longform-animation-studio/SKILL.md",
    ]
    files: list[Path] = []
    for pattern in patterns:
        files.extend(root.glob(pattern))
    return sorted(path for path in files if path.is_file() and (include_index or path.name != "production-validator-index.md"))


def chunks_for_file(path: Path, root: Path = ROOT) -> list[dict]:
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    sections: list[tuple[str, int, list[str]]] = []
    heading = path.stem.replace("-", " ")
    start = 1
    current: list[str] = []
    for number, line in enumerate(lines, 1):
        if re.match(r"^#{1,3}\s+", line):
            if current:
                sections.append((heading, start, current))
            heading = line.lstrip("#").strip() or heading
            start = number
            current = [line]
        else:
            current.append(line)
    if current:
        sections.append((heading, start, current))

    chunks: list[dict] = []
    for section_heading, section_start, section_lines in sections:
        buf: list[str] = []
        buf_start = section_start
        size = 0

        def flush(end_line: int) -> None:
            nonlocal buf, buf_start, size
            text = chr(10).join(buf).strip()
            if len(text) >= 80:
                chunks.append({
                    "file": str(path.relative_to(root)),
                    "heading": section_heading,
                    "line_start": buf_start,
                    "line_end": end_line,
                    "text": text,
                })
            buf, size = [], 0

        for offset, line in enumerate(section_lines):
            line_number = section_start + offset
            if buf and (size + len(line) > 1400 or len(buf) >= 80):
                flush(line_number - 1)
                buf_start = line_number
            buf.append(line)
            size += len(line) + 1
        if buf:
            flush(section_start + len(section_lines) - 1)
    return chunks


def build_index(root: Path = ROOT, include_index: bool = False) -> tuple[list[dict], dict[str, float]]:
    chunks: list[dict] = []
    for path in knowledge_files(root, include_index):
        chunks.extend(chunks_for_file(path, root))
    df: defaultdict[str, int] = defaultdict(int)
    for chunk in chunks:
        chunk["token_counts"] = Counter(tokens(chunk["text"] + " " + chunk["heading"] + " " + chunk["file"]))
        for token in chunk["token_counts"]:
            df[token] += 1
    total = max(1, len(chunks))
    idf = {token: math.log((1 + total) / (1 + count)) + 1.0 for token, count in df.items()}
    return chunks, idf


def search(query: str, limit: int = 8, root: Path = ROOT, unique_files: bool = True, include_index: bool = False) -> list[dict]:
    query_tokens = list(dict.fromkeys(tokens(query)))
    if not query_tokens:
        return []
    chunks, idf = build_index(root, include_index)
    exact = " ".join(query_tokens)
    scored: list[tuple[float, dict]] = []
    for chunk in chunks:
        counts = chunk["token_counts"]
        score = 0.0
        matched: list[str] = []
        for token in query_tokens:
            count = counts.get(token, 0)
            if count:
                matched.append(token)
                score += (1.0 + math.log(count)) * idf.get(token, 1.0)
        if not matched:
            continue
        coverage = len(matched) / len(query_tokens)
        score *= 0.35 + 0.65 * coverage
        lower = chunk["text"].lower()
        if exact in lower:
            score += 2.5
        if any(token in chunk["heading"].lower() for token in matched):
            score += 0.8
        scored.append((score, {**chunk, "score": round(score, 3), "matched_terms": matched}))
    scored.sort(key=lambda item: item[0], reverse=True)
    results: list[dict] = []
    seen_files: set[str] = set()
    for _, chunk in scored:
        if unique_files and chunk["file"] in seen_files:
            continue
        seen_files.add(chunk["file"])
        clean = dict(chunk)
        clean.pop("token_counts", None)
        clean["snippet"] = re.sub(r"\s+", " ", clean["text"])[:420]
        clean.pop("text", None)
        results.append(clean)
        if len(results) >= limit:
            break
    return results


def render(results: list[dict]) -> str:
    lines: list[str] = []
    for index, row in enumerate(results, 1):
        lines.append(f"{index}. {row['file']}:{row['line_start']}-{row['line_end']} — {row['heading']} (score {row['score']})")
        lines.append(f"   {row['snippet']}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--allow-multiple-per-file", action="store_true")
    parser.add_argument("--include-index", action="store_true", help="include the generated production-validator table")
    args = parser.parse_args()
    results = search(args.query, args.limit, unique_files=not args.allow_multiple_per_file, include_index=args.include_index)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(render(results))


if __name__ == "__main__":
    main()

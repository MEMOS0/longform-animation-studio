"""Quality heuristics for machine-generated transcript evidence."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

_NON_SPEECH = {"music", "oh", "no", "hey", "ha", "ah", "aah", "aaah", "aaaah", "yeah", "wow", "ooh"}


_CJK_RE = r"[㐀-䶿一-鿿぀-ヿ가-힯]"


def is_low_information_interjection(text: str) -> bool:
    normalized = " ".join(str(text).lower().split()).strip(" .!?")
    if not normalized:
        return True
    if re.search(_CJK_RE, normalized):
        compact = re.sub(r"[\s,.!?;:'\"-]+", "", normalized)
        return len(compact) > 1 and len(set(compact)) == 1
    if normalized in _NON_SPEECH:
        return True
    if re.fullmatch(r"(a+|o+|h+)[ah]*", normalized):
        return True
    tokens = re.findall(r"[a-z]+", normalized)
    return bool(tokens) and all(token in _NON_SPEECH for token in tokens)


def transcript_tokens(text: str) -> list[str]:
    value = str(text).lower()
    latin = re.findall(r"[a-z']+", value)
    cjk = []
    for match in re.finditer(_CJK_RE + "+", value):
        previous = None
        for char in match.group(0):
            if char != previous:
                cjk.append(char)
            previous = char
    return latin + cjk


def substantive_transcript_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [row for row in rows if not is_low_information_interjection(str(row.get("text", "")))]


def assess_machine_transcript(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Estimate whether machine transcript rows are usable dialogue evidence.

    Whisper-style models can hallucinate dense short exclamations over near-wordless
    action or music. Pure interjections are first removed from dialogue-evidence
    consideration; repetition/diversity heuristics then decide whether the remaining
    rows are reliable enough to merge into timelines.
    """
    if not rows:
        return {"status": "empty", "dialogue_evidence_reliable": False, "cue_count": 0, "flags": ["empty_transcript"]}

    duration_minutes = max(float(row.get("end", 0.0)) for row in rows) / 60.0
    substantive = substantive_transcript_rows(rows)
    if not substantive:
        return {
            "status": "low_confidence_machine_transcript",
            "dialogue_evidence_reliable": False,
            "cue_count": len(rows),
            "substantive_cue_count": 0,
            "flags": ["no_substantive_dialogue"],
        }

    texts = [" ".join(str(row.get("text", "")).lower().split()) for row in substantive]
    tokenized = [transcript_tokens(text) for text in texts]
    all_words = [word for tokens in tokenized for word in tokens]
    cue_count = len(substantive)
    line_counts = Counter(texts)
    cues_per_minute = cue_count / max(duration_minutes, 0.1)
    words_per_cue = len(all_words) / cue_count
    unique_line_ratio = len(line_counts) / cue_count
    top_line_share = line_counts.most_common(1)[0][1] / cue_count
    short_cue_ratio = sum(1 for tokens in tokenized if 0 < len(tokens) <= 2) / cue_count
    vocabulary_diversity = len(set(all_words)) / max(len(all_words), 1)

    flags = []
    if len(all_words) < 25 or cue_count < 8:
        flags.append("insufficient_substantive_dialogue")
    if words_per_cue < 3.0 and short_cue_ratio > 0.55:
        flags.append("repetitive_short_exclamations")
    if unique_line_ratio < 0.5 and cues_per_minute > 5.0:
        flags.append("low_diversity_high_density")
    if top_line_share > 0.35 and words_per_cue < 4.0:
        flags.append("dominant_repeated_line")

    reliable = not flags
    return {
        "status": "usable_machine_evidence" if reliable else "low_confidence_machine_transcript",
        "dialogue_evidence_reliable": reliable,
        "cue_count": len(rows),
        "substantive_cue_count": cue_count,
        "cues_per_minute": round(cues_per_minute, 4),
        "words_per_cue": round(words_per_cue, 4),
        "unique_line_ratio": round(unique_line_ratio, 4),
        "top_line_share": round(top_line_share, 4),
        "short_cue_ratio": round(short_cue_ratio, 4),
        "vocabulary_diversity": round(vocabulary_diversity, 4),
        "flags": flags,
    }

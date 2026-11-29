"""Descriptive sound-arc summarization for second-resolution evidence timelines.

The classifications here are descriptive craft observations, not retention or emotional
causality claims. They compare each 10-second window with the same video's own median
so different mixes can be inspected on a relative scale.
"""
from __future__ import annotations

import statistics
from typing import Any


def _median(rows: list[dict[str, Any]], key: str, default: float = 0.0) -> float:
    values = [float(row.get(key, 0.0) or 0.0) for row in rows]
    return statistics.median(values) if values else default


def classify_sound_window(row: dict[str, Any], medians: dict[str, float]) -> str:
    words = float(row.get("dialogue_word_count", 0.0) or 0.0)
    rms = float(row.get("audio_rms_mean", 0.0) or 0.0)
    onset = float(row.get("audio_onsets_per_second", 0.0) or 0.0)
    silence = float(row.get("audio_silence_ratio", 0.0) or 0.0)

    median_words = medians["dialogue_word_count"]
    median_rms = medians["audio_rms_mean"]
    median_onset = medians["audio_onsets_per_second"]
    median_silence = medians["audio_silence_ratio"]

    low_words = words <= max(3.0, median_words * 0.35)
    dense_words = words >= max(8.0, median_words * 0.75)
    loud_or_attack_dense = (median_rms > 0 and rms >= median_rms) or (median_onset > 0 and onset >= median_onset)

    if low_words and loud_or_attack_dense:
        return "action_or_event_dense"
    if dense_words and rms <= median_rms * 1.15:
        return "dialogue_forward"
    if median_silence > 0 and silence >= median_silence * 1.25 and words <= max(5.0, median_words * 0.8):
        return "sparse_reconsolidation"
    return "mixed"


def summarize_sound_arc(timeline: list[dict[str, Any]], dialogue_evidence_available: bool | None = None) -> dict[str, Any]:
    rows = [row for row in timeline if "audio_rms_mean" in row]
    if not rows:
        return {"available": False, "dialogue_evidence_available": False, "mode_seconds": {}, "segments": [], "onset_peaks": [], "loudness_peaks": [], "quiet_dense_dialogue": []}
    if dialogue_evidence_available is None:
        dialogue_evidence_available = any(float(row.get("dialogue_word_count", 0.0) or 0.0) > 0 or row.get("dialogue_text") for row in rows)

    medians = {
        key: _median(rows, key)
        for key in ("dialogue_word_count", "audio_rms_mean", "audio_onsets_per_second", "audio_silence_ratio")
    }
    classified = []
    for row in rows:
        mode = classify_sound_window(row, medians)
        classified.append((row, mode))

    mode_seconds: dict[str, int] = {}
    segments = []
    current_mode = None
    current_rows: list[dict[str, Any]] = []

    def flush() -> None:
        nonlocal current_rows, current_mode
        if not current_rows or current_mode is None:
            return
        start = int(current_rows[0].get("start", 0))
        end = int(current_rows[-1].get("end", start + 10))
        if end - start >= 20:
            segments.append({
                "start": start,
                "end": end,
                "duration_seconds": end - start,
                "mode": current_mode,
                "mean_dialogue_words": round(sum(float(r.get("dialogue_word_count", 0.0) or 0.0) for r in current_rows) / len(current_rows), 3),
                "mean_rms": round(sum(float(r.get("audio_rms_mean", 0.0) or 0.0) for r in current_rows) / len(current_rows), 5),
                "mean_onsets_per_second": round(sum(float(r.get("audio_onsets_per_second", 0.0) or 0.0) for r in current_rows) / len(current_rows), 3),
                "mean_silence_ratio": round(sum(float(r.get("audio_silence_ratio", 0.0) or 0.0) for r in current_rows) / len(current_rows), 4),
            })
        current_rows = []

    for row, mode in classified:
        duration = max(0, int(row.get("end", 0)) - int(row.get("start", 0)))
        mode_seconds[mode] = mode_seconds.get(mode, 0) + duration
        if mode != current_mode:
            flush()
            current_mode = mode
        current_rows.append(row)
    flush()

    def peak(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "start": int(row.get("start", 0)),
            "end": int(row.get("end", 0)),
            "rms_mean": round(float(row.get("audio_rms_mean", 0.0) or 0.0), 5),
            "onsets_per_second": round(float(row.get("audio_onsets_per_second", 0.0) or 0.0), 3),
            "silence_ratio": round(float(row.get("audio_silence_ratio", 0.0) or 0.0), 4),
            "dialogue_word_count": int(row.get("dialogue_word_count", 0) or 0),
            "dialogue_excerpt": str(row.get("dialogue_text", ""))[:160],
        }

    onset_peaks = [peak(row) for row in sorted(rows, key=lambda r: float(r.get("audio_onsets_per_second", 0.0) or 0.0), reverse=True)[:5]]
    loudness_peaks = [peak(row) for row in sorted(rows, key=lambda r: float(r.get("audio_rms_mean", 0.0) or 0.0), reverse=True)[:5]]
    dense = [row for row in rows if float(row.get("dialogue_word_count", 0.0) or 0.0) >= max(8.0, medians["dialogue_word_count"] * 0.75)]

    def quiet_sort_key(row: dict[str, Any]) -> float:
        value = row.get("audio_rms_mean")
        return 999.0 if value is None else float(value)

    quiet_dense = [peak(row) for row in sorted(dense, key=quiet_sort_key)[:5]]

    if not dialogue_evidence_available:
        mode_seconds = {}
        segments = []
        quiet_dense = []

    return {
        "available": True,
        "dialogue_evidence_available": bool(dialogue_evidence_available),
        "window_count": len(rows),
        "mode_seconds": mode_seconds,
        "segments": segments,
        "onset_peaks": onset_peaks,
        "loudness_peaks": loudness_peaks,
        "quiet_dense_dialogue": quiet_dense,
        "classification_note": "Relative descriptive craft categories; not retention, emotional, or causal audience-response evidence. Dialogue-dependent modes require subtitle/dialogue evidence.",
    }

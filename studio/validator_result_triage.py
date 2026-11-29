"""Triage production-validator output into an actionable revision order.

Validators are creative warning systems, not audience-response predictors. This module does not
decide whether a warning is correct; it separates applicable warnings from non-applicable noise and
ranks mechanism-specific warnings by explicit premise overlap so agents revise the most relevant
craft problems first instead of scanning a flat wall of validator output.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TOKEN_RE = re.compile(r"[a-z][a-z0-9]+")
GENERIC_VALIDATOR_TOKENS = {
    "integrity", "intelligence", "evaluate", "evaluation", "checks", "validator", "scene", "scenes", "story", "film", "ending",
    "power", "care", "romance", "family", "creature", "institutional", "public", "hidden", "consent", "autonomy", "repair", "restoration",
    "protection", "labor", "reversal", "humiliation", "extraction", "compressed", "dignity", "economic", "craft", "vindication", "testimony", "survival", "system",
}
PREMISE_SKIP_KEYS = {"schema_version", "generated_at", "premise_id"}
PREMISE_SKIP_KEY_FRAGMENTS = ("evidence", "research", "reference", "provenance", "source", "citation", "failure_intelligence", "doctrine")


STOPWORD_TOKENS = {
    "about", "after", "again", "against", "before", "being", "because", "becomes", "between", "cannot", "choice", "could",
    "does", "each", "either", "every", "exact", "final", "first", "from", "have", "into", "just", "make", "making", "more",
    "must", "never", "only", "rather", "requires", "same", "should", "than", "that", "their", "them", "then", "there", "these",
    "they", "this", "through", "when", "where", "while", "with", "without", "work", "works", "would",
}




BROAD_CRAFT_KEYS = {
    "agency_intelligence", "board_prompt_dependency_integrity", "channel_contract_fit", "character_psychology_integrity",
    "dialogue_craft", "dialogue_power_turns", "edit_hook_causality", "emotional_retention_loops", "full_runtime_pacing",
    "lighting_color_arc", "production_lane_allocation", "screenplay_prose_integrity", "shot_semantic_coverage",
    "sound_design_quality", "sound_envelope_planning", "sound_music_arc", "storyboard_continuity_dependencies",
    "storyboard_pacing", "time_jump_reorientation", "visual_causality", "visual_causality_continuity", "visual_sound_export_consistency",
}




def default_validator_index_path() -> Path:
    return Path(__file__).resolve().parents[1] / "data" / "processed" / "validator_index.json"


def load_validator_rows(index_path: str | Path | None = None) -> list[dict[str, Any]]:
    path = Path(index_path) if index_path else default_validator_index_path()
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("rows", []) if isinstance(data, dict) else []


def _warning_list(value: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    for field in ("warnings", "project_warnings"):
        raw = value.get(field) or []
        if isinstance(raw, str):
            raw = [raw]
        warnings.extend(str(item) for item in raw if item)
    return warnings


def _is_applicable(value: dict[str, Any]) -> bool:
    if "applies" in value:
        return bool(value.get("applies"))
    if "applicable" in value:
        return bool(value.get("applicable"))
    return True


def _flatten_text(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(
            _flatten_text(v)
            for k, v in value.items()
            if k not in PREMISE_SKIP_KEYS and not any(fragment in str(k).lower() for fragment in PREMISE_SKIP_KEY_FRAGMENTS)
        )
    if isinstance(value, list):
        return " ".join(_flatten_text(item) for item in value)
    return str(value or "")


def _tokens(text: str) -> set[str]:
    return {token for token in TOKEN_RE.findall(text.lower()) if len(token) >= 4 and token not in STOPWORD_TOKENS}


def _corpus_token_df(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        text = " ".join(str(row.get(field) or "") for field in ("key", "docstring", "craft_rule", "domain"))
        for token in _tokens(text.replace("_", " ")):
            counts[token] = counts.get(token, 0) + 1
    return counts


def _validator_relevance(row: dict[str, Any], premise_tokens: set[str], corpus_df: dict[str, int] | None = None) -> tuple[str, list[str]]:
    domain = str(row.get("domain") or "")
    key = str(row.get("key") or "")
    if not premise_tokens:
        return "core", []
    key_tokens = {token for token in _tokens(key.replace("_", " ")) if token not in GENERIC_VALIDATOR_TOKENS}
    direct_all = sorted(key_tokens & premise_tokens)
    corpus_df = corpus_df or {}
    distinctive_direct = [token for token in direct_all if corpus_df.get(token, 0) <= 7]
    if distinctive_direct:
        return "core", distinctive_direct
    if key in BROAD_CRAFT_KEYS:
        return "core", []
    rule_text = " ".join(str(row.get(field) or "") for field in ("docstring", "craft_rule", "domain"))
    rule_tokens = {token for token in _tokens(rule_text) if token not in GENERIC_VALIDATOR_TOKENS}
    overlap_all = sorted(rule_tokens & premise_tokens)
    overlap = [token for token in overlap_all if corpus_df.get(token, 0) <= 7]
    if distinctive_direct or len(overlap) >= 2:
        return "contextual", (distinctive_direct or overlap)[:8]
    if direct_all or overlap_all:
        return "contextual", (direct_all or overlap_all)[:8]
    domain_tokens = {token for token in _tokens(domain.replace("/", " ")) if token not in GENERIC_VALIDATOR_TOKENS}
    domain_overlap = sorted(domain_tokens & premise_tokens)
    if domain_overlap:
        return "contextual", domain_overlap
    return "low_context", overlap[:4]


def triage_validator_results(result: dict[str, Any], index_path: str | Path | None = None, premise: dict[str, Any] | None = None) -> dict[str, Any]:
    rows = load_validator_rows(index_path)
    premise_tokens = _tokens(_flatten_text(premise or {}))
    corpus_df = _corpus_token_df(rows)
    evaluated: list[dict[str, Any]] = []
    missing: list[str] = []

    for row in rows:
        key = row.get("key")
        value = result.get(key)
        if not key or not isinstance(value, dict):
            if key:
                missing.append(key)
            continue
        warnings = _warning_list(value)
        applicable = _is_applicable(value)
        relevance, overlap = _validator_relevance(row, premise_tokens, corpus_df)
        evaluated.append(
            {
                "key": key,
                "domain": row.get("domain", ""),
                "applicable": applicable,
                "relevance": relevance,
                "premise_overlap_tokens": overlap,
                "score_0_to_1": value.get("score_0_to_1"),
                "warning_count": len(warnings),
                "warnings": warnings,
            }
        )

    applicable_rows = [row for row in evaluated if row["applicable"]]
    attention_rows = [row for row in applicable_rows if row["warning_count"]]
    passing_rows = [row for row in applicable_rows if not row["warning_count"]]
    relevance_rank = {"core": 0, "contextual": 1, "low_context": 2}
    attention_rows.sort(key=lambda row: (relevance_rank.get(row["relevance"], 1), -row["warning_count"], row["key"]))
    passing_rows.sort(key=lambda row: (relevance_rank.get(row["relevance"], 1), row["key"]))

    def compact(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "key": row["key"],
            "domain": row["domain"],
            "relevance": row["relevance"],
            "premise_overlap_tokens": row["premise_overlap_tokens"],
            "score_0_to_1": row["score_0_to_1"],
            "warning_count": row["warning_count"],
            "first_warning": row["warnings"][0] if row["warnings"] else "",
        }

    return {
        "validator_count": len(rows),
        "evaluated_count": len(evaluated),
        "missing_validator_count": len(missing),
        "missing_validator_keys": missing,
        "applicable_count": len(applicable_rows),
        "not_applicable_count": len(evaluated) - len(applicable_rows),
        "attention_count": len(attention_rows),
        "passing_applicable_count": len(passing_rows),
        "attention_validators": [compact(row) for row in attention_rows],
        "passing_applicable_keys": [row["key"] for row in passing_rows],
        "reading_order": [row["key"] for row in attention_rows] + [row["key"] for row in passing_rows],
        "relevance_counts": {
            relevance: sum(1 for row in applicable_rows if row["relevance"] == relevance)
            for relevance in ("core", "contextual", "low_context")
        },
        "craft_rule": "Revise applicable core/contextual warnings first. Low-context mechanism warnings are not proof of failure and may reflect an incomplete premise summary; non-applicable validators are context noise. Passing validators are not audience-response predictions.",
    }

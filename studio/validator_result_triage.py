"""Triage production-validator output into an actionable revision order.

Validators are creative warning systems, not audience-response predictors. This module does not
decide whether a warning is correct; it separates applicable warnings from non-applicable noise so
agents revise the underlying craft problem instead of scanning a flat wall of validator output.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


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


def triage_validator_results(result: dict[str, Any], index_path: str | Path | None = None) -> dict[str, Any]:
    rows = load_validator_rows(index_path)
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
        evaluated.append(
            {
                "key": key,
                "domain": row.get("domain", ""),
                "applicable": applicable,
                "score_0_to_1": value.get("score_0_to_1"),
                "warning_count": len(warnings),
                "warnings": warnings,
            }
        )

    applicable_rows = [row for row in evaluated if row["applicable"]]
    attention_rows = [row for row in applicable_rows if row["warning_count"]]
    passing_rows = [row for row in applicable_rows if not row["warning_count"]]
    attention_rows.sort(key=lambda row: (-row["warning_count"], row["key"]))

    return {
        "validator_count": len(rows),
        "evaluated_count": len(evaluated),
        "missing_validator_count": len(missing),
        "missing_validator_keys": missing,
        "applicable_count": len(applicable_rows),
        "not_applicable_count": len(evaluated) - len(applicable_rows),
        "attention_count": len(attention_rows),
        "passing_applicable_count": len(passing_rows),
        "attention_validators": [
            {
                "key": row["key"],
                "domain": row["domain"],
                "score_0_to_1": row["score_0_to_1"],
                "warning_count": row["warning_count"],
                "first_warning": row["warnings"][0] if row["warnings"] else "",
            }
            for row in attention_rows
        ],
        "passing_applicable_keys": [row["key"] for row in passing_rows],
        "reading_order": [row["key"] for row in attention_rows] + [row["key"] for row in passing_rows],
        "craft_rule": "Revise applicable warnings first. Non-applicable validators are context noise, not evidence of failure; passing validators are not audience-response predictions.",
    }

#!/usr/bin/env python3
"""Build a machine/human-readable index of production validators.

The index is a navigation layer for agent handoff, not a claim that validators
predict performance. It extracts wiring from studio/production.py and static
craft rules/docstrings from validator modules.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _first_paragraph(doc: str) -> str:
    lines = [line.strip() for line in (doc or "").splitlines()]
    out = []
    for line in lines:
        if not line and out:
            break
        if line:
            out.append(line)
    return " ".join(out)


def _literal_craft_rule(tree: ast.AST) -> str:
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if isinstance(key, ast.Constant) and key.value == "craft_rule" and isinstance(value, ast.Constant) and isinstance(value.value, str):
                    return value.value
    return ""


def validator_rows() -> list[dict]:
    prod = (ROOT / "studio" / "production.py").read_text(encoding="utf-8")
    rows = []
    pairs = re.findall(r'"([a-z0-9_]+)"\s*:\s*(evaluate_[a-z0-9_]+)\(', prod)
    for key, func in sorted(dict.fromkeys(pairs)):
        imp = re.search(rf"from \.([a-z0-9_]+) import {func}\b", prod)
        module = imp.group(1) if imp else key
        path = ROOT / "studio" / f"{module}.py"
        doc = ""
        craft_rule = ""
        if path.exists():
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text)
            doc = _first_paragraph(ast.get_docstring(tree) or "")
            craft_rule = _literal_craft_rule(tree)
        domain = "general"
        for name, pattern in [
            ("creature/fantasy", r"creature|dragon|monster|mermaid|wolf|werewolf|vampire|animal|guardian|deep_time|folk|curse|chosen_bond"),
            ("family/kinship/care", r"family|child|kinship|care|nanny|elder|guardian|parent|coparent|adoption"),
            ("identity/status/romance", r"identity|romance|marriage|incognito|disguised|hidden|appearance|transformation|taboo|age_gap|bl_power"),
            ("institution/procedure/economy", r"civic|institution|education|service|labor|economic|company|venture|artifact|resource|provenance|archive|handwriting"),
            ("survival/world/format", r"survival|vehicle|cozy|compressed|compound|format|closure|meaning|relational|spatial|serial|anthology"),
        ]:
            if re.search(pattern, key):
                domain = name
                break
        rows.append({
            "key": key,
            "function": func,
            "module": f"studio/{module}.py",
            "domain": domain,
            "docstring": doc,
            "craft_rule": craft_rule,
        })
    return rows


def main() -> None:
    rows = validator_rows()
    payload = {
        "purpose": "Navigation index for reusable creative warning validators. These are advisory craft gates, not performance predictors.",
        "validator_count": len(rows),
        "rows": rows,
    }
    out = ROOT / "data" / "processed" / "validator_index.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Production validator index",
        "",
        "These validators are creative warning systems, not audience/CTR/retention predictors. Use them after choosing a mechanism; do not stack every validator onto every story.",
        "",
        "| validator | domain | craft rule/evidence summary |",
        "|---|---|---|",
    ]
    for row in rows:
        summary = row["craft_rule"] or row["docstring"] or "—"
        summary = summary.replace("|", "/")
        if len(summary) > 260:
            summary = summary[:257].rstrip() + "…"
        lines.append(f"| `{row['key']}` | {row['domain']} | {summary} |")
    (ROOT / "knowledge" / "craft" / "production-validator-index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"validators": len(rows), "output": str(out)}))


if __name__ == "__main__":
    main()

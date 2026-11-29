"""Creative warnings for humble-labor hidden-power melodrama.

Transparent heuristic, not a performance predictor.
"""
from typing import Any
import re


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def evaluate_humble_labor_hidden_power_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    arch = _text(architecture).lower()
    opening = _text(premise).lower() + "\n" + arch[: max(1, len(arch) // 3)] + "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch[-max(1, len(arch) // 2):] + "\n" + _text(scenes[-max(1, len(scenes) // 3):]).lower()

    labor = bool(re.search(r"farm\w*|cook\w*|clean\w*|househusband|housework|repair\w*|labor|labour|fields?|crop|shovel|servant|caregive\w*|care for|meal", full))
    hidden_power = bool(re.search(r"hidden|secret|conceal\w*|useless|immortal|kung fu|dragon|invincible|master|power|identity|legendary", full))
    misread = bool(re.search(r"useless|coward|trash|humiliat\w*|mock\w*|look down|underestimat\w*|divorce|abandon\w*|disrespect", full))
    if not (labor and hidden_power and misread):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    checks = {
        "concrete_humble_labor_is_visible_early": bool(
            re.search(r"farm\w*|cook\w*|clean\w*|fields?|shovel|meal|housework|repair\w*|care for", opening)
        ),
        "labor_is_care_or_commitment_not_only_degradation": bool(
            re.search(r"for dinner|care for|protect|promise|vow|family|home|parents|daughter|wife|community|choose|content", full)
        ),
        "others_misread_service_as_low_status_or_uselessness": bool(
            re.search(r"useless|coward|trash|just a|mere|humiliat\w*|mock\w*|look down|divorce|abandon", full)
        ),
        "hidden_mastery_is_established_before_public_vindication": bool(
            re.search(r"hidden|conceal\w*|never hid|immortal|kung fu|master|legendary|power|invincible", opening)
        ),
        "power_reveal_is_triggered_by_protection_or_moral_boundary": bool(
            re.search(r"protect|hurt my (?:wife|daughter|family)|save|defend|threat|attack|villain|boundary|reason to", full)
        ),
        "power_has_vow_cost_rule_or_constraint": bool(
            re.search(r"vow|promise|oath|rule|constraint|cannot|must not|disable|sealed|hide|never use|cost|because grandpa asked", full)
        ),
        "reveal_creates_concrete_accountability_not_only_awe": bool(
            re.search(r"arrest|court|expos\w*|defeat|apolog\w*|confess|lose|ruin|justice|evidence|proof|accountability", late)
        ),
        "ending_values_chosen_ordinary_home_or_dignified_autonomy": bool(
            re.search(r"simple farmer|content living|farm work|home|choose|choice|dignif\w*|walked away|key|return|family|ordinary", late)
        ),
        "service_identity_survives_after_status_reveal": bool(
            re.search(r"still (?:cook|farm|care|protect)|simple farmer|home|family|care|ordinary|content|return", late)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Humble-labor hidden-power integrity risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

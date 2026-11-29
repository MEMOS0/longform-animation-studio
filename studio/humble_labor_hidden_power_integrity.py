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


def _ordered_units(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        def sort_key(item: tuple[Any, Any]) -> str:
            return str(item[0])
        return [value for _, value in sorted(value.items(), key=sort_key)]
    return []


def _phase_text(architecture: dict[str, Any], scenes: list[dict[str, Any]], phase: str) -> str:
    opening_keys = ("opening", "inciting", "establish", "first")
    ending_keys = ("ending", "resolution", "final", "climax", "payoff", "future")
    wanted = opening_keys if phase == "opening" else ending_keys
    explicit = "\n".join(_text(value) for key, value in architecture.items() if any(token in key.lower() for token in wanted))
    units: list[Any] = []
    for key in ("sequences", "acts", "episodes", "structure"):
        units.extend(_ordered_units(architecture.get(key)))
    if units:
        count = max(1, len(units) // 3) if phase == "opening" else max(1, len(units) // 2)
        selected = units[:count] if phase == "opening" else units[-count:]
    else:
        selected = []
    scene_count = max(1, len(scenes) // 3) if scenes else 0
    selected_scenes = scenes[:scene_count] if phase == "opening" else scenes[-scene_count:]
    return (explicit + "\n" + _text(selected) + "\n" + _text(selected_scenes)).lower()


def evaluate_humble_labor_hidden_power_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    opening = _text(premise.get("opening_event")).lower() + "\n" + _phase_text(architecture, scenes, "opening")
    late = _phase_text(architecture, scenes, "late")

    labor = bool(re.search(r"farm(?:er|ing|work)?|cook(?:ing)?|clean(?:ing|er)?|househusband|housework|repair\w*|fields?|crop|shovel|servant|caregiver|meal", full))
    hidden_power = bool(re.search(r"hidden (?:power|identity|mastery)|concealed (?:power|identity)|secretly (?:an?|the)?\s*(?:immortal|master|invincible)|useless|hides? (?:his|her|their) power|immortal|kung fu|invincible|legendary master", full))
    misread = bool(re.search(r"useless|coward|trash|humiliat\w*|mock(?:ed|s|ing)?|look(?:ed|s)? down|underestimat\w*|divorce\w*|disrespect\w*", full))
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
            re.search(r"useless|coward|trash|just a|mere|humiliat\w*|mock(?:ed|s|ing)?|look(?:ed|s)? down|divorce\w*|disrespect\w*", full)
        ),
        "hidden_mastery_is_established_before_public_vindication": bool(
            re.search(r"hidden (?:power|identity|mastery)|concealed (?:power|identity)|never hid|hides? (?:his|her|their) power|immortal|kung fu|legendary master|invincible", opening)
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
            re.search(r"simple farmer|content living|farm work|chosen ordinary|go(?:es)? back to (?:cook\w*|farm\w*|care\w*|clean\w*)|dignified autonomy|walked away|key to (?:the )?home|free choice|independent life|ordinary home", late)
        ),
        "service_identity_survives_after_status_reveal": bool(
            re.search(r"still (?:cook\w*|farm\w*|care\w*|clean\w*|protect\w*)|returns? to (?:the )?(?:farm|kitchen|home|work)|continues? (?:cook\w*|farm\w*|care\w*|clean\w*)|simple farmer|ordinary home care|go(?:es)? back to (?:cook\w*|farm\w*|care\w*|clean\w*)|ordinary labor|ordinary labour", late)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Humble-labor hidden-power integrity risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

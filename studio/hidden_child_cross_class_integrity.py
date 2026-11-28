"""Creative warnings for hidden-child, cross-class family-reunion melodrama.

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


def evaluate_hidden_child_cross_class_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    premise_text = _text(premise).lower()
    arch_text = _text(architecture).lower()
    scene_text = _text(scenes).lower()
    full = "\n".join([premise_text, arch_text, scene_text])
    ending_fields = "\n".join(
        _text(architecture.get(key, ""))
        for key in ("ending_payoff", "ending", "resolution", "final_image", "future_image")
    ).lower()
    final_outline_unit = ""
    expected_units = 0
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(value[-1]).lower()
        elif isinstance(value, dict) and value:
            expected_units = max(expected_units, len(value))
            final_outline_unit += "\n" + _text(list(value.values())[-1]).lower()
    final_scene = _text(scenes[-1]).lower() if scenes else ""
    outline_end = ending_fields + "\n" + final_outline_unit
    partial_draft = bool(scenes and expected_units and len(scenes) < expected_units)
    end = (outline_end + "\n" + final_scene).strip() if (not scenes or partial_draft) else final_scene
    opening_premise = "\n".join(
        _text(source.get(key, ""))
        for source in (premise, architecture)
        for key in ("opening_event", "opening", "hook", "inciting_incident", "first_minute", "first_60_seconds")
    ).lower()
    opening = opening_premise + "\n" + arch_text[: max(1, len(arch_text) * 2 // 5)]
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    hidden_child = bool(re.search(r"(?:secret|unknown|illegitimate|love) (?:son|daughter|child)|paternity|biological father|father he never knew|child he never knew|son he never knew|daughter she never knew|own (?:son|daughter|child)|(?:boy|girl|child)[^\n]{0,80}(?:discover\w*|learn\w*|reveal\w*|turns out|actually|really)[^\n]{0,40}(?:his|her) (?:son|daughter|child)|(?:his|her) (?:son|daughter|child)[^\n]{0,80}(?:discover\w*|learn\w*|reveal\w*|turns out|actually|really)[^\n]{0,40}(?:boy|girl|child)|(?:discover\w*|learn\w*|reveal\w*)[^\n]{0,80}(?:boy|girl|child)[^\n]{0,40}(?:is|(?<!pretending )(?<!pretends )to be|turns out to be|actually is|really is)[^\n]{0,20}(?:his|her) (?:son|daughter|child)|hidden (?:son|daughter)|hidden child[^\n]{0,80}(?:father|mother|parent|paternity|heir|family)|(?:father|mother|parent|paternity|heir|family)[^\n]{0,80}hidden child", full))
    family_class = bool(re.search(r"rich|wealthy|poor|class|mansion|village|servant|heir|inheritance|ceo|fianc\w+|family|mother|father", full))
    reunion = bool(re.search(r"reunion|reunite|recognize|reveal|identity|secret|hidden|find|search|return|discover", full))
    if not (hidden_child and family_class and reunion):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    narrative_order = arch_text + "\n" + scene_text
    bond_match = re.search(r"bond(?:s|ed|ing)? with|befriend(?:s|ed|ing)?|care(?:s|d)? for|protect(?:s|ed|ing)?|kindness|helps? (?:the )?(?:boy|girl|child)", narrative_order)
    reveal_match = re.search(r"learn(?:s|ed|ing)?|discover(?:s|ed|ing)?|reveal(?:s|ed|ing)?|identity|paternity|dna|biological", narrative_order)
    ordered_pre_reveal_bond = bool(bond_match and reveal_match and bond_match.start() < reveal_match.start())
    end_flat = re.sub(r"\s+", " ", end)
    broken_departure_vow = bool(
        re.search(r"(?<!never )(?<!never just )(?:breaks|broke|broken|betrayed|violates?)[^\n]{0,30}(?:vow|promise)[^\n]{0,50}(?:never to leave|not to leave|to (?:stay|remain) (?:with|by)|(?:that )?(?:he|she|they) would (?:stay|remain) (?:with|by)|to protect|to care)[^.\n]{0,80}(?:son|daughter|child|boy|girl)", end_flat)
        or re.search(r"(?:breaks|broke|broken|betrayed|violates?)[^\n]{0,30}(?:vow|promise)[^\n]{0,50}(?:and )?(?:left|leaves|leaving)[^.\n]{0,30}(?:his|her|the|their)?\s*(?:son|daughter|child|boy|girl)[^.\n]{0,20}(?:behind|alone|with strangers)", end_flat)
    )
    separated_ending = broken_departure_vow or bool(re.search(r"remaining with strangers|(?<!refuses to )(?<!refused to )(?<!will not )(?<!won't )(?<!never to )(?<!promise to )(?<!promised to )leaves? (?:the )?(?:the |his |her |their )?(?:boy|child|son|daughter) (?:behind|alone|with strangers)|(?<!refuses to )(?<!refused to )(?<!will not )(?<!won't )left (?:the )?(?:the |his |her |their )?(?:boy|child|son|daughter) (?:behind|alone|with strangers)|without (?:the )?(?:boy|child|son|daughter)|goes home alone", end_flat))

    checks = {
        "opening_seeds_cross_class_care_through_concrete_need": bool(
            re.search(r"medicine|sick mother|hospital|ride home|food|meal|clothes|shelter|tuition|school fees|work|job|helping (?:her|his|their) mother|concrete need", opening)
        ),
        "caregiver_bonds_with_child_before_identity_reveal": bool(
            re.search(r"before (?:learning|knowing|discovering)|before the reveal|without knowing|not knowing|sees himself in the child", full) or ordered_pre_reveal_bond
        ),
        "child_has_agency_needs_and_labor_not_only_plot_device": bool(
            re.search(r"child (?:works|helps|asks|chooses|refuses|protects|hides|earns)|helps? (?:his|her) mother|sick mother|school|buys medicine|runs errands|voice|choice", full)
        ),
        "class_difference_is_materialized_in_spaces_objects_and_institutions": bool(
            re.search(r"mansion|village|slum|servant|maid|gate|car|jeep|office|hospital bill|debt|title|inheritance|private school|company|estate|village house|rich|poor", full)
        ),
        "identity_secret_has_procedural_cost_and_reason": bool(
            re.search(r"scandal|inheritance|custody|engagement|fianc\w+|arranged marriage|class shame|protect|safety|job loss|disinherit|secret because|hides? (?:the )?truth|investigat", full)
        ),
        "antagonist_uses_class_gatekeeping_or_family_control": bool(
            re.search(r"bribe|forg\w+|false information|class slur|poor|gold digger|servant|custody threat|evict|arranged|family control|investigator|manipulat|kicked out|not good enough", full)
        ),
        "kinship_reveal_requires_evidence_not_only_resemblance": bool(
            re.search(r"dna|birth certificate|medical record|records|documents|witness|timeline|photograph|investigation|(?<!no )(?<!without )(?<!lacks )proof|(?<!no )(?<!without )(?<!lacks )evidence", full)
        ),
        "recognition_is_emotional_and_material_not_only_biological": bool(
            re.search(r"time with|presence|care|protect|responsibility|school|education|home|medicine|support|provide|shows up|keeps promise", full)
        ),
        "romance_reunion_preserves_child_and_parent_autonomy": bool(
            re.search(r"consent is|gives consent|asks consent|mother decides|child decides|(?:son|daughter|child|mother).{0,30}?(?:agree\w*|choose\w*|decide\w*|accept\w*)[^\n]{0,20}on (?:his|her|their) own terms|(?:son|daughter|child|mother)\W{0,10}(?:returns?|came back|comes back|goes home|went home)[^\n]{0,20}on (?:his|her|their) own terms|freely chooses|chooses freely|chooses to remarry|on (?:her|their) own terms|not property|cannot force|no forced reconciliation|right to refuse|not because of the child", full)
        ),
        "public_or_family_consequences_resolve_class_breach": bool(
            re.search(r"public|family confrontation|expos\w+|legal|custody|inheritance|truth|witnesses|acceptance|consequences|fired|stripped", late)
        ),
        "ending_converts_wealth_into_care_infrastructure_and_shared_family": bool(
            re.search(r"(?:home|school|education|hospital|care|presence|family dinner|chosen family|legal adoption|shared custody|future together).{0,60}(?:child|son|daughter|boy|girl|family)|(?:child|son|daughter|boy|girl|family).{0,60}(?:home|school|education|hospital|care|presence|family dinner|chosen family|legal adoption|shared custody|future together)|child included|wedding.{0,60}(?:child|son|daughter|boy|girl)|(?:child|son|daughter).{0,60}wedding", end_flat) and not separated_ending
        ),
        "care_objects_recur_with_transformed_meaning": bool(
            re.search(r"medicine|clothes|phone|ring|meal|house|song|photograph|letter|toy|schoolbag|mangoes|paper bag|keepsake", full)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Hidden-child cross-class family melodrama risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

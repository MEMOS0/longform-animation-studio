"""Cross-world reciprocal object-exchange integrity checks.

Derived from Velvet Drama hit/medium/low evidence. Creative warnings, not
performance predictions.
"""
from __future__ import annotations

import re
from typing import Any


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_text(v) for v in value)
    return "" if value is None else str(value)


def evaluate_cross_world_object_exchange_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    portal = bool(re.search(r"(?:magical|mysterious|ancient|glowing|blue-light|time) portal|portal (?:to|into|between|opens?)|two worlds|another world|different worlds|ancient world|modern world|time travel|crosses? worlds|otherworldly", full)) or bool(re.search(r"\bportal\b", full) and (re.search(r"medieval|ancient|kingdom|another world|other world|otherworldly", full) or re.search(r"(?:steps?|walks?|goes?|passes?|travels?|crosses?)[^.\n]{0,60}(?:through|across)[^.\n]{0,60}portal|(?:through|across)[^.\n]{0,60}portal[^.\n]{0,100}(?:village|market|town|kingdom)|trades?[^.\n]{0,100}portal", full)))
    ordinary_livelihood = bool(re.search(r"shop|store|market|restaurant|bakery|clinic|pharmacy|farm|business|debt|rent|livelihood", full))
    if not (portal and ordinary_livelihood):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    first_sequences = architecture.get("sequences", [])[:2] if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) else []
    opening = "\n".join([_text(premise), _text(first_sequences), _text(scenes[:2])]).lower()
    ending_parts: list[str] = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_image", "final_act"):
            if key in architecture:
                ending_parts.append(_text(architecture[key]))
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_parts.append(_text(architecture["sequences"][-2:]))
    ending_parts.append(_text(scenes[-2:]))
    ending = "\n".join(ending_parts).lower() or full[-max(1, len(full) // 4):]
    scene_texts = [_text(scene).lower() for scene in scenes]
    outbound_exchange = bool(re.search(r"(?:sends?|sent|gives?|gave|brings?|brought)[\s\S]{0,100}(?:food|water|medicine|supplies|bread|object)", full))
    inbound_exchange = bool(re.search(r"(?:in return|comes? back|gives? back|brings? back|sends? back)[\s\S]{0,120}(?:coin|artifact|proof|payment|value)|(?:coin|artifact|proof|payment)[\s\S]{0,120}(?:in return|comes? back|gives? back|pays? .*debt)", full))
    experiment_scenes = sum(bool(re.search(r"portal|transfer|send|test|experiment|failed|modify|modified|try again", scene_text)) for scene_text in scene_texts)
    care_match = re.search(r"food|water|medicine|bandage|blanket|seed|milk|bread|first aid|supplies", full)
    power_match = re.search(r"weapon|gun|sword|army|firepower|military|battle", full)
    care_before_power = bool(care_match and (not power_match or care_match.start() < power_match.start()) and re.search(r"first|initially|begins with|before power", full))

    checks = {
        "opening_establishes_material_pressure_in_both_worlds": bool(re.search(r"(?:shop|store|market|business|bakery|modern)[^.;\n]{0,100}(?:debt|rent|losing money|business failing|bankrupt)|(?:debt|rent|losing money|business failing|bankrupt)[^.;\n]{0,100}(?:shop|store|market|business|bakery|modern)", opening)) and bool(re.search(r"(?:ancient|village|army|siege|city|community|other world|another world)[^.;\n]{0,120}(?:starv\w*|siege|drought|illness|shortage|no water|no food)|(?:starv\w*|siege|drought|illness|shortage|no water|no food)[^.;\n]{0,120}(?:ancient|village|army|city|community|other world|another world)", opening)),
        "first_crossing_is_small_concrete_care_before_power": care_before_power,
        "exchange_is_bidirectional_and_materially_consequential": outbound_exchange and inbound_exchange,
        "portal_rules_emerge_through_repeated_object_experiments": experiment_scenes >= 2 or bool(re.search(r"repeated|again and again|several experiments|multiple tests|test\w* the portal|experiment\w*[^.;\n]{0,100}(?:again|repeated|several|multiple)|what happens if[^.;\n]{0,120}(?:then|next|again)|tries? sending[^.;\n]{0,120}(?:again|another|more)|failed transfer|modified test|second transfer", full)),
        "identity_misreading_creates_institutional_or_social_cost": bool(re.search(r"goddess|god|saint|witch|heretic|impostor|priest|temple|law|public test|worship|trial|rumor|suspicion", full)),
        "protagonist_corrects_false_divine_or_special_identity": bool(re.search(r"i am not a goddess|i'm not a goddess|not a goddess|not divine|just call me|not a saint|not chosen|corrects? the misunderstanding|tells? the truth|admits? she is mortal", full)),
        "reverse_world_crossing_creates_object_level_adaptation": bool(re.search(r"faucet|hot water|clothes|phone|elevator|traffic|modern law|supermarket|ancient clothes|learns? how|fish out of water", full)),
        "imported_power_is_ethically_or_strategically_constrained": bool(re.search(r"can't kill|stop .*kill|not here|modern law|proportional|collateral|consequence|too much power|responsib|rules? of engagement|refuse\w* to send weapons", full)),
        "intimacy_is_not_worship_ownership_or_permanent_utility": bool(re.search(r"not just .*guard|not only .*useful|not yours|not a goddess|choice|ask first|boundary|cannot stay forever|belong to another world", full)),
        "ending_preserves_mutual_agency_and_world_boundary": bool(re.search(r"both carry|each carries|both can cross|they can cross|chosen date|choose\w* to meet|mutual|neither world|without permanent separation|watch the stars|boundary|door remains", ending)),
    }
    labels = {
        "opening_establishes_material_pressure_in_both_worlds": "the portal premise lacks simultaneous material pressure in both worlds",
        "first_crossing_is_small_concrete_care_before_power": "the first crossing escalates to power/spectacle before small concrete care",
        "exchange_is_bidirectional_and_materially_consequential": "the exchange is one-way wish fulfillment rather than bidirectional material consequence",
        "portal_rules_emerge_through_repeated_object_experiments": "portal rules are exposition-only instead of emerging through repeated object experiments",
        "identity_misreading_creates_institutional_or_social_cost": "mistaken divine/special identity has no institutional or social cost",
        "protagonist_corrects_false_divine_or_special_identity": "the protagonist benefits from false divine/special identity without correcting it",
        "reverse_world_crossing_creates_object_level_adaptation": "the story never reverses the crossing into object-level adaptation in the other world",
        "imported_power_is_ethically_or_strategically_constrained": "imported modern/magical power is consequence-free rather than ethically or strategically constrained",
        "intimacy_is_not_worship_ownership_or_permanent_utility": "intimacy remains worship, ownership, or permanent utility rather than bounded chosen care",
        "ending_preserves_mutual_agency_and_world_boundary": "the ending erases one world or agency instead of preserving mutual crossing rules and boundaries",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Cross-world object-exchange fantasy works when both worlds begin under material pressure, the first transfer is small concrete care, exchange becomes bidirectional, portal rules emerge through object experiments, false divine identity has institutional cost and is corrected, act three reverses the crossing, imported power is ethically constrained, intimacy is bounded rather than worship/utility, and the ending preserves mutual agency across the world boundary.",
    }

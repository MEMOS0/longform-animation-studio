"""Creative warnings for sea-sacrifice ecological reciprocity fantasy.

Derived from Nov Drama's Sea God's Queen hit/target/low comparison. These are
transparent craft checks, not performance predictors.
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


def evaluate_sea_sacrifice_ecological_reciprocity_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    sea = bool(re.search(r"sea god|ocean|sea\b|mermaid|merman|deep sea|marine|siren|trident", full))
    sacrifice = bool(re.search(r"sacrific|offering|bride|thrown into|offered|volunteered to take|take her place", full))
    coercion = bool(re.search(r"coerc\w*|forced|forcing|forces?\s+(?:her|him|them|the\s+(?:bride|woman|girl)|\w+\s+to\s+(?:become|be|marry|enter))|unwilling|not willingly|inheritance|betray|family.*sacrific|thrown|let me go|\bdie\b", full))
    if not (sea and sacrifice and coercion):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    for source in (premise, architecture):
        if isinstance(source, dict):
            for key in ("ending", "ending_payoff", "resolution", "final_act", "final_image"):
                if key in source:
                    ending_units.append(source[key])
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        ending_units.extend(architecture["sequences"][-2:])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    ending_sentences = [x.strip() for x in re.split(r"[.!?\n]+", ending) if x.strip()]
    def positive_clause(pattern: str, negative_pattern: str | None = None) -> bool:
        for sentence in ending_sentences:
            if not re.search(pattern, sentence):
                continue
            if negative_pattern and re.search(negative_pattern, sentence):
                continue
            return True
        return False

    involuntary_positive = any(
        re.search(r"coerced|coercion|forced|thrown|let me go|don't do this|never volunteered|sacrificed against|forces?\s+[a-z]+\s+to\s+(?:become|be|marry|enter|take\s+her\s+place)", sent)
        and not re.search(r"\b(?:no|never|without|denies?|denied)\s+(?:\w+\s+){0,2}(?:coercion|coerced|force|forced)\b", sent)
        for sent in re.split(r"[.!?\n]+", full)
    ) or bool(re.search(r"not willingly|volunteered.*lie", full))

    checks = {
        "sacrifice_has_material_betrayal_motive_not_generic_cruelty": bool(re.search(r"inheritance|money|debt|land|title|take her place|instead of|family.*benefit|fortune", full)),
        "victim_names_or_shows_that_the_offering_is_involuntary": involuntary_positive,
        "sea_power_initially_distrusts_or_tests_motive_before_intimacy": bool(re.search(r"liar|real purpose|test|gold|jewels|power|mirror|spare me the act|don't trust|distrust", full)),
        "victim_maintains_boundary_and_personhood_before_romance": bool(re.search(r"strike|slap|refuse|humiliated|no\b|not yours|choice|won't seduce|person|not a prize", full)),
        "care_is_risky_material_action_not_instant_adoration": bool(re.search(r"herb|heal|medicine|deep sea|danger|pain|food|shelter|tends?|protects?|risk", full)),
        "human_family_or_court_propaganda_is_exposed": bool(re.search(r"willingly offered|mourn|lie|liar|public|announcement|blame|inheritance|betrayal|truth", full)),
        "ecological_crisis_has_perceptible_systemic_signs": bool(re.search(r"sea turns black|black sea|stench|rotten|no fish|tsunami|beasts|mutant|parasit|siren|heart|corruption", full)),
        "victim_becomes_diplomatic_bridge_not_only rescued_prize": bool(re.search(r"ask for help|communicate with sea creatures|beg.*help|alliance|territory|trust|speak|bridge|diplom", full)),
        "nonhuman_allies_have_reasonable_distrust_and_independent_interests": bool(re.search(r"humans.*slaughter|sweet talk|can't let you|territory|chieftain|creatures.*help|behemoth|ocean.*survival", full)),
        "climax_is_won_through_coalition_or_reciprocal_trust": positive_clause(r"behemoth|creatures|together|trust me|plotted.*together|alliance|help.*hold|army|clan", r"fail(?:s|ed|ure)?|collaps\w*|betray\w*|abandon\w*|alone|without them"),
        "ending_lets_victim_choose_realm_or_vocation_beyond_being_queen": positive_clause(r"ocean suits me|choose|chose|land needs|take care of the land|vocation|freedom|her own|independent|diplomat|steward|protects? the ocean|leads? the (?:ocean|sea)|not only.*queen", r"fail(?:s|ed|ure)?|collaps\w*|offered but|choice.*unmade"),
        "romance_or_power_does_not_erase_initial_coercion": bool(re.search(r"choice|willingly|apolog|truth|freedom|not.*property|not.*prize|renewed consent|accountab", ending)) or not re.search(r"bride|wife|queen|beloved|romance", ending),
    }
    labels = {
        "sacrifice_has_material_betrayal_motive_not_generic_cruelty": "give the sacrifice a material inheritance/debt/substitution motive rather than generic cruelty",
        "victim_names_or_shows_that_the_offering_is_involuntary": "make involuntariness visible instead of letting ‘bride’ language imply consent",
        "sea_power_initially_distrusts_or_tests_motive_before_intimacy": "the sea power should test or distrust motives before intimacy rather than instantly adore the victim",
        "victim_maintains_boundary_and_personhood_before_romance": "the victim needs boundary, refusal, and personhood before romance",
        "care_is_risky_material_action_not_instant_adoration": "care should be risky material action rather than instant adoration",
        "human_family_or_court_propaganda_is_exposed": "expose the human family/court lie that the victim volunteered",
        "ecological_crisis_has_perceptible_systemic_signs": "make ecological crisis perceptible through black water, stench, absent fish, beasts, corruption, or tsunami",
        "victim_becomes_diplomatic_bridge_not_only rescued_prize": "the victim should become a diplomatic bridge rather than remain a rescued prize",
        "nonhuman_allies_have_reasonable_distrust_and_independent_interests": "nonhuman allies need independent interests and reasonable distrust of humans",
        "climax_is_won_through_coalition_or_reciprocal_trust": "the climax should use coalition/reciprocal trust rather than solo divine force",
        "ending_lets_victim_choose_realm_or_vocation_beyond_being_queen": "the ending should let the victim choose ocean/land/vocation/community rather than reduce her to queenly reward",
        "romance_or_power_does_not_erase_initial_coercion": "romance or divine power must not erase the initial coercive sacrifice without truth, choice, and restored agency",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "A sea-sacrifice fantasy works when the sacrifice is material coercion, the victim's involuntariness remains morally visible, the sea power tests rather than instantly claims her, care is risky action, human propaganda is exposed, ecological crisis becomes perceptible, nonhuman allies have independent interests, the victim becomes a diplomatic bridge, and the ending gives her realm/vocation/agency beyond being a queenly reward.",
    }

"""Creative warnings for mpreg/reproductive-autonomy fantasy.

Derived from the Pisces Love hit/medium/low comparison. Heuristic only; not a
performance predictor.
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


def evaluate_mpreg_reproductive_autonomy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    pregnancy = bool(re.search(r"pregnan|mpreg|male pregnancy|brood pouch|egg-bound|expecting|\blabor\b|gives? birth", full))
    speculative_body = bool(re.search(r"seahorse|merman|dragon|omegaverse|omega|alpha|mermaid|hybrid|creature|monster|alien|fantasy|magic|royal|bloodline", full))
    romance_or_family = bool(re.search(r"romance|love|consort|mate|husband|wife|queen|king|partner|marriage|family|baby|child", full))
    if not (pregnancy and speculative_body and romance_or_family):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act", "final_image"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()
    opening = full[: max(1200, len(full) // 3)]

    impaired_conception = bool(re.search(
        r"(?:conceiv\w*|impregnat\w*|sex(?:ual)?|intimacy|rape|assault|took advantage|lay with|penetrat\w*)[^.!?]{0,80}(?:unconscious|asleep|passed out|comatose|incapacitated)|(?:unconscious|asleep|passed out|comatose|incapacitated)[^.!?]{0,80}(?:conceiv\w*|impregnat\w*|sex(?:ual)?|intimacy|rape|assault|took advantage|lay with|penetrat\w*)",
        full,
    ))
    coercion_present = bool(re.search(
        r"drugged|forced|against (?:his|her|their) will|no time to explain|can't refuse|cannot refuse|heat(?:-| )crisis|compelled|owned|bought|slave|claimed|took (?:him|her|them)|without consent",
        full,
    )) or impaired_conception
    violation_named = bool(re.search(
        r"violation|assault|rape|no consent|without consent|not consent|coercion|coerced|wrong to take|took advantage|stole (?:his|her|their) choice|denied (?:his|her|their) choice",
        full,
    ))

    def affirmative(pattern: str) -> bool:
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", full):
            for match in re.finditer(pattern, sentence):
                prefix = sentence[max(0, match.start() - 20):match.start()]
                if "not only" in prefix or not re.search(r"(?:no|without|never|not)\s+(?:\w+\s+){0,2}$", prefix):
                    return True
        return False

    accountability = affirmative(
        r"apolog\w*|answer for|admits?|confesses?|accepts? punishment|restitution|makes amends|accountability|asks? forgiveness|tells the truth|reported|justice"
    )
    renewed_consent = affirmative(
        r"asks? again|renewed consent|freely chooses?|chooses? freely|informed consent|can say no|allowed to refuse|choice is (?:his|hers|theirs)|without threat|after capacity returns|when sober"
    )

    checks = {
        "pregnant_person_has_dignity_work_or_inner_life_before_reproduction": bool(re.search(
            r"work|job|serve|clean|craft|shop|home|dream|dignity|worth|not worthless|family|friend|inner|wants?|fears?",
            opening,
        )),
        "coerced_or_impaired_conception_is_named_accountable_and_reconsented": (not coercion_present) or (violation_named and accountability and renewed_consent),
        "reproductive_choice_is_explicit_and_continuing": bool(re.search(
            r"insist on keeping|choose to keep|chooses? to keep|decides? to keep|free to end|right to end|choose abortion|right to refuse|hide the pregnancy|reveal the pregnancy|his choice|her choice|their choice|choice is yours|consent to carry",
            full,
        )),
        "pregnancy_has_bodily_cost_logistics_not_only_magical_reward": bool(re.search(
            r"morning sickness|drain|pain|hurt|risk|could die|medical|physician|doctor|nutrition|nourish|labor|contractions|exhaust|rest|recovery|body cannot|body can't",
            full,
        )),
        "care_is_material_repeated_and_not_only_possessive_protection": bool(re.search(
            r"doctor|physician|medicine|tonic|rest|food|feed|warm|blanket|guard|protect|shelter|comfort|stay beside|listen|ask what|help",
            full,
        )),
        "partner_loves_person_beyond_womb_egg_heir_or_bloodline": bool(re.search(
            r"love(?:s|d)? (?:him|her|them|the person)|not (?:just|only) (?:the )?(?:heir|baby|child|womb|brood pouch|egg)|more than (?:the )?(?:heir|baby|child|womb|brood pouch|egg)|even without (?:the )?(?:child|heir|baby|egg)|person not (?:a )?(?:womb|brood pouch)|not merely",
            full,
        )),
        "bloodline_or_caste_stigma_is_challenged_through_action": bool(re.search(
            r"lowly|lowest bloodline|impure|caste|class stigma|bloodline stigma|bastard|trash|slur|equal|dignity|abolish|change the law|publicly defend|strip the title|challenge",
            full,
        )),
        "birth_or_revelation_has_consequence_cost_and_recovery": bool(re.search(
            r"labor|birth|born|deliver|blood|fire|wound|scar|pain|recover|aftermath|hospital|infirmary|weak|cost",
            full + " " + ending,
        )),
        "ending_grants_selfhood_equality_or_family_beyond_producing_an_heir": bool(re.search(
            r"equal|co-rule|rule together|queen|king in his own right|own name|future|freedom|home|family|ordinary life|choose|not only an heir|more than an heir",
            ending,
        )),
        "forced_reproductive_use_is_not_eroticized_as_final_reward": not bool(re.search(
            r"(?:forced|drugged|without consent|against (?:his|her|their) will|owned|slave)[^.!?]{0,120}(?:romantic reward|happily ever after|forgiven without|no consequences)|(?:romantic reward|happily ever after)[^.!?]{0,120}(?:forced|drugged|without consent|against (?:his|her|their) will)",
            ending,
        )),
    }
    labels = {
        "pregnant_person_has_dignity_work_or_inner_life_before_reproduction": "the pregnant person is introduced as a reproductive object before gaining work, dignity, relationships, or inner life",
        "coerced_or_impaired_conception_is_named_accountable_and_reconsented": "drugged, forced, heat-driven, enslaved, or otherwise impaired conception is romanticized without violation naming, accountability, and renewed consent",
        "reproductive_choice_is_explicit_and_continuing": "the powerful partner/state decides the pregnancy instead of the pregnant person making explicit continuing choices",
        "pregnancy_has_bodily_cost_logistics_not_only_magical_reward": "pregnancy is treated as a magical reward without bodily cost, medical logistics, pain, recovery, or risk",
        "care_is_material_repeated_and_not_only_possessive_protection": "care is only claiming/protecting ownership rather than repeated material acts of rest, food, medicine, warmth, listening, and shelter",
        "partner_loves_person_beyond_womb_egg_heir_or_bloodline": "the partner's love remains indistinguishable from desire for an heir, womb, brood pouch, egg, or bloodline",
        "bloodline_or_caste_stigma_is_challenged_through_action": "low-bloodline or bastard stigma is used as spectacle but never challenged through protective action or institutional change",
        "birth_or_revelation_has_consequence_cost_and_recovery": "birth or revelation functions as an effortless finish line rather than a consequential transformation with cost and recovery",
        "ending_grants_selfhood_equality_or_family_beyond_producing_an_heir": "the ending rewards reproduction with status but gives the pregnant person no equality, selfhood, ordinary family future, or freedom beyond the heir",
        "forced_reproductive_use_is_not_eroticized_as_final_reward": "forced reproductive use is converted directly into a romantic reward without consequence",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
    }

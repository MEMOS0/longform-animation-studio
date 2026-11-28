"""Creative warnings for costly creature-birth protection-chain fantasy.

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


def _has_successor_action(text: str) -> bool:
    roles = r"apprentice|captain|crew|community|village|mother|father|sister|brother|aunt|uncle|friend"
    all_care_roles = r"apprentice|captain|crew|community|village|mother|father|sister|brother|aunt|uncle|friend|princess|guardian|protector|caregiver"
    if len(set(re.findall(all_care_roles, text))) < 2:
        return False
    takeover = r"takes? over|takes? [^\n.]{0,30} in"
    care_actions = r"protects?|cares? for|shelters?|continues? (?:the )?(?:protection|care|work)|joins? (?:the )?(?:protection|care)"
    negations = r"refus\w*|won't|will not|does not|did not|denies|denied"
    for sentence in re.split(r"[.\n]+", text):
        if not re.search(roles, sentence):
            continue
        for match in re.finditer(takeover, sentence):
            prefix = sentence[max(0, match.start() - 20):match.start()]
            if not re.search(r"(?:not|never|won't|refus\w*|did not|does not)\s*$", prefix):
                return True
        if re.search(care_actions, sentence) and not re.search(negations, sentence):
            return True
    return False


def evaluate_creature_birth_cost_protection_chain_integrity(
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
    opening = opening_premise
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            opening += "\n" + _text(value[0]).lower()
        elif isinstance(value, dict) and value:
            opening += "\n" + _text(list(value.values())[0]).lower()
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    creature = bool(re.search(r"dragon|creature|beast|griffin|phoenix|wolf|serpent|monster|hatchling|egg", full))
    birth_origin = bool(re.search(r"born|birth|hatch\w*|pregnancy|pregnant|(?:dragon|creature|beast|griffin|phoenix|wolf|serpent|monster|hatchling)(?:['’]s)? (?:last |unhatched |unborn |clutch of |nest of )?eggs?\b|\beggs?\b[^\n]{0,20}(?:hatch|nest|clutch)|(?:hatch|nest|clutch)[^\n]{0,20}\beggs?\b|forbidden pact|last of (?:his|her|their|its) kind|last dragon|extinct|vanished", full))
    protection = bool(re.search(r"protect|save|hide|shelter|guard|look after|care for|keep safe|defend", full))
    pursuit = bool(re.search(r"hunt\w*|capture|bounty|king|merchant|poacher|slaver|collector|weapon|experiment|sell|buyer|belongs to", full))
    if not (creature and birth_origin and protection and pursuit):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    transfer_language = bool(re.search(r"look after what|protected us both|entrust|takes? over|passes? (?:care|protection)|hands? (?:him|her|the creature)|takes? (?:him|her|it|the creature|the dragon) in|chain of care|community shelters|(?:guardian|mother|father|caregiver|captain|princess)[^\n]{0,60}(?:entrusts?|asks?|begs?|passes?|hands?)[^\n]{0,60}(?:protect|care|look after|shelter|keep safe)", full))
    single_caregiver = bool(re.search(r"only guardian|sole guardian|raises?[^\n]{0,50}alone|cares?[^\n]{0,50}alone|alone as (?:its|the) guardian", full))
    successor_present = _has_successor_action(full)
    role_count = sum(bool(re.search(pattern, full)) for pattern in (r"\bmother\b", r"\bfather\b", r"\bprincess\b", r"apprentice", r"captain", r"crew", r"community|village"))
    captive_ending = bool(re.search(r"chains?|cage|captive|captivity|owned|owns the|belongs to (?:the )?(?:king|merchant|hunter|captain|queen)|(?<!not )(?<!no longer )property|locked", end))
    checks = {
        "opening_establishes_active_threat_to_vulnerable_creature_or_caregiver": bool(
            re.search(r"hunt|chase|pursu|capture|catch|kill|dead|danger|tracks|soldiers|hunters|hide|escape|protect", opening)
        ),
        "creature_origin_has_cost_rules_or_irreversible_consequence": bool(
            re.search(r"when the child is born|will die|dies? after|forbidden pact|price|cost|sacrifice|curse|forbidden|irreversible", full)
        ),
        "creature_has_subjectivity_attachment_needs_not_only_plot_object": bool(
            re.search(r"afraid|frightened|misses?|hungry|feed|play|trust|choice|chooses|voice|cries|looks for|grief|attached|little one", full)
        ),
        "protection_transfers_through_relational_chain": bool(
            transfer_language or successor_present or (role_count >= 2 and not single_caregiver)
        ),
        "hunters_commodify_or_institutionalize_the_creature": bool(
            re.search(r"belongs to me|fortune|gold|bounty|sell|buyer|king|merchant|collector|experiment|weapon|alive|bring me|capture", full)
        ),
        "protection_has_material_social_or_legal_cost": bool(
            re.search(r"coin|gold|repair|timber|canvas|rope|food|exile|closed|refused|lose|debt|job|home|law|arrest|trust|risk|cost", full)
        ),
        "ordinary_care_labor_sustains_bond": bool(
            re.search(r"feed|cloth|shelter|hide|clean|heal|comfort|hold|carry|look after|work|care|protect|keeps? watch", full)
        ),
        "community_trust_is_procedural_not_instant": bool(
            re.search(r"earn trust|get to know|rules|promise|supervis|work here|do not run|prove|time|believe|speak to the others", full)
        ),
        "serial_micro_objectives_close_with_specific_continuation_hooks": bool(
            re.search(r"supplies|repair|rescue|escape|port|gate|cure|map|witness|evidence|help me|someone(?:'s| is) aboard|to be continued|next episode|at first light", full)
        ),
        "climax_uses_spatial_tactical_defense_not_vague_power": bool(
            re.search(r"deck|cabin|door|boats|starboard|port|gate|bridge|roof|corridor|both sides|surround|hold|cover me|retreat|trap", late)
        ),
        "exploitation_exposure_or_reversal_requires_evidence_witnesses_or_procedure": bool(
            re.search(r"witness|testimony|proof|evidence|record|map|documents|public|reveal|truth|investigation|tracker|trail", full)
        ),
        "ending_preserves_creature_agency_and_shared_future_not_ownership": bool(
            re.search(r"free|freedom|choose|home|habitat|sanctuary|family|protect|care|release|belongs to (?:no one|himself|herself|itself)|not for sale|not property", end) and not captive_ending
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Costly creature-birth protection chain risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

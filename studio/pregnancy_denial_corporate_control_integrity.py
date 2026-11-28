"""Creative warnings for pregnancy-denial/corporate-control melodrama.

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


def evaluate_pregnancy_denial_corporate_control_integrity(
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

    pregnancy = bool(re.search(r"pregnant|pregnancy|baby|unborn|expecting|labor|maternity", full))
    denial = bool(re.search(r"denies|denied|not my wife|introduc\w*[^\n]{0,40}(?:wife|fiancée|fiancee|partner)[^\n]{0,20}as (?:just |only )?(?:an )?employee|husband[^\n]{0,30}introduc\w*[^\n]{0,20}her[^\n]{0,10}as (?:just |only )?(?:an )?employee|calls? (?:her|his wife|wife) (?:just |only )?(?:an )?employee|(?:just|only) an employee|ashamed|disown|reject|humiliat|pretend\w* not to know|erase", full))
    control = bool(re.search(r"company|shares|corporate|investor|board|executive|inheritance|business|firm|startup|control", full))
    if not (pregnancy and denial and control):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    autonomy_stakes = bool(re.search(
        r"pregnan\w*[^\n]{0,120}(?:work|job|career|choice|consent|decision|autonomy|body|labor|sign|remov\w* (?:her |his wife's |wife's )?name|without (?:asking|permission|consent))|(?:work|job|career|choice|consent|decision|autonomy|body|labor|sign|remov\w* (?:her |his wife's |wife's )?name|without (?:asking|permission|consent))[^\n]{0,120}(?:pregnan\w*|maternity|unborn|baby)|maternity[^\n]{0,120}(?:work|job|career|choice|consent|decision|autonomy|body|labor|sign|remov\w* (?:her |his wife's |wife's )?name|without (?:asking|permission|consent))",
        full,
    ))
    public_denial = bool(re.search(r"employee|not my wife|introduced|ashamed|denies|denied|rejected|humiliated", full))
    paper_erasure = bool(re.search(r"stepped down|resigned|remov\w* (?:her )?name|on paper|share register|documents?|signature|(?:lists?|labels?|records?|describes?)\s+(?:her|his wife|wife|the founder|founder)(?:\s+by name)?\s+as (?:staff|an employee|one)", full))
    checks = {
        "opening_stages_public_kinship_denial_as_social_transaction": bool(
            re.search(r"not my wife|employee|denies|denied|introduc\w+|ashamed|gala|client|public|event|reject", opening)
        ),
        "shame_is_tied_to_institutional_image_not_only_romance": bool(
            re.search(r"investor|client|board|company event|image|gala|funding|presentation|inheritance|press|public", full)
        ),
        "pregnancy_affects_autonomy_work_or_consent_not_only_appearance": autonomy_stakes,
        "victim_competence_and_contribution_are_established": bool(
            re.search(r"worked on|campaign|founder|founding|creative strategy|built|savings|client|lead|manage|six months|contribution", full)
        ),
        "control_extraction_is_procedural_through_documents_or_corporate_rules": bool(
            re.search(r"sign|signature|documents?|papers|agreement|share register|controlling shares|board|authority|power of attorney|resignation|stepped down", full)
        ),
        "victim_verifies_truth_before_counterattack": bool(
            re.search(r"lawyer|barrister|original documents|share register|checked|records|verify|evidence|investigate|questions", full)
        ),
        "public_denial_and_paper_erasure_mirror_each_other": public_denial and paper_erasure,
        "reversal_has_material_legal_or_reputational_consequences": bool(
            re.search(r"controlling shares|executive position|fired|removed|lost|court|legal|exposed|truth|funding|company|strike|void", late)
        ),
        "replacement_support_is_care_infrastructure_not_rebound_revenge": bool(
            re.search(r"father|mother|friend|hospital|labor|care|support|not alone|help|presence|family", end + "\n" + late)
        ),
        "ending_preserves_maternal_autonomy_child_care_and_selfhood": bool(
            re.search(r"baby|child|labor|hospital|not alone|walk(?:ing)? away|find (?:her|your)self|own terms|choose|future|care|home", end)
        ),
        "ending_does_not_reward_coercive_reconciliation": bool(
            not re.search(r"forgives? him and returns|forced reconciliation|no choice but to return|takes her back as property", end)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Pregnancy-denial corporate-control integrity risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

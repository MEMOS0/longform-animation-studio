"""Creative warnings for legal-status/contract-marriage dependent-care melodrama.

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


def _sentence_containing(text: str, start: int, end: int) -> str:
    left = max(text.rfind(mark, 0, start) for mark in ".!?\n") + 1
    right_positions = [pos for mark in ".!?\n" if (pos := text.find(mark, end)) != -1]
    right = min(right_positions) if right_positions else len(text)
    return text[left:right]


def _positive_match(pattern: str, text: str, negated_window: int = 18, coercion_sensitive: bool = False, invalidating_pattern: str | None = None) -> bool:
    for match in re.finditer(pattern, text):
        prefix = text[max(0, match.start() - negated_window) : match.start()]
        sentence = _sentence_containing(text, match.start(), match.end())
        if re.search(r"(?:no|not|never|without|lack(?:s|ed|ing)?)\s*$", prefix):
            continue
        if invalidating_pattern and re.search(invalidating_pattern, sentence):
            safeguarded = re.search(r"\b(?:forbid\w*|prohibit\w*|never|no|not|prevent\w*|ban\w*|refus\w*|stop\w*)\b", sentence)
            if not safeguarded:
                continue
        if coercion_sensitive:
            refusal = re.search(r"\brefus\w+\s+(.{0,45})", sentence)
            if refusal:
                refusal_object = refusal.group(1)
                benign_object = re.search(r"inheritance|money|wealth|fortune|gift|offer", refusal_object)
                explicit_despite = re.search(r"even though|despite|even when|still refused", sentence)
                if not benign_object or explicit_despite:
                    continue
            if re.search(r"\bforc(?:e|ed|es|ing)\b|\bcoerc\w+\b|under (?:forceful )?(?:pressure|duress)|pressured into|against (?:the|her|his|their) will", sentence):
                continue
        return True
    return False


def evaluate_legal_status_care_transaction_integrity(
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
    end_flat = re.sub(r"\s+", " ", end)
    opening_premise = "\n".join(
        _text(source.get(key, ""))
        for source in (premise, architecture)
        for key in ("opening_event", "opening", "hook", "inciting_incident", "first_minute", "first_60_seconds")
    ).lower()
    opening_outline = ""
    for key in ("sequences", "acts", "episodes", "structure"):
        value = architecture.get(key)
        if isinstance(value, list) and value:
            opening_outline += "\n" + _text(value[0]).lower()
        elif isinstance(value, dict) and value:
            opening_outline += "\n" + _text(list(value.values())[0]).lower()
    opening = opening_premise + "\n" + opening_outline
    if scenes:
        opening += "\n" + _text(scenes[: max(1, len(scenes) // 3)]).lower()
    late = arch_text[-max(1, len(arch_text) // 3) :] + "\n" + scene_text[-max(1, len(scene_text) // 3) :] + "\n" + end

    legal_status = bool(re.search(r"visa|residency|immigration|legal family status|citizenship|green card|paperwork|marriage certificate|child custody|legal custody|custody (?:of|battle|case|hearing)|(?:keep|retain|lose|win|fight for|battle for) custody|school enrollment|enrollment review|legal guardianship", full))
    transaction = bool(re.search(r"contract marriage|marriage of convenience|marry\w* (?:a )?stranger|fake wife|fake husband|arranged marriage|register\w* (?:a )?marriage", full))
    dependent_care = bool(re.search(r"\b(?:child|children|son|sons|daughter|daughters)\b|single mom|single mother|school|preschool|dependent|(?:\bcare\b|care for|caregiving|custody|school|medical|hospital|dependent)[^\n]{0,30}\b(?:mother|father|parent|family)\b|\b(?:mother|father|parent|family)\b[^\n]{0,30}(?:\bcare\b|medical|hospital|healthcare (?:bills?|costs?|expenses?|debt)|access to healthcare|healthcare access|surgery|treatment|operation)|(?:custody|\bcare\b|school|preschool|dependent)[^\n]{0,30}\btwins?\b", full))

    material_care_stakes = bool(re.search(r"surgery|medical|medicine|medication|hospital|treatment|operation|healthcare|care for (?:the |his |her )?(?:child|children|son|daughter|twins?)", full))

    if not (transaction and dependent_care and (legal_status or material_care_stakes)):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    opening_bureaucratic_deadline = bool(
        re.search(r"visa|residency|paperwork|deadline|school enrollment|enrollment review|school place|public preschool|child custody|legal custody|custody (?:of|battle|case|hearing)|(?:keep|retain|lose|win|fight for|battle for) custody|application|file|register|without legal", opening)
    )
    opening_medical_stake = bool(re.search(r"surgery|medical|hospital|treatment|operation|medication|transplant", opening))
    opening_medical_urgency = bool(re.search(r"deadline|due|\b\d+\s+(?:hours?|days?|weeks?)\b|before|urgent|emergency|immediately|cannot wait|time-sensitive|deposit|payment due|operation date|surgery date", opening))
    opening_material_deadline = opening_bureaucratic_deadline or (opening_medical_stake and opening_medical_urgency)
    medical_resolution_visible = _positive_match(
        r"hospital (?:completes|performs)|(?:completed?|successful|successful completion of) (?:the )?(?:surgery|treatment|operation)|surgery (?:is )?(?:successful|completed|paid|covered)|treatment (?:is )?(?:successful|completed|paid|covered)|fully recovered|recovery|rehab|medication (?:secured|covered|provided)|deposit (?:paid|covered)|afford(?:ed)? (?:the )?(?:surgery|treatment|operation)", late
    )

    checks = {
        "opening_establishes_bureaucratic_deadline_and_material_consequence": opening_material_deadline,
        "transaction_is_dependent_care_not_lifestyle_upgrade": bool(
            re.search(r"school|preschool|medicine|hospital|healthcare|surgery|child custody|legal custody|custody (?:of|battle|case|hearing)|(?:keep|retain|lose|win|fight for|battle for) custody|\b(?:child|children|son|sons|daughter|daughters|twin|twins|mother)\b|family residency|legal family", full)
        ),
        "contract_terms_consent_and_exit_are_explicit": bool(
            re.search(r"one year|contract states|agreement|terms|separate after|exit|divorce|consent|willing|sign any agreement|choose|choice", full)
        ),
        "wrong_person_or_identity_error_is_procedural_not_vague_fate": bool(
            not re.search(r"wrong certificate|wrong man|wrong person|mistaken|mix.?up", full)
            or re.search(r"wrong certificate|wrong man|wrong person|city hall|paperwork|registry|mistaken|mix.?up|clerical|booked|appointment", full)
        ),
        "hidden_status_deception_has_information_cost": bool(
            re.search(r"secret billionaire|hidden identity|small brewery|lied|lie|fraud|don't know the man|hid my identity|afraid of losing|maneuvered", full)
        ),
        "child_or_dependent_needs_remain_active_after_marriage": bool(
            re.search(r"school|preschool|take him to school|custody|child|children|son|sons|daughter|daughters|twin|twins|mother|care|pick up|drop off", late)
        ),
        "antagonists_exploit_institutional_vulnerability": bool(
            re.search(r"judge|court|custody|visa|residency|school|testing agency|report|blackmail|threat|sue|paperwork|public information", full)
        ),
        "evidence_and_procedure_drive_reversal": bool(
            re.search(r"dna|test|testing agency|report|records|documents|public information|verify|court|evidence|investigation|certificate", full)
        ),
        "ordinary_care_builds_love_before_wealth_resolution": bool(
            re.search(r"flower|school run|meal|cake|care|protect|help|daily|take care|brought|pick up|emotional|hospital", full)
        ),
        "sexual_or_romantic_access_is_not_part_of_the_care_transaction": _positive_match(
            r"no sex(?!ual)|sexual boundary|separate room|separate bedroom|not (?:a )?real marriage|not.*owe.*body|platonic|no romantic obligation", opening,
            invalidating_pattern=r"\bforc\w*.{0,80}into (?:his|the marital) bed|\bforc\w*.{0,80}share(?:s|d|ing)? (?:his |the )?bed|(?:out of|from).{0,25}separate (?:room|bedroom).{0,40}into (?:his|the marital) bed"
        ),
        "dependent_or_stepchild_choice_converts_care_into_chosen_kinship": _positive_match(
            r"child(?:ren)? (?:choose|chose|chosen)|(?:son|daughter|child|children) .{0,50}(?:choose|chose|chosen|calls? .*mom|calls? .*dad)|chosen (?:daughter|son|family)|(?:voluntary|freely chosen|willing) (?:legal adoption|name change)|(?:legal adoption|name change) .{0,30}(?:chosen|voluntary|free choice)", late, coercion_sensitive=True
        ),
        "powerful_partner_learns_restraint_or_procedural_justice": bool(
            re.search(r"does not kill|did not kill|don't kill|do not kill|listen(?:s|ing)? to (?:her|mom|the mother)|asks? .*out|asked? .*permission|police|judge|court|camera|evidence|restraint|procedural", late)
        ),
        "repair_requires_truth_and_agency_not_only_apology_or_money": bool(
            re.search(r"truth|believe me|finish one sentence|consent|choice|choose|on (?:her|his|their) own terms|not because|fraud|maneuvered|sorry|forgive", late)
        ),
        "legal_or_school_or_custody_resolution_is_visible": bool(
            re.search(r"residency|school papers|custody|court|certificate|paperwork|legal|title|proper title|enrolled", late)
        ) or medical_resolution_visible,
        "ending_converts_transaction_into_chosen_shared_family_burden": bool(
            re.search(r"(?:child|children|son|sons|daughter|daughters|twin|twins|family|mommy|daddy).{0,80}(?:together|cake|home|school|family|chosen|shared)|(?:together|cake|home|school|family|chosen|shared).{0,80}(?:child|children|son|sons|daughter|daughters|twin|twins|family|mommy|daddy)|carried by two people|stay together", end_flat)
        ),
    }
    missing = [k for k, v in checks.items() if not v]
    score = round(sum(1 for v in checks.values() if v) / len(checks), 3)
    warnings = []
    if missing:
        warnings.append("Legal-status dependent-care transaction risks weakening: " + ", ".join(missing[:5]))
    return {"applies": True, "score_0_to_1": score, "warnings": warnings, "checks": checks}

"""Scripted-fate rewrite with villain-alliance integrity checks.

Derived from ThroneFlix hit/medium/low evidence. Creative warnings, not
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


def _end_text(architecture: Any, scenes: list[dict[str, Any]], full: str) -> str:
    parts = []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_image"):
            if key in architecture:
                parts.append(_text(architecture[key]))
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            parts.append(_text(architecture["sequences"][-2:]))
    parts.append(_text(scenes[-2:]))
    return "\n".join(parts).lower() or full[-max(1, len(full) // 4):]


def _has_coerced_romance(ending: str) -> bool:
    sentences = [part.strip() for part in re.split(r"[.!?\n]+", ending) if part.strip()]
    scrubbed: list[str] = []
    for sentence in sentences:
        scrubbed_sentence = re.sub(r"not to (?:repay|pay)(?: back)?(?:\s+what(?:ever)? (?:she|he|they) owe\w* (?:him|her|them)|\s+(?:a|the|her|his|their) debt)?|not because (?:she|he|they|of)[^.,;!?\n]{0,80}(?:debt|owe|owed|repay|payment)|owes? (?:him|her|them) nothing|expects? nothing in return(?!\s+(?:except|but|if|unless))|(?:there is |with )?no debt\b(?![^.;!?\n]{0,50}(?:relief|forgiv\w*|eras\w*|clear\w*|cancel\w*|waiv\w*|write.?off|\bif\b|\bunless\b|\buntil\b|\bprovided\b|so long as|in return|in exchange))", " ", sentence)
        scrubbed_sentence = re.sub(r"(?:the |her |his |their )?debt(?: is| was| gets)?(?: settled| paid off| cleared| repaid)\b(?![^.;!?\n]{0,50}(?:\bif\b|\bunless\b|in return|in exchange|provided))|(?:settled|paid off|cleared|repaid) (?:the |her |his |their )?debt\b(?![^.;!?\n]{0,50}(?:\bif\b|\bunless\b|in return|in exchange|provided))|accept\w* (?:of )?(?:his |her |the )?apology|asks? only for thanks(?: in return)?|only (?:wants?|want) thanks(?: in return)?|in return except (?:my |his |her )?thanks\b(?![^.;!?\n]{0,60}(?:marry|marriage|wife|bride|proposal|wedding))", " ", scrubbed_sentence)
        scrubbed.append(scrubbed_sentence)
        if re.search(r"(?:in return|in exchange)[^.;!?\n]{0,80}except[^.;!?\n]{0,80}(?:accept\w* of (?:his |her |the )?proposal|accepts? (?:his |her |the )?proposal|says? yes|yes|marry|marriage|proposal|wedding)", scrubbed_sentence):
            return True
        if re.search(r"(?:in return|in exchange|as (?:his|the) price|price is|demand\w*|requires?\w*|condition)[^.;!?\n]{0,110}(?:accept\w*[^.;!?\n]{0,50}(?:offer|proposal)[^.;!?\n]{0,50}(?:wife|bride)|become\w* (?:his|her) wife|be (?:his|her) wife|marry\w*|marriage|wedding)", scrubbed_sentence):
            return True
        if re.search(r"(?:yes|marry|marriage|wedding|choose|love)[^.;!?\n]{0,120}(?:repay|debt|owe|payment|forced|coerced|because he helped)|(?:repay|debt|owe|payment|forced|coerced|because he helped)[^.;!?\n]{0,120}(?:yes|marry|marriage|wedding|choose|love)", scrubbed_sentence):
            return True
        if re.search(r"(?:debt|owe|repay|payment)[^.;!?\n]{0,100}(?:if|unless|until|provided|so long as|in return|in exchange)[^.;!?\n]{0,100}(?:marry|marriage|proposal|wedding)|(?:marry|marriage|proposal|wedding)[^.;!?\n]{0,100}(?:erase|settle|clear|pay off|repay)[^.;!?\n]{0,80}(?:debt|owe|payment)", scrubbed_sentence):
            return True
    for index, debt_sentence in enumerate(scrubbed[:-1]):
        if not re.search(r"debt|owe|repay|payment", debt_sentence):
            continue
        proposal_sentence = scrubbed[index + 1]
        if re.search(r"accept\w*|marry|marriage|proposal|wedding|says? yes", proposal_sentence) and re.search(r"\bso\b|therefore|because of (?:the |her |his |their )?debt|to (?:repay|settle|clear|pay off)(?: the | her | his | their )?debt|for the debt", proposal_sentence):
            return True
    return False


def evaluate_scripted_fate_villain_alliance_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    meta_story = bool(re.search(r"in the plot|in the script|in the series|og [a-z]+|original heroine|tragic heroine|wak\w* (?:up )?(?:inside|in) (?:a |the )?novel|finds? (?:herself|himself|themselves) inside (?:a |the )?novel|transported into (?:a |the )?(?:novel|story|script)|transmigrat\w* into (?:a |the )?(?:novel|story|script)|trapped in (?:a |the )?(?:novel|story|script)|enters? (?:a |the )?(?:novel|story|script)|scripted ending|rewriting|drama world|fate script", full))
    villain_ally = bool(re.search(r"(?:villain|mafia|mob boss|crime lord|dangerous enemy)[\s\S]{0,140}(?:ally|allies|allying|alliance|help|protect|partner|team up|joins? forces|join forces)|(?:ally|allies|allying|alliance|help|protect|partner|team up|joins? forces|join forces)[\s\S]{0,140}(?:villain|mafia|mob boss|crime lord|dangerous enemy)", full))
    betrayal_reversal = bool(re.search(r"cheat\w*|mistress|affair|betray\w*|ex[- ]husband|husband", full)) and bool(re.search(r"revenge|payback|take .*down|rewrite|divorce|expose", full))
    if not (meta_story and villain_ally and betrayal_reversal):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    first_sequences = architecture.get("sequences", [])[:2] if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) else []
    opening = "\n".join([_text(premise), _text(first_sequences), _text(scenes[:2])]).lower()
    ending = _end_text(architecture, scenes, full)
    reunion_scan = re.sub(r"refus\w* to take (?:him|the ex|her ex) back", " ", ending)
    explicit_ex_reunion = bool(re.search(r"reunit\w* with (?:her |his |the )?(?:ex|husband)|gets? back together with (?:her |his |the )?(?:ex|husband)|takes? (?:him|the ex|her ex) back", reunion_scan))
    coerced_romance = _has_coerced_romance(ending)
    checks = {
        "tragic_original_endpoint_is_dramatized_before_rewrite": bool(re.search(r"worst ending|tragic ending|dies? in prison|scapegoat|washed up|rot in|bad ending|original ending|sacrificial wife|goes down", opening or full)),
        "meta_knowledge_is_specific_not_omniscient": bool(re.search(r"land bidding|fatal weakness|secret identity|still getting married|canonical wedding|original decision|canon event|plot landmark", full)),
        "initial_betrayal_is_reputational_and_material": bool(re.search(r"mistress|affair|cheat\w*|pregnant|miscarriage|media|press|stock|company shares|reputation|scandal|online", full)),
        "protagonist_counterperforms_with_evidence": bool(re.search(r"medical report|proof|evidence|press conference|lawyer|attorney|records?|dna test|video|live stream|receipts", full)),
        "villain_alliance_begins_transactional_and_distrustful": bool(re.search(r"debt|convince me|if you lie|gun|threat|deal|transaction|help you secure|using me|test(?:s|ed)? (?:her|his|their) claim|prove (?:it|yourself)", full)),
        "villain_has_independent_vendetta_and_vulnerability": bool(re.search(r"(?:villain|mafia|mob boss|crime lord)[\s\S]{0,180}(?:his revenge|villain.?s revenge|mafia.?s revenge|vengeance|enemy|family.*kicked out|fatal weakness|protect|bullet|bastard|backstory)|(?:his revenge|villain.?s revenge|mafia.?s revenge|vengeance|enemy|family.*kicked out|fatal weakness|protect|bullet|bastard|backstory)[\s\S]{0,180}(?:villain|mafia|mob boss|crime lord)", full)),
        "heroine_competence_extends_beyond_romantic_seduction": bool(re.search(r"grammy|songwriting|music|business|company|design|strategy|legal|lawyer|violin|career|competence|stock|bid", full)),
        "family_repair_is_independent_of_romance": bool(re.search(r"family love|best parents|love them for her|apolog\w* to (?:her |his |their )?(?:parents|mom|dad|mother|father)|protect (?:her |his |their )?(?:parents|mom|dad|mother|father)|repair\w* (?:with )?(?:her |his |their )?family|parents accept|support (?:her |his |their )?parents", full)),
        "institutional_power_struggle_is_procedural": bool(re.search(r"bidding|shares|board|dna|lawyer|court|police|arrest|company|stock|proposal|inheritance", full)),
        "canon_fate_reasserts_pressure_after_deviation": bool(re.search(r"timeline unchangeable|still getting married|destined|fate.*unchanged|same ending|fate (?:interferes|pushes back|reasserts)", full)),
        "ending_converts_reversal_into_legal_or_financial_consequences": bool(re.search(r"arrest|sentenced|prison|fraud|money laundering|financial crime|bankrupt|assets|court|judge|shares", ending)),
        "ex_regression_is_not_rewarded_with_reunion": bool(re.search(r"killed that version|that .* is dead|dead long ago|you killed her|not falling|never forgive|good ex.*ghost|don.?t deserve|refuse", ending or full)) and not explicit_ex_reunion,
        "romance_is_chosen_after_autonomy_not_payment_for_revenge": bool(re.search(r"i want to spend|marry me|yes\b|love you|choose|free|freedom|not because|rest of my life", ending)) and not coerced_romance,
    }
    labels = {
        "tragic_original_endpoint_is_dramatized_before_rewrite": "the rewrite premise lacks a concrete original tragic endpoint to overturn",
        "meta_knowledge_is_specific_not_omniscient": "story knowledge is vague omniscience rather than specific plot landmarks, identity secrets, or canon events",
        "initial_betrayal_is_reputational_and_material": "the original betrayal is private rudeness rather than public reputation, media, assets, pregnancy, or corporate harm",
        "protagonist_counterperforms_with_evidence": "the heroine wins by outburst rather than counterperformance backed by reports, proof, lawyers, records, video, or public procedure",
        "villain_alliance_begins_transactional_and_distrustful": "the villain alliance becomes instant trust/romance instead of a tested transaction with distrust, debt, threat, or proof",
        "villain_has_independent_vendetta_and_vulnerability": "the villain ally is a powerful accessory rather than a person with independent vendetta, backstory, and vulnerability",
        "heroine_competence_extends_beyond_romantic_seduction": "the heroine's competence is only desirability rather than creative, legal, corporate, strategic, or craft capability",
        "family_repair_is_independent_of_romance": "family repair is absent or used only as a romance accessory",
        "institutional_power_struggle_is_procedural": "power reversal lacks bidding, shares, board, DNA, court, police, proposal, or inheritance procedure",
        "canon_fate_reasserts_pressure_after_deviation": "once the plot is changed, fate stops resisting, removing the central meta-narrative tension",
        "ending_converts_reversal_into_legal_or_financial_consequences": "the ending remains emotional rather than converting exposure into legal, corporate, or financial consequences",
        "ex_regression_is_not_rewarded_with_reunion": "the cheating ex's late regression is rewarded instead of recognizing that the prior loving self is gone",
        "romance_is_chosen_after_autonomy_not_payment_for_revenge": "the villain romance reads as payment for alliance/revenge rather than a chosen relationship after autonomy",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Scripted-fate villain-alliance drama works when the original tragic endpoint is dramatized, meta-knowledge is limited to specific canon landmarks, the heroine counterperforms betrayal with evidence and institutional procedure, the villain alliance starts distrustful and transactional, both parties retain independent wounds and competence, canon fate keeps reasserting pressure, and the ending converts reversal into legal/financial consequences before freely chosen romance.",
    }

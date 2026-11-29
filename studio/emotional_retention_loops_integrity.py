"""Emotional polarity and retention-loop integrity for long-form architecture.

This is a creative warning system, not a performance predictor. It checks
whether sequence-level emotion, turns, and hooks create changing pressure and
meaningful payoff rather than generic cliffhanger wallpaper.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

EXPANSION = {"purpose", "agency", "hope", "confidence", "resolve", "belonging", "relief", "trust", "love", "safety", "dignity", "warmth", "courage", "connection", "joy", "vindication", "home", "recognition", "tenderness", "competence", "self-direction", "permission", "authorship", "change", "trust", "direction"}
CONTRACTION = {"shame", "fear", "vulnerability", "despair", "grief", "helplessness", "loss", "humiliation", "panic", "guilt", "guilty", "emergency", "self-concealment", "concealment", "suspicion"}
MOBILIZING = {"anger", "urgency", "determination", "danger", "pressure"}
GENERIC_HOOK_PATTERNS = re.compile(r"what happens next|what will happen|will she survive|will he survive|will they survive|will she succeed|will he succeed|will they succeed|can they win|who will win|you won't believe|find out next time|to be continued", re.I)
QUESTION_OPENERS = re.compile(r"\b(?:why|how|which|what|whose)\b", re.I)
TURN_ACTION = re.compile(r"\b(?:cross|offer|protect|hid|choose|refus|reveal|accus|fram|separat|steal|plant|read|find|show|expos|confront|repair|return|open|shar|admit|los|win|break|build|testif|rescu|attack|escap|betray|promis|accept|repeat|threaten|treat|begin|divert|throw|derail|appear|enter|lead|attract|free|play|reinterpret|force|answer)\w*", re.I)
PRESSURE_TERMS = re.compile(r"maximum|irreversible|public|accusation|frame|framed|exposure|separation|loss|deadline|arrest|betrayal|collapse|point of no return|no way back|revers\w*|rescue obligation|turn back", re.I)
SPECIFIC_TERMS = re.compile(r"\b(?:creature|dragon|child|proof|evidence|ledger|witness|timeline|fire|oven|debt|home|key|object|letter|recording|ledger|system|audience|trap|secret|identity|license|contract|wound|scar|mark|guild|family|mother|father|sister|brother|husband|wife|lover|monster|mermaid|machine|archive|garden|work|craft)\b", re.I)
SEQUEL_BAIT = re.compile(r"new enemy|another threat|not over|just beginning|sequel|next war|elsewhere|to be continued", re.I)
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "without", "before", "after", "when", "while", "what", "will", "would", "could", "can", "how", "why", "which", "whose", "does", "did", "is", "are", "was", "were", "she", "he", "they", "her", "his", "their", "them", "person", "story", "audience", "protagonist",
}


def _flat(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(_flat(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_flat(v) for v in value)
    return ""


def _emotional_endpoint(shift: str) -> str:
    if " to " in shift.lower():
        return shift.lower().rsplit(" to ", 1)[-1].strip()
    return shift.lower().strip()


def _polarity(endpoint: str) -> str:
    words = set(re.findall(r"[a-z]+", endpoint.lower()))
    hits = sum(bool(words & group) for group in (CONTRACTION, EXPANSION, MOBILIZING))
    if hits > 1:
        return "mixed"
    if words & CONTRACTION:
        return "contraction"
    if words & EXPANSION:
        return "expansion"
    if words & MOBILIZING:
        return "mobilizing"
    return "unknown"


def _hook_kind(hook: str) -> str:
    text = hook.lower()
    if re.search(r"audience|trap|secret|hidden|identity|who planted|does not know|before the protagonist", text):
        return "dramatic_irony_or_secret"
    if re.search(r"proof|evidence|detail|timeline|ledger|witness|record|object|mark|document", text):
        return "proof_or_investigation"
    if re.search(r"trust|kindness|love|bond|creature|child|belonging|family|care|contact", text):
        return "relationship_or_belonging"
    if re.search(r"cost|sacrifice|moral|willing|price|survive|choice|sell|cage|own", text):
        return "moral_cost_or_choice"
    if re.search(r"home|debt|status|shame|public|work|livelihood|license|guild", text):
        return "status_home_or_economics"
    if re.search(r"attack|war|monster|danger|storm|battle|threat", text):
        return "threat_or_spectacle"
    return "generic"


def _salient_words(text: str) -> set[str]:
    words = set(re.findall(r"[a-z][a-z'-]{3,}", text.lower()))
    return {word.strip("'-") for word in words if word.strip("'-") not in STOPWORDS}


def _specific_hook(hook: str) -> bool:
    if GENERIC_HOOK_PATTERNS.search(hook):
        return False
    return bool(SPECIFIC_TERMS.search(hook)) or len(_salient_words(hook)) >= 3


def _sequel_bait(hook: str) -> bool:
    if not SEQUEL_BAIT.search(hook):
        return False
    negated = re.search(r"rather than|instead of|answers? .*rather than|not .*teas", hook.lower())
    return not bool(negated)


def evaluate_emotional_retention_loops(premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    sequences = architecture.get("sequences") or []
    if len(sequences) < 4:
        return {
            "applies": bool(sequences),
            "score_0_to_1": 0.0 if sequences else 1.0,
            "warnings": ["not enough sequence architecture to evaluate emotional polarity or retention loops"] if sequences else [],
            "checks": {},
            "craft_rule": "Long-form retention requires changing emotional pressure, specific questions, meaningful turns, and payoff-linked closure.",
        }

    rows = []
    for index, seq in enumerate(sequences):
        shift = str(seq.get("emotional_shift") or "")
        endpoint = _emotional_endpoint(shift)
        hook = str(seq.get("retention_hook") or "")
        turn = str(seq.get("turn") or "")
        rows.append({
            "sequence": seq.get("sequence", index + 1),
            "endpoint": endpoint,
            "polarity": _polarity(endpoint),
            "hook": hook,
            "hook_kind": _hook_kind(hook),
            "specific_hook": _specific_hook(hook),
            "turn_action": bool(TURN_ACTION.search(turn)),
            "text": _flat(seq).lower(),
        })

    polarities = [row["polarity"] for row in rows]
    non_final = polarities[:-2] if len(polarities) > 2 else polarities
    max_same_run = 1
    run = 1
    for before, after in zip(non_final, non_final[1:]):
        run = run + 1 if before == after and before != "unknown" else 1
        max_same_run = max(max_same_run, run)
    contraction_count = non_final.count("contraction")
    expansion_count = non_final.count("expansion")

    hook_kinds = [row["hook_kind"] for row in rows[:-1]]
    hook_counts = Counter(hook_kinds)
    generic_count = sum(1 for row in rows[:-1] if GENERIC_HOOK_PATTERNS.search(row["hook"]))
    specific_count = sum(1 for row in rows[:-1] if row["specific_hook"])

    later_texts = []
    for idx, row in enumerate(rows):
        later_texts.append("\n".join(later["text"] for later in rows[idx + 1:]))
    payoff_overlap_ratios = []
    unresolved_hooks = []
    for row, later_text in zip(rows[:-1], later_texts[:-1]):
        salient = _salient_words(row["hook"])
        if not salient:
            payoff_overlap_ratios.append(0.0)
            unresolved_hooks.append(row["sequence"])
            continue
        later_words = _salient_words(later_text)
        overlap = len(salient & later_words) / max(1, min(len(salient), 8))
        payoff_overlap_ratios.append(overlap)
        if overlap < 0.18:
            unresolved_hooks.append(row["sequence"])
    hook_payoff_ratio = sum(1 for ratio in payoff_overlap_ratios if ratio >= 0.18) / max(1, len(payoff_overlap_ratios))

    ending_text = _flat(architecture.get("ending_payoff") or {}).lower() + "\n" + "\n".join(row["text"] for row in rows[-2:])
    central_question = str(architecture.get("central_dramatic_question") or premise.get("central_dramatic_question") or "")
    central_overlap = len(_salient_words(central_question) & _salient_words(ending_text))
    opening_text = _flat(premise.get("opening_event") or {}).lower() + "\n" + _flat((premise.get("emotional_engine") or {}).get("wound") or "").lower()
    opening_overlap = len(_salient_words(opening_text) & _salient_words(ending_text))
    final_hook = rows[-1]["hook"]
    release_format = str(premise.get("release_format") or "").lower()
    standaloneish = "serial" not in release_format and "season" not in release_format

    checks = {
        "emotional_endpoints_are_legible": all(row["polarity"] != "unknown" for row in rows),
        "pressure_and_relief_both_exist_before_finale": contraction_count >= 1 and expansion_count >= 2,
        "no_monotone_polarity_run_before_finale": max_same_run <= 3,
        "sequence_turns_change_power_information_or_relationship": sum(1 for row in rows if row["turn_action"]) / len(rows) >= 0.75,
        "first_hook_is_specific_and_early": bool(rows[0]["specific_hook"]),
        "hooks_are_specific_not_generic_cliffhangers": generic_count == 0 and specific_count / max(1, len(rows) - 1) >= 0.6,
        "hook_types_vary_across_the_film": len(hook_counts) >= min(3, max(1, len(rows) - 1)),
        "questions_are_not_only_yes_no": sum(1 for row in rows[:-1] if QUESTION_OPENERS.search(row["hook"])) >= 1,
        "most_hooks_are_escalated_or_answered_later": hook_payoff_ratio >= 0.6,
        "midpoint_creates_public_or_irreversible_pressure": bool(PRESSURE_TERMS.search(str(architecture.get("midpoint_reversal") or "").lower())),
        "ending_addresses_central_dramatic_question": central_overlap >= 2,
        "ending_repays_opening_wound_or_material_stakes": opening_overlap >= 2,
        "standalone_final_hook_repays_instead_of_teasing_unrelated_sequel": not standaloneish or not _sequel_bait(final_hook),
    }
    labels = {
        "emotional_endpoints_are_legible": "some emotional shifts do not resolve to legible emotional states",
        "pressure_and_relief_both_exist_before_finale": "the sequence chain lacks both contraction/pressure and expansion/relief before the finale",
        "no_monotone_polarity_run_before_finale": "emotional polarity runs in one direction too long before the finale; vary pressure, relief, and mobilizing anger",
        "sequence_turns_change_power_information_or_relationship": "too many sequence turns are descriptive rather than actions that change power, information, or relationship",
        "first_hook_is_specific_and_early": "the first retention hook is generic rather than a concrete early question tied to the story engine",
        "hooks_are_specific_not_generic_cliffhangers": "retention hooks rely on generic cliffhanger language instead of specific evidence, relationship, cost, or consequence questions",
        "hook_types_vary_across_the_film": "retention hooks repeat one type of curiosity; vary relationship, proof, dramatic irony, moral cost, status/economic, and threat hooks",
        "questions_are_not_only_yes_no": "retention questions are mostly yes/no outcome questions; use why/how/which-detail curiosity where appropriate",
        "most_hooks_are_escalated_or_answered_later": "many hooks do not visibly escalate or receive later development in the architecture",
        "midpoint_creates_public_or_irreversible_pressure": "midpoint does not create public, irreversible, or point-of-no-return pressure",
        "ending_addresses_central_dramatic_question": "ending does not clearly answer or transform the central dramatic question",
        "ending_repays_opening_wound_or_material_stakes": "ending does not repay the opening wound, home/economic stakes, or material promise",
        "standalone_final_hook_repays_instead_of_teasing_unrelated_sequel": "standalone final hook teases unrelated continuation instead of repaying the film's own question",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    score = sum(1 for ok in checks.values() if ok) / len(checks)
    return {
        "applies": True,
        "score_0_to_1": round(score, 3),
        "warnings": warnings,
        "checks": checks,
        "emotional_polarity_sequence": polarities,
        "hook_type_sequence": hook_kinds + [rows[-1]["hook_kind"]],
        "hook_payoff_ratio": round(hook_payoff_ratio, 3),
        "weakly_developed_hook_sequences": unresolved_hooks,
        "central_question_ending_overlap": central_overlap,
        "opening_wound_ending_overlap": opening_overlap,
        "craft_rule": "Retention is not constant jeopardy. Sequence emotion should move between pressure, relief, and mobilizing anger; hooks should be specific and varied; turns should change power, information, or relationship; and the ending must answer the central question while repaying the opening wound/material stakes.",
    }

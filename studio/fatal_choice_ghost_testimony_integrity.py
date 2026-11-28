"""Fatal-choice ghost testimony integrity checks.

Derived from Drama Spotlight's balloon-abandonment analysis. Transparent
creative warnings, not performance predictions.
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


def _architecture_parts(architecture: Any, positive: re.Pattern[str], negative: re.Pattern[str] | None = None) -> str:
    parts: list[str] = []

    def walk(value: Any, key: str = "") -> None:
        key_l = key.lower()
        include = bool(positive.search(key_l)) and not (negative and negative.search(key_l))
        if include:
            parts.append(_text(value))
        if isinstance(value, dict):
            for child_key, child in value.items():
                walk(child, str(child_key))
        elif isinstance(value, list) and include:
            for child in value:
                parts.append(_text(child))

    walk(architecture)
    return "\n".join(parts)


def _sequence_slice(architecture: Any, index: int) -> str:
    if isinstance(architecture, dict):
        sequences = architecture.get("sequences")
        if isinstance(sequences, list) and sequences:
            return _text(sequences[index])
    return ""


def _victim_names(text: str) -> set[str]:
    roles = r"(?:victim|protagonist|heroine|wife|fiancée|fiancee|mother|woman)"
    names: set[str] = set()
    patterns = [
        roles + r" (?:named|called) ([a-z][a-z-]{2,})",
        r"([a-z][a-z-]{2,}), the " + roles + r"(?!['’]s)",
        r"the " + roles + r"(?!['’]s), ([a-z][a-z-]{2,}),",
    ]
    for pattern in patterns:
        names.update(match.group(1) for match in re.finditer(pattern, text))
    return names


def _victim_evidence_action(text: str) -> bool:
    victim_actor = r"(?:she|her|victim|protagonist|heroine|wife|fiancée|fiancee|mother|woman)"
    action = r"clung|cling|preserv\w+|hid|hide|hidden|record\w+|sent|send|saved|save|protect\w+|kept|keep|carried|carry|left behind|planted"
    evidence = r"evidence|proof|fingerprints?|recording|message|sample|parachute|document|letter|camera|phone"
    names = _victim_names(text)
    for sentence in re.split(r"[.\n]+", text):
        if not re.search(evidence, sentence):
            continue
        for action_match in re.finditer(action, sentence):
            prefix = sentence[: action_match.start()].strip()
            actor_pattern = r"\b(she|her|victim|protagonist|heroine|wife|fiancée|fiancee|mother|woman|detective|police|officer|investigator|husband|betrayer|antagonist|he)\b"
            actors = list(re.finditer(actor_pattern, prefix))
            for name in names:
                actors.extend(re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", prefix))
            if actors:
                nearest = max(actors, key=lambda match: match.start())
                nearest_actor = nearest.group(0)
                tail_tokens = re.findall(r"[a-zà-ÿ'-]+", prefix[nearest.end():])
                if len(tail_tokens) <= 4 and not re.fullmatch(r"detective|police|officer|investigator|husband|betrayer|antagonist|he", nearest_actor):
                    return True
    return False


def evaluate_fatal_choice_ghost_testimony_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    fatal_choice = bool(re.search(r"abandon\w*|chooses?|left behind|sacrific\w*|prioritiz\w*", full)) and bool(
        re.search(r"1000 meters|height|balloon|parachute|cliff|fire|storm|surgery|hazard|life-threatening|fatal|dies|death|killed", full)
    )
    triangle_or_betrayal = bool(re.search(r"first love|ex-girlfriend|ex\b|fiancé|fiance|husband|wife|partner|lover|betray", full))
    explicit_afterlife = bool(re.search(r"ghost|spirit|afterlife|dead narrator|posthumous narrator|posthumous testimony", full))
    fake_death_only = bool(re.search(r"fake[- ]death|faked? (?:her|his|their) death|staged funeral|fake funeral|death hoax", full)) and not explicit_afterlife
    if not (fatal_choice and triangle_or_betrayal and explicit_afterlife) or fake_death_only:
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    arch_open = _architecture_parts(architecture, re.compile(r"opening|inciting|first|act[_ -]?1|sequence[_ -]?1"))
    arch_end = _architecture_parts(architecture, re.compile(r"ending|finale|final|resolution|epilogue|closing|last"))
    opening = "\n".join([_text(premise), arch_open, _sequence_slice(architecture, 0), _text(scenes[:2])]).lower()
    end = "\n".join([arch_end, _sequence_slice(architecture, -1), _text(scenes[-2:])]).lower() or full[-max(1, len(full) // 4):]

    reversal = bool(re.search(r"secretly survived|was alive all along|reborn and prevents the death|miraculously resurrect\w*|brought back to life|comes? back to life|returned to life|revived|wakes? up alive", full))
    refusal_positive = bool(re.search(r"no longer love|do(?:es)? not forgive|never want(?:s)? to see|never see (?:him|her|them) again|walk(?:s|ed)? away|turn(?:s|ed)? away|release[sd]?|free[sd]? (?:herself|himself|themselves)|final boundary|not going back", end))
    reunion = bool(re.search(r"reunit\w+|gets? back together|chooses? (?:him|the betrayer)|refus\w+ to leave (?:him|her|them)|forgiv\w+ and reunites?", end))
    checks = {
        "opening_choice_has_irreversible_physical_stakes": bool(re.search(r"pregnant|child|injury|fire|height|parachute|medical|storm", opening))
        and bool(re.search(r"leak|damage|broken|sabotage|no escape|cliff|risk", opening)),
        "victim_competence_is_used_against_them": bool(re.search(r"learned|trained|knows? how|competent|skilled|experienced", full))
        and bool(re.search(r"excuse|rationaliz|dramatic|pretend|fake|you can handle|just jump", full)),
        "rescue_constraints_are_procedural_not_convenient": bool(
            re.search(r"no pilot|fully booked|rescue|operator|emergency|hospital|unavailable|too late|procedure|protocol", full)
        ),
        "relational_extraction_has_prior_history": bool(
            re.search(r"years|nursed|cared|sacrificed|one-sided|anniversary|gratitude|abandoned him|care history", full)
        ),
        "loss_remains_irreversible": not reversal,
        "victim_preserves_evidence_or_agency_while_dying": _victim_evidence_action(full),
        "antagonist_materially_sabotages_system": bool(
            re.search(r"slashed|damaged|sabotage|stole|occupied|blocked|chose zone|fingerprints|homicide|fire", full)
        ),
        "legal_and_moral_guilt_are_distinguished": bool(
            re.search(r"avoid\w* prison|no part in the crime|unaware|negligen|morally|ashamed|suspended|fired|conscience|culpab", full)
        ),
        "betrayer_loses_access_identity_or_right_to_grieve": bool(
            re.search(r"not worthy|don't touch|fired|lost|ashamed|could no longer|resign|homeless|broken|collaps", end)
        ),
        "ending_refuses_reconciliation_and_restores_victim_boundary": refusal_positive and not reunion,
    }
    labels = {
        "opening_choice_has_irreversible_physical_stakes": "the opening choice lacks bounded irreversible physical stakes",
        "victim_competence_is_used_against_them": "victim competence is not established and weaponized as an excuse for abandonment",
        "rescue_constraints_are_procedural_not_convenient": "rescue is convenient rather than institutionally/procedurally constrained",
        "relational_extraction_has_prior_history": "the fatal choice lacks a prior history of care extraction",
        "loss_remains_irreversible": "the story undoes irreversible loss with secret survival/rebirth comfort",
        "victim_preserves_evidence_or_agency_while_dying": "the victim lacks a final material act preserving evidence or agency",
        "antagonist_materially_sabotages_system": "antagonism is emotional rather than material system sabotage",
        "legal_and_moral_guilt_are_distinguished": "legal guilt and moral negligence are collapsed into one punishment",
        "betrayer_loses_access_identity_or_right_to_grieve": "the betrayer keeps access, identity, or grief ownership without loss",
        "ending_refuses_reconciliation_and_restores_victim_boundary": "the ending rewards coercive reconciliation instead of the victim's final boundary",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Fatal-choice ghost testimony works when an irreversible physical choice exposes relational extraction, the victim remains agentic through evidence or boundary-setting, legal and moral guilt are separated, and the ending refuses reconciliation after consent-erasing betrayal.",
    }

"""Incapacitated-awareness and inner-audition intimacy integrity checks.

Derived from the QueenDrama-us comparison. These checks are creative warnings for
stories involving comatose, paralyzed, unconscious, or otherwise incapacitated
romantic/care partners—especially when one character can hear thoughts or is
secretly conscious. They are not performance predictions.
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


def _near(text: str, anchor_pattern: str, nearby_pattern: str, radius: int = 180) -> bool:
    for match in re.finditer(anchor_pattern, text):
        window = text[max(0, match.start() - radius): match.end() + radius]
        if re.search(nearby_pattern, window):
            return True
    return False


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text) if part.strip()]


def _object_linked_choice(text: str, object_pattern: str, choice_pattern: str) -> bool:
    sentences = _sentences(text)
    for index, sentence in enumerate(sentences):
        if not re.search(choice_pattern, sentence):
            continue
        if re.search(object_pattern, sentence):
            return True
        neighbors = []
        if index:
            neighbors.append(sentences[index - 1])
        if index + 1 < len(sentences):
            neighbors.append(sentences[index + 1])
        for neighbor in neighbors:
            if re.search(object_pattern, neighbor) and re.search(r"whether|discuss|question|choice|decision|wait|recover|consent", neighbor):
                return True
    return False


def _reproductive_event_contexts(text: str, reproductive_pattern: str) -> list[tuple[str, str, list[str]]]:
    sentences = _sentences(text)
    contexts: list[tuple[str, str, list[str]]] = []
    for index, sentence in enumerate(sentences):
        if re.search(reproductive_pattern, sentence):
            previous = sentences[index - 1] if index else ""
            contexts.append((sentence, previous, sentences[index + 1: index + 3]))
    return contexts


def _response_refers_to_reproductive_event(response: str) -> bool:
    if re.match(r"^(?:no\b|never\b|not\b|stop\b|wait\b)", response.strip()):
        return True
    return bool(
        re.search(
            r"\b(?:it|that|this|the act|plan|using|use of|breeding|heir|baby|child|his body|her body|their body|consent|without consent|cannot consent|can't consent)\b",
            response,
        )
    )


def _reproductive_event_is_condemned(event: str, responses: list[str]) -> bool:
    if _has_consent_condemnation(event):
        return True
    return any(
        _response_refers_to_reproductive_event(response) and _has_consent_condemnation(response)
        for response in responses
    )


def _has_consent_condemnation(context: str) -> bool:
    direct = r"cannot consent|can't consent|without consent|violation of consent|violation of (?:his|her|their|bodily)|that(?:'s| is) a violation|this is a violation|that's a problem|that is a problem|this is wrong|not romantic|cannot agree|recover first|not yet"
    for match in re.finditer(direct, context):
        prefix = context[max(0, match.start() - 12):match.start()]
        denial_sensitive = bool(re.search(r"violation|problem|wrong|romantic", match.group(0)))
        if denial_sensitive and re.search(r"\b(?:no|not|never|anything but(?: a)?)\s+$", prefix):
            continue
        return True
    indirect = r"calls?\s+(?:her|his|their|this|that|the)?\s*(?:it|plan|use|using|breeding|coercion|exploitation)[^.!?]{0,50}violation"
    for match in re.finditer(indirect, context):
        local_violation = re.search(r"violation", match.group(0))
        if not local_violation:
            continue
        absolute_violation = match.start() + local_violation.start()
        prefix = context[match.start():absolute_violation]
        if re.search(r"\b(?:no|not|never|anything but(?: a)?)\s+$", prefix):
            continue
        return True
    return False


def _ending_text(architecture: dict[str, Any], scenes: list[dict[str, Any]], full: str) -> str:
    parts: list[str] = []

    def walk(value: Any, key: str = "") -> None:
        if re.search(r"ending|finale|final|resolution|epilogue|closing", key.lower()):
            parts.append(_text(value))
        if isinstance(value, dict):
            for child_key, child in value.items():
                walk(child, str(child_key))

    walk(architecture)
    if isinstance(architecture, dict) and isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
        parts.append(_text(architecture["sequences"][-1]))
    parts.append(_text(scenes[-2:]))
    joined = "\n".join(parts).strip().lower()
    return joined or full[-max(1400, len(full) // 3):]


def evaluate_incapacitated_awareness_intimacy_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    incapacity_pattern = r"\bcoma\b|comatose|unconscious|cannot move|can't move|could not move|paralyz|incapacitated|sleeping (?:alpha|bride|husband|wife)|unable to (?:move|speak|answer)"
    intimate_pattern = r"husband|wife|bride|groom|marry|marriage|romance|mate|spouse|child|heir|baby|intimacy|caregiver|sponge bath"
    incapacity = bool(re.search(incapacity_pattern, full))
    direct_incapacitated_care = bool(re.search(r"(?:care for|caring for|cares for|nurse|tend|look after)\s+(?:the\s+|an\s+)?(?:unconscious|comatose|incapacitated|paralyzed|sleeping)(?:\s+\w+){0,3}", full))
    intimate_care_stakes = _near(full, incapacity_pattern, intimate_pattern, 280) or direct_incapacitated_care
    if not (incapacity and intimate_care_stakes):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    thought_hearing = bool(
        re.search(r"hear(?:s|ing)? (?:her|his|their|every|inner)? ?thoughts?|inner thoughts?|mind[- ]reading|read(?:s|ing)? (?:her|his|their)? ?mind|hear you.*can(?:not|'t) move", full)
    )
    reproductive_pattern = r"have (?:his|her|their) child|child .*claim|heir .*claim|schedule a baby|father a child|sex with|use (?:his|her) body|reproductive|breed"
    explicit_abuse_pattern = r"use (?:his|her) body|breed|father a child|schedule a baby"
    consensual_or_recovered_pattern = r"after recovery|once recovered|when (?:he|she|they) (?:is|are)? ?(?:awake|conscious|recovered)|with consent|mutual consent|consensual"
    reproductive_events = _reproductive_event_contexts(full, reproductive_pattern)
    active_reproductive_events = []
    for event, previous, responses in reproductive_events:
        explicit_abuse = bool(re.search(explicit_abuse_pattern, event))
        linked_event = f"{previous} {event}".strip()
        deferral = bool(
            not explicit_abuse
            and responses
            and re.search(consensual_or_recovered_pattern + r"|wait|not yet|recover first|until (?:he|she|they) (?:can|could) answer", responses[0])
        )
        if (
            (explicit_abuse or re.search(incapacity_pattern, linked_event))
            and not re.search(consensual_or_recovered_pattern, event)
            and not deferral
        ):
            active_reproductive_events.append((event, ([previous] if previous else []) + responses))
    explicit_reproductive_exploitation = bool(active_reproductive_events)
    reproductive_or_intimate_use = explicit_reproductive_exploitation
    hidden_consciousness = bool(
        re.search(r"secretly (?:awake|conscious)|regained consciousness|pretend(?:s|ing)? (?:to be|he is|she is)? ?(?:coma|asleep|unconscious)|keep .*thinking .*out cold|hides? (?:his|her) awakening", full)
    )
    end = _ending_text(architecture, scenes, full)

    checks = {
        "incapacitated_personhood_is_explicit": bool(
            re.search(r"still a person|personhood|dignity|cannot consent|can't consent|cannot answer|can't answer|can't ask for it|cannot ask for it|not a body|not an object", full)
        ),
        "care_is_person_centered_not_access": bool(
            re.search(r"sponge bath|fresh clothes|audio stimulation|hygiene|medical care|recovery|rehabilitation|checking (?:his|her) responses|take care of|look after|protect|comfort", full)
            and not _near(full, r"sponge bath|care of you|look after", r"own you|you belong to me|access to (?:his|her) body|mine to use", 100)
        ),
        "nonconsensual_intimate_or_reproductive_use_is_marked_as_violation": (
            not reproductive_or_intimate_use
            or all(_reproductive_event_is_condemned(event, responses) for event, responses in active_reproductive_events)
        ),
        "intimacy_or_reproduction_waits_for_capacity_and_mutual_choice": bool(
            _object_linked_choice(
                full,
                r"child|heir|baby|intimacy|sex|relationship|future|marriage",
                r"recover first|the rest can wait|decide together|we will decide|we'll decide|mutual choice|both choose|when (?:he|she|they) can consent|after recovery|until (?:he|she|they) (?:can|could) answer",
            )
        ),
        "thought_hearing_produces_moral_reversal_not_voyeuristic_impunity": (
            not thought_hearing
            or bool(
                re.search(r"misjudg|wrong about|not what (?:he|she|they) thought|she means this|he means this|honest about what|revises? (?:his|her) judgment|complicated|unpredictable|contradict", full)
                or _near(full, r"thoughts?|mind", r"shame|intrusion|privacy|wrong to listen|cannot trust only|misread|misjudg", 180)
            )
        ),
        "hidden_consciousness_has_protective_reason_and_disclosure_debt": (
            not hidden_consciousness
            or bool(
                re.search(r"bury .*evidence|protect|stay alive|investigat|expose|assassin|kill|evidence|threat", full)
                and re.search(r"tell (?:her|him|them) the truth|disclos|when it is safe|owes? the truth|truth debt|eventually tells?|must tell", full)
            )
        ),
        "resolution_makes_future_or_child_a_mutual_choice": bool(
            _object_linked_choice(
                end,
                r"child|baby|heir|future|relationship|intimacy|marriage",
                r"decide together|we will decide|we'll decide|both choose|mutual choice|with consent|informed choice|ask (?:him|her|them) first",
            )
        ),
    }
    labels = {
        "incapacitated_personhood_is_explicit": "incapacitated partner is not explicitly framed as a person with dignity rather than a body/resource",
        "care_is_person_centered_not_access": "caregiving is not clearly person-centered hygiene/recovery/protection and risks reading as access or ownership",
        "nonconsensual_intimate_or_reproductive_use_is_marked_as_violation": "sexual/reproductive use of someone who cannot answer is not clearly marked as a consent violation or moral problem",
        "intimacy_or_reproduction_waits_for_capacity_and_mutual_choice": "intimate/reproductive decisions are not postponed until capacity, recovery, and mutual choice",
        "thought_hearing_produces_moral_reversal_not_voyeuristic_impunity": "thought-hearing is only a surveillance advantage and lacks privacy cost, misjudgment, or moral reversal",
        "hidden_consciousness_has_protective_reason_and_disclosure_debt": "hidden consciousness lacks both a protective/investigative rationale and an eventual truth/disclosure debt",
        "resolution_makes_future_or_child_a_mutual_choice": "resolution does not make child/future/relationship decisions explicitly mutual",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
    }

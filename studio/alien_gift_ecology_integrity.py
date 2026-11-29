"""Alien gift/ecology reciprocity integrity checks.

Derived from Stellar Cinema contact/living-planet evidence. Creative warnings
only; not performance predictions.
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


def evaluate_alien_gift_ecology_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    strong_alien_contact = bool(re.search(r"\balien\b|extraterrestrial|kepler|second contact|first contact|off-world|living planet|another world|terraform|colonist|colony ship", full))
    planetary_ecology = bool(
        re.search(r"\bplanet\b", full)
        and re.search(r"ecology|reef|symbiont|parasite|infection|species|terraform|colony|colonist|living planet", full)
    )
    system = bool(re.search(r"gift|lantern|stone|lamp|ecology|reef|symbiont|parasite|infection|species|terraform|colony|colonist", full))
    if not ((strong_alien_contact or planetary_ecology) and system):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    checks = {
        "alien_presence_is_person_or_ecosystem_not_only_monster": bool(re.search(r"remember|speak|chose|gift|alive|reef|symbiont|person|intelligence|they|she", full)),
        "contact_or_conflict_begins_from_reciprocal_history": bool(re.search(r"thirty years ago|remember you|return your gift|came to thank|first contact|second contact|before you came|shared|history", full)),
        "gift_or_technology_has_rules_costs_and_limits": bool(re.search(r"stone|lamp|light|age slowly|forty days|carrier|keeper|cannot|cost|limit|only one|empty", full)),
        "gift_becomes_an_economic_system_not_only_magic": bool(re.search(r"tin|token|buy|sell|crate|market|fund|work|foreman|quartermaster|trade|ledger|payment", full)),
        "extraction_targets_culture_memory_or_ecology_not_only minerals": bool(re.search(r"songs?|voice|memory|stories|reef|air|ground|seeds?|cells?|culture|old songs", full)),
        "selective_access_creates inequality_or_gatekeeping": bool(re.search(r"only one|couldn't buy|apply|chosen|kept|in charge|defending them|gate|broker|fund|tokens", full)),
        "ecological_behavior_is_observed_as repeatable evidence": bool(re.search(r"never eat|carry.*somewhere|chose not to strike|doesn't touch|only earth plants|clean|white cells|every time|watched|observed", full)),
        "violence_is_reframed_as_misclassification_or immune_response": bool(re.search(r"monster|infection|fever|body fighting|parasite|symbiont|white cells|doesn't hate|no hatred|guardian", full)),
        "resolution_redistributes_or_shares_the gift rather than crowning one owner": bool(re.search(r"give it to all|give them back to all|to all of us|everyone|shared|communal|no one owner|belonged only to the living", ending)),
        "ending_preserves_local_agency_and_future_diplomatic_risk": bool(re.search(r"foreman|they will finish|proposal|rules our world|will not want|leave|go home|next threat|worth defending|decide before", ending)),
        "wonder_is_grounded_in_communal_or_ecological ritual": bool(re.search(r"lantern|hand to hand|one line|songs|light|gates|reef|shore| crater|ritual|everyone", full)),
    }
    labels = {
        "alien_presence_is_person_or_ecosystem_not_only_monster": "the alien presence remains monster/spectacle rather than person, intelligence, or living ecological system",
        "contact_or_conflict_begins_from_reciprocal_history": "contact lacks a prior reciprocal history, debt, memory, or gift that complicates simple invasion",
        "gift_or_technology_has_rules_costs_and_limits": "the gift/technology is magic without rules, carriers, costs, duration, aging, access, or limits",
        "gift_becomes_an_economic_system_not_only_magic": "the gift never enters labor, trade, tokens, ledgers, markets, or institutional allocation",
        "extraction_targets_culture_memory_or_ecology_not_only minerals": "extraction remains generic resource theft rather than taking songs, voices, memory, air, ecology, or cultural continuity",
        "selective_access_creates inequality_or_gatekeeping": "access is not socially stratified; the gift does not create keepers, gatekeepers, funds, or inequality",
        "ecological_behavior_is_observed_as repeatable evidence": "ecological intelligence is asserted rather than inferred from repeated observed behavior and exceptions",
        "violence_is_reframed_as_misclassification_or immune_response": "violence remains good-human/bad-alien instead of being reframed through misclassification, fever, immunity, or protection",
        "resolution_redistributes_or_shares_the gift rather than crowning one owner": "the ending crowns a chosen owner instead of redistributing/sharing the gift or restoring communal access",
        "ending_preserves_local_agency_and_future_diplomatic_risk": "the ending solves everything through departure rather than preserving local agency, unfinished governance, and diplomatic risk",
        "wonder_is_grounded_in_communal_or_ecological ritual": "wonder is only scale/spectacle rather than a communal or ecological ritual such as lanterns, songs, hand-to-hand return, gates, reef, or shore",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "An alien gift/ecology story works when contact grows out of reciprocal history, gifts have rules and carriers, allocation creates political economy and inequality, extraction threatens culture/ecology rather than only minerals, intelligence is inferred from repeatable behavior, violence is reframed as misclassification or immune response, and resolution redistributes the gift while preserving local agency and future diplomatic risk.",
    }

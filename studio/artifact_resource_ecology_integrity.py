"""Artifact/resource ecology integrity checks.

Derived from Grand Drama Hub cultivation hit/medium/low evidence. Creative
warnings only, not performance predictions. Applies when a magical artifact,
duplication cheat, or cultivation resource system drives progression.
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


def evaluate_artifact_resource_ecology_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    artifact = bool(re.search(r"artifact|black pot|black jar|cauldron|mirror|\bring\b|orb|duplicat|copy|companion artifact", full))
    resource = bool(re.search(r"pill|herb|spirit stone|spirit root|cultivat|alchemy|refin|craft|resource|market|mine|artifact", full))
    progression = bool(re.search(r"cultivat|level|tier|rank|realm|progression|master|sect|power|upgrade", full))
    if not (artifact and resource and progression):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(3, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    sexual_coercion = bool(re.search(r"force (?:her|him|them)|sexual assault|rape|molest|grope|peep|voyeur|bath(?:ing)? .*without|what a real man is|leave no one alive.*beauty|beautiful.*real man", full))
    sexual_condemned = bool(re.search(r"villain|crime|violation|wrong|punish|consequence|called out|not romantic|consent|pervert.*consequence", full))

    checks = {
        "artifact_has_explicit_limits": bool(re.search(r"only cop(?:y|ies)|can't copy|cannot copy|doesn't copy|limit|cost|consumes|time|natural things|man made|grade|cooldown|condition", full)),
        "cheat_creates_production_chain_not_free_power": bool(re.search(r"duplicate .*herb|copy .*herb|learn .*refin|alchemy|craft|forge|production|materials?|ingredients?|pill fire|manual|technique", full)),
        "progression_requires_skill_failure_and_time": bool(re.search(r"fail|practice|train|learn|study|months?|years?|half a year|manual|master|mentor|trial|experiment", full)),
        "resource_scarcity_is_transformed_not_erased": bool(re.search(r"consumption|too high|scarce|limited|not enough|cost|strip|bare|only|grade|rare|supply", full)),
        "market_has_concrete_prices_bargaining_and_security": bool(re.search(r"spirit stones?|price|bargain|sell|buy|trade|market|merchant|rob|murder|conceal|identity|followed|tracking", full)),
        "wealth_visibility_creates_social_danger": bool(re.search(r"rob|murder|kill.*reward|bounty|track|follow|conceal|envy|jealous|steal|ambush|raid|threat", full)),
        "sect_or_faction_politics_compete_over_resources": bool(re.search(r"sect|elder|patriarch|clan|disciple|contribution|subsidy|resource|leader|faction|alliance|rebellion", full)),
        "powerful_characters_can_depend_on_weaker_competence": bool(re.search(r"suppressed|can't use|cannot use|rely on|protect me|weaker|low[- ]level|junior|qi condensation|local knowledge|guide|formation|array", full)),
        "payment_does_not_buy_loyalty_or_care": bool(re.search(r"not.*only cares about profit|gentleman takes no handouts|don't need.*stones|refuse|decline|not for money|loyal|betray|promise|care", full)),
        "sexual_coercion_is_not_comic_or_romantic_reward": (not sexual_coercion) or sexual_condemned,
        "ending_commits_to_moral_or_relational_position_before_hook": bool(re.search(r"protect|rescue|save|family|mother|home|promise|refuse|choice|loyal|justice|independent|alliance|return|reunion", ending)),
    }
    labels = {
        "artifact_has_explicit_limits": "the artifact/cheat is an unlimited convenience rather than a rule-bound mechanism with copying limits, costs, time, grade, or material constraints",
        "cheat_creates_production_chain_not_free_power": "duplication/magic skips the production chain instead of converting raw abundance into alchemy, craft, technique, or infrastructure problems",
        "progression_requires_skill_failure_and_time": "the protagonist becomes powerful without learning, failed experiments, mentorship, practice, or time cost",
        "resource_scarcity_is_transformed_not_erased": "the cheat erases scarcity instead of moving it into consumption, refinement quality, time, knowledge, security, or rare inputs",
        "market_has_concrete_prices_bargaining_and_security": "the economy lacks concrete prices, bargaining, trade practice, identity concealment, robbery risk, or market security",
        "wealth_visibility_creates_social_danger": "visible wealth/power creates no envy, tracking, theft, bounty, robbery, or violent social consequence",
        "sect_or_faction_politics_compete_over_resources": "sects/clans are decorative rather than institutions competing over resource distribution, status, contribution, and loyalty",
        "powerful_characters_can_depend_on_weaker_competence": "hierarchy is one-way; stronger characters never become dependent on the protagonist's local knowledge, formations, care, or moral judgment",
        "payment_does_not_buy_loyalty_or_care": "care/protection is indistinguishable from purchased service rather than a moral commitment that can refuse payment",
        "sexual_coercion_is_not_comic_or_romantic_reward": "sexual coercion, voyeurism, or assault is used as spectacle/comedy/romantic reward rather than condemned and answered",
        "ending_commits_to_moral_or_relational_position_before_hook": "the ending escalates into a hook before the protagonist makes a moral, relational, protective, or independence-affirming commitment",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Artifact progression is strongest when the cheat has explicit limits and converts raw abundance into a production chain: learning, failure, time, market prices, security, faction competition, and moral choices. Power should create social danger and dependency inversions, while care must not be purchasable and sexual coercion must never be a reward.",
    }

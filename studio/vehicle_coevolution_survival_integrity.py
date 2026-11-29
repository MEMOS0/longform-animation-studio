"""Vehicle co-evolution survival integrity checks.

Derived from Star Anime road-survival hit/continuation/low evidence. These are
creative warnings for survival stories where a vehicle/mobile base evolves or is
synthesized alongside the protagonist. They are not performance predictions.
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


def evaluate_vehicle_coevolution_survival_integrity(
    premise: dict[str, Any], architecture: dict[str, Any], scenes: list[dict[str, Any]]
) -> dict[str, Any]:
    full = "\n".join([_text(premise), _text(architecture), _text(scenes)]).lower()
    vehicle = bool(re.search(r"\b(?:vehicle|van|rv|motorcycle|bike|car|truck|mobile fortress|armored vehicle|skateboard|hoverboard)\b", full))
    strong_progression = bool(re.search(r"evolv\w*|synthesi[sz]\w*|upgrade\w*|module\w*|mobile fortress|vehicle symbiosis", full))
    vehicle_terms = r"(?:vehicle|van|rv|motorcycle|bike|car|truck|mobile fortress|armored vehicle|skateboard|hoverboard)"
    vehicle_leveling = False
    direct_level_patterns = [
        rf"\b{vehicle_terms}\s+(?:slowly|quickly|eventually|finally)?\s*levels?\s+up\b",
        rf"\b{vehicle_terms}\s+(?:slowly|quickly|eventually|finally)?\s*(?:is|was|reaches?|hits?|gains?|unlocks?|upgrades?|evolves?)\s+(?:at\s+|to\s+|another\s+|a\s+)?levels?\b(?!\s+(?:with|of|in|on|to)\b)",
        rf"\blevels?\s+\d+\s+{vehicle_terms}\b",
    ]
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", full):
        if any(re.search(pattern, sentence) for pattern in direct_level_patterns):
            vehicle_leveling = True
            break
    progression = strong_progression or vehicle_leveling
    vehicle_progression = vehicle_leveling or any(
        re.search(r"evolv\w*|synthesi[sz]\w*|upgrade\w*|module\w*|mobile fortress|vehicle symbiosis", full[max(0, match.start() - 120): match.end() + 120])
        for match in re.finditer(r"\b(?:vehicle|van|rv|motorcycle|bike|car|truck|mobile fortress|armored vehicle|skateboard|hoverboard)\b", full)
    )
    survival = bool(re.search(r"\b(?:survival|survive|sandstorm|apocalypse|wasteland|road|highway|service area|supplies|water|fuel|monster|safe zone)\b", full))
    if not (vehicle and progression and survival):
        return {"applies": False, "score_0_to_1": 1.0, "warnings": [], "checks": {}}

    ending_units = scenes[-max(1, min(4, len(scenes))):] if scenes else []
    if isinstance(architecture, dict):
        for key in ("ending", "ending_payoff", "resolution", "final_act"):
            if key in architecture:
                ending_units.append(architecture[key])
        if isinstance(architecture.get("sequences"), list) and architecture["sequences"]:
            ending_units.append(architecture["sequences"][-1])
    ending = (_text(ending_units) or full[-max(1, len(full) // 3):]).lower()

    checks = {
        "vehicle_is_mobile_home_not_only_transport": bool(
            re.search(r"interior|bedroom|kitchen|bathroom|shower|water tank|food storage|shelter|climate control|washing machine|power module|living space|mobile base|fortress", full)
        ),
        "evolution_produces_visible_capability_changes": bool(
            re.search(r"adds?|install|equip|increase|capacity|armor|machine gun|weapon|defense|flight|fly|hover|speed|fuel tank|module|upgrade", full)
        ),
        "synthesis_choices_have_material_costs_and_tradeoffs": bool(
            re.search(r"materials?|fuel|coins?|condition|%|damaged|broken|choose .*(?:of|from)|only .*(?:module|option)|cost|consumes?|limited|scrap|parts", full)
        ),
        "human_vehicle_feedback_loop_has_cost": bool(
            re.search(r"vehicle symbiosis|evolve alongside|for every level|stats? .*vehicle|vehicle .*stats?|mental power|sequence|bond|maintenance|repair|driver skill|feedback", full)
            and re.search(r"cost|consumes?|mental power|fuel|maintenance|repair|damage|risk|limit|cooldown|penalty", full)
        ),
        "comfort_progression_creates_care_and_obligations": bool(
            re.search(r"cook|meal|food|water|shower|rest|sleep|shelter|protect|share|team|passenger|survivors|community|care", full)
        ),
        "route_ecology_forces_tactical_decisions": bool(
            re.search(r"sandstorm|storm|terrain|fuel|service area|safe zone|road|route|monster|ambush|checkpoint|deadline|weather|night|desert", full)
        ),
        "team_competencies_are_complementary": bool(
            re.search(r"support|crowd control|archer|medic|healer|engineer|mechanic|cook|scout|shield|driver|gunner|navigator|pilot|sequence", full)
        ),
        "power_growth_has_social_consequences": bool(
            re.search(r"trade|recruit|team|envy|jealous|raid|ambush|rob|threat|safe zone|leader|followers|debt|protection|share|community", full)
        ),
        "gendered_objectification_is_not_rewarded_as_romance": bool(
            not re.search(r"woman belongs to me|save the woman for me|take your pick of .*women|maid .*reward|sexual favor|sleep with me .*supplies", full)
            or re.search(r"villain|bastard|creep|wrong|violation|consequence|defeat|punish|not romantic|called out|threat", full)
        ),
        "ending_closes_route_loop_before_next_hook": bool(
            re.search(r"reach(?:ed)?|arrive|enter|clear|complete|secure|shelter|built|upgrade|alliance|plan|escape|safe|reward|unlock", ending)
        ),
    }
    labels = {
        "vehicle_is_mobile_home_not_only_transport": "the evolving vehicle is only transport/weaponry rather than a mobile home with shelter, water, food, hygiene, power, or living-space stakes",
        "evolution_produces_visible_capability_changes": "upgrades are abstract numbers rather than visible capability changes such as armor, weapons, capacity, flight, interior, power, or fuel systems",
        "synthesis_choices_have_material_costs_and_tradeoffs": "synthesis/upgrades lack material condition, fuel, coins, parts, mutually exclusive modules, or other costs and tradeoffs",
        "human_vehicle_feedback_loop_has_cost": "the protagonist/vehicle co-evolution is one-way or free rather than a bounded feedback loop with maintenance, fuel, damage, mental, or skill costs",
        "comfort_progression_creates_care_and_obligations": "comfort progression does not create care, feeding, hygiene, rest, protection, sharing, or passenger/community obligations",
        "route_ecology_forces_tactical_decisions": "the road is a backdrop rather than an ecology of weather, terrain, fuel, service areas, safe zones, ambushes, monsters, and route decisions",
        "team_competencies_are_complementary": "companions are decorative because support, control, engineering, healing, scouting, driving, or combat roles do not complement the vehicle plan",
        "power_growth_has_social_consequences": "vehicle power growth has no trade, recruitment, envy, raid, protection, debt, or community consequence beyond domination",
        "gendered_objectification_is_not_rewarded_as_romance": "gendered objectification or survival leverage is framed as reward/romance rather than villainy, threat, critique, or conduct with consequences",
        "ending_closes_route_loop_before_next_hook": "the ending teases escalation without first closing a local route, shelter, upgrade, alliance, challenge, or survival loop",
    }
    warnings = [label for key, label in labels.items() if not checks[key]]
    return {
        "applies": True,
        "score_0_to_1": round(sum(checks.values()) / len(checks), 3),
        "warnings": warnings,
        "checks": checks,
        "craft_rule": "Vehicle co-evolution survival works when the vehicle is a mobile home and progression object, upgrades visibly change capabilities, synthesis has material tradeoffs, human/vehicle feedback has costs, comfort creates care obligations, route ecology forces decisions, team roles complement the machine, power creates social consequences, gendered coercion is not rewarded, and each route phase closes locally before the next hook.",
    }

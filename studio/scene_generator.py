"""Generate first-pass scene screenplay units from story architecture.

These scenes are structured creative scaffolds: they preserve causality, power
change, subtext, sound negative space, and edit hooks so a later writing/directing
pass can deepen them rather than inventing structure from nothing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .creature_dialogue import creature_dialogue_materials
from .creature_lineage_dialogue import creature_lineage_scene_materials
from .social_dialogue import social_test_dialogue_materials
from .survival_scene import compressed_survival_scene_materials
from .transformation_scene import transformation_scene_materials
from .sound_music_arc_integrity import has_dynamic_drop as has_directed_dynamic_drop
from .relational_visual_motif_integrity import object_meaning_tokens

POWER_START = [
    "socially exposed and institutionally powerless",
    "dependent on care but beginning to act",
    "emotionally bonded but economically vulnerable",
    "competent but not yet publicly believed",
    "publicly accused and close to maximum powerlessness",
    "no longer passive but still outmatched",
    "morally credible and nearly ready to confront power",
    "able to choose the terms of public repair",
]
RELATIONAL_VISUAL_MOTIF_STATES = [
    "held or positioned close to the vulnerable body/bond as secret protection",
    "used inside care labor or shelter behavior without becoming an ownership claim",
    "gripped, hidden, or controlled when extraction pressure threatens the bond",
    "revealed to one witness as proof of competence, care, or cost",
    "publicly exposed, seized, or reinterpreted as evidence against the vulnerable bond",
    "handled jointly during investigation or preparation while the protagonist keeps agency",
    "offered, placed, or opened only after consent, restitution, or accountable repair",
    "left, shared, or opened in the communal/final space as transformed chosen bond rather than possession",
]


POWER_END = [
    "protector with a defined relational duty",
    "worker with a first zone of dignity",
    "threatened but visibly competent",
    "dangerous enough to provoke the antagonist",
    "stripped of status but in possession of the decisive question",
    "active investigator with an accountable alliance",
    "author of the coming public reversal",
    "secure in agency, work, truth, and chosen belonging",
]
SUBTEXT = [
    "Care is meaningful only when it crosses a social boundary at cost.",
    "Help becomes dignity when it creates work rather than dependence.",
    "Love and trust are shown through repeated protection, not declared as feelings.",
    "Competence threatens people whose power depends on others remaining illegible.",
    "Public shame is an attack on identity before it is an attack on facts.",
    "Agency means accepting help without surrendering authorship of the proof.",
    "Forgiveness is not owed before conduct changes.",
    "Belonging is chosen when the wound-space becomes reversible and shared.",
]


def scene_from_sequence(sequence: dict[str, Any], premise: dict[str, Any], index: int, previous_sequence: dict[str, Any] | None = None) -> dict[str, Any]:
    object_name = premise.get("meaning_carrier", {}).get("object_or_space", "inherited object")
    motif = premise.get("meaning_carrier", {}).get("sensory_signature") or f"{object_name} contact, material resonance, and restrained breath"
    visual = sequence.get("visual_setpiece", "a status space under pressure")
    turn = sequence.get("turn", "the power balance changes")
    clue = sequence.get("new_capability_or_clue", "a new clue or capability appears")
    relationship = sequence.get("ally_or_relationship_change", "the relationship balance changes")
    hook = sequence.get("retention_hook", "what will this choice cost?")
    function = sequence.get("function", "escalate the dramatic question")
    sound = sequence.get("sound_design_intent", "prioritize breath, room tone, and object texture over constant score")
    emotional_shift = sequence.get("emotional_shift", "pressure to resolve")
    line_options = [
        ["Sit here if you choose. No one eats beneath us again.", "I will protect her before I protect myself.", "Let them laugh; I won't leave her alone."],
        ["I will work for my shelter, not sell my shame.", "Take the wage only when the work is real.", "I can help if you let me stand on my own feet."],
        ["I refuse to hide the work my hands can prove.", "Watch what this object remembers.", "If you trust me, don't ask me to become small again."],
        ["Stop the spectacle before someone else pays for your pride.", "I can prove the flaw if you give me the bench.", "Power built on someone else's hands always leaves a mark."],
        ["I did not take it. Let me prove who did.", "Do not mistake survival for consent.", "You can chain my name, but you can't make the evidence obey you."],
        ["Help me, but do not take the proof from my hands.", "I choose the risk because silence costs more.", "The object remembers what power overlooked."],
        ["I choose the room, the witnesses, and the questions.", "If you want forgiveness, change what you do before you ask for trust.", "Give me back the proof and I will show you the truth."],
        ["This floor is not punishment anymore. Everyone sits by choice.", "I refuse revenge without repair.", "We save the legacy by opening the doors, not by becoming the cage."],
    ]
    lighting_designs = [
        {"key_light": "cold overhead or public practicals press downward while the vulnerable figure remains readable", "color_temperature": "cold/neutral public light with one small warm or saturated object glint", "contrast": "hard vertical contrast", "visibility_motivation": "status spectacle and exposure", "final_light_change": "the meaning-carrier catches a small readable glint despite hostile light"},
        {"key_light": "lower practical/work light moves closer to hand, body, shelter, or care labor", "color_temperature": "cold edges warmed only by chosen labor or protection", "contrast": "softening horizontal contrast", "visibility_motivation": "work and care must remain practically visible", "final_light_change": "object/body contact becomes easier to read without romanticizing scarcity"},
        {"key_light": "institutional, mechanical, or territorial light cuts across the previous warmth", "color_temperature": "cool institutional or hostile tones interrupted by the object's/material's identifying color", "contrast": "broken contrast and interrupted sightlines", "visibility_motivation": "control systems trying to make competence illegible", "final_light_change": "the identifying mark or material trace becomes readable through a narrow beam"},
        {"key_light": "task lighting follows hands, tools, movement, or creature response rather than heroic faces", "color_temperature": "mixed work colors, neither glamorous nor uniformly dark", "contrast": "competence pools against door/lock/predator/authority shadow", "visibility_motivation": "procedure and risk must be spatially legible", "final_light_change": "a completed action or proof detail remains visible as control interrupts the space"},
        {"key_light": "harsh public/exposure light flattens the accused or protective body", "color_temperature": "overbright public color against shadowed witness or vulnerable anchor", "contrast": "maximum public contrast", "visibility_motivation": "humiliation, attack, accusation, or exposure", "final_light_change": "the decisive proof/object/vulnerable body stays visible at low or marginalized level"},
        {"key_light": "forensic side light rakes across objects, records, terrain, mechanisms, or witnesses", "color_temperature": "alternating cool evidence light and warmer care/craft practicals", "contrast": "layered investigative contrast", "visibility_motivation": "proof assembly and causal linkage", "final_light_change": "independent proof elements align in one readable visual path"},
        {"key_light": "controlled low-key light strips away spectacle while keeping hands, object, breath, and witness readable", "color_temperature": "restrained near-monochrome with one recurring warm/cold motif color", "contrast": "quiet narrowed contrast", "visibility_motivation": "reconsolidation and irreversible choice", "final_light_change": "the decisive object/proof/relationship remains visible without triumph lighting"},
        {"key_light": "the opening hostile public light returns but is reorganized by shared action and open access", "color_temperature": "the original cold/public palette transformed by warm communal, free, or environmental light", "contrast": "horizontal shared contrast replaces vertical spectacle", "visibility_motivation": "restoration, return, consent, or communal consequence", "final_light_change": "the opening shadow/glare becomes shared visibility rather than erasing the cost"},
    ][index - 1]
    key_lines = line_options[index - 1]
    first_image_override = None
    final_image_override = None
    generic_face_reactions = [
        "her eyes drop under pressure, then fix on the vulnerable person's hands or body rather than the dominant crowd",
        "her jaw tightens while her hands continue the practical task instead of pleading for permission",
        "her gaze catches the crucial object/mark and holds there while fear remains visible in her shoulders",
        "her breath shortens when control interrupts competence, but her fingers finish the exact necessary motion",
        "her face freezes under accusation or threat, then turns toward the person or creature she can still protect",
        "her eyes move between object, record, witness, and space as separate facts become one proof chain",
        "grief reaches her eyes without collapse; she keeps the decisive object or path visible and waits for others to choose",
        "her face unguards into tired recognition as bodies, work, or movement become chosen rather than forced",
    ]
    generic_verticals = [
        "status height, predator scale, or audience control dominates the frame while vulnerable figures remain legible in the foreground",
        "horizontal labor, care, shelter, or threshold surfaces answer the opening hierarchy with shared practical ground",
        "institutional aisles, machinery, terrain, or social lanes compress the vulnerable body while witness sightlines quietly widen",
        "doors, locks, clocks, predator paths, or authority frames interrupt but cannot contain bench/body-level competence",
        "crowd, creature, family, or institutional geometry closes around the accused/protective body while proof remains visible at ground level",
        "proof, objects, bodies, and material traces spread across horizontal surfaces rather than heroic elevation",
        "the original arena returns, but the protagonist controls distance, timing, placement, and who may enter the sightline",
        "vertical hierarchy resolves into shared ground, open thresholds, free movement, or communal work rather than triumphant elevation",
    ]
    face_reaction_override = generic_face_reactions[index - 1]
    vertical_override = generic_verticals[index - 1]
    sound_override = None
    spoken_exchange = []
    scene_rhythm = "enter inside pressure, compress the objection into a concrete unsafe choice, let the protagonist answer through behavior, then end on proof/cost rather than explanation"
    rewrite_directives = [
        "make pressure procedural and specific rather than generically cruel",
        "let the protagonist answer through action or refusal rather than theme explanation",
        "end on visible proof, cost, or changed access instead of explanation",
    ]
    opposition_beats = [
        {"beat": "external_pressure", "voice": "antagonist or social crowd", "dramatic_job": turn, "writing_note": "pressure must be specific behavior, not generic cruelty"},
        {"beat": "witness_objection", "voice": "caregiver, worker, or vulnerable witness", "dramatic_job": relationship, "writing_note": "the objection should make the safe choice reasonable"},
        {"beat": "protagonist_decision", "voice": "protagonist", "dramatic_job": sequence.get("protagonist_choice", "act despite cost"), "writing_note": "the answer is a choice or refusal, not a theme statement"},
        {"beat": "evidence_or_cost", "voice": "object, proof, or consequence", "dramatic_job": clue, "writing_note": "the scene must leave a visible cost or proof implication"},
    ]
    if premise.get("channel_contract") == "creature_lineage_melodrama":
        lineage_materials = creature_lineage_scene_materials(premise, index, object_name)
        key_lines = lineage_materials["key_lines"]
        spoken_exchange = lineage_materials["spoken_exchange"]
        scene_rhythm = lineage_materials["scene_rhythm"]
        rewrite_directives = lineage_materials["rewrite_directives"]
        opposition_beats = lineage_materials["opposition_beats"]
        sound_override = lineage_materials["sound_override"]
        first_image_override = lineage_materials["first_image_override"]
        final_image_override = lineage_materials["final_image_override"]
    if premise.get("channel_contract") == "creature_economic_melodrama":
        contract_text = json.dumps(premise, ensure_ascii=False).lower()
        heat_based = any(term in contract_text for term in ["oven", "ember", "fire", "coal", "volcanic"])
        resource = "fire" if heat_based else "water"
        system = "oven" if heat_based else "pump"
        evidence = "heat" if heat_based else "salt"
        authority = "coal guild" if heat_based else "land trust"
        trait = "feathers" if heat_based else "fins"
        object_term = str(object_name).lower()
        raw_child = str(premise.get("emotional_engine", {}).get("protective_counterforce", "the creature child"))
        creature = raw_child.split(" plus ")[0].split(";")[0].split(", whose")[0].strip() or "the creature child"
        raw_care = str(premise.get("relational_contract", {}).get("safety_or_kindness_before_power", "the caregiver"))
        caregiver = re.split(r"\s+(?:offers?|feeds?|gives?|shelters?)\s+", raw_care, maxsplit=1)[0].split(";")[0].split(" and ")[0].strip() or "the caregiver"
        creature_label = creature[:1].upper() + creature[1:]
        caregiver_label = caregiver[:1].upper() + caregiver[1:]
        protagonist_identity = str(premise.get("protagonist", {}).get("identity", "the protagonist"))
        protagonist_name = protagonist_identity.split(",")[0].strip() or "the protagonist"
        dialogue_materials = creature_dialogue_materials({
            "creature": creature,
            "creature_label": creature_label,
            "caregiver": caregiver,
            "authority": authority,
            "protagonist_name": protagonist_name,
            "object_term": object_term,
            "resource": resource,
            "system": system,
            "evidence": evidence,
            "trait": trait,
            "heat_based": heat_based,
        }, index)
        key_lines = dialogue_materials["key_lines"]
        spoken_exchange = dialogue_materials["spoken_exchange"]
        scene_rhythm = dialogue_materials.get("scene_rhythm")
        rewrite_directives = dialogue_materials.get("rewrite_directives") or []
        creature_opposition = [
            {"pressure": f"the crowd or {authority} demands that the humiliated protagonist abandon the exposed child", "objection": f"hiding {creature} can destroy the protagonist's last economic shelter", "decision": "the protagonist hides/protects before knowing whether anyone will help", "evidence_or_cost": f"the {resource} response marks {creature} as a witness rather than a commodity"},
            {"pressure": "shelter is offered in a way that could become debt, pity, or control", "objection": f"{caregiver} needs labor and honesty, not ownership of the creature", "decision": "the protagonist accepts work but refuses to monetize suffering", "evidence_or_cost": f"the {object_term} separates access from possession"},
            {"pressure": f"the {authority} repeats the public punishment and prices the creature's pain", "objection": f"selling even a little of {creature}'s value could solve the debt faster", "decision": "the protagonist chooses slower safety over profitable harm", "evidence_or_cost": f"fear, {trait}, and {evidence} make exploitation physically visible"},
            {"pressure": f"the {authority} reframes competence as theft or illegality", "objection": "one honest witness is safer than a dramatic public claim", "decision": "the protagonist protects consent before economic rescue", "evidence_or_cost": f"the {system} creates timestamps, pressure marks, or access traces"},
            {"pressure": "public accusation converts the creature into evidence and the protagonist into a thief", "objection": f"revealing {creature} may prove innocence while causing capture", "decision": "the protagonist protects the child before protecting reputation", "evidence_or_cost": f"the {object_term} falls open as proof but does not complete the chain"},
            {"pressure": "waiting for rescue would leave both truth and creature inside institutional control", "objection": "help is needed, but help can steal authorship of the proof", "decision": "the protagonist accepts accountable help while keeping control of the evidence", "evidence_or_cost": f"ledger timing, {evidence}, pressure marks, and witness geometry begin aligning"},
            {"pressure": "forgiveness or rescue is offered before restitution", "objection": "a public win without consent repair would turn the creature into a trophy", "decision": "the protagonist demands return of what papers/power stole before trust", "evidence_or_cost": f"the proof chain shows fraud and makes {creature}'s choice audible/visible"},
            {"pressure": "the ending could become possession, revenge, or escape-only relief", "objection": "community survival matters more than punishing one villain", "decision": "the protagonist chooses non-possessive belonging after safety and proof", "evidence_or_cost": f"the transformed {system} space visibly shares or rebuilds access to {resource}"},
        ]
        beat = creature_opposition[index - 1]
        opposition_beats = [
            {"beat": "external_pressure", "voice": authority, "dramatic_job": beat["pressure"], "writing_note": "pressure should arrive as a demand, payment, threat, or institutional move"},
            {"beat": "witness_objection", "voice": caregiver if index in (1, 2, 6, 8) else creature, "dramatic_job": beat["objection"], "writing_note": "the objection makes the safe choice reasonable and forces a cost"},
            {"beat": "protagonist_decision", "voice": "protagonist", "dramatic_job": beat["decision"], "writing_note": "decision is spoken through action/refusal, not theme explanation"},
            {"beat": "evidence_or_cost", "voice": object_name, "dramatic_job": beat["evidence_or_cost"], "writing_note": "end the scene with visible proof implication or irreversible cost"},
        ]
        if heat_based:
            material_motif = "blackened brass key clicks, ember breath, wing-feather tremor, and oven stone resonance"
            resource_texture = "fire crackle, coal shift, oven-door metal, warm bakery labor"
        else:
            material_motif = "blue glass vial taps, salt grains, water droplets, fin movement, and pump-stone resonance"
            resource_texture = "water droplets, pump pressure, wet stone, and shared-food labor"
        creature_sound = [
            ("public clatter and accusation thin until creature breath, infant-like movement, and the first object touch remain audible", "no heroic score yet; let the protection choice register as close breath and contact before music enters"),
            (resource_texture + " replace crowd noise as care becomes labor", "music may form a small rhythmic motif only after work/shelter becomes chosen rather than charitable"),
            ("institutional chains, coin counts, ledger paper, and hostile murmur press against small creature fear sounds", "keep the creature's fear acoustically close while power remains reverberant and distant"),
            ("practical repair textures and system mechanics carry competence; guild/customer murmur interrupts rhythm", "use sound interruptions to show the antagonist converting competence into threat"),
            ("public noise drops into room tone, heartbeat, cloth movement, and the object striking stone", "music must withhold resolution during accusation so shame remains spatial and bodily"),
            ("paper, pressure ticks, measurement scratches, witness whispers, and repeated object handling build the proof chain", "let investigation rhythm replace battle music; each proof layer should have a distinct tactile sound"),
            ("near-silent proof assembly: each ledger, trace, witness, and object placement lands as a separate acoustic event", "a restrained motif can answer earlier care sounds but must not become triumph before consent repair"),
            (resource_texture + " open into communal rhythm while the original public-humiliation sound returns transformed", "the ending motif resolves because home, consent, and shared survival are visible, not because the score insists they are resolved"),
        ]
        negative_space, music_function = creature_sound[index - 1]
        sound_mode_intents = [
            "mixed",
            "dialogue_forward",
            "mixed",
            "dialogue_forward",
            "dialogue_forward",
            "mixed",
            "sparse_reconsolidation",
            "mixed",
        ]
        sound_override = {
            "mode_intent": sound_mode_intents[index - 1],
            "dialogue_priority": "close dialogue remains intelligible beneath crowd, labor, weather, or institutional texture; creature/child breath and contact sounds remain specific rather than generic cute noise",
            "music_function": music_function,
            "silence_or_negative_space": negative_space,
            "motif": material_motif,
        }
        if "key" in object_term:
            unlock_action = f"the protagonist turns the {object_term} in the {system} lock and compares its maker mark with the first {evidence} trace"
            dropped_evidence = f"the {object_term} drops beside the exposed ledger seam as evidence"
            final_public_proof = f"the {system} ledger wall remains unlocked while the {object_term} stays visible as public proof"
        else:
            unlock_action = f"the protagonist opens the {object_term} and compares its mark with the first {evidence} trace"
            dropped_evidence = f"the {object_term} falls open as evidence"
            final_public_proof = f"the {object_term} remains open as public proof"
        creature_visuals = [
            (f"the crowd watches the protagonist being barred from the public {system} as {creature} crosses toward her", f"the protagonist kneels, hides {creature}, and closes a protective hand around the {object_term}"),
            (f"{caregiver} carries food into the shelter while the protagonist refuses payment for pain", f"the protagonist places the {object_term} beside {creature} instead of selling access to it"),
            (f"the antagonist's people chain the public {system} while {creature} shakes behind the protagonist", unlock_action),
            (f"the protagonist repairs a small {system} fault while guild/customer witnesses watch", f"she pockets a marked ledger fragment and carries {creature} away from the offer of sale"),
            (f"guards force the protagonist before the public {system} as the accusation lands", f"she shields {creature} with her body while {dropped_evidence}"),
            (f"the protagonist lifts the {object_term} over the work surface and reads pressure, timing, and witness geometry", f"the care network carries matched proof pieces toward the public hearing"),
            (f"the protagonist lays ledger, {evidence} trace, witness statement, and {object_term} in one line", f"{creature} steps forward by choice as the protagonist refuses to claim ownership"),
            (f"neighbors carry shared {resource} into the transformed {system} space", f"{creature} crosses the home threshold freely while {final_public_proof}"),
        ]
        first_image_override, final_image_override = creature_visuals[index - 1]
    transformation_materials = transformation_scene_materials(premise, index)
    if premise.get("channel_contract") == "social_test_melodrama":
        social_materials = social_test_dialogue_materials(premise, index)
        key_lines = social_materials["key_lines"]
        spoken_exchange = social_materials["spoken_exchange"]
        scene_rhythm = social_materials["scene_rhythm"]
        rewrite_directives = social_materials["rewrite_directives"]
        social_modes = ["dialogue_forward", "dialogue_forward", "dialogue_forward", "mixed", "dialogue_forward", "mixed", "sparse_reconsolidation", "mixed"]
        social_music = [
            "no heroic score yet; public laughter and room geometry must expose the status ritual before music comments",
            "a small labor rhythm may form only after shelter becomes work rather than charity",
            "institutional murmur and license language interrupt craft texture; music stays restrained",
            "a competent work pulse is interrupted by doors, locks, and institutional silence rather than becoming montage wallpaper",
            "music withholds resolution during accusation so public shame remains bodily and spatial",
            "investigation rhythm is tactile and procedural; paper, measurement, witness movement, and object contact replace battle scoring",
            "a restrained care motif may answer earlier kindness but must not become triumph before restitution",
            "the original humiliation rhythm returns transformed into communal labor/meal rhythm because access and conduct have changed",
        ]
        sound_override = {
            "mode_intent": social_modes[index - 1],
            "dialogue_priority": "close dialogue remains intelligible beneath crowd, labor, machinery, ledger, or institutional texture",
            "music_function": social_music[index - 1],
            "silence_or_negative_space": sound,
            "motif": motif,
        }
        social_final_images = [
            f"she closes a protective hand around {object_name} while the audience above misreads labor as shame",
            f"{object_name} moves from hidden inheritance onto the shared work surface as shelter becomes labor rather than charity",
            f"she turns {object_name} toward the light, exposing a maker's mark while the punishment lesson fails to erase it",
            f"she uses {object_name} to complete the repair as institutional witnesses record control instead of competence",
            f"{object_name} slides into public view while she shields the vulnerable witness instead of protecting her own image",
            f"{object_name} is measured beside independent records, changing from private memory into forensic proof",
            f"she places {object_name} openly before the same audience and steps back rather than claiming ownership of the truth",
            f"{object_name} remains in use on the communal work surface as the former punishment floor becomes chosen shared space",
        ]
        social_faces = [
            "her eyes drop under public shame, then lift toward the vulnerable person's hands instead of the laughing faces",
            "her jaw tightens at charity language while her hands keep working rather than pleading",
            "her gaze catches the object mark and holds there while fear stays visible in her shoulders",
            "her breath shortens when control interrupts the repair, but her fingers finish the exact motion",
            "her face freezes under accusation, then turns toward the witness she can still protect",
            "her eyes move from object to record to witness as separate facts become one proof chain",
            "tears reach her eyes without collapse; she keeps the object visible and waits for others to choose",
            "her face unguards into tired recognition as people sit or work by choice around her",
        ]
        social_verticals = [
            "status height stays above the grease-pit floor, but the vulnerable figures remain larger in the moral foreground",
            "table height and doorway control are answered by hands working on the same horizontal surface",
            "the institution's aisle and podium compress the object lesson while witness sightlines quietly widen",
            "office doors, locks, and raised authority frames interrupt but cannot fully contain the bench-level repair",
            "the audience circle closes around the accused body while the object remains visible at floor level",
            "proof spreads across horizontal benches, ledgers, windows, and doorways rather than heroic elevation",
            "the original audience geometry returns, but the protagonist controls placement, distance, and timing",
            "vertical status collapses into shared floor-level labor, meal space, and open access routes",
        ]
        final_image_override = social_final_images[index - 1]
        face_reaction_override = social_faces[index - 1]
        vertical_override = social_verticals[index - 1]
    if transformation_materials:
        key_lines = transformation_materials["key_lines"]
        spoken_exchange = transformation_materials["spoken_exchange"]
        scene_rhythm = transformation_materials["scene_rhythm"]
        rewrite_directives = transformation_materials["rewrite_directives"]
        first_image_override = transformation_materials["first_image"]
        final_image_override = transformation_materials["final_image"]
        sound_override = transformation_materials.get("sound_override")
    if premise.get("channel_contract") == "compressed_creature_survival":
        survival_materials = compressed_survival_scene_materials(premise, index)
        key_lines = survival_materials["key_lines"]
        spoken_exchange = survival_materials["spoken_exchange"]
        scene_rhythm = survival_materials["scene_rhythm"]
        rewrite_directives = survival_materials["rewrite_directives"]
        opposition_beats = survival_materials["opposition_beats"]
        sound_override = survival_materials["sound_override"]
        first_image_override = survival_materials["first_image"]
        final_image_override = survival_materials["final_image"]
    first_image = first_image_override or visual
    final_image = final_image_override or f"{object_name} visible after the power shift, its meaning altered by: {clue}"
    power_start = POWER_START[index - 1]
    power_end = POWER_END[index - 1]
    subtext = SUBTEXT[index - 1]
    if premise.get("channel_contract") == "compressed_creature_survival":
        power_start = survival_materials["power_start"]
        power_end = survival_materials["power_end"]
        subtext = survival_materials["subtext"]
    elif transformation_materials:
        power_start = transformation_materials["power_start"]
        power_end = transformation_materials["power_end"]
        subtext = transformation_materials["subtext"]

    rhythm_prefixes = [
        "enter inside the status/threat procedure before exposition and let protection become spatial",
        "compress care into repeatable labor or shelter behavior rather than gratitude speeches",
        "let retaliation interrupt the bond rhythm and force proof/object rules into action",
        "alternate competence procedure with institutional obstruction so skill becomes dangerous visibly",
        "slow the public rupture enough for shame/exposure to become bodily, then cut on protective choice",
        "shift into investigation/preparation rhythm where each proof or tool layer changes capability",
        "thin the pace into reconsolidation and consent before the public reversal",
        "return to the opening arena with transformed spacing, communal consequence, and no sequel-bait tail",
    ]
    scene_rhythm = rhythm_prefixes[index - 1] + "; " + scene_rhythm

    psychology_by_index = [
        ("public competence mask is pressured by humiliation", "accepting help feels like surrendering control", "hides danger and solves the first threat alone", "protects before knowing whether protection is safe"),
        ("self-reliance is tested by shelter/work", "help appears possible but is misread as debt or control", "tries to pay immediately or refuse care", "accepts work/boundary without surrendering dignity"),
        ("composure is tested by renewed extraction", "control feels safer than trust", "controls proof, creature, or access instead of asking for help", "chooses protection even when control becomes costly"),
        ("competence becomes visible and therefore dangerous", "competence must be hidden or it will be stolen", "keeps proof close and under-explains to allies", "lets one witness verify the work"),
        ("public mask collapses under accusation", "silence feels safer than exposing the vulnerable anchor", "tries to absorb punishment alone", "protects truth without surrendering the vulnerable anchor"),
        ("self-reliance becomes insufficient", "help still feels like loss of authorship", "accepts help only after controlling every term", "shares part of the proof process while keeping agency"),
        ("control must give way to trust", "winning alone feels safer than repair", "wants confession/victory before restitution", "waits for consent and makes restitution precede trust"),
        ("the old mask is no longer needed", "safety no longer requires possession", "the final temptation is control, revenge, or ownership", "opens/shares the space and lets belonging remain chosen"),
    ]
    mask_pressure, misbelief_test, defensive_behavior, change_seed = psychology_by_index[index - 1]

    sound_mode_value = (sound_override or {}).get("mode_intent", "")
    dialogue_value = (sound_override or {}).get("dialogue_priority", "close dialogue remains intelligible beneath crowd, labor, weather, or institutional texture")
    music_value = (sound_override or {}).get("music_function", "music enters only when relational power changes; it must not paper over unresolved tension")
    negative_value = (sound_override or {}).get("silence_or_negative_space", sound)
    sound_transition_source = " ".join([str(sound), str(negative_value), str(music_value)]).lower()
    has_dynamic_drop = has_directed_dynamic_drop(sound_transition_source)
    default_post_drop = f"after pressure drops, use {sound} to reveal recognition, cost, care, or belonging rather than procedure alone" if has_dynamic_drop else ""
    default_aftermath_proof = f"first five seconds after pressure drops isolate breath, footstep/contact, room tone, and the tactile sound of {object_name}, so aftermath proves cost, care, recognition, grief, or survival rather than merely the danger stopping" if has_dynamic_drop else ""
    default_sonic_subject = f"{sound}; keep the listener with vulnerable bodies/bonds and the narrative object {object_name} beneath the institutional or spectacle layer"
    default_vulnerable_audibility = f"breath, cloth/contact, small human/creature vocal sounds, and the tactile sound of {object_name} must remain audible rather than being swallowed by machinery, crowd, or score"
    object_tokens = object_meaning_tokens(object_name)
    visible_staging_text = " ".join([
        str(first_image),
        str(final_image),
        str(vertical_override or ""),
        str(function),
        str(turn),
        str(sequence.get("protagonist_choice", "")),
    ]).lower()
    object_is_staged = bool(object_tokens) and any(token in visible_staging_text for token in object_tokens)
    relational_motif_state = f"{object_name} {RELATIONAL_VISUAL_MOTIF_STATES[index - 1]}" if object_is_staged else ""

    return {
        "scene_id": f"S{index:02d}",
        "time_range": sequence.get("time_range", "0-0 minutes"),
        "objective": function,
        "conflict": turn,
        "power_position_start": power_start,
        "power_position_end": power_end,
        "turn": turn,
        "protagonist_decision": sequence.get("protagonist_choice", "act despite social cost"),
        "subtext": subtext,
        "meaning_carrier": premise.get("meaning_carrier", {}),
        "character_psychology": {
            "mask_pressure": mask_pressure,
            "misbelief_test": misbelief_test,
            "defensive_behavior": defensive_behavior,
            "change_seed": change_seed,
        },
        "visual_action": {
            "first_image": first_image,
            "face_reaction": face_reaction_override or f"the protagonist's expression shifts from {emotional_shift.split(' to ')[0]} toward controlled attention when the turn lands",
            "vertical_composition": vertical_override or "vulnerable or morally important figures remain visually legible while status power occupies height, threshold, or audience control",
            "lighting_color_design": lighting_designs,
            "relational_visual_motif_state": relational_motif_state,
            "final_image": final_image,
        },
        "dialogue_design": {
            "function": "make choices, objections, and proof implications audible rather than explaining theme",
            "subtext_rule": "characters negotiate status, debt, permission, blame, and care; they rarely name the theme directly",
            "max_exposition_sentences": 2,
            "key_lines": key_lines,
            "opposition_beats": opposition_beats,
            "spoken_exchange": spoken_exchange,
            "scene_rhythm": scene_rhythm,
            "rewrite_directives": rewrite_directives,
        },
        "sound_design": {
            "mode_intent": (sound_override or {}).get("mode_intent", ""),
            "sonic_subject": (sound_override or {}).get("sonic_subject", default_sonic_subject),
            "vulnerable_audibility": (sound_override or {}).get("vulnerable_audibility", default_vulnerable_audibility),
            "post_dynamic_drop_reframe": (sound_override or {}).get("post_dynamic_drop_reframe", default_post_drop),
            "post_drop_aftermath_proof": (sound_override or {}).get("post_drop_aftermath_proof", default_aftermath_proof),
            "dialogue_priority": (sound_override or {}).get("dialogue_priority", "close dialogue remains intelligible beneath crowd, labor, weather, or institutional texture"),
            "music_function": (sound_override or {}).get("music_function", "music enters only when relational power changes; it must not paper over unresolved tension"),
            "silence_or_negative_space": (sound_override or {}).get("silence_or_negative_space", sound),
            "motif": (sound_override or {}).get("motif", motif),
        },
        "edit_hook": {
            "entry_hook": (
                f"enter inside {visual}; establish {object_name}, power geography, and the cost of attention before explanation"
                if index == 1 or not previous_sequence
                else f"enter on the visible consequence of the prior turn — {previous_sequence.get('turn', 'the power balance changed')} — while the unanswered question remains: {previous_sequence.get('retention_hook', 'what will this cost?')}"
            ),
            "exit_hook": hook,
        },
        "failure_checks": [
            "Does the scene change power, trust, evidence, capability, or relational obligation?",
            "Is the object/space doing narrative work rather than decorative worldbuilding?",
            "Is public or institutional pressure expressed through visible behavior rather than exposition?",
            "Does the protagonist retain agency instead of being rescued into passivity?",
        ],
    }


def generate_scenes(premise: dict[str, Any], architecture: dict[str, Any]) -> list[dict[str, Any]]:
    scenes = []
    previous = None
    for i, seq in enumerate(architecture.get("sequences", [])):
        scenes.append(scene_from_sequence(seq, premise, i + 1, previous))
        previous = seq
    return scenes


def write_scenes(premise_path: Path, architecture_path: Path, output_dir: Path) -> list[dict[str, Any]]:
    premise = json.loads(premise_path.read_text(encoding="utf-8"))
    architecture = json.loads(architecture_path.read_text(encoding="utf-8"))
    scenes = generate_scenes(premise, architecture)
    output_dir.mkdir(parents=True, exist_ok=True)
    for scene in scenes:
        (output_dir / f"{scene['scene_id']}.json").write_text(json.dumps(scene, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return scenes

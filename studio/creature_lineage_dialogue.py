"""Creature-lineage dialogue scaffolds.

These are original planning scaffolds, not final shooting-script lines. They convert
lineage-recognition evidence into command-grammar collisions, pronoun reversals,
protective separation, object-mediated recognition, and non-possessive aftermath.
"""
from __future__ import annotations

from typing import Any
import re


def creature_lineage_dialogue_materials(ctx: dict[str, Any], index: int) -> dict[str, Any]:
    creature = ctx["creature"]
    creature_label = ctx["creature_label"]
    caregiver = ctx["caregiver"]
    authority = ctx["authority"]
    protagonist = ctx["protagonist_name"]
    object_term = ctx["object_term"]
    witness = ctx.get("witness") or "tower witness"
    descendant = ctx.get("descendant") or "the grown heir"

    rows = [
        [
            (authority, "The law says beast. End it before the bells.", "the culling order is delivered as procedure"),
            (caregiver, "Newborn blood is on your hands either way.", f"{caregiver} refuses to take the infant"),
            (protagonist, "Then my hands choose differently.", f"{protagonist} wraps {creature} in cloth"),
            (witness, "It breathes like a child. Look at the chest.", f"the infant creature's breath and {object_term} glint become visible"),
        ],
        [
            (authority, "Open every basket. The tower hides contraband.", "inspection turns care objects into threats"),
            (caregiver, "Milk first. Questions after he stops shaking.", f"{caregiver} places herself between basket and guard"),
            (protagonist, "Take the lamp, not the child.", f"{protagonist} hides {creature} beneath the cloth"),
            (witness, "Your lamp is smoking. The creature moved it.", f"the hidden creature accidentally alters the room's light as visible proof"),
        ],
        [
            (authority, "You kept it alive. Admit the crime.", "the interrogation begins with objecthood"),
            (caregiver, "Alive is not a crime you get to name.", f"{caregiver} withholds the hiding place"),
            (protagonist, "I kept him. I stay with him.", f"{protagonist} steps forward before anyone can search"),
            (witness, "Him? Then the order was murder.", f"the pronoun reversal lands as evidence, not speech"),
        ],
        [
            (authority, "Stand aside. Archers, take the target.", "military grammar converts the child into a target"),
            (caregiver, "He hears wings before he hears words.", f"{caregiver} warns that panic can cost him his life"),
            (protagonist, "Fly. Find the high nest. Now.", f"{protagonist} blocks the line of fire while giving separation purpose"),
            (witness, "She is inside the arrow line.", "bodily protection becomes publicly undeniable"),
        ],
        [
            (authority, "Years bury treason. They do not erase it.", "old concealment returns as political threat"),
            (caregiver, "Years also teach children who stayed.", f"{caregiver} carries memory forward instead of absolving power"),
            (protagonist, "Tell him the truth after he is safe.", f"{protagonist} chooses protection before explanation"),
            (descendant, "Then truth has teeth. Who fed him?", f"the medallion marks and aged cloth make the next generation's inherited care debt visible proof"),
        ],
        [
            (descendant, "You caged my mother. Fight me.", "revenge begins as repeated bodily challenge"),
            (authority, "I commanded the hunt. Strike if blood can undo it.", "the old power accepts bodily harm because it cannot answer kinship"),
            (protagonist, "Wait. Where did that scale-mark come from?", f"{protagonist} raises the {object_term} instead of a weapon"),
            (witness, "It matches hers. There were two.", f"the paired {object_term} interrupts the revenge loop"),
        ],
        [
            (authority, "I signed the order. I cannot unsign it.", "guilt remains attached to institutional authorship"),
            (caregiver, "No. But you can stop hiding behind it.", f"{caregiver} refuses easy absolution"),
            (protagonist, "Open the rookery before asking forgiveness.", f"{protagonist} demands restitution as behavior"),
            (creature_label, "He answers with a low cry.", f"{creature} approaches the opened threshold voluntarily, visible proof that consent replaced coercion"),
        ],
        [
            (authority, "He could have burned us all.", "danger is acknowledged rather than erased"),
            (caregiver, "He could have. He did not.", f"{caregiver} keeps agency and risk in the same sentence"),
            (protagonist, "Easy. I open my hands.", f"{protagonist} offers contact without restraint"),
            (witness, "He stays because the door is open.", "the open door and free movement are visible proof that belonging replaced capture"),
        ],
    ][index - 1]

    beat_names = ["external_pressure", "witness_objection", "protagonist_decision", "evidence_or_cost"]
    power_focus = {
        "external_pressure": [
            "legal objectification and death command", "inspection pressure against hidden care", "interrogation framed as confession", "military target procedure",
            "political erasure of old care", "revenge challenge trapped in bodily force", "institutional guilt without repair", "danger acknowledged without dehumanization",
        ],
        "witness_objection": [
            "birth/care cost made morally visible", "bodily fear outranks interrogation", "language itself becomes a moral boundary", "panic and sensory reality complicate rescue",
            "memory is transferred without absolution", "combat is interrupted by evidence", "absolution is refused until repair", "creature agency is kept visible",
        ],
        "protagonist_decision": [
            "choose protective custody through action", "trade exposure of a tool for concealment of the child", "claim personhood before defending self", "separate the child protectively while blocking fire",
            "protect before explaining lineage", "choose evidence over weapon", "require restitution before forgiveness", "offer non-possessive contact",
        ],
        "evidence_or_cost": [
            "breath/object glint proves vulnerable life", "creature behavior exposes hidden presence", "pronoun reversal exposes murderous objecthood", "body inside weapon line proves protection",
            "the next generation inherits unanswered care debt", "paired object recognition interrupts violence", "voluntary approach confirms consent", "open door makes freedom and belonging inseparable",
        ],
    }
    delivery = {
        "external_pressure": ["cold legal command", "clipped inspection order", "controlled accusation", "barked military procedure", "dry political warning", "breathless challenge", "heavy institutional admission", "quiet residual fear"],
        "witness_objection": ["grave maternal warning", "low sensory urgency", "firm linguistic boundary", "urgent creature-behavior warning", "quiet intergenerational memory", "sharp evidentiary interruption", "controlled refusal of absolution", "calm corrective clarity"],
        "protagonist_decision": ["barely audible protective choice", "quick practical substitution", "controlled pronoun reversal", "compressed protective command", "protective restraint", "urgent evidence question", "steady restitution demand", "soft contact invitation"],
        "evidence_or_cost": ["hushed observation", "startled visual recognition", "quiet moral realization", "alarmed witness call", "hard inherited question", "hushed recognition", "nonverbal voluntary movement", "quiet verification"],
    }
    acoustics = [
        "birth cloth, rain/room tone, distant bells", "basket slats, lamp smoke, cupboard breath", "stone interrogation echo, withheld breath", "bowstrings, wing panic, cloth, heartbeat",
        "old papers, fire crackle, generational silence", "armor shift, weapon drop, paired-object scrape", "door chains opening, wing breath, room tone", "wind through open threshold, contact breath, distant communal sound",
    ]
    voice_profiles = {
        authority: {
            "voice_signature": "objectifying institutional grammar: law, target, order, contraband, treason; threat is procedural rather than emotional",
            "withheld_need": "preserve authority and avoid admitting that the institution ordered violence against a child",
        },
        caregiver: {
            "voice_signature": "sensory care grammar: breath, milk, fear, memory, contact, timing; knowledge comes from hands and attention",
            "withheld_need": "keep the vulnerable alive without letting protection become possession or absolution",
        },
        protagonist: {
            "voice_signature": "short embodied choices and pronoun corrections: touch, block, hide, open, wait; conviction appears as behavior",
            "withheld_need": "protect the creature without repeating the coercive control that created the wound",
        },
    }
    witness_profile = {
        "voice_signature": "observational evidence grammar: what is seen, matched, heard, or physically undeniable",
        "withheld_need": "tell the truth without letting violence decide what the evidence means",
    }
    descendant_profile = {
        "voice_signature": "inherited wound grammar: direct accusation, bodily challenge, questions about who fed or betrayed the bond",
        "withheld_need": "turn inherited grief into truth rather than reproduce the violence that caused it",
    }

    exchange = []
    subtexts = {
        "external_pressure": "power tries to define the vulnerable body before anyone can know it",
        "witness_objection": "the objection comes from concrete sensory or relational knowledge, not abstract virtue",
        "protagonist_decision": "the protagonist answers pressure by changing what her body or hands do",
        "evidence_or_cost": "the final turn proves something verbal control can no longer erase",
    }
    for beat, row in zip(beat_names, rows):
        speaker, line, action = row
        profile = voice_profiles.get(speaker, descendant_profile if speaker == descendant else witness_profile)
        exchange.append({
            "beat": beat,
            "speaker": speaker,
            "line": line,
            "action": action,
            "subtext": subtexts[beat],
            **profile,
            "power_move": power_focus[beat][index - 1] + ("; concrete relational or bodily cost" if beat == "witness_objection" else ""),
            "listening_response": power_focus[beat][index - 1] + "; answers the preceding threat, fear, object, or bodily movement rather than speaking adjacent theme",
            "delivery": delivery[beat][index - 1],
            "status_shift": power_focus[beat][index - 1] + "; power moves through objecthood/personhood, evidence, bodily protection, or consent rather than speech volume",
            "room_sound": acoustics[index - 1],
        })

    key_lines = [line for _, line, _ in rows if line][:3]
    rhythms = [
        "birth command first; objectification is answered by hands, breath, and protective choice",
        "inspection pressure; care routines become contraband; creature behavior exposes presence",
        "interrogation narrowing; objecthood collapses through one pronoun correction",
        "military compression; care command and target command collide over one body",
        "generational memory; truth is delayed only to protect the vulnerable, then inherited",
        "revenge loop first; object recognition interrupts combat and changes the moral plane",
        "restitution before absolution; consent must become materially possible",
        "aftermath compression; danger admitted, agency preserved, belonging proven by open choice",
    ]
    return {
        "key_lines": key_lines,
        "spoken_exchange": exchange,
        "scene_rhythm": rhythms[index - 1],
        "rewrite_directives": [
            "track pronouns as power: it/thing/beast versus him/her/child/name",
            "collide care commands with institutional commands instead of writing thematic debate",
            "let paired objects, breath, marks, and voluntary movement interrupt violence",
            "keep aftermath small only after danger and guilt are explicit",
        ],
    }


def creature_lineage_scene_materials(premise: dict[str, Any], index: int, object_name: str) -> dict[str, Any]:
    """Return scene-specific lineage writing, sound, opposition, and visual staging."""
    raw_child = str(premise.get("emotional_engine", {}).get("protective_counterforce", "the creature child"))
    creature = raw_child.split(" plus ")[0].split(";")[0].split(", whose")[0].strip() or "the creature child"
    raw_care = str(premise.get("relational_contract", {}).get("safety_or_kindness_before_power", "the midwife network"))
    caregiver = re.split(r"\s+(?:offers?|feeds?|gives?|shelters?)\s+", raw_care, maxsplit=1)[0].split(";")[0].split(" and ")[0].strip() or "the midwife network"
    protagonist_identity = str(premise.get("protagonist", {}).get("identity", "the protagonist"))
    protagonist_name = protagonist_identity.split(",")[0].strip() or "the protagonist"
    authority = str(premise.get("lineage_authority") or "the culling authority").split(" and ")[0].strip() or "the culling authority"
    object_term = str(object_name).lower()
    creature_label = creature[:1].upper() + creature[1:]
    dialogue_materials = creature_lineage_dialogue_materials({
        "creature": creature,
        "creature_label": creature_label,
        "caregiver": caregiver,
        "authority": authority,
        "protagonist_name": protagonist_name,
        "object_term": object_term,
        "witness": "tower witness",
        "descendant": "the grown heir",
    }, index)

    opposition_rows = [
        ("the birth/culling order turns the creature infant into disposable evidence", "caregiver knowledge reveals that the infant is already bonded and vulnerable", "the protagonist chooses protective custody before legal safety", "breath, cloth, blood, and the paired object prove vulnerable personhood"),
        ("inspection converts ordinary care objects into contraband", "sudden exposure may panic or kill the creature", "the protagonist sacrifices a tool or safety margin to conceal the child", "the creature's behavior accidentally alters light/sound and makes hiding costly"),
        ("interrogation demands confession in objectifying language", "the safe answer would preserve the protagonist by betraying personhood", "the protagonist corrects the pronoun and claims care before self-defense", "the pronoun reversal exposes the murder inside the legal order"),
        ("military procedure turns the creature into a target", "panic and flight can kill him even if separation is necessary", "the protagonist blocks bodily harm while commanding protective escape", "her body inside the weapon line makes protection undeniable"),
        ("time is used to erase institutional responsibility", "the next generation inherits the cost and demands truth", "the protagonist delays explanation only to protect the vulnerable first", "the grown heir inherits an unanswered care debt"),
        ("inherited revenge locks violence into repetition", "fighting cannot answer who fed, hid, or betrayed the bond", "the protagonist chooses evidence over weapon", "the paired object/mark recognition interrupts combat"),
        ("institutional guilt seeks absolution without repair", "paper confession cannot reopen the space or restore trust", "the protagonist requires restitution before forgiveness", "the creature approaches voluntarily only after the threshold opens"),
        ("the ending could reduce the creature to weapon, pet, or victory proof", "danger and agency must remain visible rather than erased", "the protagonist offers contact without restraint", "the creature stays because the door is open, making freedom and belonging inseparable"),
    ]
    pressure, objection, decision, evidence = opposition_rows[index - 1]
    sound_rows = [
        ("birth breath, cloth, rain/room tone, and distant bells isolate the infant before scale or spectacle", "no triumphant theme; the first care choice must sound fragile"),
        ("basket slats, lamp smoke, cupboard breath, and soft feeding sounds replace exposition", "a restrained care rhythm may form only through repeated labor"),
        ("stone interrogation echo drops into withheld breath around the pronoun correction", "music withholds resolution so language and silence carry the moral reversal"),
        ("bowstrings, wing panic, cloth, and heartbeat compress into one held silence around protective separation", "action sound should stay bodily; creature fear remains specific"),
        ("old papers, fire crackle, and generational silence carry memory transfer", "do not drown inherited truth in nostalgia"),
        ("armor shift, weapon drop, and paired-object scrape interrupt combat rhythm", "recognition must create negative space before emotion resolves"),
        ("door chains opening, wing breath, and room tone make consent acoustically material", "restitution is heard as labor before any emotional swell"),
        ("wind through the open threshold, contact breath, and distant communal sound replace capture/closure", "music may resolve only after open-door freedom is visible"),
    ]
    negative_space, music_function = sound_rows[index - 1]
    visual_rows = [
        (f"the birth cloth hides a trembling creature infant while the culling order is read", f"the protagonist wraps the child and closes a hand around the {object_term}"),
        ("care baskets and lamps become suspicious objects while the medallion stays hidden inside the feeding cloth", "the protagonist reaches to shield the smoking lamp as the creature's hidden movement bends light across the medallion"),
        ("the interrogation table separates caregiver, authority, and accused protector while the concealed medallion presses into the protagonist's palm", "the protagonist steps forward as the pronoun correction lands, one hand still hiding the medallion"),
        ("archers draw while the creature panics behind the protector and the medallion hangs beneath the cloth", "the creature crosses toward safety carrying the medallion while the protagonist holds her body inside the weapon line"),
        (f"years later, old cloth and the surviving {object_term} pass into younger hands", "the grown heir carries the old cloth and unanswered care debt into the present"),
        ("weapons rise between the heir and old authority", f"the protagonist lowers the weapons and holds up the {object_term} or matching mark"),
        ("the rookery threshold remains chained while guilt is spoken and the matched medallion halves rest in open hands", "the creature crosses voluntarily only after the protagonist places the medallion beside the open door"),
        ("the open rookery frames wind, contact, and the medallion left unclaimed on the threshold", "the creature crosses back by choice and touches her open hand while the medallion and door remain open behind it"),
    ]
    first_image, final_image = visual_rows[index - 1]
    return {
        **dialogue_materials,
        "opposition_beats": [
            {"beat": "external_pressure", "voice": authority, "dramatic_job": pressure, "writing_note": "institutional pressure should sound procedural and objectifying"},
            {"beat": "witness_objection", "voice": caregiver if index in (1, 2, 7, 8) else "lineage witness", "dramatic_job": objection, "writing_note": "the objection must arise from sensory/care knowledge or inherited cost"},
            {"beat": "protagonist_decision", "voice": "protagonist", "dramatic_job": decision, "writing_note": "decision is embodied protection, pronoun correction, evidence choice, or consent demand"},
            {"beat": "evidence_or_cost", "voice": object_name, "dramatic_job": evidence, "writing_note": "end with proof that changes what violence or authority can no longer erase"},
        ],
        "sound_override": {
            "mode_intent": ["mixed", "dialogue_forward", "dialogue_forward", "action_or_event_dense", "mixed", "mixed", "sparse_reconsolidation", "sparse_reconsolidation"][index - 1],
            "dialogue_priority": "close dialogue remains intelligible beneath institutional echo, weapon noise, weather, or labor texture; creature breath/contact remains specific rather than generic cute noise",
            "music_function": music_function,
            "silence_or_negative_space": negative_space,
            "motif": "paired scale-medallion scrape, infant breath, wingcloth friction, threshold chain, and open-door wind",
        },
        "first_image_override": first_image,
        "final_image_override": final_image,
    }

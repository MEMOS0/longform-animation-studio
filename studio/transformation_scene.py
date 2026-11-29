"""Scene-level materials for transformation-romance packages."""

from typing import Any


def transformation_scene_materials(premise: dict[str, Any], index: int) -> dict[str, Any] | None:
    if premise.get("channel_contract") != "transformation_romance":
        return None
    protagonist = str(premise.get("protagonist", {}).get("identity", "the protagonist")).split(",", 1)[0]
    key_lines = {
        1: ["Stop filming her.", "I'm fine. Please don't make it worse."],
        2: ["You taught me hiding was love.", "Whatever I become, I choose it this time."],
        3: ["Choose again. One more try.", "I am not doing this for their mirror."],
        4: ["Don't trust their mirror. They only know what they want to see."],
        5: ["I don't know how to be watched yet.", "Then don't perform. Do the work."],
        6: ["Stop deciding for me.", "Then ask me now. Really ask."],
        7: ["You remembered me before anyone clapped.", "I choose you, not the gratitude."],
        8: ["I am not the person you filmed.", "This time I choose the light."],
    }
    spoken_exchange = {
        1: [
            ("witness_objection", "student witness", "Everyone is filming. We should go.", "the witness pulls at a sleeve while phones rise", "escape is reasonable because exposure has already become harm", "whispered urgency"),
            ("protagonist_decision", protagonist, "Don't film her.", f"{protagonist} steps between the vulnerable person and the phones", "protection precedes self-protection", "low, shaking but firm"),
        ],
        2: [
            ("external_pressure", "caregiver", "I only wanted them not to hurt you.", "the caregiver cannot meet the mirror or the protagonist's eyes", "love is defending the control that caused the wound", "defensive, breaking"),
            ("protagonist_decision", protagonist, "You taught me hiding was love.", f"{protagonist} places the hidden garment/object down instead of obeying it", "naming the system is the first act of authorship", "quiet, exact"),
        ],
        4: [
            ("witness_objection", "school witness", "Do you know who she is?", "phones and bodies turn toward the transformed entrance", "the crowd's desire is still ignorance", "hushed, excited"),
            ("protagonist_decision", protagonist, "They don't know me. They only know what they want to see.", f"{protagonist} keeps walking without smiling for the phones", "visibility does not equal recognition", "controlled, private"),
        ],
        6: [
            ("external_pressure", "director or coach", "We already arranged it. This is your chance.", "the authority offers the opportunity as if refusal is ingratitude", "good outcomes do not erase consent violations", "efficient, impatient"),
            ("protagonist_decision", protagonist, "You decided for me. Then ask me now. Really ask.", f"{protagonist} stops at the threshold until the choice is returned", "the opportunity is worthless if it repeats erasure", "steady, unblinking"),
        ],
        7: [
            ("evidence_or_cost", "love interest", "You protected me before anyone clapped.", "the love interest returns the damaged memory object that proves their shared past", "memory proves recognition before transformation", "barely above breath"),
            ("protagonist_decision", protagonist, "I choose you, not the gratitude.", f"{protagonist} closes the distance only after the truth is separated from performance", "desire is chosen after worth is known", "quiet, certain"),
        ],
        8: [
            ("protagonist_decision", protagonist, "This time I choose the light.", f"{protagonist} steps into the original public geometry and uses the object openly", "visibility becomes authorship rather than approval-seeking", "clear, unforced"),
        ],
    }
    power_positions = [
        ("hidden and publicly misread", "protector despite social exposure"),
        ("self-erasing inside a protective family system", "person who can name the wound and choose change"),
        ("ashamed of practice failure", "disciplined author of transformation"),
        ("object of shallow attention", "skeptical observer of the crowd's reversal"),
        ("validated but professionally unprepared", "participant in a second arena of competence"),
        ("beneficiary of arranged visibility", "person who reclaims consent before opportunity"),
        ("uncertain whether love is gratitude or performance", "reciprocally recognized partner"),
        ("target of the original gaze", "public author and leader in the transformed wound-space"),
    ]
    subtexts = [
        "Protection is meaningful only when it crosses the gaze boundary at cost.",
        "Love distorted by fear can become the wound it tries to prevent.",
        "Transformation is self-authorship only when behavior, practice, and consent carry it.",
        "The crowd's reversal is power, not recognition.",
        "A second arena converts image into competence.",
        "Even helpful allies violate personhood when they arrange visibility without consent.",
        "Romance becomes credible when memory proves love before transformation.",
        "Visibility is repaired when the protagonist controls the original public space.",
    ]
    image_pairs = [
        ("phones rise while the protagonist steps between a frightened performer and the crowd", "the protagonist lowers the performer's shaking hands and guides her through a side door"),
        ("the caregiver hides a bright garment while the protagonist stands before a mirror", "the protagonist opens the garment bag and lays it aside instead of wearing the imposed image"),
        ("the protagonist runs speech/movement drills until she drops to the floor beside the key or whistle", "she lifts the object, opens the practice-room door, and enters again after failure"),
        ("students raise phones as the transformed protagonist crosses the public staircase or pool gallery", "she lowers her phone hand, holds the railing, and walks past without performing for the crowd"),
        ("a camera or rescue clock starts while the rival blocks the lane or stage entrance", "the protagonist enters the performance/training space and begins the work under witnesses"),
        ("the authority holds a consent form or entry list while machinery runs behind them", "the protagonist takes the form back, closes the pen in her hand, and waits until they ask"),
        ("the love interest places a damaged memory object in the protagonist's hand during rehearsal", "their hands close around the object as they step out of the staged pose and face each other"),
        ("the rival raises a phone or blocks the final public threshold", "the protagonist steps into the same public space, lifts the object openly, and guides others forward"),
    ]
    first_image, final_image = image_pairs[index - 1]
    turn_craft = {
        ("witness_objection", 1): {
            "power_move": "escape is offered as protection because filming has already become harm",
            "listening_response": "the witness answers rising phones and bodily exposure rather than the protagonist's later transformation wish",
            "status_shift": "public spectatorship owns the immediate danger",
        },
        ("protagonist_decision", 1): {
            "power_move": "steps between the vulnerable person and the filming crowd",
            "listening_response": "answers the witness's fear by protecting the more exposed person instead of escaping first",
            "status_shift": "the protagonist becomes protector despite being misread herself",
        },
        ("external_pressure", 2): {
            "power_move": "protective control is confessed as love while still defending the hiding system",
            "listening_response": "the caregiver answers the protagonist's pain by justifying the original fear rather than hearing the wound",
            "status_shift": "family protection is exposed as part of the coercive gaze structure",
        },
        ("protagonist_decision", 2): {
            "power_move": "names the hiding system and lays down the imposed object/garment",
            "listening_response": "answers the caregiver's justification with exact recognition rather than rebellion spectacle",
            "status_shift": "the protagonist becomes author of the transformation instead of its object",
        },
        ("witness_objection", 4): {
            "power_move": "public desire is revealed as ignorance about identity",
            "listening_response": "the witness reacts to the transformed surface before knowing the person inside it",
            "status_shift": "the crowd gains desire without gaining recognition",
        },
        ("protagonist_decision", 4): {
            "power_move": "refuses to perform recognition for people who only see the surface",
            "listening_response": "answers the crowd's reversal with controlled skepticism rather than gratitude",
            "status_shift": "visibility becomes a test of recognition rather than a reward",
        },
        ("external_pressure", 6): {
            "power_move": "arranged opportunity is offered as if gratitude should replace consent",
            "listening_response": "the authority answers ambition and scarcity while ignoring the violated choice",
            "status_shift": "institutional help becomes another form of authorship theft",
        },
        ("protagonist_decision", 6): {
            "power_move": "stops at the threshold until the decision is returned as a real question",
            "listening_response": "answers the arranged opportunity by separating a good outcome from a violating process",
            "status_shift": "the protagonist reclaims consent before advancement",
        },
        ("evidence_or_cost", 7): {
            "power_move": "memory evidence proves recognition before transformation",
            "listening_response": "the love interest answers the fear of being loved only for the image by returning a pre-transformation object",
            "status_shift": "desire becomes credible because it is tied to shared history rather than applause",
        },
        ("protagonist_decision", 7): {
            "power_move": "chooses intimacy only after memory and gratitude are separated",
            "listening_response": "answers the returned memory object by choosing the person rather than the rescue narrative",
            "status_shift": "romance becomes reciprocal recognition rather than reward",
        },
        ("protagonist_decision", 8): {
            "power_move": "enters the original public geometry and uses the object openly by choice",
            "listening_response": "answers the original gaze wound with controlled visibility rather than approval-seeking",
            "status_shift": "the protagonist becomes public author and leader in the transformed wound-space",
        },
    }

    def transformation_voice(speaker_name: str) -> dict[str, str]:
        if speaker_name == protagonist:
            return {
                "voice_signature": "short consent/authorship boundaries: what she will enter, refuse, return, choose, or stop; no confidence speeches",
                "withheld_need": "be visible without letting visibility repeat erasure or become payment for love",
            }
        if "love interest" in speaker_name:
            return {
                "voice_signature": "memory-specific recognition: concrete shared details, returned objects, and careful questions rather than praise of transformation",
                "withheld_need": "prove that desire predates the image without pressuring the protagonist to reward care",
            }
        if "witness" in speaker_name:
            return {
                "voice_signature": "social visibility risk in concrete terms: phones, stairs, whispers, names, and who is looking",
                "withheld_need": "avoid becoming part of the crowd's harm while still responding honestly to what is visible",
            }
        return {
            "voice_signature": "protective or institutional control framed as help: arrangements, chances, hiding, timing, and practical consequences",
            "withheld_need": "preserve control or care while avoiding admission that help became authorship theft",
        }

    exchange = []
    for beat, speaker, line, action, subtext, delivery in spoken_exchange.get(index, []):
        craft = turn_craft.get((beat, index), {})
        exchange.append({
            "beat": beat,
            "speaker": speaker,
            "line": line,
            "action": action,
            "subtext": subtext,
            **transformation_voice(speaker),
            "power_move": craft.get("power_move", "image pressure answered through consent, authorship, protection, or recognition"),
            "listening_response": craft.get("listening_response", "the next behavior answers the concrete boundary rather than explaining confidence"),
            "delivery": delivery,
            "status_shift": craft.get("status_shift", "the speaker converts spectatorship or arranged visibility into chosen agency"),
            "room_sound": [
                "phone clicks, crowd murmur, sleeve fabric, side-door air, and the protected performer's shaking breath remain beneath the line",
                "mirror-room tone, garment zipper/cloth, held breath, and distant family noise make hiding acoustically exact",
                "practice-room impact, repeated breath, object contact, corridor silence, and the door reopening carry failure as labor",
                "phone clicks, staircase/pool-gallery resonance, rail touch, crowd hush, and controlled breath expose shallow attention",
                "camera/stage/pool machinery, clock ticks, water or stage impact, rival movement, and narrowed breath frame the chosen work",
                "pen click, consent-form paper, machinery pause, institutional hum, and threshold silence make consent audible",
                "memory-object contact, rehearsal-room tone, sparse shared breath, and hands moving out of pose carry recognition",
                "opening phone/crowd texture transformed into open doorway air, object resonance, communal steps, and forward movement",
            ][index - 1],
        })
    mode_intent = [
        "dialogue_forward",
        "dialogue_forward",
        "mixed",
        "mixed",
        "action_or_event_dense",
        "dialogue_forward",
        "sparse_reconsolidation",
        "mixed",
    ][index - 1]
    return {
        "key_lines": key_lines.get(index, []),
        "spoken_exchange": exchange,
        "first_image": first_image,
        "final_image": final_image,
        "scene_rhythm": "visual/social pressure first; dialogue names consent, recognition, or authorship only after blocking, objects, phones, thresholds, and protective behavior have made the psychology legible",
        "rewrite_directives": [
            "write the scene so the gaze geometry is understandable with sound off",
            "make the protagonist answer image pressure through behavior, boundaries, work, or movement rather than speeches about confidence",
            "use phones, mirrors, thresholds, cameras, water/stage machinery, and repeated public spaces as psychology carriers",
            "do not use despair harm as a cheap transformation trigger",
            "separate desire, gratitude, performance, and recognition in the romance turns",
        ],
        "sound_override": {
            "mode_intent": mode_intent,
            "dialogue_priority": "dialogue remains close and sparse; phones, mirrors, thresholds, water/stage machinery, breath, and object texture carry the gaze psychology beneath it",
            "music_function": [
                "no confidence music yet; phone/crowd pressure must remain social threat before protection lands",
                "mirror-room music withdraws so hiding, fear, and the first act of naming remain exact",
                "practice rhythm may form through failure and repetition, but never as glossy transformation montage",
                "crowd hush and phone noise become suspense around whether attention is recognition or consumption",
                "performance machinery/clock energy can rise, then narrow to controlled breath at the work decision",
                "machinery and institutional momentum pause around the consent question",
                "near-silent room tone lets the memory object and reciprocal recognition carry the romantic turn",
                "the original public gaze rhythm returns transformed into chosen visibility and communal forward movement",
            ][index - 1],
            "silence_or_negative_space": [
                "hold a thin silence inside phone noise when the protective body blocks the camera view",
                "let the mirror/garment room drop to breath before the protagonist names the hiding system",
                "use failed practice breath and room tone rather than continuous inspirational scoring",
                "hold the staircase/pool-gallery hush long enough to expose shallow attention",
                "pause machinery for the exact instant the protagonist chooses work over performance",
                "stop institutional noise around the returned pen/form so consent is audible",
                "use near silence around the damaged memory object before hands or words close distance",
                "return the opening phone/crowd texture transformed into open threshold air and forward movement",
            ][index - 1],
            "motif": [
                "phone clicks, sleeve fabric, crowd breath, and side-door air",
                "mirror glass, garment zipper/cloth, held breath, and room tone",
                "practice-room impact, repeated breath, object contact, and door reopening",
                "phone clicks, staircase/pool-gallery resonance, rail touch, and controlled breath",
                "camera/stage/pool machinery, clock ticks, lane/stage impact, and narrow breath",
                "pen click, consent-form paper, machinery pause, and threshold silence",
                "memory-object contact, rehearsal-room tone, breath, and sparse shared movement",
                "the opening phone/crowd texture transformed into open doorway air, object resonance, and communal steps",
            ][index - 1],
        },
        "power_start": power_positions[index - 1][0],
        "power_end": power_positions[index - 1][1],
        "subtext": subtexts[index - 1],
    }

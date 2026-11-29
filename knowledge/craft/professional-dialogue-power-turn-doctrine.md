# Professional Dialogue Power-Turn Doctrine

## Evidence base

Derived from the current deep-dive corpus: QueenFlix hidden-identity procedural repair, Velvet family-exit boundary dialogue, MythicTwist animal-guise consent naming, Twistora safeguarding/accountability dialogue, WUFO sparse creature melodrama, ReelQuest class-exclusion confrontation, and visual-first creature films where behavior must carry what dialogue does not explain.

This doctrine is for professional screenplay generation and revision. It is not a claim that every hit uses dense dialogue. Creature spectacle may be sparse; vertical melodrama may be dense. The shared professional rule is that dialogue must perform dramatic work when it appears.

## 1. A line is a move, not information

Every important line should do at least one of the following:

- demand: force a choice, payment, confession, permission, boundary, or surrender;
- refuse: block extraction, coercion, ownership, humiliation, or premature intimacy;
- offer: provide help with a visible price or risk;
- object: make the safe/betraying choice reasonable;
- prove: introduce evidence that changes what the room can deny;
- boundary: define what will no longer happen;
- re-choice: ask again after truth/freedom has been restored.

If a line only explains what the audience already sees, cut it or convert it into action.

## 2. Listening is visible in the answer

A professional answer responds to the previous speaker's concrete move, not merely to the theme.

Bad pattern:

- Authority: “Sign the confession.”
- Protagonist: “I believe in truth and love.”

Better pattern:

- Authority: “Sign the confession and the house survives.”
- Protagonist: “Then the house burns honestly. I don't sign.”

The second answer hears the exact bargain. It costs something.

## 3. The objection must make betrayal reasonable

A weak witness says “be careful.” A strong objection explains why the wrong choice is tempting:

- “Give them the child; perhaps they'll leave the oven standing.”
- “Price her pain, and you eat somewhere else.”
- “He uses that form because he knows you cannot bear to lose it.”

This is how dialogue creates suspense without plot confusion: the audience understands the seductive wrong path.

## 4. Protagonist decisions should be embodied and interruptible

Prefer short behavior-forward lines:

- “Not while she's shaking.”
- “Then run beside me. Don't take it from my hands.”
- “Door first. If she comes uncaged, they can see why.”

These lines work because they attach to physical action: stepping into reach, refusing proof transfer, opening a gate. Long speeches should be reserved for moral pivots after action has already proven the stakes.

## 5. Proof should not be self-certified by the protagonist

If the protagonist both makes the moral choice and announces that the proof validates them, the scene becomes self-explanatory. Stronger endings let a witness, object, opponent, or environment confirm the cost/proof:

- customer witnesses work quality;
- caregivers observe creature fear/trust;
- ledgers, heat marks, salt patterns, doors, keys, and timestamps contradict authority;
- opponents accidentally reveal that commodification was the real motive.

Production rule added to `dialogue_craft`: when the same speaker carries `protagonist_decision` and `evidence_or_cost`, flag protagonist self-explanation.

## 6. Explicit moral language belongs at the pivot, not everywhere

MythicTwist shows when explicit naming is powerful:

- “I hate being lied to.”
- using animal form to obtain forgiveness “destroyed” the remaining trust;
- “Whether you want to stay or leave, I won't force you again.”
- “This time it's my choice.”

These lines work because the audience has already seen the deception, boundary, restitution, and no-force choice. Do not start with abstract consent speeches. Let behavior create the problem, then use exact moral language to make the pivot undeniable.

## 7. Boundary dialogue is forward-looking, not revenge decoration

Velvet's strongest family-exit language does not merely accuse. It defines future reality:

- not because of one object, but because she was at the bottom of priorities;
- not to punish them, but to live outside the favored sibling's shadow;
- return is conditional and no longer needed in the old way.

Professional boundary dialogue should answer: what will the speaker no longer participate in, what material condition must change, and what behavior would count as repair?

## 8. Voice differentiation by function

### Authority / institution

Uses procedure, price, permission, deadline, ledger, license, legality, public order. It rarely needs to sound emotional. Its power is impersonal.

Example shape: “No license, no hand on that pump.”

### Caregiver / witness

Uses sensory risk, practical timing, bodily consequence, work knowledge, and immediate safety. It warns because it knows cost.

Example shape: “Pull it, and no hand will ever mean safety again.”

### Protagonist

Uses embodied refusal, concrete acceptance of cost, and short directives tied to action. Avoid generic courage language.

Example shape: “Then run beside me. Don't take it from my hands.”

### Evidence voice

Can belong to a witness, opponent, object-reading expert, or observational caregiver. It states what can no longer be denied, not what the theme means.

Example shape: “Salt inside this seal is fresh. Your ledger says it was closed.”

### Vulnerable creature/child

Should not become a cute exposition device. Nonverbal reaction, fragments, withdrawal, approach, freezing, singing, or touching often carry more truth than dialogue.

## 9. Convert exposition into procedure

Instead of “The land trust has controlled water for twenty years,” stage:

- a ration line;
- a ledger timestamp;
- a pump that only opens for paying households;
- a signature demand;
- a witness who remembers the meter being changed.

Exposition becomes dramatized when someone uses it to extract behavior.

## 10. Scene rhythm template

The default four-turn professional rhythm is:

1. **External pressure** — institution/person demands something concrete.
2. **Witness objection** — a reasonable voice makes the safe betrayal legible.
3. **Protagonist decision** — protagonist answers through behavior and accepts cost.
4. **Evidence or cost** — proof/consequence escapes verbal control.

This template is not mandatory for visual-first creature scenes. If only one spoken turn exists, it should still carry pressure/decision/subtext while images do the rest.

## 11. Density must match format

- **Vertical romantic/melodrama:** dense negotiation, procedural repair, boundary language, repeated status shifts.
- **Creature fantasy:** sparse imperatives and care language; let visual objectives, creature behavior, sound, and spatial movement carry causality.
- **Found-family compression:** origin/endangerment and care montage can be nearly dialogue-free; the few lines should be protective, instructional, or rupture-defining.
- **Political fantasy:** institutional language must remain concrete—decrees, ledgers, licenses, borders, signatures—not floating lore.

## 12. Rewrite checklist

For every exchange ask:

1. What does each speaker want in this exact moment?
2. What concrete pressure is being answered?
3. What is the safe/betraying option, and why is it tempting?
4. Which line changes behavior rather than opinion?
5. Who confirms proof—and is it someone other than the protagonist?
6. Which feeling is already visible and therefore should not be named?
7. Can any long line be split by movement, interruption, object handling, or silence?
8. Does the final turn escape the protagonist's verbal control?

## Current production integration

- `creature_dialogue.py` now distributes proof/cost confirmation away from repeated protagonist self-certification in key creature-economic scenes.
- `dialogue_craft.py` warns when the same speaker carries both protagonist decision and evidence/cost confirmation.
- Existing performance fields (`power_move`, `listening_response`, `delivery`, `status_shift`, `room_sound`) should remain synchronized with actual speaker role.

## Bottom line

Professional dialogue is not prettier exposition. It is a sequence of audible power moves in which characters listen, evade, pressure, refuse, protect, and reveal—while objects, witnesses, silence, and behavior carry the psychology the words cannot honestly say.

## Epic/procedural dialogue addendum from *THE LOST KIND* (2026-11-27)

Evidence source: `knowledge/market/veylorn-lost-kind-epic-dark-fantasy-deep-dive.md`.

1. **Institutional dialogue should expose jurisdiction, not just lore.** Around 60:00–64:45, the useful lines are concrete: gate rotations, rear entrances, wagon counts, archive authority versus necromancy authority. Exposition becomes a tool characters use to gain access.
2. **Rescue dialogue must separate spatial escape from psychological liberation.** “You're not in that cell anymore” and “Then why can't I stop my hands?” work because the second line contradicts the comfort line with bodily evidence. Write comfort as an action under pressure, not a cure.
3. **Climactic moral language belongs at the decision point.** “If we break the heart now, we'll destroy what's left of them” converts the climax into triage. Do not distribute this kind of moral exposition evenly through the film; reserve it for irreversible choices.
4. **Accountability scenes need positional conflict.** The post-battle command argument around 40:00–44:45 works because characters are not discussing war abstractly: casualties, blame, command splitting, creature value, and the protagonist's strategic value all alter power.
5. **Closing thematic dialogue must be earned by visible consequence.** The final peace speech works only because the audience has seen casualties, extraction, trapped souls, infrastructural darkness, and return/home imagery. A similar speech without those images would be unearned thesis dialogue.

## Supernatural child-witness dialogue addendum from *Beyond the Night* (2026-11-27)

Evidence source: `knowledge/market/frame-horizon-beyond-night-supernatural-investigation-deep-dive.md`.

1. **Belief dialogue must cost the adult something.** The useful conflict is not “Is the child magical?” but whether a parent, officer, doctor, or sheriff will risk reputation, safety, or local standing by believing them.
2. **Convert impossible knowledge into procedure through dialogue.** Lines about walking routes, recognizing buildings, checking photographs, records, or witnesses turn visions into investigation. Do not let the child merely pronounce answers.
3. **Keep skepticism in the room after evidence begins.** Ray's resistance to reincarnation framing preserves tension because interpretation and proof remain separate. The audience can believe the clue while doubting the explanation.
4. **Care language must interrupt extraction language.** “You are not alone” and “I will keep you safe” should actively stop adults from interrogating the child as an oracle.
5. **The confession should reveal moral contradiction, not only culprit identity.** Marty's “I loved her / I tried” material lands because love, cowardice, protection, and violence coexist. Culprit naming alone is thinner.

## Patronage/consent dialogue addendum from *Kukua Asante* (2026-11-27)

Evidence source: `knowledge/market/ananse-kukua-patronage-consent-transformation-deep-dive.md`.

1. **Ethical patronage must speak the power imbalance aloud.** Eliot's “she still depends on me” is stronger than generic kindness because it names exactly why confession would contaminate consent.
2. **Training dialogue should protect identity rather than erase it.** The voice-coaching scene works because the goal is the middle voice that “still sounds like you,” not a polished replacement self.
3. **Material care becomes romantic evidence when phrased as responsibility, not ownership.** “You're not a bill I can return” answers shame and fear of disposal without demanding intimacy.
4. **Legal/professional consent belongs in dialogue.** Lawyer review, contract sections, travel arrangements, account passwords, and control of earnings are dramatic proof because characters say and act on them.
5. **The final choice should reverse who is protected from whom.** Kukua's proposal works because she tells Eliot not to protect her from her own feelings; agency becomes audible action.

## Attachment-repair dialogue addendum from *Poppy* (2026-11-27)

Evidence source: `knowledge/market/daily-drama-poppy-parentification-attachment-repair-deep-dive.md`.

1. **Repair promises must become protocols.** “I'll call before five if I'm delayed” is stronger than “I'll always be there” because the child can verify whether behavior changes.
2. **Comfort should not erase death or fear.** The useful lines allow contradiction: the place can be happy and Mommy can still be dead; the child can be loved and still not be responsible for curing anyone.
3. **Parentification correction should be explicit but relational.** “You didn't have to cure me” lands because it is paired with “you can love me and still go play,” not with rejection of the child's care.
4. **Children should speak in concrete fear logic.** “I thought you forgot me again” is more dramatically useful than generic sadness because it gives the adult a repairable accusation.
5. **Public recovery dialogue should destigmatize help without claiming cure.** Ethan's therapy speech works because it names shame and first steps rather than declaring himself fixed.

## Coerced hidden-identity re-choice dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/strong-enough-for-love-coerced-hidden-identity-deep-dive.md`.

1. **Refusal should preserve anger.** “I am not signing away my anger” is stronger than instant forgiveness because choice can coexist with accountability.
2. **Assets are not apology unless framed as restored control.** Property becomes dramatically meaningful only when it returns agency, not when it buys affection.
3. **Final romantic lines should redefine the relationship.** “Partner, not rescuer” converts rescue fantasy into chosen equality.
4. **Playful consent language works only after no-force conditions are established.** “She said yes. We checked.” is safe because truth and agency have already landed.

## Child economic-claimant dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/dramavoxie-lulu-child-economic-claimant-deep-dive.md`.

1. **Care becomes speakable when itemized.** Formula, diapers, emotional damages, and hardship pay make invisible maternal labor concrete and dramatically collectible.
2. **Child logic should be literal but not stupid.** Lulu's invoice, stranger distrust, hiding, and tea observation work because they are concrete child-scale inferences.
3. **Adult apology must be interrogated.** “Is a simple sorry enough?” is stronger than instant reunion because it forces material history back into the scene.
4. **Accountability dialogue should name systems.** Cameras, tests, lawyers, forged evidence, recovered assets, and court turn family melodrama into verifiable consequence.

## Economic-abandonment repair dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/nightfall-ivy-economic-abandonment-repair-deep-dive.md`.

1. **Anti-rescue lines protect love and agency at once.** “Don't pay your way out of this for me” refuses dependency without refusing the relationship.
2. **Class wounds should echo in new forms.** The aunt's leave-town check repeats Brett's abandonment letter, allowing Ivy to answer the same insult with greater agency.
3. **Financial dialogue can be dramatic when exact.** Power of attorney, invoice numbers, auction deadlines, loan amounts, and repayment terms create stakes because they are testable.
4. **Final consent should name belonging structure.** “Wherever I live, she lives” is stronger than a generic proposal answer because it defines who is included in the future home.

## Wrongful-accusation restoration dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/nightfall-luke-wrongful-accusation-restoration-deep-dive.md`.

1. **Dignity boundaries can be very short.** “Not with your money. Not for me.” blocks rescue dependency without rejecting love.
2. **Investigation dialogue should ask testable questions.** Time of call, safe logs, chain of custody, pawn slips, camera motion, and signatures create drama because each answer can be falsified.
3. **Institutional repair needs plain speech.** “Northbrook owes you an apology” matters because it names the institution that stole the future, not just the villain.
4. **Romantic closure should leave room for refusal.** “You don't have to answer” makes the yes meaningful because the past letter cannot coerce the present choice.

## Victim-authored revenge dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/many-drama-elena-twin-deception-revenge-autonomy-deep-dive.md`.

1. **Strategy lines should turn victim vocabulary into predator vocabulary.** “Bait gets the predator close” works because the heroine reclaims a position others tried to impose on her.
2. **Consent boundaries can be procedural.** “Private words usually start with asking” and “Stop confusing a room with ownership” turn public humiliation into a testable ethics violation.
3. **Money dialogue should distinguish ownership from attention.** “I'm bidding for myself” and “She owns the formula” make wealth meaningful as authorship/control rather than spectacle.
4. **Autonomy endings need nonpossessive responses.** “I won't belong to anyone again” / “Then I'll wait” / “Now I live” allows romance without transferring ownership.

## Hidden-wealth institutional-power dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/lioren-billionaire-scholarship-hidden-wealth-counterexample-deep-dive.md`.

1. **Competence dialogue should challenge assumptions, not merely insult status.** The finance lecture works because Ethan names concrete currency/terminal-value inconsistencies and demonstrates them publicly.
2. **Anti-status lines are strongest when tied to behavior.** “Inherited influence is not understanding” is more durable than generic rich-versus-poor insults.
3. **Trust repair language must be backed by time.** “Billions cannot buy back trust” and “no more secrets” are correct principles, but Lioren compresses the behavioral proof; original work should extend the repair.
4. **Ordinary-family elders can carry disclosure ethics.** Olivia's father does not care about wealth; he cares that she learns the truth before accidental discovery.

## Object-testimony procedural dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/drama-aura-whispering-relics-object-testimony-provenance-deep-dive.md`.

1. **Evidentiary restraint is a power move.** “Most people lose cases that way” makes refusal to accuse without proof feel stronger than accusation.
2. **Expertise should be priced as prevented error.** “You're not paying me for hours; you're paying me for the mistake you don't make” converts supernatural perception into professional labor.
3. **Control can be named inside generosity.** “A gift stops being a gift when you use it to demand obedience.”
4. **Guilt and usefulness are separate.** “Don't confuse guilt with usefulness” allows a wrongdoer to help without instant forgiveness.
5. **Restoration is anti-ownership.** “They never belonged to us” turns treasure spectacle into cultural-memory ethics.

## Contract-marriage consent-repair dialogue addendum (2026-11-27)

Evidence source: `knowledge/market/seven-clover-nora-contract-marriage-consent-repair-deep-dive.md`.

1. **Name transactional boundaries.** “I sell my skills, not my body” makes the ethical floor explicit without stopping the plot.
2. **Name missing choice.** “You're not really giving me a choice, are you?” prevents economic desperation from being mistaken for consent.
3. **Let the victim own revenge.** “Let her have her revenge. We'll step in if she needs us.”
4. **Institutions can defend refusal.** “If Nora doesn't want you anymore, I stand with Nora.”
5. **Non-retaliation is the romantic proof.** “This is business. The deal stands” and “Liking her is my problem. She doesn't owe me a thing.”

## Cross-scene anti-template doctrine (2026-11-29)

Generated scaffolds must not reuse one rhythm, parenthetical delivery, or acoustic description across an entire film. Repetition is sometimes useful as a motif, but exact reuse is usually a sign that the machine is filling slots rather than directing scenes.

Production rules now encoded in `dialogue_craft.py`:

- flag a scene-rhythm string repeated across most scenes;
- flag exact room-sound reuse when it dominates the exchange or repeats within the same dramatic beat across scenes;
- flag exact delivery/parenthetical reuse the same way;
- treat these as rewrite warnings, not proof that a film will fail.

The creature-economic generator now varies scene rhythm by dramatic movement: threshold protection, shelter/labor negotiation, bodily bargain, procedural competence test, public shame/proof escape, proof-custody relay, restitution-before-absolution, and communal aftermath. It also varies delivery and acoustic layers so each scene has a distinct pressure/proof job. This does not make the scaffold a final script; it prevents template monotony from masquerading as structure.

## Dialogue power-turn/listening integration (2026-11-29)

`studio/dialogue_power_turn_integrity.py` now evaluates whether spoken exchanges function as power turns rather than adjacent speeches. The core unit is:

1. external pressure that coerces through a concrete demand, threat, procedure, scarcity, or social move;
2. a witness objection that makes the safe betrayal reasonable because it carries bodily, material, social, or relational cost;
3. a protagonist decision expressed through behavior rather than thematic explanation;
4. proof or irreversible cost that escapes verbal control through object behavior, witness reaction, creature response, infrastructure, or visible consequence.

Every spoken turn should carry voice signature, withheld need, power move, listening response, delivery intention, status shift, and room sound. These are direction/writing metadata, not dialogue to be quoted aloud. Exact repetition of listening response, power move, or status shift across scenes is a template warning.

Important anti-overfit rule: visual-first contracts must not be forced into four spoken beats per scene. In compressed creature-survival and transformation-romance packages, sparse or absent dialogue can be correct when opposition beats and visual action carry the same pressure/objection/decision/proof structure. The validator therefore distinguishes dialogue-forward scenes from visual-first scenes: absent speech is not automatically weak, but any speech that exists must remain short, practical, non-expository, and subordinate to visible action.

Generated social, creature-economic, compressed-survival, and transformation-romance examples now pass this gate after scene-specific power-move/listening/status enrichment. Passing means the scaffold has the required dramatic mechanics; it does not prove final screenplay brilliance, acting quality, or audience retention.

## Screenplay prose integration (2026-11-29)

Generated screenplay drafts are now checked as prose rather than metadata containers. Action lines must be visible behavior, room-sound lines scene-specific, delivery/listening varied, dialogue non-repeated, rhythm distinct across the film, and sparse visual-first scenes protected rather than forced into talk. Machine gate: `screenplay_prose_integrity` / `studio/screenplay_prose_integrity.py`.

## Creature-lineage command-grammar addendum (2026-11-29)

Evidence source: `knowledge/craft/queen-monster-dialogue-power-turns.md`, derived from exact machine-assisted audio segments in VNDL `NHAHR3v9La8` and synchronized sampled visual evidence. Use as mechanism doctrine, not quotation-perfect copying.

1. **Pronouns are plot events.** A shift from “it” to “him/her/child/son/daughter” can dramatize the movement from objecthood to personhood more powerfully than a speech about humanity. Track who uses which pronoun and when.
2. **Care commands and institutional commands should collide.** Care speech counts, soothes, instructs, and protects (“listen,” “hide,” “fly,” “easy”); institutional speech categorizes, targets, and orders (“move,” “loose,” “bring it down,” “kill it”). Scene tension rises when both grammars fight over the same vulnerable body.
3. **Exposure should narrow one cost at a time.** Witness, location, duration, kinship, and command should emerge in sequence. A single complete confession wastes the interrogation engine.
4. **Recognition questions can overpower violence.** “Where did you get this?” / “the same as mine” / “she had two” shows how paired objects can interrupt revenge without exposition. The object must have been visually planted.
5. **Aftermath lines stay small because danger remains real.** “You could have burned me,” “easy,” and “I've got you” work only after bodily risk, guilt, and recognition have been established. Do not use tender minimalism before the film earns it.
6. **Music follows behavior.** Score enters after protective action, recognition, or contact changes the relationship; it must not manufacture tenderness that the dialogue/action chain has not proven.

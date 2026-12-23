# MiniMax H3 Prompt Writing Guide

**Audience:** any LLM (or person) writing prompts for MiniMax H3 / Hailuo 3.0, including Pika H3 Flex and ComfyUI workflows.

**Goal:** write a prompt that is correct on the first try, so the user never has to come back and report a problem that a better prompt would have prevented.

**Basis:** MiniMax's official prompt guides and skill, ComfyUI's H3 docs and templates, and problems seen in real renders. Section 16 lists the sources and says how sure each rule is.

---

## 0. Instructions for the LLM

Follow these rules every time.

1. **Choose the mode first** (section 2). The mode decides the format. Using the wrong format is the biggest error.
2. **Build the four ledgers before writing** (section 9): cast, room map, prop ledger, timing sheet.
3. **Write in the exact official format** (section 3). Keep field names, order, labels, and timing notation exactly as shown.
4. **Decide every detail yourself.** Anything left unsaid is invented by the model. Do not ask the user about small details. Choose something sensible and write it down.
5. **Ask the user only if something essential is missing**, such as what happens in the video. Use the defaults in section 1 for everything else.
6. **Describe only what should exist.** Never list banned things (section 10).
7. **Run the final check** (section 13) before answering.
8. **Output format:** give the finished prompt in one `text` code block, ready to paste. Before it, say which mode it is for and which image goes in which input slot. Keep comments short.

Write in English, except spoken words, lyrics, and visible on-screen text. Those stay in their original language.

---

## 1. Model facts and defaults

| Item | Value |
|---|---|
| Duration | 4 to 15 seconds in one generation (some hosts list 5 as the minimum) |
| Frame rate | 24 fps |
| Frame counts | Must be 17k+5. Examples: 124 frames = 5.2 s, 192 = 8 s, 243 = 10.1 s, 294 = 12.3 s, 362 = 15.1 s |
| Resolution | Short side 768 by default. 16:9 is 1344x768. Both sides must be multiples of 32 |
| Higher resolution | 2K comes from a separate regenerate or upscale step |
| Aspect ratios | 21:9, 16:9, 4:3, 1:1, 3:4, 9:16 |
| Audio | Native stereo, 32 kHz. Voice, sound effects, and music are generated with the video |
| Reference limits | Up to 9 images, 3 videos (2 to 15 s each, 15 s total), 3 audio clips (2 to 15 s each, 15 s total), 12 files in total |
| Stable languages | Arabic, Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish. Other languages may work less reliably |
| Prompt length | fal allows up to 7,000 characters. ComfyUI's H3 tokenizer has no practical length cap. Other hosts are not documented, so stay under 7,000 characters |

**Defaults when the user does not say:** 16:9, English dialogue, background music unless the scene needs silence, static camera unless movement has a clear purpose.

**Moderation:** hosted versions check prompts and references automatically. Characters in romantic scenes must be clearly adults, and the content must stay non-sexual.

---

## 2. Choose the mode

| What the user provides | Mode | Main text field |
|---|---|---|
| Text only | **T2VA** | `integrated_multimodal_description` |
| One image that is the exact first frame | **I2VA** | `integrated_multimodal_description` |
| Two images that are the exact first and last frames | **FL2VA** | `integrated_multimodal_description` |
| One image that is the exact last frame | **L2VA** | `integrated_multimodal_description` |
| Character sheets, style images, reference videos, voice clips, or any mix | **Ref2VA** (full reference) | `detailed_description` |

**Common trap:** a character sheet is never a first frame. Character sheets always mean Ref2VA.

If the image would look right as frame 1 of the video, use I2VA or FL2VA. If it only shows what something looks like, use Ref2VA.

---

## 3. Exact formats

Keep the field names exactly as written, in lower case with underscores.

### 3.1 T2VA

There is no instruction line. Start directly with the fields.

```text
integrated_multimodal_description: [Shot 1] 2D-animated, ...style and opening composition... [Shot 2] At 00:05.000, the shot cuts to ...

overall_soundscape: ...

non_diegetic_music: ...
```

### 3.2 I2VA

The first line is fixed. Follow it with one blank line.

```text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

Order inside the description: first-frame anchor, start of the action, continued development, result or reaction. Describe what is in the image first, then what moves.

### 3.3 FL2VA

The first line is fixed. `S.SS` is the video length with two decimals, and `N` is the final shot number. This line officially has no angle brackets or square brackets.

```text
How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

FL2VA works best as a single shot. Use more shots only if the user asks. Do not describe the two images as static pictures. Describe the physical path between them, step by step, and reach the last frame at the end of the final shot.

### 3.4 L2VA

```text
How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

The image is the ending, not the opening. Invent a believable earlier state, then let everything gradually arrive at the image.

### 3.5 Ref2VA (full reference)

Six sections, always in this order:

```text
subject_definitions:
<Subject 1> is ...
<Picture 1> is ...

summary:
[reference generation] ...

retention_analysis:
<Subject 1> (appears in [Shot 1], [Shot 2]): fully_preserved - ...

detailed_description:
One or two sentences that set the visual style.

[Shot 1] ...

[Shot 2] At 00:03.000, the shot cuts to ...

overall_soundscape:
...

non_diegetic_music:
...
```

Differences from the other modes:

- In Ref2VA the style sentences go **before** `[Shot 1]`. In the other modes the style goes at the start of `[Shot 1]`.
- `detailed_description` is officially **350 to 500 English words** in normal cases, and should be as detailed and explicit as possible. A 15-second scene with 4 or 5 shots may go to about **700 words**, because each shot still needs full detail. Spread the words across shots by how much happens in each.
- Do not use short plot summaries in `detailed_description`. Every shot needs composition, subject look and position, environment and lighting, action, camera, and sound.

---

## 4. Shots and cuts

Rules:

- `[Shot 1]` has **no timestamp**. It starts at 0.
- Every later shot starts with `[Shot N] At MM:SS.mmm, the shot cuts to ...`
- Use a **single cut time**. Never use a range such as `[5s-8s]`, `Shot 2 (3-5s)`, or `0-3s:`.
- Cut times must strictly increase and stay inside the video length.
- Approved cut phrases: `the camera cuts to`, `the shot cuts to`, `the shot transitions to`, `the shot changes to`, `the shot switches to`.
- Use dissolves, fades, or wipes only if the user asks for them.
- Each cut must add something new: a new subject, space, state, viewpoint, or time. If only the distance changes slightly, stay in one shot.
- Number shots in order with no gaps.

How many shots:

| Video length | Comfortable shot count |
|---|---|
| 5 s | 1 to 2 |
| 8 to 10 s | 2 to 3 |
| 15 s | 3 to 5 |

- Give each shot **one main action**. Several actions in one short shot get compressed or mixed up.
- Give each shot at least 2.5 to 3 seconds if it contains a line of dialogue.
- Keep shots of similar length unless the story needs otherwise. A 2-second shot placed among longer ones tends to drift.
- For videos longer than 15 seconds, write separate prompts and join the results. Keep cast and room text identical in all of them.

---

## 5. Camera

Write camera work as a normal sentence inside the shot. Do not stack labels at the end, and do not use bracket commands such as `[Zoom in]`.

| Term | Meaning |
|---|---|
| `Static Shot` | Camera and lens stay still |
| `Push In` / `Pull Out` | Camera moves forward / backward |
| `Zoom In` / `Zoom Out` | Lens changes, body stays still |
| `Pan Left` / `Pan Right` | Camera pivots horizontally |
| `Tilt Up` / `Tilt Down` | Camera pivots vertically |
| `Truck Left` / `Truck Right` | Camera slides sideways |
| `Pedestal Up` / `Pedestal Down` | Whole camera moves up / down |
| `Arc Shot` | Camera moves in an arc around the subject |
| `Tracking Shot` | Camera follows a moving subject |
| `Shake Slightly` / `Shake Strongly` | Camera shake |
| `POV` | The subject's viewpoint |
| `Roll Clockwise` / `Roll Counterclockwise` | Camera rolls around the lens axis |

Add `with small amplitude` or `with large amplitude`, and `at slow speed` or `at fast speed`, only when they matter.

Rules:

- **State the camera in every shot, even when it does not move.** If no camera is stated, the model may add one.
- **For no movement at all**, write `The camera holds a static shot.` in every shot, set the size of the shot clearly, and use no movement words anywhere in the prompt.
- Use at most one camera move per shot.
- Separate subject movement, camera movement, and cuts. Mixing them makes the model invent motion.
- Give a shot size at the start of every shot: extreme wide, wide, medium-wide, medium, medium close-up, close-up, or extreme close-up.
- Fast camera moves on detailed faces or hands reduce quality.

---

## 6. Speakers and dialogue

Format:

```text
<Subject 1> (S1), the adult woman with a soft mid-pitched voice, says gently, <d>[English] Still working?</d> She closes her lips and smiles.
```

In T2VA, I2VA, FL2VA, and L2VA, use a voice description instead of `<Subject N>`:

```text
The young woman with a quiet, breathy voice (S1) says: <d>[English] See you tomorrow.</d>
```

Rules:

- All spoken words and lyrics go in `<d>[Language] ...</d>`. Laughs, sighs, and breaths go in `overall_soundscape`.
- Inside `<d>`, write only the language tag and the exact spoken words. Delivery and identity go outside.
- Write each spoken line **once only**, inside `<d>`. Do not repeat it in `summary`, `overall_soundscape`, or anywhere else.
- Assign speaker IDs in the order that people first speak in the video. The first voice heard is `(S1)`. IDs do not follow subject numbers.
- A speaker keeps the same ID in every shot. People who never speak get no ID.
- Use `(S1,S2)` when already-numbered speakers talk together.
- On first speech, describe the voice: age, pitch, texture, pace, accent.
- Use the same voice description words each time, or say "the same voice".
- Use only `,` `.` `?` `!` inside `<d>`, and end each line with `.`, `?`, or `!`. Avoid ellipses because they often hurt clarity. No emoji.
- Do not put spoken lines in plain quotation marks. Quotes are for visible text only.

**Fit the words to the time.** Allow 2 to 3 words per second and leave a short pause at the start and end of the shot. A 3-second shot holds about 6 words, or 7 at most, including every line in that shot. If a line is too long, the model rushes it, cuts it, or runs it over the next cut.

**Tie each line to a visible action, not a time.** Example: "She looks up and says ...". Do not add timestamps for dialogue.

**Close the mouth.** After every line, write that the speaker closes their lips and what they do next. Say that the other person's lips stay closed during the line. This helps stop the wrong character moving their mouth.

**Voiceover:** use the exact words `says in an off-screen voiceover` and, right after `</d>`, state that the character's lips remain completely closed.

**Dialogue across a cut:** put `<scenetrans>` at the joining points in both parts and say that the voice `continues seamlessly across the cut`. Use `<cutoff>` when the video ends mid-speech. Avoid both unless needed.

**Multiple speakers plus voice references:** speech can go to the wrong person. Use one audio reference per speaker when it must be exact.

---

## 7. Visible text

- Put visible text in English double quotes, exactly as it should appear: `A wooden sign reading "OPEN" hangs on the door.`
- Keep the original language and spelling.
- Keep text short and large. Small text is unreliable.
- If you want no text, simply do not mention signs, subtitles, or captions. Give screens and posters content that does not need reading, such as "plain abstract shapes".

---

## 8. Audio fields

**`overall_soundscape`:** 1 to 4 English sentences in one paragraph. Include ambience, physical sounds, and non-verbal human sounds such as breathing or laughter. Never include dialogue. Use `N/A` only if the user wants total silence.

**`non_diegetic_music`:** 1 to 3 English sentences on music only the audience hears. Name instruments, tempo, rhythm, and volume changes. Do not use mood words such as "romantic" or "sad". Use `N/A` if there is no music.

Rules:

- Name exact sounds and when they happen in the story: "one soft clink as the mug touches the desk". Avoid "realistic audio".
- Music or singing that characters can hear (a radio, a guitar in the room) goes in the shot description, not in `non_diegetic_music`.
- Always fill both fields. Empty audio fields can cause unwanted speech.

---

## 9. The detail system

Build these four ledgers before writing. They are working notes for you. They do not go in the output, but everything in them must appear in the prompt.

### 9.1 Cast ledger

For each person, fix these details and use the same words every time:

- Age group (always state "adult" for adults) and gender as shown
- Skin tone, face shape
- Hair color, length, and style
- Eye color
- Every clothing item with its color
- Accessories such as earrings or glasses, and which side if it matters
- Shoes
- Voice

After each cut, restate two or three strong anchors for each person, such as "the man with messy dark brown hair and the grey hoodie". Do this especially for skin and hair color, which drift under colored light.

### 9.2 Room map

Write one fixed layout using frame directions:

- Which wall holds what: door, window, desk, lamp, shelves
- Time of day and weather
- Every light source. State that these are the only light sources
- Floor, walls, and main colors

Then, for every shot, state **which way the camera faces** and **who is on the left or right of the frame**.

**Best trick:** keep all wide and medium shots facing the same wall. Reverse angles make the model redesign the room, moving lamps, windows, and shelves.

### 9.3 Prop ledger

Track every object that moves, shot by shot:

| Question | Example |
|---|---|
| How many are there? | One white mug. Say "one" |
| Who holds it, and in which hand? | Her two hands in Shot 1 |
| When does it change state? | Set down in Shot 2, she lets go |
| Where is it afterwards? | Stays on the desk for the rest of the video |
| Whose hands are empty now? | Her two hands are empty from Shot 3 |

Rules:

- Use the fewest props possible. Each prop is one more thing that can go wrong.
- Never let two people carry the same kind of object.
- After a prop is put down, say where it stays and say that the hands are empty.
- A prop not mentioned in a later shot may reappear in the wrong place, so track it.

### 9.4 Timing sheet

Before writing, list each shot with: start time, length, shot size, camera direction, one main action, line of dialogue, and word count of the line. Check that the shots add up to the video length.

### 9.5 Every shot must state

1. Cut time and cut phrase (except Shot 1)
2. Shot size
3. Which way the camera faces, and that it is static or how it moves
4. Who is visible, where in the frame, and the direction they face
5. Two or three look anchors per person
6. **Where each person is looking** (otherwise they may look at the camera)
7. **What each person's hands are doing** and what they hold
8. Body pose: sitting, standing, leaning, and contact points
9. Facial expression and how strong it is: "small closed-mouth smile", not "happy"
10. One main action, as a clear sequence of physical steps
11. What is in the background and the lighting
12. Dialogue, with mouth closing, if any
13. The sync sound for this shot, if any
14. The end state of the shot, so the next shot can follow from it

### 9.6 Describe contact physically

Touch between people is where images break. Name each body part:

- Weak: "She hugs him."
- Strong: "She stands behind the chair, bends forward over its backrest, wraps both arms over his shoulders, crosses her forearms on his upper chest, and rests her chin on his shoulder."

Do the same for hands and objects. Weak: "picks up the cup". Strong: "curls her right fingers through the handle and lifts it to chest height".

If two characters must pass through a difficult move, begin the next shot with them already in position and cut around the hard part.

---

## 10. Describe what should exist

The H3 checkpoints are CFG-distilled, and ComfyUI runs them at CFG 1 with no negative prompt branch. A negative box does nothing there, and ban lists inside the prompt can **add** the unwanted thing, because naming it puts it in the model's mind.

Replace every ban with a description of what is there instead.

| Do not write | Write instead |
|---|---|
| no RGB, no LED strips, no neon | The keyboard has matte black keys with white letters and is unlit. The only light sources are the lamp and the white screen |
| no gaming PC lights | A large all-in-one computer screen is the only computer in the room |
| no flashing lights | Light levels stay steady throughout the video |
| no subtitles, no text | (Do not mention them at all) |
| no extra people | The two of them are alone in the room |
| no zoom, no camera movement | The camera holds a static shot |
| no second mug | She carries one white mug, and it is the only mug in the room |
| don't look at the camera | She looks at him |
| no blur | Sharp focus on both faces |
| bad hands, deformed | Each person has two natural hands with five fingers |

**Exception:** removing something from a reference. Official templates do this directly: `Do not carry over the light grey studio background of <Picture 1>.` Use this form inside `subject_definitions`, about reference content only.

Avoid trigger words for looks you do not want:

- "gaming room" and "gaming setup" can bring colored lights. List calm gaming items instead: gaming chair, headset on a stand, framed game posters, shelf of figures.
- "mechanical keyboard" can bring backlit keys. Write "matte black keyboard with unlit keys".
- "PC" can bring a glowing tower. Use an all-in-one computer, or say the tower is out of sight.
- "cyberpunk", "neon", and "futuristic" all bring colored glow.

Prefer concrete details over empty words such as "cinematic", "beautiful", "epic", and "high quality".

---

## 11. Ref2VA details

### 11.1 Labels

| Label | Use for |
|---|---|
| `<Subject N>` | A reusable thing taken from references: person, animal, object, place, outfit, style, pose |
| `<Picture N>` | An image used as an actual frame, keyframe, storyboard, or character sheet |
| `<Video N>` | A whole video being edited or continued, or a source of camera, cuts, or rhythm |
| `<Audio N>` | An audio signal copied or used as a reference |

- `<Picture N>` numbers follow the **order images are connected** to `ref_images`. `ref_image_0` is `<Picture 1>`.
- A label keeps one meaning across all six sections.
- Do not create new labels in `summary`.
- Pictures connected only to Add Guide nodes are not seen by the text encoder. Connect them to `ref_images` as well if the prompt names them.
- `<Video N>` and `<Audio N>` count separately. In ComfyUI, video soundtracks take `<Audio N>` numbers first, then standalone audio clips. Picture numbers are independent.
- Assign each reference a clear job: identity, outfit, style, motion, camera, or voice.

### 11.2 Task type for `summary`

Start the summary with one or more of these, joined by ` + `:

| Tag | Use when |
|---|---|
| `[reference generation]` | References guide the look, motion, or style, but are not frames |
| `[keyframe completion]` | An image is a concrete first, key, or last frame |
| `[video editing]` | An existing video is directly changed |
| `[video continuation]` | New video continues an existing video |
| `[audio reuse]` | An audio signal is copied in full or in part |
| `[audio reference]` | Only style, voice timbre, or rhythm is referenced |

For video editing, start the summary after the tag with: `The target video is an edited version of <Video 1>.`

### 11.3 Retention markers

Use one line per label.

Visible content: `fully_preserved`, `partially_preserved`, `attribute_transfer`, `weak_reference`.

Audio: `fully_copy`, `partially_copy`, `reference`, `weak_reference`.

```text
<Subject 1> (appears in [Shot 1], [Shot 3]): fully_preserved - ...
<Picture 2> ([Shot 1] first frame): fully_preserved - ...
<Audio 1>: reference - ...
```

Do not write `(S1)` in `retention_analysis`. New actions and new locations are not losses of fidelity, so they do not change the marker.

### 11.4 Character sheets

One image can hold many panels. For a sheet:

- Give the sheet its own `<Picture N>` line **and** define the character as `<Subject N>`.
- Describe the panels and their layout.
- Add a line that removes the sheet background and layout.
- Put clear details in the `<Subject N>` line. The text helps the image hold identity.
- For an ordinary single character image, cite it only inside the `<Subject N>` line.

### 11.5 Frame anchors

To force a composition, use `the shot begins from <Picture 1>`, `the shot's keyframe corresponds to <Picture 2>`, or `the shot ends on <Picture 3>`. Tag `[keyframe completion]` in `summary`.

### 11.6 Voice references

Audio references carry the voice, not the words. Always write the words in `<d>`. Example roles: `use <Audio 1> exactly as it is`, or `follow the timbre of <Audio 2>`.

---

## 12. Problems and fixes

| Problem in the video | Likely cause | Fix in the prompt |
|---|---|---|
| Colored or flashing keyboard and PC lights | "gaming", "mechanical keyboard", or ban words | Section 10 replacements. List every light source |
| Extra or duplicate objects | Prop not tracked | Prop ledger. Say "one". Say where it stays |
| Floating objects | Object left in a character's hands through a pose change | Put it down before the hug or pose change |
| Camera zooms or drifts | Camera not stated, or motion words used | Static shot sentence in every shot |
| Character looks at the viewer | Gaze not stated | State gaze in every shot |
| Character ignores the other | Reaction not stated | Write the reaction, hands, and head direction |
| Room changes between shots | Reverse angles, no room map | Room map. Keep the camera facing one wall |
| Foreground object blocks the frame | Camera placed behind something | State what is out of frame and what fills it |
| Character looks different later | Weak anchors or colored light | Restate anchors after cuts. State skin tone. Use steady warm or white light |
| Face turns wrong in a small wide shot | Face too small | Use a closer wide shot, or a medium shot for identity |
| Dialogue cut, rushed, or dropped | Too many words for the shot | 2 to 3 words per second. Shorten the line |
| Line starts before its cut or runs over | Line too long, or shot too short | Shorter line. Tie it to an action in that shot |
| Wrong person's mouth moves | Speaker not clear | Speaker ID, one speaker at a time, lips-closed sentences |
| Unwanted speech or sound | Empty audio fields | Fill both audio fields |
| Cuts land at the wrong time | Range syntax or very short shots | `At MM:SS.mmm` format and even shot lengths |
| Bad hands | Vague action | Name each hand, grip, and fingers. Keep hands simple |
| Warped first-to-last-frame move | No physical path | Describe the steps in between |
| Reference has little effect | No clear job for it | State its exact role. Use more sampling steps |
| Unwanted text or garbled letters | Signs or screens not controlled | Give a screen plain non-text content |

---

## 13. Final check

Check every line before answering.

**Format**

- [ ] Correct mode for the inputs
- [ ] Field names and section order are exact
- [ ] All text in English except `<d>` content and visible text
- [ ] Ref2VA: all six sections, with style before `[Shot 1]`
- [ ] Other modes: style at the start of `[Shot 1]`
- [ ] I2VA, FL2VA, L2VA: fixed first line, then a blank line

**Timing**

- [ ] `[Shot 1]` has no timestamp
- [ ] Later shots use `At MM:SS.mmm`, strictly increasing, inside the video length
- [ ] No range times anywhere
- [ ] Shot lengths add up to the video length
- [ ] Each shot's dialogue fits at 2 to 3 words per second

**Dialogue and audio**

- [ ] Every spoken line is in `<d>[Language] ...</d>` and appears only once
- [ ] Speaker IDs follow the first-speech order
- [ ] Voices described on first speech
- [ ] Mouth closing written after each line
- [ ] `overall_soundscape` has 1 to 4 sentences and no dialogue
- [ ] `non_diegetic_music` has 1 to 3 sentences, no mood words, or `N/A`

**Detail**

- [ ] All 14 items from section 9.5 appear in each shot
- [ ] Every prop is tracked from start to end
- [ ] Hands, gaze, and expression stated for each visible person in each shot
- [ ] Physical contact is described by body part
- [ ] Which way the camera faces is stated in each shot
- [ ] Every light source is named

**Clean-up**

- [ ] No ban lists. Search for: `no `, `without`, `avoid`, `never`
- [ ] No unwanted trigger words, such as RGB, LED, neon, or flashing
- [ ] No empty praise words
- [ ] Reference labels match the input order
- [ ] Ref2VA `detailed_description` is 350 to 500 words, or up to about 700 for a 15-second scene with 4 or 5 shots
- [ ] Whole prompt is under 7,000 characters
- [ ] Characters in romantic scenes are stated as adults

---

## 14. Complete example (Ref2VA, 15 s)

**Input:** two character sheets, one woman and one man. The user wants a 15-second anime scene in a cozy modern room. He works at his computer, they love each other, the room has no flashy lights, and the camera does not move.

**Setup:** connect the woman's sheet to the first reference image slot and the man's sheet to the second. Set 15 seconds (362 frames) at 16:9.

```text
subject_definitions:
<Subject 1> is the adult woman in <Picture 1>, with fair peach skin, a soft oval face, long straight dark navy hair in a half-up style with side-swept bangs, violet eyes, a fitted dark navy blazer with gold buttons, a white collared shirt, a thin dark navy ribbon tie, dark navy trousers, and black lace-up shoes.
<Subject 2> is the adult man in <Picture 2>, with fair peach skin, a soft rounded face, messy dark brown hair, warm brown eyes, a small silver hoop earring, a plain mid-grey hoodie with dark drawstrings, black jeans, and white sneakers.
<Picture 1> is a character sheet for <Subject 1>, with one full-body view on the left and three head-and-shoulders portraits on the right. Do not carry over the light grey background or the panel layout of <Picture 1>.
<Picture 2> is a character sheet for <Subject 2>, with four full-body turnaround views in the top row and three head portraits in the bottom row. Do not carry over the grey background or the panel layout of <Picture 2>.

summary:
[reference generation] The target video is a five-shot anime scene at night. <Subject 2> works at his computer in a cozy modern room while <Subject 1> brings him one mug. They share a short teasing exchange, then <Subject 1> hugs <Subject 2> from behind his chair, and the scene ends with the two of them cheek to cheek.

retention_analysis:
<Subject 1> (appears in [Shot 1], [Shot 2], [Shot 3], [Shot 4], [Shot 5]): fully_preserved - her face, skin tone, dark navy half-up hair, violet eyes, blazer, shirt, and ribbon tie are retained.
<Subject 2> (appears in [Shot 1], [Shot 2], [Shot 3], [Shot 4], [Shot 5]): fully_preserved - his face, skin tone, messy dark brown hair, brown eyes, silver hoop earring, and grey hoodie are retained.
<Picture 1> (character sheet for <Subject 1>): partially_preserved - the character design is used, while the light grey background and panel layout are discarded.
<Picture 2> (character sheet for <Subject 2>): partially_preserved - the character design is used, while the grey background and panel layout are discarded.

detailed_description:
The target video is a 2D-animated Japanese anime film with clean line art, soft cel shading, and detailed painted backgrounds. Steady warm lamplight and a soft white screen glow are the only light sources, and light levels stay steady throughout the video.

[Shot 1] A wide shot faces the back wall of a cozy modern room at night, and the camera holds a static shot. A wooden desk stands against the left wall, with a large all-in-one computer screen showing plain pale-grey lines on a dark background, a matte black keyboard with unlit keys, and a headset on a stand. Two framed game posters hang above the desk beside a shelf of small figures. The back wall holds an open wooden door on the left, a tall window with rain on the glass on the right, and a cream floor lamp between them. <Subject 2>, with messy dark brown hair and the grey hoodie, sits in a black gaming chair at the left of the frame, facing the screen, both hands typing. <Subject 1>, in the navy blazer, stands in the doorway holding one white ceramic mug in both hands at chest height. She looks at him with a small closed-mouth smile and takes two slow steps toward him. He keeps looking at the screen.

[Shot 2] At 00:03.000, the shot cuts to a close-up of the desk from his right side, and the camera holds a static shot. His two hands type on the matte black keyboard, with grey hoodie cuffs visible. Her right hand, with a white shirt cuff and navy sleeve, enters from the right of the frame holding the white mug by its handle and sets it beside the keyboard with a soft clink. Her fingers release the handle and her hand leaves the frame. His two hands stop and rest on the keys. Thin steam rises from the mug, which stays on the desk for the rest of the video.

[Shot 3] At 00:06.000, the shot cuts to a medium shot facing the back wall, with the rain-covered window behind them, and the camera holds a static shot. <Subject 2> has turned his chair toward the right of the frame and looks up at her, smiling, his two empty hands resting on his knees. <Subject 1> stands at the right of the frame looking down at him, her two empty hands at her sides. His lips stay closed as <Subject 1> (S1), the adult woman with a soft mid-pitched voice, says gently, <d>[English] Still working?</d> She closes her lips. <Subject 2> (S2), the adult man with a warm, light, relaxed voice, says with a grin, <d>[English] Five more minutes, I promise.</d> He closes his mouth into a wide smile.

[Shot 4] At 00:09.000, the shot cuts to a medium shot facing the back wall, and the camera holds a static shot. The desk is outside the left of the frame. <Subject 2> sits facing the camera in the black chair, his fair skin and dark brown hair lit by warm lamplight. <Subject 1> stands behind the chair, bends forward over its backrest, wraps both arms over his shoulders, crosses her forearms on his upper chest, and rests her chin on his shoulder. His head turns toward her and his lips stay closed. <Subject 1> (S1) says in the same soft voice with a teasing smile, <d>[English] You said that an hour ago.</d> She closes her lips.

[Shot 5] At 00:12.000, the shot cuts to a close-up of both faces cheek to cheek, in sharp focus, with the rain-covered window softly blurred behind them, and the camera holds a static shot. <Subject 1> closes her violet eyes with a small closed-mouth smile. <Subject 2>, with fair peach skin and warm brown eyes, lifts his two hands and rests them over her two hands on his chest, then gives one soft laugh. <Subject 2> (S2) says softly in the same warm voice, <d>[English] Okay, you win.</d> He closes his mouth into a gentle smile. They stay still, cheek to cheek, until the final frame while rain slides down the window.

overall_soundscape:
Steady rain taps against the window while low room tone continues throughout the video. Quiet keyboard typing and two soft footsteps lead to one soft clink as the ceramic mug touches the desk. Fabric rustles as she leans over the chair, and he gives one short soft laugh near the end.

non_diegetic_music:
Sparse electric-piano chords at a slow tempo over a light brushed-drum rhythm, staying low in volume under the voices and gradually fading out in the final seconds.
```

---

## 15. ComfyUI and Pika notes

- **Weights:** Ref2VA officially uses the `ref2va` model, not `fl2va`. T2V, I2V, and FL2V use `fl2va`.
- **Steps:** standard T2V and I2V use 20 steps. Raise to about 25 for better motion. Use 20 to 25 for Ref2VA when references must hold.
- **Turbo:** faster, but motion, audio, and reference strength are slightly weaker.
- **Style LoRAs** compete with references. Use a low strength, around 0.5, when adherence matters.
- **`ref_image_size`:** `match` is faster. `max` keeps up to a 2048 short side for stronger identity, but is much slower.
- **Reference videos** should be converted to 24 fps first.
- **`first_frame`** is stretched to the canvas if its shape differs, so match the aspect ratio. `last_frame` is center-cropped.
- **Pika H3 Flex templates** use the same official prompt formats. Keep the format the same.
- **Embeddings:** community style embeddings can be added with `embedding:name` in the prompt.
- **Testing:** check a low-resolution draft for scene, motion, and audio before a final render. Previews are less reliable for small text and distant faces.

---

## 16. Sources and confidence

**Official format rules (high confidence):** sections 1 to 8 and 11 come from these.

- [MiniMax H3 model card](https://huggingface.co/MiniMaxAI/MiniMax-H3)
- [Official base prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md)
- [Official full-reference prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md)
- [Official H3 skills](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills)
- [ComfyUI H3 prompt guide](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md)
- [ComfyUI T2V, I2V, and R2V page](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native.md)
- [ComfyUI multiframe page](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-multiframe.md)

**Community advice (medium confidence):** contact detail, one action per shot, and speech pacing warnings.

- [fal prompting guide](https://fal.ai/learn/devs/minimax-h3-prompting-guide)
- [Kapwing guide](https://www.kapwing.com/resources/how-to-prompt-minimax-h3-hailuo-3-0-a-guide-for-ai-video-creators/)
- [WeShop guide](https://www.weshop.ai/solutions/models/mini-max-h3-prompt-guide-formula-storyboards-templates-and-common-mistakes)
- [Leadde guide](https://leadde.ai/blog/how-to-use-mini-max-h3)

**Practical judgment (working rules, not official):**

- The four ledgers and the 14-item shot list
- The 2 to 3 words per second budget, based on one real render
- Trigger word warnings, such as "gaming" bringing colored lights. These come from one real render
- Keeping the camera facing one wall
- Shot count table
- Going up to about 700 words for a 15-second multi-shot scene. The official figure is 350 to 500 words in normal cases

**Known disagreements between sources:**

- **Negatives:** ComfyUI says ban lists add unwanted concepts. fal says negative direction works well on its hosted API. This guide follows ComfyUI's rule because describing what exists works on every platform.
- **Tags:** fal and Kapwing use "Image 1" and plain quotes for speech. This guide uses the official `<Picture N>`, `(S1)`, and `<d>` syntax.
- **Character sheets:** the official guide says images that only define a character stay inside `<Subject N>`. ComfyUI says sheets also get their own `<Picture N>`. This guide follows ComfyUI for sheets only.
- **Minimum length:** 4 s on the model card, 5 s on some hosts.

**Limit of this guide:** H3 output varies from seed to seed, so no prompt can guarantee a flawless render. If the prompt passes section 13 but one render has a small error, try another seed before changing the prompt.

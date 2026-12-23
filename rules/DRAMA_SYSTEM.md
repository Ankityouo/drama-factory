# DRAMA SYSTEM: how every new drama series is made

This file is the rulebook for every new series. Read it before starting one, and follow it exactly.
It goes together with [story-rules.md](story-rules.md) (the story rules — all sixteen are binding) and
[MINIMAX_H3_PROMPT_GUIDE.md](MINIMAX_H3_PROMPT_GUIDE.md) (the exact H3 prompt format). Where the guide's
defaults differ (static camera, calm pacing), **section 4.4 of this file wins**.

---

## 0. Non-negotiables

| Rule | Value |
|---|---|
| Video workflow | The current graph is `workflows\workflow_v4_api.json` (the v4 SharpLockedUpscale graph with **Singularity v1.3**): model `Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8.safetensors` + `pika_h3_flex_ref2va_comfy_bf16` LoRA 1.0 (always on), all EXTRA LORAs off exactly as saved, sol-attn tau 1.3, lcm 6-step Pika curve, used exactly as saved. The graph is driven by the `GRAPHS` map in `clip.py` (the default entry); for a 3D-animated series use `workflow_v4_api_3d.json`. The Singularity V3 + Pika6 graph (`workflow_v3pika6_api.json`) and the Pika Flex graph ship in `workflows\` and are selectable via series.json `"api"` |
| Upscale + size | **ReCaVSR replaces the MiniMax H3 latent upscale**: `engine\recavsr.py SERIES CLIP` runs the `ReCaVSR AUTO Upscale Any Video` workflow as saved (`workflows\workflow_recavsr.json`, auto fit up to 4x / 3840 long side) on the checked step-1 preview. New videos are made at **1 megapixel** (series.json `"megapixels": 1.0`). Takes made before the switch are upscaled as they are, not recreated. Overrides the 0.5 MP and FINAL SIZE rows below |
| Daylight | "Don't make too dark or night videos": bright day and golden hour, no night scenes |
| Face refiner | **Only when faces are small.** `9. FACE REFINE?` stays `false` by default; set it `true` for a clip only when a main character's face is small in frame (wide shot, character far from camera) — mark that clip `face_refine: yes` in the episode file, under its `refs:` line. Medium close-ups and close-ups: always `false`. Prefer a closer shot first; the refiner is the fallback for small faces, not a substitute for framing |
| Reference pictures | **P-H3-Image (MiniMax H3 image) at 8 MP** for every character sheet, location, prop and edit, run by `engine\gen_ph3.py SERIES` from `_work\refs_spec.json` (an item with `refs` is an edit). `gen_ph3.py` builds the MiniMax H3 Image t2i/edit graphs itself (matching the official `PH3_Text_to_Image_16GB.json` / `PH3_Edit_8_Images_16GB.json` workflows). Section 3's layouts and checks still apply; the Qwen Image 2.1 notes in 3.1 are history |
| Speed | **Speed-first** (section 4.5): Episode 1 starts with the hit already happening in the first second, the story continues clip to clip with no time skips — but every clip opens on a different shot/person/angle than the previous clip ended on (section 4.5B) — and something new happens in every shot. A common failure mode: a boring, slow phase where people just swipe |
| Aspect ratio | **9:16** vertical, always |
| Video size | **1 megapixel** (series.json `"megapixels": 1.0`) for the new video (step 1), then upscale (step 2). Every clip renders at 1 MP; only with `"mp_by_refs": true` in series.json do drafts with 5+ refs drop to 0.75 MP (low-RAM machines) |
| Final size | Step 2 upscale to **1080p (1088 x 1920)**: the workflow's FINAL SIZE (node 242) multiple **0.75** (~20-35% faster than 1.0, only slightly softer than 1440p); episodes delivered as 1080 x 1920 |
| Clip length | 15 s per clip |
| Re-renders | **Never re-render a clip unless it is really bad** (section 7). The first take is used |
| Look | Rich, clean, high-quality, production-ready, Hollywood film look (section 2) |
| Glitches | **None.** Every prompt is written to avoid them (section 4.3), and every take is checked (section 7) |
| Energy | **No dead air, real human movement, aggressive drama** (section 4.4). A common failure mode: the quality was good, but too many empty, slow moments, stiff "robotic" movement, and not dramatic enough |
| Music | No background music bed in the edit. H3 prompts say "There is no music." |
| Order | One episode at a time: preview, check, upscale, assemble, then the next episode |
| Language and culture | **Everything in English, American.** American characters, American names, American cities and homes, American English dialogue, captions and thumbnails. **No Indian stories, characters, names, places, clothing, food, customs or anything related to India.** |

---

## 1. Series format

- **6 episodes x 5 clips x 15 s** (about 75-80 s per episode after the title card and end hold).
- Every episode follows the story rules in [story-rules.md](story-rules.md) — all sixteen are binding
  (the five below are the core; 6-7 are energy, 8-12 the quality bar, 13-16 speed-first):
  1. **Question first:** clip 1 opens on a moment that makes the viewer ask why. The answer is held back.
  2. **Make us care:** early on, the lead does something kind or fair and is treated badly for it.
  3. **The viewer knows more:** show the viewer one danger or secret the lead can't see.
  4. **Every beat turns:** each clip flips good to bad or bad to good. Beats link with "but" or "therefore",
     never "and then".
  5. **Pay off, then reopen:** give the hoped-for win, then open a bigger question and stop.
- Something must happen in **every shot** (an action, a reveal, a confrontation, a turn). No slow, empty talking,
  no shot where people just stand and look at each other. See section 4.4.

### What kind of story works

- **Drama comes from people, not from disasters.** Betrayal, secrets, revenge, hidden identity, rich vs. poor,
  family, love, justice. The power is in faces, looks, a slap, a reveal, a document, a ring, a door opening.
- **Rich, beautiful worlds:** mansions, luxury penthouses, grand hotel lobbies, weddings, galas, boardrooms,
  sports cars parked (not racing), elegant restaurants, golden-hour gardens, rainy night streets with warm
  streetlights. These look expensive and H3 draws them well.
- **Action is sharp, physical and clear:** a hand yanks a wrist, a glass is slammed down, a woman shoots up from
  her chair, a man rips a contract in half and throws it at her, a door is flung open, a drink is thrown in a
  face, a slap. One clear, forceful move per shot (section 4.4), never a big multi-move fight.
- **Turn up the conflict:** villains are openly cruel and say it to the lead's face; the lead fights back within
  the same episode. No long stretches of quiet suffering.

---

## 2. The Hollywood look

Every prompt, reference picture and edit choice aims for a real feature film.

- **Camera:** "shot on a large-sensor cinema camera" with a named lens per shot (35 mm for wides, 50 mm for
  mediums, 85 mm for close-ups), shallow depth of field, sharp focus on the faces.
- **Light:** always a named, motivated light source, steady through the clip. Good recipes:
  - warm golden-hour sun from one side, soft blue sky fill;
  - a luxury interior lit by warm table lamps and soft window daylight;
  - night: warm practical lamps and streetlights, deep shadows, faces clearly lit;
  - rain at night: wet reflective ground, warm light, light rain only.
  End each lighting description with "these are the only light sources, and light levels stay steady throughout
  the video."
- **Texture:** natural skin with fine pores, real hair strands, detailed fabric weave, polished surfaces.
- **Production design:** every location is described like a set: materials, colours, furniture, decor.
- **Wardrobe:** well-fitted, expensive-looking, simple strong colours that separate the characters
  (e.g. one in deep red, one in navy, one in cream). Never two main characters in the same colour.
- **Framing:** mostly medium shots and medium close-ups, where faces are big enough to stay perfect.
  Wide shots only to set the place, and never with tiny faces that matter.
- **Edit:** clean hard cuts, burned-in subtitles, short title card, no music bed.

---

## 3. Reference pictures with Qwen Image 2.1

### 3.1 Models (already installed in your ComfyUI)

| Part | File |
|---|---|
| Diffusion model | `qwen_image_2.1_int8_convrot.safetensors` (or `qwen_image_2.1_bf16.safetensors`) |
| Text encoder | `qwen3vl_8b_int8_convrot.safetensors` (type `qwen_image`) |
| VAE | `qwen_image_2.1_vae_bf16.safetensors` |
| Prompt node | `TextEncodeQwenImage21` (positive / negative, resolution 1024) |
| Sampler | KSampler: 25 steps, CFG 1.0, `euler`, `simple`, seed randomize |

Base it on your `Qwen Image 2.1 - All in One (T2I + Edit) 9x16.json` / the
`Qwen Image 2.1 - Desmoulins Character Sheet.json` workflow in ComfyUI's `user\default\workflows`.
Use the edit mode (reference images `<image1>`...) for changed versions of a character (wet, injured, new
outfit, prop removed).

### 3.2 Character sheets (`characters\`)

**One sheet per character, and nothing else.** No separate close-face picture: the sheet's bottom row is the
close face.

**Layout.** Copy this example exactly:
[`character_sheet_example.webp`](character_sheet_example.webp). Portrait **1088 x 1440**,
plain light-grey studio backdrop, thin dark lines between the panels:

| Row | Panels | Faces |
|---|---|---|
| **Top** (about the upper half) | 4 full-body turnaround photos, head to shoes, standing straight, arms relaxed, hands empty: **front - left side profile - right side profile - back** | **Painted solid black** in the front and both side views (section below). The back view shows only hair |
| **Bottom** (about the lower half) | 3 big head-and-shoulders close-ups: **front - side profile - three-quarter** | The only faces on the sheet. **A little bigger than in the example**: the head (top of the hair to the chin) fills about 75% of the panel height, the shoulders just showing at the bottom |

Why: H3 takes the face from the three big close-ups, so the small full-body faces can't pull it off. The
turnaround still gives the exact body, outfit, shoes and hair from every side.

Sheet prompt pattern (Qwen Image 2.1):

> A photorealistic character reference sheet of one real [adult man / woman], [Name], [age], [role] from a
> high-budget Hollywood drama film, photographed on a plain light-grey seamless studio backdrop with soft even
> daylight, thin dark lines between the panels. Top row: four full-body photographs of the same person standing
> straight, head to shoes, arms relaxed at the sides, hands empty, a full turnaround - facing the camera, left
> side profile, right side profile, back view. Bottom row: three large close-up head-and-shoulders portraits of the
> same person, the head filling most of each panel - facing the camera, side profile, three-quarter view - with a
> [calm] expression. [Face: skin tone, face shape, eyes, brows, freckles, hair colour, length, style.] [Every
> clothing item with its colour and material, shoes, jewellery.] Two arms, two legs, five fingers on each hand.
> Real unretouched skin texture, sharp focus, true-to-life colours. The same single person in every view. No text,
> no labels, no logos, no watermark.

**Painting the faces black** (after the sheet passes its check, by script, not in the prompt): fill a solid black
`#000000` shape over the face in the top-row front and both side views, from the hairline to the chin and ear to
ear. In the side views it follows the profile: forehead, nose, lips, chin. The hair around it stays visible, as
in the example. Keep the unpainted sheet in `characters\_raw\`; the painted one is the reference that goes into
H3. Check the painted sheet: no skin of the face showing in the top row, the bottom-row faces untouched.

In the clip prompt, the `<Picture N>` line for a sheet says: "<Picture N> is a character sheet of <Subject N>:
the top row shows the full body from the front, both sides and the back, with the face blacked out; the bottom row
shows the face up close. Take the face only from the bottom row. Do not carry over the grey studio background, the
black face shapes or the panel layout of <Picture N>."

Rules:
- Characters are attractive, well-cast, clearly distinct from each other (hair colour, age, outfit colour).
- Hands empty, no props, no symmetry-dependent features (scars on one side, one earring, an eye patch), no missing
  or extra body parts. H3 can't hold left/right features or missing limbs.
- Anything that must later change (a lost ring, torn dress, wet clothes) gets its own edited sheet.
- **Check every sheet:** same face in every panel, count arms, legs and fingers, no text, outfit identical in
  all panels. Redo it if any check fails.

### 3.3 Locations (`locations\`)

- **9:16 portrait, 1088 x 1920**, photographed from the angle the clips will use.
- **Empty: no people, no animals, no mannequins, no portraits of people on the walls** (H3 turns them into extra
  people).
- **The floor must be clearly visible in the foreground, and no long table or other big flat surface runs through the
  foreground or middle of the picture** (a common failure: in one episode the boardroom table ran down the
  foreground and H3 placed the characters standing ON the table). Tables are small and round, to the side, with
  floor all around them; photograph from standing eye level in the middle of the room.
- Written like a film set with the lighting from section 2 and the time of day of the scene.
- One location picture per set. If a scene needs a second angle, make a second picture.

### 3.4 Props (`props\`)

Only for an object that is central to the story (a ring, a letter, a car). Show it alone, in the exact state it
appears (closed, folded, etc.). If a prop appears in only one state but the picture shows another, H3 copies the
picture, so leave the prop picture out and describe it in text.

---

## 4. Clip prompts (`video prompts\Episode N.md`)

### 4.1 Format

Ref2VA (full reference) format from [MINIMAX_H3_PROMPT_GUIDE.md](MINIMAX_H3_PROMPT_GUIDE.md), six sections in order:
`subject_definitions`, `summary`, `retention_analysis`, `detailed_description`, `overall_soundscape`,
`non_diegetic_music`. The example prompt in the old `workflows\source\Finalworkflow_LowRes_fixedfgwreffgf.json` (node 70, the cafe terrace scene) is the model.

- Live-action prompts start with the realism trigger word **`r34l1sm`** on the first line.
- Each character: one `<Subject N>` line with the full look, plus one `<Picture N>` line that describes the sheet
  (blacked-out faces in the top row, face from the bottom row: exact wording in section 3.2) and says "Do not
  carry over the grey studio background, the black face shapes or the panel layout of <Picture N>."
- The location is a `<Subject N>` plus its `<Picture N>` ("The people in the video are placed into this location.").
- `<Picture N>` numbers follow the order the images go into reference image 1, 2, 3...
- Each clip block in the episode file:

  ````text
  ## E01_C01
  dur: 15
  refs: characters/01_Name.png, characters/02_Name.png, locations/L01_Place.png
  ```text
  r34l1sm
  subject_definitions:
  ...
  ```
  ````

### 4.2 Shot plan per 15 s clip

- **4 or 5 shots**, each 3-4 s (never over 4.5 s), cut times written as `At 00:03.500, the shot cuts to ...`.
- One main action per shot. Each shot states: shot size, which way the camera faces, the camera move
  (section 4.4), who is where in the frame and which way they face, two or three look anchors per person, where
  each person looks, what each hand does **and how the body moves** (section 4.4), the expression and how strong
  it is, the background and the light, the end state.
- Dialogue: 2-3 words per second, max about 8-9 words per shot, in `<d>[English] ...</d>`, then "closes her lips"
  **plus a physical reaction** (never just the closed lips). One speaker at a time.
- **Word budget: 24-34 spoken words per 15 s clip.** Under 22 words means dead air: rewrite.
  No one-word shots ("And?") that sit on a 3 s shot: either give the shot more words or a hard action.
- A silent shot is allowed only for a hard physical beat (a slap, a door flung open, a document thrown down),
  at most one per clip, at most 3 s. It says "Nobody speaks in this shot." and its sound is loud and specific.
- `overall_soundscape`: exact sounds tied to actions. `non_diegetic_music`: "There is no music."

### 4.3 No-glitch rules (from every past series)

1. **At most 2 people in a shot, at most 3 named characters in a clip.** Extras are far in the background,
   blurred, in colours that can't be mistaken for a main character.
2. **No big physics:** no floods, explosions, collapsing buildings, crowds running, car chases, fights with fast
   multi-move combos, falling from heights. Show the reaction, the aftermath, or a cut around it.
3. **Camera:** one move per shot, as in section 4.4 (subtle handheld, push-in, tracking). Never a whip pan, a
   fast spin or a fast move very close on faces or hands.
4. **Keep wides and mediums facing the same wall** of a location so the set doesn't redesign itself.
5. **Contact is spelled out physically** (which hand, where, how). Start the next shot already in position to
   cut around a hard move (a hug, a fall, sitting down).
6. **Props:** fewest possible, say "one", say who holds it in which hand, where it is put down and that the hands
   are empty afterwards. Never two people holding the same kind of object.
7. **Nothing through glass, bars or windows** with a second character on the other side.
8. **Steady light**, no flashing lights, no coloured neon, no screens with readable text.
9. **Describe only what should exist.** No ban lists (CFG 1, they add the thing).
10. **Restate look anchors after every cut** (hair colour, outfit colour) so faces don't drift.
11. Faces that matter are in medium shots or closer. If a shot must be wide with small faces, mark that
    clip `face_refine: yes` in the episode file so the workflow's face refiner runs on it (section 0);
    every clip without small faces keeps the refiner off.
12. Blood, wounds, crying make-up: keep stains small and on clothes, not faces.

### 4.4 Energy: no dead air, real movement, aggressive drama

A common failure mode: *quality good, but lots of empty moments that feel slow and not engaging;
movement should be realistic, not robotic; more dramatic, more engaging, more aggressive.* Every new clip
prompt follows this section. It never overrides the no-glitch rules in 4.3: the drama gets louder and sharper,
not messier.

What went wrong in a past series (example E05_C01): 16 spoken words in 15 s, four static camera shots, people standing
with arms folded or hands folded on the lap, a one-word line ("And?") on a 2.5 s shot, every line said
"gently", "softly", "quietly". It looks like a stage play: correct, but empty and stiff.

**A. No dead air**
1. **Enter late, leave early.** Every clip starts in the middle of the fight or the action, never with people
   arriving, sitting down or looking at each other first. Every clip ends on a sting: a hard line, a threat, a
   slap, a reveal. Never on a smile and a pause.
2. **Every second is filled** with a line or a visible action. Keep the 24-34 word budget (4.2). The listener
   is never idle: while one talks, the other reacts with the body (flinches, scoffs, steps back, grips the table,
   shakes the head, eyes narrow).
3. **Exposition is a weapon.** Background information comes out as an accusation, a threat or a reveal shouted
   in a fight, never as a calm explanation.
4. **Short, punchy lines.** 3-8 words, spoken like a strike: "You're fired. Get out. Now." Not polite,
   complete sentences.
5. **Cut on the action.** A shot cuts the moment its action lands (the slap hits, the paper hits the table),
   straight to the reaction close-up.

**B. Real human movement, not robotic**
1. **Never a frozen pose.** Do not write "stands with arms folded", "hands folded on his lap", "stands still".
   Every person is always doing something: shifting weight, stepping in, leaning over the table, turning the head
   before the body, breathing hard (chest rising), swallowing, blinking, jaw tightening, a hand curling into a fist.
2. **Gesture on the stressed word:** a jabbed finger, a palm slapped on the table, a hand thrown up, a step forward
   as the threat lands.
3. **Walk and talk.** Where the set allows, the speaker moves while talking: storms toward the other person,
   circles them, turns away and turns back.
4. **Speed and weight words.** Write "quickly", "sharply", "abruptly", "at natural human speed with real weight
   and momentum". Use "slowly" only for deliberate menace (a villain stepping in close). Natural speed is the default.
5. **Strong verbs:** storms, snatches, yanks, shoves, slams, flings, grabs, jabs, spins around, recoils. Not
   "moves", "places", "puts", "turns" on their own.
6. **After "closes her lips"**, always the next motion: "She closes her lips, her jaw tight, her chest heaving."

**C. Camera with life**

> **Override: no constant zooming.** The default is a nearly still camera
> with a very slight handheld sway. A "very slow push-in" only on 2-3 climactic shots in a whole series. Never a
> quick push-in as a default. This overrides C.1 and C.2 below.
1. Confrontation shots: "The camera is handheld with a slight natural sway, staying on <Subject N>." (small
   amplitude). This alone removes most of the stiff, stage-play feel.
2. Reveals and threats: "The camera pushes in quickly on <Subject N>'s face." (one per clip, on the key line).
3. Walk-and-talk: "The camera tracks alongside <Subject N> as she walks."
4. Static only for one held sting close-up at the end of a clip, or for a wide that sets the place.
5. Mostly medium close-ups and close-ups (85 mm) in fights: big faces, big emotion. Over-the-shoulder shots keep
   both people in the fight.

**D. More dramatic, more aggressive**
1. **Every clip has at least one raised voice or one hard physical beat**, most clips both.
2. **Delivery tags are strong by default:** shouts, snaps, hisses through clenched teeth, spits out, yells, says
   coldly, her voice cracking with rage. "Gently / softly / quietly" only for one deliberate contrast beat per
   episode (the calm, deadly line before an explosion).
3. **Allowed hard beats** (one per shot, contact spelled out as in 4.3 rule 5): a slap (cut on impact to the
   reaction), grabbing a wrist or the upper arm, a shove at the shoulder, throwing a drink in the face, ripping
   a document and throwing the pieces, sweeping a glass off a table, slamming a door, slamming a palm on a desk,
   pulling a ring off and throwing it down, pinning someone's arm against a wall. Still no fights with
   multi-move combos (4.3 rule 2).
4. **Villains are openly cruel**, with clear stakes in words: firing, eviction, public humiliation, taking the
   child, exposing a secret. They say it to the lead's face, in front of others.
5. **The lead fights back fast.** She can be knocked down in one clip, but she hits back (a sharp reply, a
   reveal, a slap returned, walking out with the last word) in the same or the next clip. No episode is only
   suffering.
6. **Faces show it:** furious eyes, flared nostrils, trembling lips, tears of anger, a cold smirk. Say how strong
   the expression is ("burning with rage", not "a little upset").
7. **Sound hits hard:** in `overall_soundscape`, name the impact sounds and make them loud and sharp (the crack
   of a slap, a door slamming, glass shattering, a palm hitting wood, a sharp gasp from a bystander).

**E. Energy check before rendering** (add to the guide's final check, for every clip):
- [ ] Starts mid-action, ends on a sting.
- [ ] 24-34 spoken words; no shot longer than 4.5 s; no idle listener.
- [ ] No frozen pose words; every person moves in every shot; strong verbs.
- [ ] Camera is handheld / push-in / tracking except the one sting or wide.
- [ ] At least one raised voice or hard physical beat; strong delivery tags.
- [ ] Still passes every rule in 4.3.

### 4.5 Speed first: hook in the first second, never let go

A common failure mode: series with a boring, slow phase where people don't hook and just swipe, with a lot of
moments where nothing happens. Examples of a good start: in a 3D series a huge snake suddenly attacks the
main character; in a live-action series a rich kid slaps the main character. Story rules 13-16.

**A. The first second**
1. Episode 1, clip 1, shot 1 starts **on the impact**: the slap is landing at 00:00, not being wound up. Write it as
   "his open right hand is already swinging into her cheek; her head snaps sideways" and cut on the reaction.
2. The first spoken line comes within the first 1.5 s and is a shout that explains the fight in a few words
   ("You scratched my car, you idiot!").
3. The title is a small overlay at the top of the frame, never a card in front of the action.

**B. Continuous story, new shot every clip**
1. The story continues with no time skip: the next clip answers the previous clip's sting in its first shot
   (same place, same people, same emotion), already moving.
2. **Never continue the same frame.** Do not upload the previous clip's last frame — or any frame from a
   previous clip — as a reference/context picture for the next clip: chained frames compound contrast,
   exposure and drift a little more every round. Refs are only the character sheets, locations and props,
   the same for every clip.
3. **Every clip opens on a different shot than the previous clip ended on:** a different person, a
   different shot size, a different angle, or a different subject (a prop insert, a hand, a doorway).
   If a clip ends on a close-up of A, the next clip starts on B, a wide shot, or a new angle — never the
   same framing. Plan the join in the prompt file: write each clip's end state, then write the next
   clip's Shot 1 as a different shot that answers it.
4. **Fixed blocking carries the continuity.** Positions never move between clips: write the room map into
   every prompt (which side the sofa/table/door/console are on, who belongs on which side) and restate it
   clip to clip — a person sitting on the right of the sofa in clip 1 is still on the right in clip 2.
   Props keep their places until the shot that moves them, and the new place is then stated every clip
   after. Keep wide/medium shots facing the same wall so the set never redesigns itself (4.3 rule 4).
5. Each clip ends in the middle of motion or on a sting that the next clip answers in its first shot.
6. The whole series happens in one night in real time. A change of place happens by running/storming there, shown
   as an arrival already in motion (bursting through a door), never as travel.

**C. A new event every shot**
1. 4-5 shots of about 3 s. Each shot has one of: a hit / grab / shove, a reveal (an object, a name, a confession), a
   threat with a concrete stake, a new person bursting in, an escape move, bad news arriving.
2. Never two shots in a row of the same kind of beat ("he threatens / he threatens again"). Reaction-only shots are
   not allowed: the reaction comes with a line or a move.
3. The stakes climb every clip (job, then freedom, then a life, then the truth in public).

**D. Check before rendering** (in addition to 4.4 E)
- [ ] Ep 1 shot 1 is the impact itself; the first line is in the first 1.5 s.
- [ ] Any shot with a small/far main face -> clip marked `face_refine: yes`; all other clips refiner off.
- [ ] Every clip opens on a different shot/person/angle than the previous clip ended on; no frame from a
  previous clip is in `refs:`; blocking (room map, places, prop places) is identical in every clip.
- [ ] Every shot adds a new event; no repeated beat; no pure reaction shot.

---

## 5. Rendering with the workflow

### 5.1 The workflow

> The current graph is `workflows\workflow_v4_api.json` (the v4 SharpLockedUpscale graph with
> Singularity v1.3, converted from `workflows\source\v4_singularity_ui.json` with `engine\ui_to_api.py`).
> The node numbers described below belong to the older Pika/v4 graphs; `clip.py`'s `GRAPHS` map holds the
> node ids for each workflow, so the description of *what* is set (size, duration, prompt, seed, face
> refine off, save name, reference pictures) still applies. The Singularity V3 + Pika6 graph
> (`workflow_v3pika6_api.json`) is selectable via series.json `"api"` but is not the default.

`workflows\source\Pika_H3_Flex_9Images_3Video_3Audioggggggg.json` (Pika H3 Flex, "15 s safe version", by VYREK AI).
**Use it for every clip of every series from now on**, **exactly as saved**. Mode stays
**Reference to video**. Only these inputs change per clip:

| Node | Title | Set to |
|---|---|---|
| 183 | 7. UPSCALE? | `false` = step 1 (make the new video + saved take), `true` = step 2 (upscale a take) |
| 115 | 2. SIZE | **`9:16`, megapixels `1.0`** (from series.json), multiple 32 |
| 132 | 3. DURATION | `15` |
| 138 | 4. PROMPT | the clip's prompt |
| 149, 150, 154, 155, 300-304 | 1. Picture 1-9 | the clip's refs in order (unused ones left out) |
| 129 | Seed | random, recorded for each take |
| 184 / 185 | Keep this video / 8. WHICH VIDEO | take name prefix `CODE_E01_C01` / the take to upscale |
| 206 | 9. FACE REFINE? | **`false` by default; `true` only for clips marked `face_refine: yes`** (small/far faces — section 0) |

Everything else stays exactly as in the file:

| Part | Setting in the file |
|---|---|
| Model | `minimax_h3_ref2va_pruned_int8_convrot.safetensors`, text encoder `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`, video VAE int8 |
| LoRAs | `pika_h3_flex_ref2va_comfy_bf16` 1.0 (always on) + EXTRA LORAS: `h3-realism-people-t2v-i2v-r2v` 0.8 |
| Attention | sol-attn sparse attention tau 1.3 + Comfy Kitchen INT8 attention |
| Step 1 | `lcm` sampler, 6 steps on the Pika curve `1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0` |
| Step 2 | H3 3D latent upscaler to 1088 x 1920 (FINAL SIZE multiple 0.75; 1.0 = 1440 x 2560), 2-step redraw `0.55, 0.3391, 0.0` (`euler`) in time chunks 119 / 17, **no tiles** at 1080p (TILE THE UPSCALE? 248 false: whole frame fits in 16 GB, ~21% faster, same picture), 2x2 tiles only for 1440p, TaoMate 3-step LoRA 1.0 + realism 0.7 (11. REALISM IN UPSCALE), pictures + prompt re-encoded at 1440p by the upscale reference node |
| Finish | detail sharpen 0.28, colour and contrast matched to the take, 24 fps, native audio, H.264 CRF 9 |

For a 3D-animated series (not live-action), set 11. REALISM IN UPSCALE to 0, switch the realism LoRA off in
EXTRA LORAS, and leave `r34l1sm` out of prompts.

### 5.2 Two steps per clip

1. **Step 1 (UPSCALE? = false):** makes the 1 MP video and saves the take to
   `ComfyUI-Shared\output\h3_takes`. Check it (section 7).
2. **Step 2 (UPSCALE? = true):** upscales that same take to 1088 x 1920 (FINAL SIZE 0.75). In Reference mode the upscale re-reads
   the pictures and the prompt, so step 2 must get **the same refs and prompt** as step 1 (clip.py does this).

### 5.3 Running ComfyUI

- ComfyUI is your own ComfyUI install; the API is at `http://127.0.0.1:8188` (the default).
- Start it headless and detached (`Invoke-CimMethod Win32_Process Create` with
  `.venv\Scripts\python.exe -s ComfyUI\main.py ...`, args from Comfy Desktop's `logs\app.log`) so it survives
  session restarts.
- **Do not open Comfy Desktop while a render runs.** It kills the headless server mid-job.
- Queue only the current episode's jobs.

### 5.4 Helper scripts (`engine\`)

- `workflows\workflow_v4_api.json` is the current graph (v4 SharpLockedUpscale, Singularity v1.3), converted from
  `workflows\source\v4_singularity_ui.json` with `engine\ui_to_api.py`. `workflow_v3pika6_api.json` (Singularity
  V3 + Pika6) and `workflow_pika_api.json` (Pika H3 Flex) ship alongside it and are selectable via series.json `"api"`.
- `clip.py SERIES s1|s2|api CLIP` queues step 1 / step 2 on it, saves the preview, a 2 fps QA sheet and a Whisper
  transcript. (`clip_v1_finalworkflow.py` is the old Finalworkflow_LowRes version, for old episodes only.)
- `gen_images.py` sends Qwen Image 2.1 jobs from `_work\refs_spec.json`,
- `assemble.py SERIES EP` builds the episode, `thumbs.py SERIES` makes thumbnails.
- `gen_ph3.py SERIES [names]` makes every reference picture with P-H3-Image at 8 MP; an item with
  `refs` is a P-H3 edit ("<change as a result>. Keep <what stays> exactly as it is."). Use edits to fix a picture
  (remove a stray person behind glass, put the same car into a second location) instead of re-rolling it.
- `paint_faces.py IN OUT --grid SPLIT,X1,X2,X3 --adaptive 7` for P-H3 sheets that have no dark divider lines.
- `assemble.py` reads `title_top: true` from series.json: a small title in the top band (speed-first series).
- **Never edit `_work\state.json` while a `clip.py` job runs**: each job loads it at start and saves over it at the
  end (an entry was lost that way). To upscale a take that is not in the state, pass its name:
  `clip.py SERIES s2 E01_C01 CODE_E01_C01_00001_`.

---

## 6. Series folder

`<workspace root>\<Series Name>\` (the workspace root comes from `config.json`; the default is the repo root)

| Folder / file | What's inside |
|---|---|
| `series.json` | title, code (2-6 letters), `style` (`realistic` / `3d`), episode names, thumbnail picks |
| `Full Series.md` | story bible: why this story, characters (look table), episode-by-episode plot |
| `characters\` `locations\` `props\` | Qwen Image 2.1 references |
| `video prompts\Episode N.md` | every clip prompt |
| `clips\` | upscaled clips (`E01_C01.mp4`) |
| `videos\` | **finished episodes**, ready to post |
| `thumbnail\` | one per episode |
| `Facebook Captions.md` | one caption per episode |
| `Night Log.md` | progress and every decision |
| `_work\` | state.json (seeds, takes), refs_spec.json, QA sheets, subtitle fixes, original prompts of re-rolled clips |

---

## 7. Checking a take (and when to re-render)

Check every preview **before** upscaling:
- frame sheet at 2 fps across the whole 15 s,
- Whisper on the audio: every line present, said once, by the right person.

**Re-render only if the take is really bad:** broken anatomy, extra or missing limb, melted or swapped face,
a duplicated or wrong character, an object passing through a body, a garbled, missing or doubled line, or a
visible glitch (morphing, flicker, sudden jump). Then:
1. fix the **prompt** (not just the seed) so the error can't happen again,
2. keep the original prompt in `_work\Episode N.orig.md`,
3. render once more.

Do **not** re-render because a beat "could be stronger". A small weakness is noted once in the Night Log and the
take is kept. If the user picks a take, their choice wins.

---

## 8. Episode assembly

- Clips joined with hard cuts at 1080 x 1920, 24 fps, clip audio only (no music bed).
- Title card on the first 2.8 s of clip 1 (series title + episode name), never covering the opening action.
- Burned-in subtitles timed by Whisper (fix files in `_work\` only when needed).
- End card: "To be continued..." (last episode: "THE END").
- Thumbnail: the strongest frame + a short hook line in big text.
- Facebook caption: hook question, 2 short lines, call to follow, 5 hashtags.
- Send each finished episode (video + thumbnail) as soon as it's done.

---

## 9. Order of work for a new series

1. Story: `Full Series.md` following [story-rules.md](story-rules.md) and section 1.
2. Character sheets (Qwen Image 2.1, section 3.2 layout), checked, then the top-row faces painted black.
3. Locations (and props only if essential), checked.
4. All clip prompts for all episodes, each checked against section 4.3, the energy check in section 4.4 E and
   the guide's final check.
5. Episode 1: step 1 for all 5 clips, check, step 2, assemble, thumbnail, caption. Send it.
6. Next episode, the same way, until the series is done or the user says stop.
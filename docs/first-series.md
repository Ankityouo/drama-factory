# Making your first series, end to end

Written to be executed literally - by an AI agent or by you. Assumes `docs/setup.md` is done
(ComfyUI running, models in place, `config.json` set).

## 1. Pick the story

The hook is everything. Read `rules/story-rules.md` (all 16 rules) and `rules/DRAMA_SYSTEM.md`
section 1. Drama comes from people, not disasters: betrayal, secrets, revenge, hidden identity,
rich vs poor. The lead is treated badly for something kind and fights back fast. Write it down
in the story bible before any rendering.

## 2. Scaffold

```bash
python engine/new_series.py "The Wedding Dress" WD [--style realistic|3d]
```

`realistic` = live-action look (prompts start with the `r34l1sm` trigger word); `3d` = animation.
Fill `series.json`: episode names first; thumbnails come after the clips exist.

## 3. Reference pictures

Describe every character, location and essential prop in `<SERIES>\_work\refs_spec.json`
(the layout rules are DRAMA_SYSTEM section 3; the example sheet is
`rules/character_sheet_example.webp` - copy its layout exactly):

```json
[{"name": "01_Nora", "dir": "characters", "w": 1088, "h": 1440, "mp": 8,
  "prompt": "A photorealistic character reference sheet of ..."}]
```

```bash
python engine/gen_ph3.py SERIES            # 8 MP pictures -> <dir>\<name>.png
python engine/paint_faces.py IN.png OUT.png --adaptive 7   # character sheets: black out top-row faces
```

Check every sheet by eye: same face in every panel, correct limb count, no text, identical
outfit. Locations: empty (no people), floor visible in the foreground, no table through the
middle. A prop picture only for objects central to the story.

## 4. Clip prompts

Write `<SERIES>\video prompts\Episode N.md`: one `## E01_C01` block per clip with `dur: 15`,
`refs:` and the six-section prompt in a ```text fence, following
`rules/MINIMAX_H3_PROMPT_GUIDE.md` and DRAMA_SYSTEM section 4. The checklists that matter:

- Energy (4.4 E): starts mid-action, ends on a sting; 24-34 spoken words; nobody frozen;
  strong verbs; one raised voice or hard physical beat per clip.
- Speed-first (4.5 D): Ep 1 shot 1 is the impact; first line within 1.5 s; the story continues
  clip to clip with no time skips, but every clip opens on a different shot/person/angle than the
  previous clip ended on; a new event in every shot.
- Face refiner per clip: a main face small in frame (wide shot, far from camera) -> add
  `face_refine: yes` under that clip's `refs:` line; otherwise leave it off (default).
- Continuity (4.5 B): never upload a frame from a previous clip as a reference (refs are only the
  character sheets, locations and props). Fixed blocking carries the joins: write the room map and
  everyone's places into every prompt and keep them identical clip to clip — a person on the right
  of the sofa in clip 1 is still on the right in clip 2.
- No-glitch (4.3): at most 2 people in a shot, one camera move per shot, contact spelled out,
  look anchors restated after every cut.

Then the machine check - it must pass before anything renders:

```bash
python engine/check_prompts.py SERIES     # prints ALL GOOD or the exact problems
```

## 5. Night run

ComfyUI running? Then:

```bash
python engine/night_run.py SERIES 1 2 3 4 5 6
```

The driver renders every missing clip, QA's each take against the expected dialogue (Whisper
transcript vs the `<d>` lines; re-rolls up to 3 takes), upscales the accepted take with ReCaVSR,
assembles the episode and makes the thumbnail. Progress goes to `<SERIES>\_work\render_log.md`.

## 6. Morning

- `videos\Episode N.mp4` - spot-watch.
- `render_log.md` - look for `THUMBNAILS FAILED` or `no usable take`; fix the prompt or the
  `series.json` thumbnails entry and re-run `night_run.py` (finished clips are skipped).
- `thumbnail\` and `Facebook Captions.md` - done? Post.

## Tips from real runs

- The first take is usually fine. Re-render only for really bad takes (DRAMA_SYSTEM 7) - and fix
  the prompt, not just the seed.
- Tangled hands: say who holds what in which hand, and where it goes afterwards.
- If a location keeps redesigning itself between shots, keep wides and mediums facing the same
  wall and restate the look anchors.
- 12 GB VRAM? Set `"mp_by_refs": true` in series.json (it caps the draft size when a clip has
  many reference pictures).

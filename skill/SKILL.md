---
name: drama-factory
description: Run the VYREK AI drama-series pipeline end to end - make 6-episode vertical (9:16) AI drama series: story bible, character/location reference sheets, H3 clip prompts, unattended overnight renders with Whisper QA and re-rolls, ReCaVSR upscale, episode assembly, thumbnails, captions. Use when asked to create or run a drama series with this repo, or to install/set up this pipeline on a PC.
---

# Drama Factory

You are running the VYREK AI drama pipeline: a local ComfyUI render farm plus a Python engine
that turns a story idea into 6-episode vertical drama series (6 eps x 5 clips x 15 s,
1080 x 1920, burned-in subtitles) - unattended overnight if the user wants.

## Read first

- `rules/DRAMA_SYSTEM.md` - the rulebook. Every render obeys it; when in doubt, it wins.
- `rules/story-rules.md` - the 16 story rules.
- `rules/MINIMAX_H3_PROMPT_GUIDE.md` - the exact clip-prompt format.

## 0. Install (fresh PC)

Follow `docs/setup.md` step by step. It is written to be executed by an agent: check the GPU,
install ComfyUI + custom nodes, download every model (links and target folders are listed there),
install the Python deps, write `config.json`, and run the smoke test. Do not skip a step's
verification check.

## 1. Create the series

```bash
python engine/new_series.py "The Wedding Dress" WD [--style realistic|3d]
```

Creates `<TITLE>\` with `series.json`, `Full Series.md` and `Night Log.md` skeletons and the
standard folders. Then:
- Write `Full Series.md` (the story bible) following `rules/story-rules.md` - all 16 rules.
  Episode 1's first second is the event itself (DRAMA_SYSTEM 4.5). At most 3 named characters
  per clip, distinct outfit colours.
- Fill `series.json`: episode names, then thumbnails (clip, second, hook line) once clips exist.
- `style`: `realistic` for live-action (prompts start with the `r34l1sm` trigger word),
  `3d` for animation (the template's `workflow_v4_api_3d.json` graph handles it; the default
  graph is `workflow_v4_api.json` — Singularity v1.3 — set via series.json `"api"`).

## 2. Reference pictures

- Describe every character sheet, location and prop in `<SERIES>\_work\refs_spec.json`
  (formats and layout rules: DRAMA_SYSTEM section 3; the character-sheet example is
  `rules/character_sheet_example.webp` - copy its layout exactly).
- `python engine/gen_ph3.py SERIES [names...] [--force]` - MiniMax H3 Image at 8 MP. An item
  with `refs` is an edit ("<change>. Keep <what stays> exactly as it is.").
- Character sheets: paint the top-row faces black after the sheet passes its check:
  `python engine/paint_faces.py IN.png OUT.png [--adaptive 7]` (use the ComfyUI venv python,
  it has cv2). Unpainted copies go to `characters\_raw\`.
- Visually check every sheet before using it: same face in every panel, arms/legs/fingers
  counted, no text, outfit identical (DRAMA_SYSTEM 3.2).

## 3. Clip prompts

- Write `<SERIES>\video prompts\Episode N.md` in the six-section Ref2VA format from
  `rules/MINIMAX_H3_PROMPT_GUIDE.md`, obeying DRAMA_SYSTEM section 4 (shot plan, word budget
  24-34, no-glitch rules 4.3, energy 4.4, speed-first 4.5). Dialogue in `<d>[English] ...</d>`.
- Face refiner per clip: if any shot leaves a main character's face small in frame (wide shot,
  character far from camera), add `face_refine: yes` under that clip's `refs:` line in the episode
  file; otherwise leave it off (default). Prefer a closer shot first — the refiner is the fallback
  for small faces, not a substitute for framing.
- Continuity between clips (DRAMA_SYSTEM 4.5B): never upload a frame from a previous clip as a
  reference — chained frames compound contrast and drift every round. Every clip opens on a
  different shot/person/angle than the previous clip ended on (plan each clip's end state, then
  write the next Shot 1 as a different shot that answers it). Fixed blocking carries continuity:
  restate the room map and everyone's places — and prop places — in every prompt, identical clip
  to clip (a person on the right of the sofa in clip 1 stays on the right in clip 2).
- Run the mechanical checker; it must print `ALL GOOD` before any render:

```bash
python engine/check_prompts.py SERIES
```

## 4. The night run (unattended - "while you sleep")

With ComfyUI running:

```bash
python engine/night_run.py SERIES 1 2 3 4 5 6 [--max-takes 3]
```

For every clip without an upscaled file: render step 1 -> transcribe with faster-whisper ->
QA against the expected lines (accept when every line is heard and at most 2 extra words,
else re-roll, max N takes) -> ReCaVSR upscale -> assemble the episode -> make thumbnails.
Everything is logged to `<SERIES>\_work\render_log.md`. This is the mode the whole repo exists
for: start it before bed, check episodes in the morning.

## 5. Morning checklist

- `<SERIES>\videos\Episode N.mp4` exist - spot-watch them.
- `render_log.md`: any `THUMBNAILS FAILED` or `no usable take` lines -> fix the prompt or the
  `series.json` thumbnails entry, then re-run `night_run.py` (it skips finished clips).
- `_work\qa\` sheets and transcripts for anything re-rolled.
- Thumbnails in `<SERIES>\thumbnail\`, captions in `Facebook Captions.md`.

## Interactive mode (watching it work)

```bash
python engine/clip.py SERIES s1 E01_C01 [--seed N]   # draft + QA frame sheet + Whisper transcript
python engine/recavsr.py SERIES E01_C01              # upscale the chosen preview -> clips\
python engine/assemble.py SERIES 1                   # videos\Episode 1.mp4
python engine/thumbs.py SERIES 1                     # thumbnail\
```

`clip.py SERIES api E01_C01` writes the API graph for debugging. `clip_v1_finalworkflow.py` is
the legacy graph (old episodes only).

## Hard rules (never break)

- Never re-render a clip unless it is really bad (DRAMA_SYSTEM 7). The first take is used.
- Never open Comfy Desktop while a render runs - it kills the headless server.
- Never edit `_work\state.json` while a `clip.py` job runs.
- Face refiner off by default — on only for clips marked `face_refine: yes` (a main face is
  small/far from camera in some shot). No music bed. 9:16 always.
- Never use a frame from a previous clip as a reference; each clip opens on a different
  shot/person/angle than the previous clip ended on (DRAMA_SYSTEM 4.5B).
- At most 2 people in a shot, at most 3 named characters per clip (DRAMA_SYSTEM 4.3).

## Command reference

| What | Command |
|---|---|
| New series | `python engine/new_series.py "Title" CODE [--style realistic\|3d]` |
| Reference pictures | `python engine/gen_ph3.py SERIES [names...]` |
| Paint sheet faces | `python engine/paint_faces.py IN.png OUT.png [--adaptive 7]` |
| Check prompts | `python engine/check_prompts.py SERIES` (must be ALL GOOD) |
| Night run | `python engine/night_run.py SERIES 1 2 ... [--max-takes N]` |
| One clip draft | `python engine/clip.py SERIES s1 E0N_C0M [--seed N]` |
| Upscale a clip | `python engine/recavsr.py SERIES E0N_C0M` |
| Assemble episode | `python engine/assemble.py SERIES N` |
| Thumbnails | `python engine/thumbs.py SERIES [N...]` |
| Convert a UI workflow | `python engine/ui_to_api.py IN.json OUT.json` (ComfyUI must be running) |

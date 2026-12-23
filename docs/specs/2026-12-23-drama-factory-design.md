# Drama Factory — public pipeline pack (design)

Date: 2026-12-23 · Status: draft for builder check · Author: lead (with VYREK AI)

## Intent and why

The author runs a vertical-drama factory (the source workspace): AI agents turn a story idea into
6-episode 9:16 drama series (6 eps × 5 clips × 15 s) — story bible, reference pictures, clip
prompts, ComfyUI renders, Whisper QA, ReCaVSR upscale, assembly, thumbnails, captions — and
`night_run.py` does the whole render/QA/assemble loop unattended overnight.

He is making a YouTube video (channel @vyrekai_1) teaching the audience to do the same. This
pack delivers what the video sells: **one GitHub repo the audience clones, points their AI agent
at (any agent: Claude Code, Codex, local), runs before bed, and wakes up to finished episodes.**
The repo stays **private** until the video publishes.

## Goals

1. A private GitHub repo, pushed and ready today, under the connected account (`Ankityouo`,
   `gh` authenticated with `repo` scope), named `drama-factory`.
2. Harness-agnostic agent skill: any agent can pick it up — root `AGENTS.md` (Codex/open standard),
   `skill/SKILL.md` (Claude Code skill format, canonical instruction set), root `CLAUDE.md` as a
   one-line pointer.
3. Public-clean rulebook: `DRAMA_SYSTEM.md`, `story-rules.md`, `MINIMAX_H3_PROMPT_GUIDE.md` with
   all rules kept, internal changelog noise and private history removed.
4. Generalized engine in `_engine/`-equivalent `engine/`: no hardcoded personal paths
   (the source workspace, the author's ComfyUI install), config-file driven, CLI shapes unchanged
   (`clip.py SERIES s1|s2 CLIP`, `night_run.py SERIES EP ...`, `assemble.py`, `thumbs.py`,
   `gen_ph3.py`, `recavsr.py`, `paint_faces.py`, `ui_to_api.py`, `series.py`, `adopt_take.py`).
5. Recreate the two missing pieces the README promises: `new_series.py` and `_template/`.
6. `docs/setup.md`: ComfyUI install, exact model file list + download locations, VRAM/Python/ffmpeg
   requirements, first-run smoke test. Honest hardware bar.
7. `examples/bride-they-erased/`: one finished series as proof (genuinely complete: 6 episodes,
   6 thumbnails, 30 clips) — text artifacts only (series.json, Full Series.md, refs_spec.json,
   all video-prompt files, captions, redacted Night Log, thumbnail JPGs). No mp4s. Morning
   Express's Night Log line ("user asleep, no questions asked") is quoted in the README as the
   autonomy hook; its Night Log does not ship as an example because the series is incomplete
   (Episode 2 stopped at 2 of 5 clips, 1 of 6 thumbnails).
8. README.md: what it is, the overnight promise, hardware bar, quick start, repo map, video link
   placeholder, license note.

## Non-goals

- No public release (user flips visibility later, after the video).
- No model-file redistribution (licensing); setup doc links to sources only.
- No video production for this project (yt-* skills are a separate, later task).
- No cloud/API edition — the pipeline is local ComfyUI only.
- No changes to the live source install; the repo is a generalized copy. The source folder stays
  untouched (this design doc is copied into the repo's `docs/specs/` in sanitized form).

## Anti-goals (a failure even if it "works")

- A pack that only *describes* the pipeline (rules without engine) — the audience must be able to
  run it end to end.
- A skill that points at nothing (no engine, no workflows) — every path in the skill must resolve
  inside the repo.
- Leaking private history into public rules ("user said on Nov 6…", the early reference-project section).
- Shipping anything over GitHub's 100 MB per-file limit (Episode 1.mp4 is 96.1 MB — excluded).

## Constraints

- Windows-first (audience and author are on Windows; scripts use Windows paths today). Cross-platform
  support is nice-to-have, not required; document Windows-only.
- ComfyUI local API at `http://127.0.0.1:8188` (configurable), ~16 GB VRAM class GPU needed
  (whole-frame upscale note in the source rules), Python 3.13 + faster-whisper, ffmpeg.
- GitHub free account; private repo; `gh` CLI available and authenticated.
- Model files (MiniMax H3, Pika LoRA, Qwen Image, P-H3-Image, ReCaVSR, text encoders, VAEs) are
  downloaded by the audience from their sources; the repo lists exact filenames.

## Approaches considered

1. **MD-file pack** (zip of the three rules) — rejected: recipe without the kitchen; audience still
   builds the engine themselves; fails the "do the same" promise.
2. **Skill only** (SKILL.md/AGENTS.md) — rejected: great brain, but scripts and workflows would have
   to live somewhere else; a skill pointing at nothing fails.
3. **GitHub repo with the skill inside (chosen)** — one repo holds rules + engine + workflows +
   skill + setup + example. The only option that delivers the end-to-end promise; the repo is the
   deliverable the video sells.

Within C, two further calls: **single monorepo** (one clone, one setup doc — split repos would make
setup a scavenger hunt) and **examples without mp4s** (96 MB episode is at the file limit and bloats
every clone; the YouTube video itself is the visual proof).

## Repo layout

```
drama-factory/                      (local: C:\drama-factory)
├── README.md                       the pitch: overnight promise, hardware bar, quick start, map
├── LICENSE                         MIT (code only; models excluded, noted in README)
├── AGENTS.md                       entry point for any agent → points at rules/ + skill/SKILL.md
├── CLAUDE.md                       one-line pointer to AGENTS.md
├── .gitignore                      config.json, __pycache__, logs, _work/, takes, *.mp4 (except examples thumbs)
├── config.example.json             comfy_host, comfy_shared_dir, workspace_root
├── rules/
│   ├── DRAMA_SYSTEM.md             cleaned public rulebook (all rules kept)
│   ├── story-rules.md              cleaned
│   └── MINIMAX_H3_PROMPT_GUIDE.md  cleaned
├── engine/
│   ├── config.py                   NEW: loads config.json (env DRAMA_CONFIG override)
│   ├── comfy.py                    generalized (host + shared dir from config)
│   ├── clip.py  clip_v1_finalworkflow.py  assemble.py  thumbs.py  gen_ph3.py  gen_images.py
│   ├── paint_faces.py  recavsr.py  night_run.py  ui_to_api.py  series.py  adopt_take.py
│   ├── new_series.py               RECREATED (missing; behavior per README)
│   ├── _template/                  RECREATED (series.json, Full Series.md skeleton, folders)
│   └── requirements.txt            faster-whisper (+ audited imports)
├── workflows/
│   ├── workflow_v4_api.json        current production graph (Singularity v1.3)
│   ├── workflow_v4_api_3d.json  workflow_v3pika6_api.json (alternative)
│   ├── workflow_recavsr.json
│   ├── workflow_pika_api.json
│   └── source/                     the user's UI .json files these were converted from
├── skill/
│   └── SKILL.md                    canonical agent instructions (frontmatter name/description)
├── docs/
│   ├── setup.md                    ComfyUI + models + Python/ffmpeg + first-run check
│   ├── first-series.md             walkthrough: idea → overnight run → finished episode
│   └── specs/2026-12-23-drama-factory-design.md   (this doc, copied in)
└── examples/
    └── bride-they-erased/          series.json, Full Series.md, refs_spec.json,
                                    video prompts/, Facebook Captions.md,
                                    night-log.md (redacted), thumbnail/ (JPGs only)
```

## Decisions (the builder's calls, stated as such)

1. **Repo name/owner**: `Ankityouo/drama-factory`, private, created with
   `gh repo create drama-factory --private --source . --push`. Renameable later.
2. **Skill entry points**: three thin files, one source of truth — `skill/SKILL.md` (canonical),
   root `AGENTS.md` and `CLAUDE.md` point at it. SKILL.md tells the agent: read rules/, create the
   series via `new_series.py`, write story/refs/prompts per the rules, then either hand the render
   loop to `night_run.py` (unattended) or drive `clip.py` interactively; morning checklist in it.
3. **Config**: `config.json` (gitignored) seeded from `config.example.json` by `new_series.py` or a
   `setup` note in README; env var `DRAMA_CONFIG` overrides the path. Fields: `comfy_host`
   (default `http://127.0.0.1:8188`), `comfy_shared_dir` (ComfyUI-Shared output/input base),
   `workspace_root` (where series folders live; replaces the source workspace root).
4. **Rules cleanup method**: keep every rule and its substance; strip dated internal-feedback quotes
    and changelog rows; drop the early reference-project section; keep the VYREK AI credit on the
   workflow; keep the American-English content-style rule as a stated style choice (it is the
   system's identity, not private info).
5. **Engine generalization method**: audit each script for hardcoded paths, route them through
   `config.py`; keep every CLI argument shape identical so the skill and README commands work
   unchanged; `night_run.py`'s Whisper-transcript QA and re-roll logic stays as-is.
6. **Examples**: Morning Express text artifacts + redacted Night Log + thumbnails; no media files.
7. **License**: MIT for code; README states models and generated outputs are governed by their own
   licenses and are not included.
8. **Verification before push**: fresh-clone smoke test in a temp dir — config loads, every engine
   script imports/parses args without ComfyUI running, `ui_to_api.py` converts one workflow,
   `new_series.py` scaffolds a throwaway series and cleans it up; then push. No GPU-time render on
   the author's machine without asking.
9. **Example series: The Bride They Erased** (decided 2026-12-23 after the builder check found
   Morning Express incomplete; user opted out of further questions — "do whatever you want").
10. **Engine script comments get the same public-clean scrub as the rulebook**: keep engineering
    substance (node quirks, OOM/tile lessons), strip dated user-quote framing and internal series
    nicknames (MWM/WWD/SWG etc.).
11. **The copy of this design doc inside the repo is sanitized**: internal project names and
    machine paths are removed.
12. **Bundle a generalized `check_prompts.py`** in `engine/` (from The Morning Express
    `_work\check_prompts.py`: refs exist, Picture/Subject numbering, six sections in order,
    spoken-word budget); the skill runs it before every night run.
13. **Builder-check decisions accepted**: bundle `_reference\character_sheet_example.webp` into
    `rules/` and fix DRAMA_SYSTEM 3.2's link; `_template` `series.json` carries every field the
    engine reads (`api` defaults to `workflow_v4_api.json` — Singularity v1.3, plus title_top, subtitles,
    time_captions, end_hold, finale_hold, thumbnails, upscale_multiple/upscale_tiles,
    megapixels, mp_by_refs, upscaler); `workflows/source/` is assemblable from existing files;
    fix `night_run.py`'s silent thumbnail failure (`thumbs.py` KeyError yet "Episode N: DONE");
    `setup.md` notes the first-run Whisper "medium" model download (`clip.py` and `assemble.py`
    fetch it at runtime).

## Left to the builder

- Import/usage audit of every engine script for hardcoded paths and Python deps (fills
  `requirements.txt` exactly).
- Exact model filenames → download-source research for `docs/setup.md` (Hugging Face links for
  MiniMax H3 ref2va, qwen3vl text encoders, Pika LoRA, P-H3-Image, ReCaVSR, VAEs).
- `new_series.py` + `_template/` recreation matching README behavior (code prefix, folders,
  series.json skeleton with title/code/style/episodes).
- SKILL.md/AGENTS.md wording; README copy (hook line, hardware bar, quick start).
- Any small script fixes the generalization audit surfaces (keep them minimal and behavior-preserving).

# Drama Factory

**AI agents make vertical drama series while you sleep.**

Point any AI agent (Claude Code, Codex, a local model - anything that can read files and run
commands) at this repo. It installs the pipeline on your PC, writes the story, generates the
character sheets and clip prompts, renders every clip on your GPU overnight with automatic
Whisper-based QA and re-rolls, upscales, assembles the episodes with subtitles and title cards,
and makes the thumbnails. You wake up to finished episodes.

> From a real night log: *"Started in the morning, user asleep, no questions asked."*
> The driver rendered, QA-checked and assembled Episode 1 unattended - and a second overnight
> run later finished Episodes 2-6, every remaining clip accepted on its first take.
> See [examples/bride-they-erased](examples/bride-they-erased).

**▶ The making-of video:** [youtube.com/@vyrekai_1](https://youtube.com/@vyrekai_1)

## What you get per series

- 6 episodes x 5 clips x 15 s, 1080 x 1920 (9:16), burned-in subtitles, title card, end card
- Character sheets + location references (MiniMax H3 Image at 8 MP)
- The Hollywood look, speed-first hooks and no-glitch prompt rules - all written down in `rules/`
- Thumbnails + platform captions

## Requirements (honest)

- Windows, an NVIDIA GPU with **16 GB+ VRAM** (the system was built around 16-17 GB; every clip
  renders at 1 MP — on smaller cards set `"mp_by_refs": true` in series.json to cap drafts
  that carry many reference pictures)
- ~100 GB free disk for the models
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) + the models listed in [docs/setup.md](docs/setup.md)
- Python 3.10+ and ffmpeg

No cloud, no API costs - everything renders on your machine.

## Quick start

```bash
git clone https://github.com/Ankityouo/drama-factory.git C:\DramaSeries
cd C:\DramaSeries
copy config.example.json config.json   # then set comfy_shared_dir (see docs/setup.md)
```

Everything lives inside **`C:\DramaSeries`** — the engine, rules, skill, workflows, config, and every series you generate. Whenever you want to make a new drama series later, just open a new AI agent session, select `C:\DramaSeries` as the folder, and say *"Read the pipeline and start creating a drama series."*

1. **Install** - give your agent [docs/setup.md](docs/setup.md); it walks the install step by
   step (GPU check, ComfyUI, custom nodes, models, Python deps, smoke test). Or do it yourself.
2. **New series** - `python engine/new_series.py "Your Title" YT`
3. **Story, references, prompts** - your agent writes `Full Series.md`, the reference specs and
   the clip prompts (see [docs/first-series.md](docs/first-series.md)).
4. **Check** - `python engine/check_prompts.py YOUR_TITLE` must print `ALL GOOD`.
5. **Sleep** - `python engine/night_run.py YOUR_TITLE 1 2 3 4 5 6`
6. **Wake up** - `YOUR_TITLE\videos\Episode 1..6.mp4` + thumbnails in `YOUR_TITLE\thumbnail\`.

## Let your AI agent do everything

Paste this to your agent (Claude Code / Codex / anything with a terminal):

> Clone https://github.com/Ankityouo/drama-factory.git into C:\DramaSeries (so the entire pipeline
> lives in one folder), follow docs/setup.md to install everything on this PC (verify every step),
> then read skill/SKILL.md and rules/ and make me a 6-episode drama series: pick a hooky original
> story, build the reference sheets and prompts, run check_prompts.py until ALL GOOD, then run
> night_run.py for all 6 episodes. Don't stop to ask me questions - I'll check the episodes in the
> morning.

## How it works

1. **Story bible** - `rules/story-rules.md`: 16 rules (question first, every beat turns, the
   hit is already happening in the first second, stakes climb every clip).
2. **Reference pictures** - MiniMax H3 Image at 8 MP: character sheets (top-row faces painted
   black so the video model takes the face only from the close-ups), locations, props.
3. **Clip prompts** - six-section Ref2VA format, 4-5 shots per 15 s, 24-34 spoken words,
   no-glitch and energy rules (DRAMA_SYSTEM 4).
4. **Render** - the ComfyUI graph (MiniMax H3 / Singularity v1.3 + Pika H3 Flex) makes a draft
   at 1 MP. Continuity is written into the prompts, never chained from frames: each clip opens
   on a different shot/person/angle than the previous clip ended on, with fixed blocking
   (DRAMA_SYSTEM 4.5B). The workflow's face refiner runs only on clips marked `face_refine: yes`
   — the ones where a face is small/far from camera; everywhere else it stays off.
5. **QA** - faster-whisper transcribes every take; the driver compares it against the expected
   lines and re-rolls (max 3 takes) until every line is heard.
6. **Upscale** - ReCaVSR to 1080p-class.
7. **Assemble** - ffmpeg: hard cuts, Whisper-timed subtitles, title/end cards, loudnorm.
8. **Thumbnails** - the strongest frame + a hook line.

## Repo map

| Folder | What's inside |
|---|---|
| `rules/` | The rulebook: DRAMA_SYSTEM.md, story-rules.md, the H3 prompt guide |
| `engine/` | The Python pipeline (config-driven, no machine-specific paths) |
| `workflows/` | ComfyUI API graphs + `source/` UI files |
| `skill/` | The canonical agent instructions (SKILL.md) |
| `docs/` | setup.md (install, with every model link), first-series.md |
| `examples/` | A finished series, text artifacts only |

## License

MIT (code). The AI model files are **not** included - [docs/setup.md](docs/setup.md) lists every
file, its download link and the folder it goes in. Models and generated videos are governed by
their own licenses.

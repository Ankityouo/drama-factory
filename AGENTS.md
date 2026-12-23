# AGENTS.md - how any AI agent works in this repo

This repo is the **VYREK AI Drama Factory**: it makes 6-episode vertical (9:16) AI drama
series with a local ComfyUI render farm and a Python engine - unattended overnight if desired.

**The canonical instructions are in [skill/SKILL.md](skill/SKILL.md) - read it and follow it.**
The rulebook it points at lives in `rules/` (`DRAMA_SYSTEM.md`, `story-rules.md`,
`MINIMAX_H3_PROMPT_GUIDE.md`). When the rulebook and anything else disagree, the rulebook wins.

Quick orientation:

- `engine/` - the Python pipeline. `engine/config.py` reads `config.json` (copy from
  `config.example.json`); nothing is hardcoded to one machine.
- `workflows/` - ComfyUI API graphs; the UI source files are in `workflows/source/`.
- `docs/setup.md` - installing the whole system on a fresh PC. Written to be executed step by
  step by an agent; every step has a verification check.
- `docs/first-series.md` - making your first series end to end.
- `examples/bride-they-erased/` - one finished series, text artifacts only.

Hard rules: never re-render unless a take is really bad; never open Comfy Desktop during a
render; face refiner off unless a clip is marked `face_refine: yes` (small/far faces); 9:16 always; no music bed; at most 2 people per shot; never use
a previous clip's frame as a reference — each clip opens on a different shot/person/angle than
the previous clip ended on, with fixed blocking between clips (DRAMA_SYSTEM 4.5B).

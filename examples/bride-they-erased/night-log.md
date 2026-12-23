# Night Log — THE BRIDE THEY ERASED (BTE)

Started overnight, unattended — no questions asked. New series (goal: hook people to watch full
episodes). Rules obeyed: ReCaVSR upscaler ONLY (`recavsr.py`), never the MiniMax H3 latent
upscale (never `clip.py s2`). Workflow `workflow_v4_api.json` (Singularity v1.3 as saved), face
refine off, 1 MP drafts with mp_by_refs cap, bright daylight/golden hour only, no night scenes,
no music bed, subtitles ON.

## Engines checked at start

- ComfyUI online at 127.0.0.1:8188, 17 GB VRAM GPU, queue empty.
- Engine scripts all present/working: clip.py (+ recavsr.py), gen_ph3.py, paint_faces.py,
  assemble.py, thumbs.py.

## Decisions

- Title: THE BRIDE THEY ERASED. Code BTE. 6 eps x 5 clips x 15 s, one wedding day to next dawn,
  real time.
- Ep1C01 shot 1 = slap landing in frame 1, first line <1.5 s. Every clip ends on a sting; every
  episode picks up the exact second the last ended.
- Lead wins by wit (bouquet-ribbon page + handwriting match + Noah's phone footage), pays a price
  (signs away claim Ep5, wedding lost). Villain right once (Emma did take the ledger - to protect
  it; she wins the Ep3 detention round via Diane). Planted twist Ep1: viewer sees Diane plant a
  fake page in the bouquet; Noah films it.
- 5 characters only, distinct colours: Emma ivory/auburn, Ryan navy, Diane deep red/blonde, Noah
  tan, Mrs Reid sage.
- Refs: MiniMax H3 Image 8 MP via gen_ph3.py; character sheets with top-row faces painted black
  (one sheet repainted with a manual grid after the auto-grid failed, one with the default skin
  range). Raw sheets in characters/_raw.

## Progress

- [x] Story bible (Full Series.md), series.json, refs_spec.json, all 30 prompts (27-39 spoken
      words/clip)
- [x] Characters 01-05, locations L01-L05, prop P01 generated and visually checked - all pass
- [x] Facebook Captions.md
- [x] Ep1: previews QA pass, ReCaVSR upscale all 5 (~3 min each; OOM retries automatic),
      assembled Episode 1.mp4 (77.7 s, all subs timed), thumbnail saved
- [x] Ep2-6: finished by the night driver (below)

## QA notes

- Ep1 previews take1 ALL PASS (no re-renders): C01 slap lands frame 1, red cheek mark, bouquet
  falls, run through gate; dialogue all heard. C02 ring-off close-up + viewer-visible page plant
  in the bouquet with Noah filming behind - the planted twist reads clearly. C03 greenhouse
  burst, ribbon, Diane entrance, Noah filming. C04 page held high, Ryan entrance, Diane
  finger-jab sting. C05 pointing scream, Noah block, Mrs Reid escort, Ryan wrist-catch, Emma runs
  into the hotel door. Minor: C01 cheek mark slightly painty, C04 paper has faint text lines -
  both acceptable, kept per the no-rerender rule.
- Ep2 DONE: C02 take1 had a tangled-hands shot2 -> prompt fixed (hold the page by the top
  corners), take2 PASS. Assembled Episode 2.mp4 77.7 s + thumbnail.
- Ep3 QA: all take1 PASS. Minor weaknesses kept (C03 shot1 wide with tiny Diane, C05 shot1/3
  distant) per the no-rerender rule. The guest-book renders as a huge tome with signature
  scribbles - reads fine.
- One ComfyUI restart was needed mid-run; the driver resumed and the episode completed.

## Final night — Ep 2-6 completed

The night driver (`night_run.py`) finished Ep 2-6: every remaining clip was accepted on its first
take (Whisper QA), ReCaVSR upscaled it, every episode was assembled and the thumbnails made. All
6 episodes are in `videos\`. Ep 6's first take had already been rendered before the last server
restart; it was upscaled and kept.

See `render_log.md` for the timestamp-by-timestamp log of that unattended run: render -> QA ->
ACCEPT -> upscale -> assemble -> thumbnails, episode after episode, no human in the loop.

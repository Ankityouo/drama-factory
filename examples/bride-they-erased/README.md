# Example: THE BRIDE THEY ERASED

A complete 6-episode drama series made with this pipeline (code BTE, `realistic` style,
`workflow_v4_api.json`). Text artifacts only - the finished videos are on the YouTube channel.

| File | What it shows |
|---|---|
| `series.json` | the series config the engine reads |
| `Full Series.md` | the story bible (all 16 story rules obeyed) |
| `refs_spec.json` | reference-picture specs: 5 characters, 5 locations, 1 prop |
| `video prompts/` | all 30 clip prompts (six-section Ref2VA format) |
| `Facebook Captions.md` | one caption per episode |
| `night-log.md` | the night log (redacted): started unattended; Episode 1 finished the first night; `night_run.py` finished Episodes 2-6 |
| `render_log.md` | the night driver's own log: render -> Whisper QA -> ACCEPT -> ReCaVSR -> assemble -> thumbnails |
| `thumbnail/` | the six episode thumbnails |

What to notice: every clip was QA'd against its expected dialogue automatically; the whole
series runs as one continuous wedding day; and the planted twist is seeded in Episode 1 so the
reveal changes how Episode 1 reads on a rewatch.

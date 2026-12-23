"""Bookkeeping for a take rendered outside clip.py: copy the output into the series' previews,
make the 2 fps QA sheet, Whisper-transcribe it and record it in state.json."""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip as C  # noqa: E402
from series import find_series, load_clips, lines_of  # noqa: E402

SERIES, CLIP, SRC = sys.argv[1], sys.argv[2], sys.argv[3]
root, cfg = find_series(SERIES)
work = os.path.join(root, "_work")
st = C.state_load(root)
cs = st["clips"].setdefault(CLIP, {"takes": []})
n = len(cs["takes"]) + 1
prev = os.path.join(work, "previews", f"{CLIP}_take{n}.mp4")
os.makedirs(os.path.dirname(prev), exist_ok=True)
shutil.copy2(SRC, prev)
m = re.match(r"(.*_\d{5}_)", os.path.basename(SRC))
take = m.group(1) if m else f"{cfg['code']}_{CLIP}_take{n}"
C.qa_sheet(prev, os.path.join(work, "qa", f"{CLIP}_take{n}.jpg"))
tr = C.transcribe(prev)
json.dump(tr, open(os.path.join(work, "qa", f"{CLIP}_take{n}.json"), "w"), indent=1)
cs["takes"].append({"take": take, "seed": None, "preview": prev,
                    "workflow": os.path.basename(cfg.get("api", "workflow_v4_api.json"))})
cs["chosen"] = take
C.state_save(root, st)
clips = load_clips(root, int(CLIP[1:3]))
print("TAKE", take)
print("EXPECTED:", " | ".join(lines_of(clips[CLIP]["prompt"])))
print("HEARD:   ", " | ".join(f"[{s['start']}-{s['end']}] {s['text']}" for s in tr))

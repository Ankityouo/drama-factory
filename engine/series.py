"""Shared helpers: find a series folder, read its config and clip prompts."""
import json
import os
import re

import config

# Series folders live in the configured workspace root (config.json); default: the repo root.
BASE = config.WORKSPACE_ROOT


def find_series(key):
    """Folder name, a unique part of it, or the series code."""
    hits = []
    for d in os.listdir(BASE):
        p = os.path.join(BASE, d, "series.json")
        if not os.path.isfile(p):
            continue
        cfg = json.load(open(p, encoding="utf-8"))
        if key.lower() in (d.lower(), cfg.get("code", "").lower()) or key.lower() in d.lower():
            hits.append((os.path.join(BASE, d), cfg))
    if len(hits) != 1:
        raise SystemExit(f"series '{key}' matched {len(hits)} folders")
    return hits[0]


def load_clips(root, ep=None):
    """{clip: {"dur": 15, "refs": [...], "face_refine": bool, "prompt": "..."}} from video prompts\\Episode N.md.

    A clip block may carry an optional `face_refine: yes` line (under `refs:`): turn the workflow's
    face refiner on for that clip only when a main face is small in frame (far from camera).
    Default: off."""
    clips = {}
    folder = os.path.join(root, "video prompts")
    for fn in sorted(os.listdir(folder)):
        m = re.match(r"Episode (\d+)\.md$", fn)
        if not m or (ep is not None and int(m.group(1)) != int(ep)):
            continue
        text = open(os.path.join(folder, fn), encoding="utf-8").read()
        for block in re.split(r"^## ", text, flags=re.M)[1:]:
            name = block.split("\n", 1)[0].strip()
            if not re.match(r"E\d\d_C\d\d$", name):
                continue
            dur = float(re.search(r"^dur:\s*([\d.]+)", block, re.M).group(1))
            refs = [r.strip() for r in re.search(r"^refs:\s*(.+)$", block, re.M).group(1).split(",") if r.strip()]
            prompt = re.search(r"```text\n(.*?)\n```", block, re.S).group(1).strip()
            mf = re.search(r"^face_refine:\s*(\S+)\s*$", block, re.M)
            face_refine = False
            if mf:
                v = mf.group(1).lower()
                if v not in ("yes", "no", "true", "false"):
                    raise SystemExit(f"{name}: face_refine must be yes or no, got {mf.group(1)!r}")
                face_refine = v in ("yes", "true")
            clips[name] = {"dur": dur, "refs": refs, "face_refine": face_refine, "prompt": prompt}
    return clips


def lines_of(prompt):
    """Spoken lines inside <d>[Lang] ...</d>."""
    return [re.sub(r"^\[[^\]]+\]\s*", "", s).strip() for s in re.findall(r"<d>(.*?)</d>", prompt, re.S)]

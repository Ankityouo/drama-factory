"""Unattended night driver: render the missing clips of one or more episodes, QA each take,
upscale the accepted take with ReCaVSR, then assemble + thumbnail the episode.

usage: python night_run.py SERIES EP [EP ...] [--max-takes N]

For every clip of the episode that has no upscaled clips\\E0N_C0M.mp4 yet:
  clip.py SERIES s1 CLIP  (a fresh take per attempt, max N takes)
  QA: expected spoken lines vs the Whisper transcript saved by clip.py, accept when
      every line is heard and at most 2 extra words, else re-roll.
  recavsr.py SERIES CLIP  (upscale the accepted preview)
Then assemble.py SERIES EP and thumbs.py SERIES EP.
Every step is appended to SERIES\\_work\\render_log.md. ComfyUI connection errors are retried.
"""
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import find_series, lines_of, load_clips  # noqa: E402

PY = sys.executable
ENGINE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    return re.sub(r"[^a-z0-9' ]", "", s.lower().replace("\u2019", "'")).split()


def log(root, text):
    stamp = time.strftime("[%Y-%m-%d %H:%M:%S] ")
    line = "\n".join(stamp + t for t in text.rstrip().split("\n"))
    print(line, flush=True)
    with open(os.path.join(root, "_work", "render_log.md"), "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def run_engine(root, script_args, retries=0):
    """Run an _engine script; returns (exit code, output)."""
    t0 = time.time()
    out = ""
    for attempt in range(retries + 1):
        p = subprocess.run([PY] + script_args, cwd=ENGINE, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        out = (p.stdout or "") + (p.stderr or "")
        if p.returncode == 0:
            break
        if attempt < retries:
            time.sleep(60)
    log(root, f"$ {' '.join(script_args[0:1] + script_args[2:])}  -> exit {p.returncode} in {(time.time()-t0)/60:.1f} min")
    if p.returncode != 0:
        tail = "\n".join(out.strip().splitlines()[-6:])
        log(root, "   " + tail.replace("\n", "\n   "))
    return p.returncode, out


def qa(clip_name, work, n):
    """score one take from its transcript: (lines found, missing, extra words)."""
    tr = json.load(open(os.path.join(work, "qa", f"{clip_name}_take{n}.json"), encoding="utf-8"))
    words = [[w[0], w[1], w[2]] for seg in tr for w in seg.get("words", [])]
    toks = [norm(w[2])[0] if norm(w[2]) else "" for w in words]
    expected = lines_of(CURRENT_PROMPTS[clip_name]["prompt"])
    import difflib
    found, missing, pos, used = 0, [], 0, 0
    for line in expected:
        target = " ".join(norm(line))
        nwords = max(1, len(norm(line)))
        best = (0.0, None, None)
        for i in range(pos, len(words)):
            for L in range(max(1, nwords - 2), nwords + 3):
                j = i + L
                if j > len(words):
                    break
                r = difflib.SequenceMatcher(None, target, " ".join(toks[i:j])).ratio()
                if r > best[0]:
                    best = (r, i, j)
        if best[0] >= 0.6:
            _, i, j = best
            found += 1
            used += j - i
            pos = j
        else:
            missing.append(line)
    return found, missing, len(words) - used


def episode(root, cfg, ep, max_takes=3):
    work = os.path.join(root, "_work")
    clips = load_clips(root, ep)
    order = sorted(clips)
    names = {k: v for k, v in clips.items()}
    global CURRENT_PROMPTS
    CURRENT_PROMPTS = names
    for name in order:
        dst = os.path.join(root, "clips", name + ".mp4")
        if os.path.exists(dst):
            log(root, f"{name}: already upscaled, skip")
            continue
        st = {}
        stp = os.path.join(work, "state.json")
        if os.path.exists(stp):
            st = json.load(open(stp, encoding="utf-8"))
        cs = st.get("clips", {}).get(name, {})
        start = len(cs.get("takes", []))
        best = None  # (score tuple, take index)
        for attempt in range(max_takes):
            code, out = run_engine(root, ["clip.py", cfg["code"], "s1", name], retries=2)
            if code != 0:
                log(root, f"{name}: s1 render FAILED (attempt {attempt + 1})")
                continue
            n = start + attempt + 1
            found, missing, extra = qa(name, work, n)
            score = (found, -extra)
            log(root, f"{name} take {n}: {found}/{found + len(missing)} lines, missing={missing}, "
                     f"extra words={extra} -> {'ACCEPT' if not missing and extra <= 2 else 'RE-ROLL'}")
            if best is None or score > best[0]:
                best = (score, n)
            if not missing and extra <= 2:
                best = (score, n)
                break
        if best is None:
            log(root, f"{name}: no usable take")
            continue
        n = best[1]
        # make the accepted take the chosen one, then upscale it
        st = json.load(open(stp, encoding="utf-8"))
        cs = st["clips"][name]
        take = cs["takes"][n - 1]["take"]
        cs["chosen"] = take
        json.dump(st, open(stp, "w"), indent=1)
        log(root, f"{name}: upscaling chosen take {take} (score {best[0]})")
        run_engine(root, ["recavsr.py", cfg["code"], name], retries=2)
    have = [c for c in order if os.path.exists(os.path.join(root, "clips", c + ".mp4"))]
    if len(have) < len(order):
        log(root, f"Episode {ep}: {len(have)}/{len(order)} clips ready - assembly skipped")
        return False
    ok, _ = run_engine(root, ["assemble.py", cfg["code"], str(ep)], retries=0)
    if ok == 0:
        tok, _ = run_engine(root, ["thumbs.py", cfg["code"], str(ep)], retries=0)
        if tok == 0:
            log(root, f"Episode {ep}: DONE")
            return True
        log(root, f"Episode {ep}: assembled but THUMBNAILS FAILED - check the series.json thumbnails entry "
                  f"for episode {ep}, then run thumbs.py manually")
        return False
    return False


CURRENT_PROMPTS = {}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    max_takes = int(sys.argv[sys.argv.index("--max-takes") + 1]) if "--max-takes" in sys.argv else 3
    root, cfg = find_series(args[0])
    log(root, f"=== night run: {cfg['title']} ({cfg['code']}), episodes {args[1:]}, max {max_takes} takes per clip ===")
    for a in args[1:]:
        episode(root, cfg, int(a), max_takes)
    log(root, "=== night run finished ===")


if __name__ == "__main__":
    main()

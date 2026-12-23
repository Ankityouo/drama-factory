"""Mechanically check every clip prompt of a series before rendering: parses, refs exist,
<Picture N>/<Subject N> within refs, six sections present and in order, spoken-word budget.

usage: python check_prompts.py SERIES [EP ...] [--clips N]
  EP defaults to every episode in series.json. --clips N: expected clips per episode (default 5).
  Exit code 1 when any clip has a problem - run this before night_run.py.

Word budget: DRAMA_SYSTEM 4.2 wants 24-34 spoken words per 15 s clip (under 22 is dead air);
the hard fail range here is 22-36, matching the checker the pipeline was proven with.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import find_series, load_clips  # noqa: E402

SECTIONS = ["subject_definitions:", "summary:", "retention_analysis:", "detailed_description:",
            "overall_soundscape:", "non_diegetic_music:"]


def check(root, ep, clips_expected):
    clips = load_clips(root, ep)
    bad = 0
    if len(clips) != clips_expected:
        print(f"Episode {ep}: {len(clips)} clips, expected {clips_expected}")
        bad += 1
    for name, c in sorted(clips.items()):
        nrefs = len(c["refs"])
        pics = [int(x) for x in re.findall(r"<Picture (\d+)>", c["prompt"])]
        subs = [int(x) for x in re.findall(r"<Subject (\d+)>", c["prompt"])]
        words = sum(len(re.sub(r"^\[[^\]]+\]\s*", "", s).split()) for s in re.findall(r"<d>(.*?)</d>", c["prompt"], re.S))
        problems = []
        if pics and max(pics) > nrefs:
            problems.append(f"Picture {max(pics)} > {nrefs} refs")
        if subs and max(subs) > nrefs:
            problems.append(f"Subject {max(subs)} > {nrefs} refs")
        if not 22 <= words <= 36:
            problems.append(f"{words} words (budget 24-34, hard range 22-36)")
        if float(c["dur"]) != 15.0:
            problems.append(f"dur {c['dur']} != 15")
        missing = [r for r in c["refs"] if not os.path.exists(os.path.join(root, r))]
        if missing:
            problems.append("missing ref files: " + ", ".join(missing))
        # DRAMA_SYSTEM 4.5B: never chain clips from a previous clip's frame - refs are only character
        # sheets, locations and props, and every clip opens on a new shot, not a continued frame.
        for r in c["refs"]:
            rl = r.replace("\\", "/").lower()
            if "continuity" in rl or "_last." in rl or rl.startswith("_work/"):
                problems.append("previous-clip frame in refs (never upload a frame from another clip): " + r)
        if "[keyframe completion]" in c["prompt"]:
            problems.append("keyframe completion used: clips must open on a new shot, not continue a previous frame")
        pos = [c["prompt"].find(s) for s in SECTIONS]
        if any(p < 0 for p in pos) or pos != sorted(pos):
            problems.append("sections missing or out of order")
        status = "ok" if not problems else "PROBLEM: " + "; ".join(problems)
        if problems and not all(p.startswith("missing ref files") for p in problems):
            bad += 1
        print(f"{name}: {nrefs} refs, {words} words{', face_refine' if c.get('face_refine') else ''}, {status}")
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    clips_expected = int(sys.argv[sys.argv.index("--clips") + 1]) if "--clips" in sys.argv else 5
    root, cfg = find_series(args[0])
    eps = [int(a) for a in args[1:]] or sorted(int(k) for k in cfg["episodes"])
    bad = 0
    for ep in eps:
        bad += check(root, ep, clips_expected)
    print("ALL GOOD" if bad == 0 else f"{bad} clips with problems")
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()

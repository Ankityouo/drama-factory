"""LEGACY: render one clip with the old Finalworkflow_LowRes graph
(workflows/workflow_finalworkflow_api.json). Use clip.py for everything new.

usage:
  python clip.py SERIES s1 E01_C01 [--seed N]   step 1: 0.5 MP 9:16 preview + saved take, QA sheet + transcript
  python clip.py SERIES s2 E01_C01 [TAKE]       step 2: upscale the clip's chosen take -> clips\\E01_C01.mp4
  python clip.py SERIES api E01_C01             write the step-1 API graph to _work\\api_E01_C01.json (debug)

Only these inputs change from the saved file: STEP, aspect 9:16, megapixels 0.5 (series.json can pin older episodes), duration, prompt,
reference images, pass-1 seed and the take name. Everything else is exactly as saved.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy  # noqa: E402
import config  # noqa: E402
from series import find_series, lines_of, load_clips  # noqa: E402

ENGINE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = config.workflow_path("workflow_finalworkflow_api.json")
TAKES_DIR = os.path.join(comfy.OUTPUT_DIR, "h3_takes")
REF_LOADERS = [27, 28, 93, 104, 122, 135]  # reference image 1..6, socket order
SKIP_TYPES = {"MarkdownNote", "Note", "PixaromaRunTimer", "PixaromaMonitor", "PreviewAny"}
NOT_INPUTS = {"upload", "control_after_generate"}
ASPECT = "9:16 (Portrait Widescreen)"
MEGAPIXELS = 0.5  # pass-1 size (544 x 960 at 9:16); was 0.7 before - faster, pass 2 still makes 2 MP
FFMPEG = "ffmpeg"


def megapixels(cfg, clip_name):
    """series.json may pin episodes made earlier: "megapixels_by_episode": {"1": 0.7}. Step 2 must use the
    same size the take was made at, so an episode keeps its size for both steps."""
    ep = str(int(clip_name[1:3]))
    return float(cfg.get("megapixels_by_episode", {}).get(ep, cfg.get("megapixels", MEGAPIXELS)))


def to_api(wf, bypass=(), enable=()):
    nodes = {n["id"]: n for n in wf["nodes"]}
    links = {l[0]: l for l in wf["links"]}
    for nid in bypass:
        nodes[nid] = dict(nodes[nid], mode=4)
    for nid in enable:
        nodes[nid] = dict(nodes[nid], mode=0)

    def resolve(link_id):
        _, src, slot, _, _, typ = links[link_id]
        while nodes[src].get("mode") == 4:
            nxt = next((i["link"] for i in nodes[src].get("inputs", [])
                        if i.get("link") is not None and typ in i["type"].split(",")), None)
            if nxt is None:
                return None
            _, src, slot, _, _, _ = links[nxt]
        if nodes[src]["type"] in SKIP_TYPES or nodes[src].get("mode") == 2:
            return None
        return [str(src), slot]

    api = {}
    for nid, n in nodes.items():
        if n["type"] in SKIP_TYPES or n.get("mode") in (2, 4):
            continue
        inputs = {k: v for k, v in (n.get("widgets_values_named") or {}).items() if k not in NOT_INPUTS}
        for i in n.get("inputs", []):
            if i.get("link") is None:
                continue
            src = resolve(i["link"])
            if src is not None:
                inputs[i["name"]] = src
            elif i.get("widget") is None:
                inputs.pop(i["name"], None)
        api[str(nid)] = {"class_type": n["type"], "inputs": inputs}
    return api


def build(root, cfg, clip_name, clip, seed, take=None):
    wf = json.load(open(WORKFLOW, encoding="utf-8"))
    refs = clip["refs"]
    if len(refs) > len(REF_LOADERS):
        raise SystemExit("too many refs")
    api = to_api(wf, bypass=REF_LOADERS[len(refs):], enable=REF_LOADERS[:len(refs)])
    for loader, ref in zip(REF_LOADERS, refs):
        api[str(loader)]["inputs"]["image"] = comfy.upload_image(
            os.path.join(root, ref), f"{cfg['code']}_{os.path.basename(ref)}", cfg["code"])
    api["25"]["inputs"].update({"aspect_ratio": ASPECT, "megapixels": megapixels(cfg, clip_name), "multiple": 32})
    api["23"]["inputs"]["value"] = float(clip["dur"])
    api["70"]["inputs"]["value"] = clip["prompt"]
    api["30"]["inputs"]["noise_seed"] = seed
    api["123"]["inputs"]["take_prefix"] = f"{cfg['code']}_{clip_name}"
    api["105"]["inputs"]["value"] = take is not None
    api["124"]["inputs"]["take"] = take or "latest"
    return api


def state_load(root):
    p = os.path.join(root, "_work", "state.json")
    return json.load(open(p)) if os.path.exists(p) else {"clips": {}}


def state_save(root, st):
    with open(os.path.join(root, "_work", "state.json"), "w") as fh:
        json.dump(st, fh, indent=1)


def run(api):
    t0 = time.time()
    pid = comfy.queue(api)
    entry = comfy.wait(pid, poll=15, timeout=4 * 3600)
    vids = [f for f in comfy.output_files(entry) if f.lower().endswith((".mp4", ".webm", ".mkv", ".mov"))]
    if not vids:
        raise RuntimeError("no video output: " + json.dumps(entry.get("outputs"))[:1500])
    return vids[0], time.time() - t0


def qa_sheet(video, out):
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", video, "-vf",
                    "fps=2,scale=180:-2,tile=6x5:padding=2", "-frames:v", "1", "-q:v", "3", out], check=True)
    return out


def transcribe(video):
    from faster_whisper import WhisperModel
    model = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(video, language="en", vad_filter=False, word_timestamps=True)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                    "no_speech": round(s.no_speech_prob, 2),
                    "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]})
    return out


def newest_take(prefix, since):
    if not os.path.isdir(TAKES_DIR):
        return None
    c = [f for f in os.listdir(TAKES_DIR) if f.startswith(prefix) and os.path.getmtime(os.path.join(TAKES_DIR, f)) >= since - 5]
    if not c:
        return None
    f = max(c, key=lambda f: os.path.getmtime(os.path.join(TAKES_DIR, f)))
    m = re.match(r"(.*_\d{5}_)", f)
    return m.group(1) if m else os.path.splitext(f)[0]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root, cfg = find_series(args[0])
    mode, clip_name = args[1], args[2]
    clips = load_clips(root, int(clip_name[1:3]))
    clip = clips[clip_name]
    st = state_load(root)
    cs = st["clips"].setdefault(clip_name, {"takes": []})
    work = os.path.join(root, "_work")

    if mode == "api":
        with open(os.path.join(work, f"api_{clip_name}.json"), "w") as fh:
            json.dump(build(root, cfg, clip_name, clip, 1), fh, indent=1)
        return

    if mode == "s1":
        seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else random.randint(1, 2**48)
        t0 = time.time()
        src, el = run(build(root, cfg, clip_name, clip, seed))
        n = len(cs["takes"]) + 1
        prev = os.path.join(work, "previews", f"{clip_name}_take{n}.mp4")
        os.makedirs(os.path.dirname(prev), exist_ok=True)
        shutil.copy2(src, prev)
        m = re.search(r"(.*_\d{5}_)preview", os.path.basename(src))
        take = m.group(1) if m else newest_take(f"{cfg['code']}_{clip_name}", t0)
        sheet = qa_sheet(prev, os.path.join(work, "qa", f"{clip_name}_take{n}.jpg"))
        tr = transcribe(prev)
        with open(os.path.join(work, "qa", f"{clip_name}_take{n}.json"), "w") as fh:
            json.dump(tr, fh, indent=1)
        cs["takes"].append({"take": take, "seed": seed, "preview": prev, "elapsed": round(el), "src": src})
        cs["chosen"] = take
        state_save(root, st)
        print(f"PREVIEW {prev}\nTAKE {take} SEED {seed} ({el/60:.1f} min)\nSHEET {sheet}", flush=True)
        print("EXPECTED:", " | ".join(lines_of(clip["prompt"])) or "(no lines)", flush=True)
        print("HEARD:   ", " | ".join(f"[{s['start']}-{s['end']} ns={s['no_speech']}] {s['text']}" for s in tr) or "(nothing)",
              flush=True)
        return

    if mode == "s2":
        take = args[3] if len(args) > 3 else cs.get("chosen")
        if not take:
            raise SystemExit("no take for " + clip_name)
        api = build(root, cfg, clip_name, clip, 1, take=take)
        sig = None
        # the workflow's own presets when the upscale drifts from the take (face, layout):
        #   --gentle = "0.8000, 0.6316, 0.3158, 0.0000"; --gentler = the "gentle" preset for a 0.5 MP+ pass 1
        if "--gentler" in sys.argv:
            sig = "0.7200, 0.5500, 0.2700, 0.0000"
        elif "--gentle" in sys.argv:
            sig = "0.8000, 0.6316, 0.3158, 0.0000"
        if sig:
            api["119"]["inputs"]["sigmas"] = sig
        src, el = run(api)
        dst = os.path.join(root, "clips", clip_name + ".mp4")
        shutil.copy2(src, dst)
        cs["upscaled"] = {"take": take, "file": dst, "elapsed": round(el), "sigmas": sig or "workflow default"}
        state_save(root, st)
        print(f"UPSCALED {dst} from {take} ({el/60:.1f} min)", flush=True)
        return
    raise SystemExit("mode must be s1, s2 or api")


if __name__ == "__main__":
    main()

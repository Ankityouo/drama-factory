"""Render one clip with the series' configured H3 workflow (default: workflows/workflow_v4_api.json,
the v4 SharpLockedUpscale graph with Singularity v1.3; selectable via series.json "api").

The workflow is used exactly as saved. The API graph in workflows/ is the UI graph (workflows/source/)
converted with ui_to_api.py (identical apart from the inputs set below).

usage:
  python clip.py SERIES s1 E05_C01 [--seed N]   step 1: draft video (series.json megapixels), QA sheet + transcript
  python clip.py SERIES s2 E05_C01 [TAKE]       OLD H3 latent upscale - deprecated, recavsr.py replaces it
  python clip.py SERIES api E05_C01             write the step-1 API graph to _work\api_E05_C01.json (debug)

Only these inputs change per clip: 7. UPSCALE? (STEP), 2. SIZE megapixels (series.json, default 1.0),
3. DURATION, 4. PROMPT, Pictures 1-9, the seed and the take name. 9. FACE REFINE? stays false (rule:
never use the face refiner). Refs are always the character sheets, locations and props from the clip's
prompt file - never a frame from a previous clip (DRAMA_SYSTEM 4.5B).
The old Finalworkflow_LowRes graph is kept as clip_v1_finalworkflow.py.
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
TAKES_DIR = os.path.join(comfy.OUTPUT_DIR, "h3_takes")
PICTURES = ["149", "150", "154", "155", "300", "301", "302", "303", "304"]  # Picture 1..9
REF_NODES = ["136", "295"]  # main reference node + upscale reference node (both get the same pictures)
ASPECT = "9:16 (Portrait Widescreen)"
MEGAPIXELS = 1.0  # every clip renders at 1 MP unless series.json says otherwise
UPSCALE_MULTIPLE = 0.75  # step-2 final size: 0.75 = 1088 x 1920 (1.0 = 1440 x 2560)
FFMPEG = "ffmpeg"

# Node ids per workflow graph. The default entry drives the Pika/v4 graphs (workflow_v4_api.json -
# Singularity v1.3, the current default - workflow_pika_api.json, workflow_v4_api_3d.json and their
# copies); the named one drives the MiniMax H3 Singularity V3 + Pika6 graph (selectable alternative).
GRAPH_V4 = {"size": "115", "duration": "132", "prompt": "138", "seed": "129", "face": "206", "save": "92",
            "ref_nodes": ["136", "295"], "ref_prefix": "ref_images.ref_image_", "pictures": PICTURES,
            "legacy_cleanup": True}
GRAPHS = {
    "workflow_v3pika6_api.json": {
        "size": "25", "duration": "23", "prompt": "70", "seed": "30", "face": "144", "save": "43",
        "ref_nodes": ["26"], "ref_prefix": "ref_images.ref_image_", "pictures": ["27"],
        "step2": "105", "take_load": "124", "realism_lora": "134", "legacy_cleanup": False,
    },
}


def graph_for(api_file):
    return GRAPHS.get(os.path.basename(api_file), GRAPH_V4)


def clip_mp(cfg, clip):
    """Draft size. On a low-RAM machine a 1 MP draft with 5+ reference pictures can thrash the page
    file (step 2 never finished); 0.75 MP runs fine. series.json "mp_by_refs": true turns the cap on."""
    if os.environ.get("CLIP_MP"):
        return float(os.environ["CLIP_MP"])
    mp = float(cfg.get("megapixels", MEGAPIXELS))
    if cfg.get("mp_by_refs"):
        n = len(clip.get("refs", []))
        mp = min(mp, 0.6 if n >= 7 else 0.75 if n >= 5 else mp)
    return mp


def build(root, cfg, clip_name, clip, seed, take=None):
    # series.json "api" picks the graph: workflow_v4_api.json = the v4 SharpLockedUpscale graph with
    # Singularity v1.3 (current default), workflow_v3pika6_api.json = the Singularity V3 + Pika6 graph.
    # Default: workflow_v4_api.json.
    api_file = cfg.get("api", "workflow_v4_api.json")
    api = json.load(open(config.workflow_path(api_file), encoding="utf-8"))
    g = graph_for(api_file)
    refs = clip["refs"]
    pics = g["pictures"]
    if len(refs) > 9:
        raise SystemExit("too many refs")
    for i in range(len(refs)):
        if i < len(pics):
            nid = pics[i]
        else:  # this graph has fewer saved picture loaders than the clip has refs: add one
            nid = str(9001 + i)
        img = comfy.upload_image(os.path.join(root, refs[i]), f"{cfg['code']}_{os.path.basename(refs[i])}", cfg["code"])
        api[nid] = {"class_type": "LoadImage", "inputs": {"image": img}}
        for r in g["ref_nodes"]:
            api[r]["inputs"][g["ref_prefix"] + str(i)] = [nid, 0]
    for i in range(len(refs), len(pics)):
        api.pop(pics[i], None)
        for r in g["ref_nodes"]:
            api[r]["inputs"].pop(g["ref_prefix"] + str(i), None)
    api[g["size"]]["inputs"].update({"aspect_ratio": cfg.get("aspect", ASPECT), "megapixels": clip_mp(cfg, clip),
                                     "multiple": 32})
    api[g["duration"]]["inputs"]["value"] = float(clip["dur"])
    api[g["prompt"]]["inputs"]["value"] = clip["prompt"]
    api[g["seed"]]["inputs"]["noise_seed"] = seed
    # FACE REFINE: off by default; on only when the clip is marked `face_refine: yes` in the episode
    # file (a main face is small in frame - wide shot, far from camera) or the series sets the default.
    api[g["face"]]["inputs"]["value"] = bool(clip.get("face_refine") or cfg.get("face_refine"))
    if g.get("step2"):  # this graph is one file for both steps: false = make the draft video, true = latent-upscale a saved take (the take carries its own prompt + refs)
        api[g["step2"]]["inputs"]["value"] = take is not None
        if take is not None and g.get("take_load") in api:
            api[g["take_load"]]["inputs"]["take"] = take
    if cfg.get("style") == "3d" and g.get("realism_lora") in api:  # 3D look: no realism LoRA
        for k, v in api[g["realism_lora"]]["inputs"].items():
            if k.startswith("lora_") and isinstance(v, dict):
                v["on"] = False
    if g["legacy_cleanup"]:
        # FINAL SIZE (node 242, mode multiple): 1.0 = 1440x2560, 0.75 = 1088x1920 (0.75 is ~20-35% faster, slightly softer)
        mult = float(cfg.get("upscale_multiple", UPSCALE_MULTIPLE))
        api["242"]["inputs"]["multiple"] = mult
        # TILE THE UPSCALE? (node 248): tiles are only needed to fit 1440p in 16 GB. At 1080p the whole frame fits, and
        # no tiles was ~21% faster with the same picture. series.json "upscale_tiles" overrides.
        api["248"]["inputs"]["value"] = bool(cfg.get("upscale_tiles", mult > 0.8))
        # Take save/load (184/185) and the branch switches (183/187/188) belong to the H3 latent-upscale flow.
        # This pipeline keeps the saved draft and upscales it with ReCaVSR instead, and those node packs are not
        # always loaded (a missing node type rejects the whole prompt). Drop them, keep every
        # remaining reference valid, and give the saved draft a fixed name.
        for nid in ("183", "184", "185", "187", "188"):
            api.pop(nid, None)
        for nid in ("240", "241"):
            if nid in api:
                api[nid]["inputs"]["on_true"] = api[nid]["inputs"]["on_false"]
        if "296" in api:
            ins = api["296"]["inputs"]
            ins["value1"] = ins["value2"] = ins["value0"]
        # H3FreeAfterRun (239) is a VIDEO pass-through, but some ComfyUI builds prune the whole graph when a
        # switch feeds it (renders complete in under a second, only the preview runs).
        # Wire SaveVideo straight to the CreateVideo node of the active branch and drop the wrapper: the
        # switch's '*' output also fails SaveVideo's VIDEO input validation.
        api["92"]["inputs"]["video"] = ["176", 0] if take is not None else ["130", 0]
        api.pop("239", None)
        # PixaromaRunTimer (156) is a display-only timer with no connections; drop it when the pack isn't loaded.
        if "156" in api and not api["156"].get("inputs"):
            api.pop("156")
        # Power Lora Loader (rgthree) (157) is a pass-through in this workflow (every LoRA slot off) and this
        # ComfyUI build doesn't register its class. Wire its consumer straight to its model source and drop it -
        # but only while every slot is off, so an enabled LoRA is never silently lost.
        if "157" in api and "151" in api:
            ins = api["157"]["inputs"]
            slots = [v for k, v in ins.items() if k.startswith("lora_") and isinstance(v, dict)]
            if slots and not any(s.get("on") for s in slots):
                api["151"]["inputs"]["model"] = ins.get("model", ["145", 0])
                api.pop("157")
    api[g["save"]]["inputs"]["filename_prefix"] = f"{cfg['code']}_{clip_name}"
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
    os.makedirs(os.path.dirname(out), exist_ok=True)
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
        if not take:  # no H3 take is saved any more (ReCaVSR upscales the preview itself): name it after the take
            take = f"{cfg['code']}_{clip_name}_take{n}"
        sheet = qa_sheet(prev, os.path.join(work, "qa", f"{clip_name}_take{n}.jpg"))
        tr = transcribe(prev)
        with open(os.path.join(work, "qa", f"{clip_name}_take{n}.json"), "w") as fh:
            json.dump(tr, fh, indent=1)
        cs["takes"].append({"take": take, "seed": seed, "preview": prev, "elapsed": round(el), "src": src,
                            "workflow": os.path.basename(cfg.get("api", "workflow_v4_api.json"))})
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
        src, el = run(build(root, cfg, clip_name, clip, 1, take=take))
        if not os.path.exists(src):  # SaveVideo in step 2 may report a subfolder it did not use: find the file by name
            hits = [os.path.join(dp, f) for dp, _dn, fn in os.walk(comfy.OUTPUT_DIR) for f in fn if f == os.path.basename(src)]
            if hits:
                src = max(hits, key=os.path.getmtime)
        dst = os.path.join(root, "clips", clip_name + ".mp4")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        cs["upscaled"] = {"take": take, "file": dst, "elapsed": round(el),
                          "workflow": os.path.basename(cfg.get("api", "workflow_v4_api.json"))}
        state_save(root, st)
        print(f"UPSCALED {dst} from {take} ({el/60:.1f} min)", flush=True)
        return
    raise SystemExit("mode must be s1, s2 or api")


if __name__ == "__main__":
    main()

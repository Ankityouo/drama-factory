"""Upscale a clip's chosen take with the ReCaVSR workflow (replaces the MiniMax H3 latent upscale).

API form of `ReCaVSR AUTO Upscale Any Video (3).json` (source UI file in workflows/source/,
API copy: workflows\\workflow_recavsr.json), every setting as saved:
LoadVideo -> ReCaVSRLoader (transformer_int8_convrot) -> ReCaVSR Upscale Video (Auto Fit: max_scale 4,
max_long_side 3840, color_fix none, seed 42, kernels fast, encoder auto) -> SaveVideo (auto). Audio and frame rate
carry over from the input video. Input = the take's step-1 preview (the video that was checked).

usage: python recavsr.py SERIES E01_C01 [PREVIEW.mp4]   -> SERIES\\clips\\E01_C01.mp4
"""
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy  # noqa: E402
from series import find_series  # noqa: E402


def graph(video_name, prefix):
    return {
        "1": {"class_type": "LoadVideo", "inputs": {"file": video_name}},
        "2": {"class_type": "ReCaVSRLoader", "inputs": {"transformer": "transformer_int8_convrot.safetensors"}},
        "3": {"class_type": "ReCaVSRUpscaleAuto",
              "inputs": {"model": ["2", 0], "video": ["1", 0], "max_scale": 4, "max_long_side": 3840,
                         "color_fix": "none", "seed": 42, "kernels": "fast", "encoder": "auto", "fps": 30}},
        "4": {"class_type": "PreviewAny", "inputs": {"source": ["3", 1]}},
        "5": {"class_type": "SaveVideo", "inputs": {"video": ["3", 0], "filename_prefix": prefix,
                                                    "format": "auto", "codec": "auto"}},
    }


def main():
    root, cfg = find_series(sys.argv[1])
    clip = sys.argv[2]
    work = os.path.join(root, "_work")
    if len(sys.argv) > 3:
        src = sys.argv[3]
    else:
        st = json.load(open(os.path.join(work, "state.json"), encoding="utf-8"))
        cs = st["clips"][clip]
        src = next(t["preview"] for t in cs["takes"] if t["take"] == cs["chosen"])
    name = comfy.upload_image(src, f"{cfg['code']}_{clip}_src.mp4", "")
    t0 = time.time()
    entry = None
    for attempt in range(5):  # a hard CUDA OOM escapes the node's own retry: free VRAM and go again
        try:
            # never /free while another job runs: a /free sent during an H3 render pushes it into
            # shared memory (37 min for one step instead of ~1). Wait for an empty queue first.
            while True:
                q = comfy._req("/queue")
                if not q.get("queue_running") and not q.get("queue_pending"):
                    break
                time.sleep(10)
            comfy.free_memory()  # unload the H3 video model etc. so ReCaVSR gets the whole card
            time.sleep(5)
            pid = comfy.queue(graph(name, f"recavsr/{cfg['code']}_{clip}"))
            entry = comfy.wait(pid, poll=5, timeout=2 * 3600)
            break
        except RuntimeError as e:
            print(f"attempt {attempt + 1} failed: {str(e)[:200]}", flush=True)
            if attempt == 4:
                raise
            time.sleep(20)
    out = [f for f in comfy.output_files(entry) if f.lower().endswith((".mp4", ".webm", ".mov", ".mkv"))]
    if not out:
        raise SystemExit(f"no video saved: {json.dumps(entry.get('outputs', {}))[:500]}")
    info = ""
    for o in entry.get("outputs", {}).values():
        if o.get("text"):
            info = o["text"][0] if isinstance(o["text"], list) else o["text"]
    dst = os.path.join(root, "clips", clip + ".mp4")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(out[-1], dst)
    el = time.time() - t0
    logp = os.path.join(work, "recavsr.json")
    log = json.load(open(logp)) if os.path.exists(logp) else {}
    log[clip] = {"src": src, "out": out[-1], "info": info, "elapsed": round(el)}
    json.dump(log, open(logp, "w"), indent=1)
    print(f"UPSCALED {dst} from {os.path.basename(src)} [{info}] ({el/60:.1f} min)", flush=True)


if __name__ == "__main__":
    main()

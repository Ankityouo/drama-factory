"""Make a series' reference pictures with MiniMax H3 Image (native ComfyUI, official minimax_h3_image model).

Graph: the native ComfyUI MiniMax H3 Image t2i/edit graphs (image_minimax_h3_image_t2i / _edit,
matching the official PH3_Text_to_Image_16GB.json / PH3_Edit_8_Images_16GB.json workflows):
minimax_h3_image_pruned_int8_convrot + qwen3vl_32b nvfp4 text encoder + h3 image VAE,
KSampler 6 steps cfg 1 euler/simple, ConditioningZeroOut negative. Output at ~8 MP (refs_spec "mp").

usage: python gen_ph3.py SERIES [name ...] [--force]
  Reads SERIES\\_work\\refs_spec.json: a list of
    {"name": "01_Nora", "dir": "characters", "w": 1088, "h": 1440, "prompt": "...", "mp": 8,
     "refs": ["characters/01_Nora.png", ...]}      # refs -> edit mode: refs[0] is image_1 (edited), the rest are refs
  Saves the full-size picture to SERIES\\<dir>\\_ph3\\<name>.png and a copy scaled/cropped to w x h to
  SERIES\\<dir>\\<name>.png. Seeds and the upsampled prompt ("brief") go to _work\\refs_seeds.json.
"""
import json
import math
import os
import random
import shutil
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy  # noqa: E402
from series import find_series  # noqa: E402

SIGMAS = "1.0, 0.984753, 0.967905, 0.951688, 0.925372, 0.881923, 0.810083, 0.528718, 0.0"
BLOCK = "<Picture {n}>: <|vision_start|><|image_pad|><|vision_end|>"


def aspect_line(w, h):
    r = w / h
    a = 9 if r < 0.61 else 2 if r < 0.71 else 3 if r < 0.87 else 1 if r < 1.15 else 4 if r < 1.41 else 3 if r < 1.63 else 16 if r < 2.05 else 21
    b = 16 if r < 0.61 else 3 if r < 0.71 else 4 if r < 0.87 else 1 if r < 1.15 else 3 if r < 1.41 else 2 if r < 1.63 else 9
    return f"{a}:{b}"


def size_for(w, h, mp):
    hh = math.sqrt(mp * 1e6 * h / w)
    ww = hh * w / h
    return int(round(ww / 32) * 32), int(round(hh / 32) * 32)


def base(prefix):
    # Native ComfyUI MiniMax H3 Image graph (template image_minimax_h3_image_t2i/edit):
    # minimax_h3_image_pruned_int8_convrot + qwen3vl_32b nvfp4 text encoder + h3 image VAE, KSampler 6 steps cfg 1
    # euler/simple, ConditioningZeroOut negative. Prompt enhancer off (our prompts are already full captions).
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_image_pruned_int8_convrot.safetensors",
                                                     "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
                                                     "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_image_vae_fp16.safetensors"}},
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["5", 0], "negative": ["6", 0],
                                                   "latent_image": ["5", 1], "seed": 0, "steps": 6, "cfg": 1.0,
                                                   "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": f"{prefix}_h3img/ref"}},
    }


def t2i_graph(prompt, w, h, mp, seed, prefix):
    g = base(prefix)
    W, H = size_for(w, h, mp)
    g["5"] = {"class_type": "MiniMaxH3ImageConditioning", "inputs": {"clip": ["2", 0], "vae": ["3", 0],
                                                                     "prompt": prompt, "width": W, "height": H}}
    g["7"]["inputs"]["seed"] = seed
    return g


def edit_graph(prompt, images, mp, seed, prefix):
    """images: uploaded names; images[0] is edited (<Picture 1>), the others are references."""
    g = base(prefix)
    cond = {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt}
    for i, img in enumerate(images, 1):
        lid, sid = str(40 + i), str(60 + i)
        g[lid] = {"class_type": "LoadImage", "inputs": {"image": img}}
        g[sid] = {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": [lid, 0], "upscale_method": "lanczos",
                                                                     "megapixels": float(mp if i == 1 else 4),
                                                                     "resolution_steps": 32}}
        cond[f"images.image_{i}"] = [sid, 0]
    g["33"] = {"class_type": "GetImageSize", "inputs": {"image": ["61", 0]}}
    cond["width"], cond["height"] = ["33", 0], ["33", 1]
    g["5"] = {"class_type": "MiniMaxH3ImageConditioning", "inputs": cond}
    g["7"]["inputs"]["seed"] = seed
    return g


def fit(src, dst, w, h):
    im = Image.open(src).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im.crop((x, y, x + w, y + h)).save(dst)


def brief_of(entry):
    for out in entry.get("outputs", {}).values():
        t = out.get("text")
        if t:
            return t[0] if isinstance(t, list) else t
    return ""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    root, cfg = find_series(args[0])
    only = set(args[1:])
    spec = json.load(open(os.path.join(root, "_work", "refs_spec.json"), encoding="utf-8"))
    seeds_path = os.path.join(root, "_work", "refs_seeds.json")
    seeds = json.load(open(seeds_path)) if os.path.exists(seeds_path) else {}
    for item in spec:
        name = item["name"]
        if only and name not in only:
            continue
        dst = os.path.join(root, item["dir"], name + ".png")
        if os.path.exists(dst) and not force and name not in only:
            print("skip", name, flush=True)
            continue
        seed = random.randint(1, 2**48)
        if item.get("refs"):
            imgs = [comfy.upload_image(os.path.join(root, r), f"{cfg['code']}_{os.path.basename(r)}", cfg["code"])
                    for r in item["refs"]]
            g = edit_graph(item["prompt"], imgs, item.get("mp", 8), seed, cfg["code"])
        else:
            g = t2i_graph(item["prompt"], item["w"], item["h"], item.get("mp", 8), seed, cfg["code"])
        pid = comfy.queue(g)
        entry = comfy.wait(pid, poll=5, timeout=3 * 3600)
        src = [f for f in comfy.output_files(entry) if f.lower().endswith(".png")][0]
        full = os.path.join(root, item["dir"], "_ph3", name + ".png")
        os.makedirs(os.path.dirname(full), exist_ok=True)
        shutil.copy2(src, full)
        fit(full, dst, item["w"], item["h"])
        seeds[name] = {"seed": seed, "brief": brief_of(entry)}
        with open(seeds_path, "w", encoding="utf-8") as fh:
            json.dump(seeds, fh, indent=1, ensure_ascii=False)
        print("saved", dst, "seed", seed, flush=True)


if __name__ == "__main__":
    main()

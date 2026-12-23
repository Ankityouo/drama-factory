"""Make a series' reference pictures with Qwen Image 2.1 (ComfyUI API).

usage: python gen_images.py SERIES [name ...] [--force]
  Reads SERIES\\_work\\refs_spec.json: a list of
    {"name": "01_Elena", "dir": "characters", "w": 1088, "h": 1440, "prompt": "...",
     "refs": ["characters/01_Elena.png"]}          # refs = optional edit inputs (<image1> ...)
  Writes SERIES\\<dir>\\<name>.png and records seeds in _work\\refs_seeds.json.
  Existing pictures are skipped unless --force or named explicitly.
"""
import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy  # noqa: E402
from series import find_series  # noqa: E402


def graph(prompt, w, h, seed, refs=(), prefix="REF"):
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors",
                                                     "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors",
                                                     "type": "qwen_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "5": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "6": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt,
                                                                "negative_prompt": "", "resolution": 1024}},
        "7": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "10": {"class_type": "KSampler", "inputs": {"model": ["5", 0], "positive": ["6", 0], "negative": ["6", 1],
                                                    "latent_image": ["7", 0], "seed": seed, "steps": 25, "cfg": 1.0,
                                                    "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["3", 0]}},
        "12": {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": f"{prefix}_refs/ref"}},
    }
    for i, ref in enumerate(refs, 1):
        g[str(20 + i)] = {"class_type": "LoadImage", "inputs": {"image": ref}}
        g["6"]["inputs"][f"images.image_{i}"] = [str(20 + i), 0]
    return g


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    root, cfg = find_series(args[0])
    only = set(args[1:])
    with open(os.path.join(root, "_work", "refs_spec.json"), encoding="utf-8") as fh:
        spec = json.load(fh)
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
        refs = [comfy.upload_image(os.path.join(root, r), f"{cfg['code']}_{os.path.basename(r)}", cfg["code"])
                for r in item.get("refs", [])]
        seed = random.randint(1, 2**48)
        pid = comfy.queue(graph(item["prompt"], item["w"], item["h"], seed, refs, cfg["code"]))
        entry = comfy.wait(pid, poll=5, timeout=3 * 3600)
        src = [f for f in comfy.output_files(entry) if f.lower().endswith(".png")][0]
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        seeds[name] = seed
        with open(seeds_path, "w") as fh:
            json.dump(seeds, fh, indent=1)
        print("saved", dst, "seed", seed, flush=True)


if __name__ == "__main__":
    main()

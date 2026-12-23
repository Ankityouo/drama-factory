"""Thumbnails: one 1080x1920 JPG per episode from series.json "thumbnails": {"1": ["E01_C04", 9.5, "SHE RETURNED\\NTHE RING..."]}

usage: python thumbs.py SERIES [EP ...]
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import find_series  # noqa: E402

W, H = 1080, 1920


def font(name, size):
    """Windows font with a Pillow default fallback (the layout is tuned for Impact)."""
    try:
        return ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", name), size)
    except OSError:
        return ImageFont.load_default(size)


def main():
    root, cfg = find_series(sys.argv[1])
    eps = sys.argv[2:] or list(cfg.get("thumbnails", {}))
    for ep in eps:
        clip, sec, hook, *rest = cfg["thumbnails"][str(ep)]
        shift = int(rest[0]) if rest else 0  # optional: move the picture down N px so a face clears the text
        frame = os.path.join(root, "_work", f"thumb_{ep}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(sec), "-i", os.path.join(root, "clips", clip + ".mp4"),
                        "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                        frame], check=True)
        img = Image.open(frame).convert("RGB")
        if shift:
            moved = Image.new("RGB", (W, H), (0, 0, 0))
            moved.paste(img, (0, shift))
            img = moved
        # darken the top for the text
        grad = Image.new("L", (1, H))
        for y in range(H):
            grad.putpixel((0, y), int(max(0, 200 * (1 - y / (H * 0.42)))))
        shade = Image.new("RGB", (W, H), (0, 0, 0))
        img = Image.composite(shade, img, grad.resize((W, H)))
        d = ImageDraw.Draw(img)
        font = font("impact.ttf", 118)
        lines = hook.replace("\\N", "\n").split("\n")
        y = 150
        for i, line in enumerate(lines):
            color = (255, 214, 64) if i == len(lines) - 1 and len(lines) > 1 else (255, 255, 255)
            w = d.textlength(line, font=font)
            d.text(((W - w) / 2, y), line, font=font, fill=color, stroke_width=7, stroke_fill=(0, 0, 0))
            y += 138
        small = font("georgiab.ttf", 46)
        tag = f"EPISODE {ep}"
        w = d.textlength(tag, font=small)
        d.text(((W - w) / 2, H - 170), tag, font=small, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        out = os.path.join(root, "thumbnail", f"Episode {ep} - thumbnail.jpg")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, quality=92)
        print("saved", out)


if __name__ == "__main__":
    main()

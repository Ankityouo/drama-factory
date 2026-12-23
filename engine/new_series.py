r"""Create a new series folder from engine/_template.

usage: python new_series.py "The Wedding Dress" WD [--style realistic|3d]
  TITLE is the series title (also the folder name), CODE is 2-6 letters that prefix every
  H3 take so series never mix. Creates <TITLE>\ with series.json, Full Series.md,
  Night Log.md, the standard folders and _work\. Then follow docs/first-series.md.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_template")
FOLDERS = ["characters", "locations", "props", "video prompts", "clips", "videos", "thumbnail", "_work"]


def main():
    if len(sys.argv) < 3:
        raise SystemExit('usage: python new_series.py "Series Title" CODE [--style realistic|3d]')
    title = sys.argv[1].strip()
    code = sys.argv[2].strip().upper()
    if not re.fullmatch(r"[A-Z]{2,6}", code):
        raise SystemExit("code must be 2-6 letters")
    style = "realistic"
    if "--style" in sys.argv:
        style = sys.argv[sys.argv.index("--style") + 1]
    if style not in ("realistic", "3d"):
        raise SystemExit('style must be "realistic" or "3d"')
    root = os.path.join(config.WORKSPACE_ROOT, title)
    if os.path.exists(os.path.join(root, "series.json")):
        raise SystemExit(f"series already exists: {root}")
    os.makedirs(root)
    for d in FOLDERS:
        os.makedirs(os.path.join(root, d), exist_ok=True)
    for fn in ("series.json", "Full Series.md", "Night Log.md"):
        text = open(os.path.join(TEMPLATE, fn), encoding="utf-8").read()
        text = text.replace("__TITLE__", title).replace("__CODE__", code).replace("__STYLE__", style)
        with open(os.path.join(root, fn), "w", encoding="utf-8") as fh:
            fh.write(text)
    print(f"created {root}")
    print("next: write Full Series.md (story bible), fill series.json episodes + thumbnails,")
    print("      describe reference pictures in _work\\refs_spec.json, then follow docs/first-series.md")


if __name__ == "__main__":
    main()

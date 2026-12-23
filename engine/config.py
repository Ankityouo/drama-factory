"""Runtime configuration for the drama pipeline.

Nothing in the engine is hardcoded to one machine. The ComfyUI address, the ComfyUI
shared folder (where ComfyUI writes its outputs and reads its inputs) and the folder
that holds your series come from config.json in the repo root - or from the file named
by the DRAMA_CONFIG environment variable.

Setup: copy config.example.json to config.json and fill it in (see docs/setup.md).
"""
import json
import os

ENGINE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(ENGINE)

DEFAULTS = {
    "comfy_host": "http://127.0.0.1:8188",
    "comfy_shared_dir": "",
    "workspace_root": "",
}


def _default_shared_dir():
    """Comfy Desktop keeps a shared folder next to its installs; a plain ComfyUI
    install uses its own folder. Pick the one that exists, else empty (must be set)."""
    p = os.path.expandvars(r"%LOCALAPPDATA%\Comfy-Desktop\ComfyUI-Shared")
    return p if os.path.isdir(p) else ""


def load():
    cfg = dict(DEFAULTS)
    cfg["comfy_shared_dir"] = _default_shared_dir()
    path = os.environ.get("DRAMA_CONFIG") or os.path.join(REPO_ROOT, "config.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as fh:  # utf-8-sig: also tolerates a BOM (PowerShell Out-File writes one)
            cfg.update(json.load(fh))
    if not cfg.get("workspace_root"):
        cfg["workspace_root"] = REPO_ROOT
    cfg["comfy_host"] = str(cfg["comfy_host"]).rstrip("/")
    return cfg


def shared_dir():
    """The ComfyUI shared folder, validated. Raises a helpful error when unset."""
    d = CONFIG["comfy_shared_dir"]
    if not d or not os.path.isdir(d):
        raise RuntimeError(
            "comfy_shared_dir is not set (or does not exist). Copy config.example.json to "
            "config.json in the repo root and set it to your ComfyUI-Shared folder (Comfy "
            "Desktop) or your ComfyUI folder (plain install) - see docs/setup.md."
        )
    return d


def workflow_path(name):
    """API workflow JSONs live in workflows/ (current) or engine/ (older layout)."""
    for d in (os.path.join(REPO_ROOT, "workflows"), ENGINE):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"workflow '{name}' not found in workflows/ or engine/ - see docs/setup.md")


CONFIG = load()

COMFY_HOST = CONFIG["comfy_host"]
WORKSPACE_ROOT = CONFIG["workspace_root"]

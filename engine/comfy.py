"""Tiny ComfyUI API client used by the drama pipeline scripts."""
import json
import os
import time
import urllib.parse
import urllib.request
import uuid

import config

HOST = config.COMFY_HOST
SHARED = config.shared_dir()
OUTPUT_DIR = os.path.join(SHARED, "output")
INPUT_DIR = os.path.join(SHARED, "input")
CLIENT_ID = str(uuid.uuid4())


def _req(path, data=None, method=None):
    body = None if data is None else json.dumps(data).encode()
    r = urllib.request.Request(HOST + path, data=body, method=method,
                               headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        raw = resp.read()
    return json.loads(raw) if raw else None


def object_info(node):
    return _req("/object_info/" + node)[node]


def free_memory():
    _req("/free", {"unload_models": True, "free_memory": True})


def queue(prompt):
    try:
        res = _req("/prompt", {"prompt": prompt, "client_id": CLIENT_ID,
                               # some nodes (rgthree Power Puter) read the workflow metadata the UI normally sends
                               "extra_data": {"extra_pnginfo": {"workflow": {"nodes": []}}}})
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read().decode(errors="replace")) from None
    return res["prompt_id"]


def wait(prompt_id, poll=10, timeout=4 * 3600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = _req("/history/" + prompt_id)
        if h and prompt_id in h:
            entry = h[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                msgs = [m for m in status.get("messages", []) if m[0] == "execution_error"]
                raise RuntimeError(json.dumps(msgs)[:3000])
            if status.get("completed") or entry.get("outputs"):
                return entry
        time.sleep(poll)
    raise TimeoutError(prompt_id)


def output_files(entry):
    """Absolute paths of every image/video file a finished prompt saved."""
    files = []
    for out in entry.get("outputs", {}).values():
        for key in ("images", "videos", "gifs", "animated"):
            for f in out.get(key, []) or []:
                if isinstance(f, dict) and f.get("filename") and f.get("type") == "output":
                    files.append(os.path.join(OUTPUT_DIR, f.get("subfolder", ""), f["filename"]))
    return files


def upload_image(path, name=None, subfolder="WOW"):
    name = name or os.path.basename(path)
    boundary = uuid.uuid4().hex
    with open(path, "rb") as fh:
        data = fh.read()
    parts = []
    for field, value in (("subfolder", subfolder), ("overwrite", "true"), ("type", "input")):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
                 f'Content-Type: image/png\r\n\r\n'.encode() + data + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    r = urllib.request.Request(HOST + "/upload/image", data=b"".join(parts),
                               headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        res = json.loads(resp.read())
    return f"{res['subfolder']}/{res['name']}" if res.get("subfolder") else res["name"]

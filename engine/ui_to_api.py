"""Convert a ComfyUI UI workflow JSON (nodes/links) to API format, using the live server's /object_info
for each node's input spec (including dynamic-combo sub-inputs). Bypassed nodes are wired through;
muted and frontend-only nodes are dropped.

usage: python ui_to_api.py IN.json OUT.json
"""
import json
import os
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

HOST = config.COMFY_HOST
_cache = {}


def obj_info(t):
    if t not in _cache:
        with urllib.request.urlopen(f"{HOST}/object_info/{urllib.parse.quote(t)}", timeout=60) as r:
            _cache[t] = json.load(r)[t]
    return _cache[t]


def spec_rows(oi_input):
    """[(name, type, opts)] in the node's own order, required then optional."""
    rows = []
    for section in ("required", "optional"):
        for name, cfg in (oi_input.get(section) or {}).items():
            opts = cfg[1] if len(cfg) > 1 and isinstance(cfg[1], dict) else {}
            rows.append((name, cfg[0], opts))
    return rows


def is_widget(typ, opts):
    if opts.get("forceInput"):
        return False
    if isinstance(typ, list) or typ in ("COMBO", "COMFY_DYNAMICCOMBO_V3"):
        return True
    return typ in ("INT", "FLOAT", "STRING", "BOOLEAN")


def compatible(typ, opts, value):
    if typ == "COMFY_DYNAMICCOMBO_V3":
        return any(o["key"] == value for o in opts.get("options", []))
    if isinstance(typ, list):
        return value in typ
    if typ == "COMBO":
        return value in (opts.get("options") or [])
    if typ == "INT":
        return isinstance(value, int) and not isinstance(value, bool)
    if typ == "FLOAT":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if typ == "BOOLEAN":
        return isinstance(value, bool)
    if typ == "STRING":
        return isinstance(value, str)
    return True


def assign(rows, values, wi, inputs, prefix=""):
    """Consume values for these spec rows. Returns the new index into values."""
    for name, typ, opts in rows:
        full = prefix + name
        if opts.get("hidden"):
            continue
        if not is_widget(typ, opts):
            continue
        if wi >= len(values):
            continue
        v = values[wi]
        if not compatible(typ, opts, v):
            continue  # the saved file had a different widget order/version: leave this one at its default
        inputs[full] = v
        wi += 1
        if typ == "INT" and opts.get("control_after_generate"):
            wi += 1  # randomize/fixed button state stored next to the seed
        if typ == "COMFY_DYNAMICCOMBO_V3":
            opt = next((o for o in opts.get("options", []) if o["key"] == v), None)
            if opt:
                wi = assign(spec_rows(opt.get("inputs", {})), values, wi, inputs, full + ".")
    return wi


def convert(ui):
    links = {l[0]: (l[1], l[2]) for l in ui.get("links", [])}
    nodes = {n["id"]: n for n in ui["nodes"]}
    out = {}

    def resolve(src_id, slot, seen=0):
        n = nodes[src_id]
        if n.get("mode", 0) == 4 and seen < 20:  # bypassed: pass through the input with the matching type
            outs = n.get("outputs") or []
            out_type = outs[slot].get("type") if slot < len(outs) else None
            cands = [inp for inp in n.get("inputs", []) if inp.get("link") is not None]
            pick = next((i for i in cands if i.get("type") == out_type), cands[0] if cands else None)
            if pick:
                src = links[pick["link"]]
                return resolve(src[0], src[1], seen + 1)
            return None
        return [str(src_id), slot]

    for n in ui["nodes"]:
        if n.get("mode", 0) != 0:
            continue
        t = n["type"]
        try:
            oi = obj_info(t)
        except KeyError:  # frontend-only node (a note, a timer)
            continue
        linked = {}
        for inp in n.get("inputs", []):
            if inp.get("link") is not None and inp.get("name"):
                r = resolve(*links[inp["link"]])
                if r:
                    linked[inp["name"]] = r
        wv = n.get("widgets_values")
        if isinstance(wv, dict):
            wv = []
        wv = list(wv or [])
        inputs = {}
        if t == "Power Lora Loader (rgthree)":  # the lora widgets are a list of slot dicts -> lora_1..lora_N
            k = 0
            for item in wv:
                if isinstance(item, dict) and item.get("lora"):
                    k += 1
                    inputs[f"lora_{k}"] = item
            wv = []
        if t == "Power Puter (rgthree)" and wv:  # dynamic widgets: [outputs config, python code]
            if isinstance(wv[0], dict):
                inputs["outputs"] = wv[0]
            if isinstance(wv[-1], str):
                inputs["code"] = wv[-1]
            wv = []
        assign(spec_rows(oi.get("input", {})), wv, 0, inputs)
        for name, val in linked.items():  # linked inputs win, including dynamic ones not in the spec
            inputs[name] = val
        out[str(n["id"])] = {"class_type": t, "inputs": inputs, "_meta": {"title": n.get("title") or t}}
    return out


def main():
    ui = json.load(open(sys.argv[1], encoding="utf-8"))
    api = convert(ui)
    json.dump(api, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
    print(f"{len(api)} nodes -> {sys.argv[2]}")


if __name__ == "__main__":
    main()

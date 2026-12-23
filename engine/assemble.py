"""Assemble one episode: clips -> 1080x1920 episode with title, time captions, burned-in subtitles and end card.

usage: python assemble.py SERIES EP
  Subtitles: each clip's spoken lines (from its prompt) are timed with faster-whisper word timestamps.
  Fix files in SERIES\\_work (optional):
    subs_overrides.json  {"E01_C03": ["line", ...]}            replaces the lines to look for
    subs_manual.json     {"E01_C03": [{"start": 1.2, "end": 2.4, "text": "..."}]}   hand-timed (clip time)
No music bed (house style). Output: SERIES\\videos\\Episode N.mp4
"""
import difflib
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import find_series, lines_of, load_clips  # noqa: E402

W, H, FPS = 1080, 1920, 24


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]).decode().strip())


def norm(s):
    return re.sub(r"[^a-z0-9' ]", "", s.lower().replace("’", "'")).split()


_model = None


def words_of(video, cache):
    if os.path.exists(cache):
        return json.load(open(cache))
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = _model.transcribe(video, language="en", vad_filter=False, word_timestamps=True)
    words = [[w.start, w.end, w.word.strip()] for s in segs for w in (s.words or [])]
    json.dump(words, open(cache, "w"), indent=0)
    return words


def align(lines, words):
    """Find each expected line in order inside the word list. Returns [(start, end, text)], missing."""
    out, missing, pos = [], [], 0
    toks = [norm(w[2])[0] if norm(w[2]) else "" for w in words]
    for line in lines:
        target = " ".join(norm(line))
        n = max(1, len(norm(line)))
        best = (0.0, None, None)
        for i in range(pos, len(words)):
            for L in range(max(1, n - 2), n + 3):
                j = i + L
                if j > len(words):
                    break
                r = difflib.SequenceMatcher(None, target, " ".join(toks[i:j])).ratio()
                if r > best[0]:
                    best = (r, i, j)
        if best[0] >= 0.6:
            _, i, j = best
            out.append((words[i][0], words[j - 1][1], line))
            pos = j
        else:
            missing.append(line)
    return out, missing


def ts(t):
    t = max(0.0, t)
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def wrap(text, width=26):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    if len(lines) == 2:  # balance two lines so no word is left alone
        best = None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            if max(len(a), len(b)) <= width + 4 and (best is None or abs(len(a) - len(b)) < best[0]):
                best = (abs(len(a) - len(b)), [a, b])
        if best:
            lines = best[1]
    return "\\N".join(lines)


ASS_HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Arial,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,2,70,70,430,1
Style: Title,Georgia,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,4,0,1,4,3,5,60,60,0,1
Style: Ep,Georgia,54,&H0087D7F5,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,6,0,1,3,2,5,60,60,0,1
Style: Time,Georgia,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,8,0,1,3,2,8,60,60,260,1
Style: End,Georgia,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: TBand,Arial,20,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: TKick,Segoe UI Semibold,34,&H004D4DFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,12,0,1,0,1,5,0,0,0,1
Style: TMain,Segoe UI Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,0,2,5,0,0,0,1
Style: TName,Segoe UI Semibold,34,&H00F0F0F0,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,6,0,1,0,1,5,0,0,0,1
Style: TRule,Arial,20,&H004D4DFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def main():
    root, cfg = find_series(sys.argv[1])
    ep = int(sys.argv[2])
    work = os.path.join(root, "_work")
    sub_dir = os.path.join(work, "subs")
    os.makedirs(sub_dir, exist_ok=True)
    prompts = load_clips(root, ep)
    clips = sorted(glob.glob(os.path.join(root, "clips", f"E{ep:02d}_C*.mp4")))
    if len(clips) != len(prompts):
        raise SystemExit(f"Episode {ep}: {len(clips)} clips on disk, {len(prompts)} in the prompts")
    over = json.load(open(os.path.join(work, "subs_overrides.json"))) if os.path.exists(
        os.path.join(work, "subs_overrides.json")) else {}
    manual = json.load(open(os.path.join(work, "subs_manual.json"))) if os.path.exists(
        os.path.join(work, "subs_manual.json")) else {}
    last_ep = max(int(k) for k in cfg["episodes"])
    hold = cfg.get("finale_hold", 4.0) if ep == last_ep else cfg.get("end_hold", 2.5)

    events, report, t = [], [], 0.0
    title = cfg["title"]
    title_txt = wrap(title, 16)
    te = cfg.get("title_end", 2.8)
    if cfg.get("title_top"):  # speed-first series (DRAMA_SYSTEM 4.5): small title in the top band, off the faces
        # Clean look: soft top shade, small red kicker, Segoe UI Black title, a red rule that draws
        # out, letter-spaced episode name. No heavy outlines, no serif.
        f = "\\fad(250,450)"
        name = cfg["episodes"][str(ep)].upper()
        same = "".join(ch for ch in name if ch.isalnum()) == "".join(ch for ch in title.upper() if ch.isalnum())
        kick = "FINAL EPISODE" if ep == last_ep else f"EPISODE {ep}"
        # long titles shrink to fit the 1080 px width (30 characters at 84 px run off both edges)
        fs_fit = f"\\fs{int(84 * 24 / len(title))}" if len(title) > 24 else ""
        ev = [f"0,TBand,{{\\pos(0,0)\\alpha&H48&\\blur50{f}\\p1}}m -100 -100 l 1180 -100 l 1180 330 l -100 330{{\\p0}}",
              f"2,TKick,{{\\pos({W // 2},92){f}\\blur0.6}}{kick}",
              f"2,TMain,{{\\pos({W // 2},152){f}\\blur0.6\\4a&H90&\\shad3{fs_fit}}}{title}",
              f"2,TRule,{{\\an5\\pos({W // 2},212){f}\\fscx0\\t(0,500,\\fscx100)\\p1}}m 0 0 l 96 0 l 96 4 l 0 4{{\\p0}}"]
        if not same:
            ev.append(f"2,TName,{{\\pos({W // 2},250){f}\\blur0.6}}{name}")
        for e in ev:
            layer, style, text = e.split(",", 2)
            events.append(f"Dialogue: {layer},{ts(0)},{ts(te)},{style},,0,0,0,,{text}")
    else:
        events.append(f"Dialogue: 1,{ts(0)},{ts(te)},Title,,0,0,0,,{{\\pos({W // 2},{int(H * 0.40)})\\fad(300,400)}}{title_txt}")
        events.append(f"Dialogue: 1,{ts(0)},{ts(te)},Ep,,0,0,0,,{{\\pos({W // 2},{int(H * 0.52)})\\fad(300,400)}}"
                      f"EPISODE {ep}: {cfg['episodes'][str(ep)].upper()}")
    for path in clips:
        name = os.path.splitext(os.path.basename(path))[0]
        d = dur(path)
        if name in cfg.get("time_captions", {}):
            events.append(f"Dialogue: 1,{ts(t + 0.2)},{ts(t + 2.7)},Time,,0,0,0,,{{\\fad(300,300)}}"
                          f"{cfg['time_captions'][name]}")
        if cfg.get("subtitles", True) is False:  # subtitles off: only the opening title, no dialogue captions
            t += d
            continue
        lines = over.get(name, lines_of(prompts[name]["prompt"]))
        words = words_of(path, os.path.join(sub_dir, name + ".json"))
        found, missing = align(lines, words)
        for s, e, text in found:  # Whisper sometimes stretches a first word back over silence (or a cut)
            if any(abs(w[0] - s) < 0.01 and w[1] - w[0] > 0.8 for w in words):
                report.append(f"CHECK {name}: '{text}' starts on a stretched word at {s:.2f} s")
        for m in manual.get(name, []):
            found.append((m["start"], m["end"], m["text"]))
            if m["text"] in missing:
                missing.remove(m["text"])
        found.sort()
        for i, (s, e, text) in enumerate(found):
            e2 = min(e + 0.35, d - 0.05, found[i + 1][0] - 0.05 if i + 1 < len(found) else 1e9)
            s2 = max(0.0, s - 0.05)
            if name == os.path.splitext(os.path.basename(clips[0]))[0] and s2 < te:
                s2 = max(s2, 0.0)
            events.append(f"Dialogue: 0,{ts(t + s2)},{ts(t + max(e2, s2 + 0.6))},Sub,,0,0,0,,{wrap(text)}")
        report.append(f"{name}: {len(found)}/{len(lines)} lines timed" + (f"  MISSING: {missing}" if missing else ""))
        t += d
    end_txt = "THE END" if ep == last_ep else "TO BE CONTINUED..."
    events.append(f"Dialogue: 1,{ts(t + 0.15)},{ts(t + hold)},End,,0,0,0,,{{\\fad(400,300)}}{end_txt}")
    ass = os.path.join(work, f"ep{ep:02d}.ass")
    with open(ass, "w", encoding="utf-8") as fh:
        fh.write(ASS_HEAD + "\n".join(events) + "\n")

    out = os.path.join(root, "videos", f"Episode {ep}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in clips:
        cmd += ["-i", p]
    cmd += ["-f", "lavfi", "-t", str(hold), "-i", f"color=c=black:s={W}x{H}:r={FPS}",
            "-f", "lavfi", "-t", str(hold), "-i", "anullsrc=r=48000:cl=stereo"]
    fc, cat = [], ""
    for i in range(len(clips)):
        fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p[v{i}]")
        # 85 Hz high-pass (24 dB/oct): H3 audio often carries a low "rrrr" growl/rumble under ambience
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=85,highpass=f=85[a{i}]")
        cat += f"[v{i}][a{i}]"
    n = len(clips)
    fc.append(f"[{n}:v]format=yuv420p,setsar=1[ve]")
    fc.append(f"[{n + 1}:a]aformat=channel_layouts=stereo[ae]")
    cat += "[ve][ae]"
    fc.append(f"{cat}concat=n={n + 1}:v=1:a=1[vc][ac]")
    fc.append(f"[vc]subtitles=ep{ep:02d}.ass[v]")
    fc.append("[ac]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow",
            "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True, cwd=work)
    print("\n".join(report))
    print(f"DONE {out}  {dur(out):.1f} s")


if __name__ == "__main__":
    main()

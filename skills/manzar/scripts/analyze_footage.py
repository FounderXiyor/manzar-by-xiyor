"""Manzar · understand raw footage completely, then propose an edit.

usage: python analyze_footage.py <clip | folder of clips> <out dir> [--lang en|ur|auto] [--fps 2] [--model small|large-v3]
       [--transcripts <dir>] [--prompt "names, terms"] [--keep-fillers] [--tighten 0.25] [--min-pause 0.55]

Transcript source (ASK the user first — manzar-talking-head/references/transcription.md):
  if <clip>.srt / .vtt / .words.json / .scribe.json sits next to the clip (or in --transcripts <dir>), it is used and
  Whisper is NOT run. Otherwise local faster-whisper runs (--model large-v3 for non-English, accents or special terms).
  Word starts after pauses are snapped to the real speech onset either way.
  Retakes found here are sentence-level only: ALSO run `retakes scan <clip>` (burst by burst) before trusting a cut.

For every clip it writes, and you READ / LOOK AT all of it:
  <out>/<clip>/transcript.json   every word with start/end/probability (faster-whisper, word timestamps)
  <out>/<clip>/shots.jpg         one frame per shot (scene detection) — the visual structure
  <out>/<clip>/frames-NN.jpg     full coverage at --fps, 24 frames per sheet — look at every one
  <out>/<clip>/clip.json         duration, size, fps, burned-in text bands (existing captions/titles to avoid),
                                 audio loudness/peak/noise floor, shots, sentences,
                                 fillers ("um", "uh"…), long pauses, retakes (a line restarted later), speech rate
and across all clips:
  <out>/footage.json             summary of every clip (what is said, where, how it sounds, how it looks)
  <out>/edl.json                 a first EDIT PLAN: segments to keep, in order, with fillers, dead air and retakes removed
                                 and long pauses tightened. Edit it (reorder, drop, trim) before rough_cut.py.
The agent understands footage through the transcript + sheets (several frames per second, read visually). It does not
"watch" like a person: subtle expressions can be missed — look at the frames around every kept line.
"""
import json, pathlib, re, shutil, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audiokit import parse_subs, snap_words, whisper as _whisper

A = sys.argv[1:]
if len(A) < 2: sys.exit(__doc__)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
src, out = pathlib.Path(A[0]), pathlib.Path(A[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
VID = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi", ".mts"}
clips = sorted([p for p in src.iterdir() if p.suffix.lower() in VID]) if src.is_dir() else [src]
if not clips: sys.exit("no video clips found")
FPS, LANG, TIGHT, MINP = float(opt("--fps", "2")), opt("--lang", "en"), float(opt("--tighten", "0.25")), float(opt("--min-pause", "0.55"))
FILLER = re.compile(r"^(um+|uh+|erm+|er|ah+|hmm+|mm+|uhm|eh)$", re.I)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", str(p)], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}"); v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    n, d = (v.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    return float(j.get("format", {}).get("duration", 0)), v.get("width", 0), v.get("height", 0), float(n) / float(d or 1), any(s.get("codec_type") == "audio" for s in j.get("streams", []))


def sheet(src_, times, path, tile):
    tmp = path.parent / "_t"; tmp.mkdir(exist_ok=True)
    for i, t in enumerate(times):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", str(src_), "-frames:v", "1", "-vf",
                        f"scale={tile[0]}:{tile[1]}:force_original_aspect_ratio=decrease,pad={tile[0]}:{tile[1]}:(ow-iw)/2:(oh-ih)/2", str(tmp / f"{i:04d}.png")])
    cols = 6 if tile[0] > tile[1] else 8
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "%04d.png"), "-vf", f"tile={cols}x{-(-len(times) // cols)}:padding=4:color=black",
                    "-frames:v", "1", "-q:v", "3", str(path)])
    shutil.rmtree(tmp, ignore_errors=True)


model = None
summary, edl = [], []
for clip in clips:
    name = clip.stem; d = out / name; d.mkdir(exist_ok=True)
    dur, w, h, fps, has_a = probe(clip); tile = (320, 180) if w >= h else (180, 320)
    # shots + full coverage sheets
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(clip), "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
    cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    bounds = [0.0] + [c for c in cuts if 0.3 < c < dur - 0.3] + [dur]
    shots = [{"start": round(a, 2), "end": round(b, 2)} for a, b in zip(bounds, bounds[1:]) if b - a > .1]
    sheet(clip, [(s["start"] + s["end"]) / 2 for s in shots][:96], d / "shots.jpg", tile)
    ts = list(np.arange(0, dur, 1 / FPS)); n_sheets = 0
    for i in range(0, len(ts), 24): sheet(clip, ts[i:i + 24], d / f"frames-{n_sheets:02d}.jpg", tile); n_sheets += 1
    # burned-in text: rows that stay sharp-edged while the picture underneath changes (existing captions, titles, watermarks)
    static_bands = []
    try:
        gw, gh = (192, 108) if w >= h else (108, 192)
        stack = []
        for t in np.linspace(0.5, max(0.6, dur - 0.5), 16):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(clip), "-frames:v", "1", "-vf", f"scale={gw}:{gh},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
            if len(raw) == gw * gh: stack.append(np.frombuffer(raw, np.uint8).reshape(gh, gw).astype(float))
        if len(stack) >= 8:
            st = np.stack(stack); edges = np.abs(np.diff(st, axis=2)).mean(axis=0)          # horizontal edge energy per pixel
            var = st.std(axis=0)[:, 1:]                                                        # how much each pixel changes (same width as edges)
            static_txt = ((edges > 22) & (var < 18)).mean(axis=1)                              # share of each row that is static + edgy
            rows = np.where(static_txt > 0.06)[0]
            if len(rows):
                grp = [[rows[0], rows[0]]]
                for r_ in rows[1:]:
                    if r_ - grp[-1][1] <= 2: grp[-1][1] = r_
                    else: grp.append([r_, r_])
                static_bands = [[round(float(a) / gh, 3), round(float(b + 1) / gh, 3)] for a, b in grp if b - a >= 1]
    except Exception:
        pass
    # sound
    audio = {"has_audio": has_a}
    words, sents, fillers, pauses, retakes = [], [], [], [], []
    if has_a:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(clip), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        pcm = np.frombuffer(raw, np.float32)
        frames_db = 20 * np.log10(np.sqrt(np.convolve(pcm ** 2, np.ones(800) / 800, mode="valid")[::800]) + 1e-9) if len(pcm) > 800 else np.array([-90])
        audio.update({"loudness_lufs": float(I[-1]) if I else None, "true_peak": float(TP[-1]) if TP else None,
                      "noise_floor_db": round(float(np.percentile(frames_db, 10)), 1), "clipping": bool(TP and float(TP[-1]) > -0.3)})
        tdir = pathlib.Path(opt("--transcripts")) if opt("--transcripts") else clip.parent
        given = next((tdir / (clip.stem + e) for e in (".words.json", ".scribe.json", ".srt", ".vtt") if (tdir / (clip.stem + e)).exists()), None)
        if given:
            words, kind = parse_subs(given); audio["transcript_source"] = f"{given.name} ({kind})"
            print(f"  transcript: using {given.name} ({kind}); Whisper not run")
        else:
            words, info = _whisper(pcm, lang=None if LANG == "auto" else LANG,
                                   model=opt("--model", "small" if LANG == "en" else "large-v3"), prompt=opt("--prompt"))
            audio["language"] = getattr(info, "language", LANG); audio["transcript_source"] = "local faster-whisper"
        words, _moved = snap_words(words, pcm, 16000)
        for wd_ in words: wd_.setdefault("p", 1.0)
    # sentences, fillers, pauses, retakes
    cur = []
    for i, x in enumerate(words):
        cur.append(i)
        gap = words[i + 1]["s"] - x["e"] if i + 1 < len(words) else 9
        if re.search(r"[.?!]$", x["w"]) or gap > 0.9:
            sents.append({"i0": cur[0], "i1": cur[-1], "s": words[cur[0]]["s"], "e": words[cur[-1]]["e"], "text": " ".join(words[j]["w"] for j in cur)}); cur = []
        if FILLER.match(norm(x["w"])): fillers.append({"i": i, "s": x["s"], "e": x["e"], "w": x["w"]})
        if i + 1 < len(words) and gap > MINP: pauses.append({"after": i, "s": x["e"], "e": words[i + 1]["s"], "len": round(gap, 2)})
    for k, sa in enumerate(sents):          # a sentence restarted later (same first 3–4 words within 45 s) = the earlier one is a retake
        ka = [norm(words[j]["w"]) for j in range(sa["i0"], min(sa["i1"] + 1, sa["i0"] + 4)) if norm(words[j]["w"]) and not FILLER.match(norm(words[j]["w"]))]
        for sb in sents[k + 1:]:
            if sb["s"] - sa["s"] > 45: break
            kb = [norm(words[j]["w"]) for j in range(sb["i0"], min(sb["i1"] + 1, sb["i0"] + 4)) if norm(words[j]["w"]) and not FILLER.match(norm(words[j]["w"]))]
            if len(ka) >= 3 and ka[:3] == kb[:3]: retakes.append({"drop": k, "keep": sents.index(sb), "text": sa["text"][:80]}); break
    drop_sent = {r_["drop"] for r_ in retakes}
    # edit plan: keep sentences (minus retakes), cut fillers, tighten long pauses
    keep_words = set()
    for k, s in enumerate(sents):
        if k in drop_sent: continue
        for j in range(s["i0"], s["i1"] + 1):
            if "--keep-fillers" in A or not FILLER.match(norm(words[j]["w"])): keep_words.add(j)
    run = []
    def flush():
        if run:
            a, b = words[run[0]]["s"], words[run[-1]]["e"]
            edl.append({"clip": str(clip.resolve()), "in": round(max(0, a - .08), 3), "out": round(min(dur, b + TIGHT), 3),
                        "text": " ".join(words[j]["w"] for j in run)})
    for j in sorted(keep_words):
        if run and (j != run[-1] + 1 or words[j]["s"] - words[run[-1]]["e"] > MINP): flush(); run = []
        run.append(j)
    flush()
    if not words:   # no speech: keep the whole clip as visual material
        edl.append({"clip": str(clip.resolve()), "in": 0, "out": round(dur, 3), "text": "(no speech)"})
    info_ = {"clip": str(clip), "duration": round(dur, 2), "size": [w, h], "fps": round(fps, 2), "aspect": "9:16" if h > w * 1.4 else "16:9" if w > h * 1.4 else "square-ish",
             "burned_in_text_bands": static_bands, "audio": audio, "shots": shots, "sentences": sents, "fillers": fillers, "long_pauses": pauses, "retakes": retakes,
             "words_per_minute": round(len(words) / (dur / 60), 1) if dur and words else 0, "coverage_sheets": n_sheets, "coverage_fps": FPS}
    (d / "transcript.json").write_text(json.dumps(words, indent=0), encoding="utf-8")
    (d / "clip.json").write_text(json.dumps(info_, indent=1), encoding="utf-8")
    summary.append({k: info_[k] for k in ("clip", "duration", "size", "aspect", "words_per_minute")} | {"shots": len(shots), "fillers": len(fillers),
                    "retakes": len(retakes), "long_pauses": len(pauses), "loudness": audio.get("loudness_lufs"), "first_words": " ".join(x["w"] for x in words[:18])})
    print(f"{name}: {dur:.1f}s {w}x{h} · {len(shots)} shots · {len(words)} words ({info_['words_per_minute']} wpm) · {len(fillers)} fillers · "
          f"{len(retakes)} retakes · {len(pauses)} long pauses · {audio.get('loudness_lufs')} LUFS · {n_sheets} sheets"
          + (f" · burned-in text at {static_bands} (pass to captions --avoid)" if static_bands else ""))
kept = sum(s["out"] - s["in"] for s in edl); total = sum(x["duration"] for x in summary)
(out / "footage.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
(out / "edl.json").write_text(json.dumps({"note": "Reorder, drop or trim segments, then: run.py rough_cut <this file> <out.mp4>", "segments": edl}, indent=1), encoding="utf-8")
print(f"edit plan: {len(edl)} segments, {kept:.1f}s kept of {total:.1f}s ({100 * kept / max(total, .01):.0f}%) -> {out / 'edl.json'}")
print("retakes above are sentence-level only: ALSO run `retakes scan <clip>` (burst by burst) before trusting the cut")
print("now READ every transcript and LOOK at shots.jpg + every frames-NN.jpg before deciding the story")

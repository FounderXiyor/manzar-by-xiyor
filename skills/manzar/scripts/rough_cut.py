"""Manzar · assemble an edit plan (edl.json) into a clean rough cut, with word timings remapped onto the new timeline.

usage: python rough_cut.py <edl.json> <out.mp4> [--size 1920x1080] [--fit crop|pad|blur] [--fps 30] [--words-from <analysis dir>]
writes:
  out.mp4              seek-friendly H.264 (+ AAC), every segment with 12 ms audio fades (no clicks at cuts)
  out.words.json       every kept word at its NEW time (w/s/e) — for captions, place cues, overlays
  out.map.json         segment boundaries on the new timeline: [{n, start, end, clip, in, out, text}] — cuts to cover with b-roll
--fit: crop = fill the frame (centre crop, e.g. 16:9 -> 9:16), pad = letterbox, blur = blurred copy fills the bars (social look)
--words-from: the analyze_footage output dir (default: next to edl.json), to remap transcripts.
"""
import json, pathlib, subprocess, sys

A = sys.argv[1:]
if len(A) < 2: sys.exit(__doc__)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
edlp, out = pathlib.Path(A[0]).resolve(), pathlib.Path(A[1]).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
segs = json.load(open(edlp, encoding="utf-8"))["segments"]
W, H = map(int, opt("--size", "1920x1080").split("x")); FIT, FPS = opt("--fit", "crop"), opt("--fps", "30")
ana = pathlib.Path(opt("--words-from", str(edlp.parent)))
inputs, fc, n = [], [], len(segs)
uniq = list(dict.fromkeys(s["clip"] for s in segs))
for c in uniq: inputs += ["-i", c]


def has_audio(c):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", c], capture_output=True, text=True)
    return bool(r.stdout.strip())


AUD = {c: has_audio(c) for c in uniq}
fit = {"crop": f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
       "pad": f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black"}
for i, s in enumerate(segs):
    k = uniq.index(s["clip"]); a, b = float(s["in"]), float(s["out"]); d = b - a
    if FIT == "blur":
        fc.append(f"[{k}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},split[bg{i}][fg{i}];"
                  f"[bg{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2[bb{i}];"
                  f"[fg{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[ff{i}];[bb{i}][ff{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[v{i}]")
    else:
        fc.append(f"[{k}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{fit[FIT]},setsar=1[v{i}]")
    if AUD[s["clip"]]:
        fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(0, d - 0.012):.3f}:d=0.012[a{i}]")
    else:
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d}[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
                "-preset", "medium", "-g", "6", "-keyint_min", "6", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], check=True)
# remap words and segment map onto the new timeline
words, cmap, t = [], [], 0.0
for i, s in enumerate(segs):
    a, b = float(s["in"]), float(s["out"])
    tr = ana / pathlib.Path(s["clip"]).stem / "transcript.json"
    if tr.exists():
        for x in json.load(open(tr, encoding="utf-8")):
            if x["s"] >= a - 0.01 and x["e"] <= b + 0.01:
                words.append({"w": x["w"], "s": round(t + x["s"] - a, 3), "e": round(t + x["e"] - a, 3)})
    cmap.append({"n": i + 1, "start": round(t, 3), "end": round(t + b - a, 3), "clip": s["clip"], "in": a, "out": b, "text": s.get("text", "")})
    t += b - a
base = out.with_suffix("")
pathlib.Path(str(base) + ".words.json").write_text(json.dumps(words, indent=0), encoding="utf-8")
pathlib.Path(str(base) + ".map.json").write_text(json.dumps(cmap, indent=1), encoding="utf-8")
print(f"rough cut -> {out} ({t:.2f}s, {n} segments, {W}x{H} {FIT}) · {len(words)} words remapped -> {base}.words.json · cut map -> {base}.map.json")

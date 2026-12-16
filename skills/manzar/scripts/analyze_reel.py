"""Manzar · take a reference video apart completely: every shot, every second, the words and the sound.

usage: python analyze_reel.py <video file or URL> <out dir> [--fps 4] [--no-transcript] [--cookies f] [--browser-cookies firefox]
URLs (Instagram, TikTok, YouTube, X, Facebook, LinkedIn, Vimeo, Threads, Reddit…) are fetched by fetch_media.cjs;
exit code 3 = LOGIN_REQUIRED (ask the user to sign in once with `fetch_media --login <platform>`, or to send the file).
Ask the user before downloading someone else's content.

writes <out>/:
  reel.json        duration, size, aspect, fps, cuts (scene changes), shot lengths, cadence stats, loudness contour,
                   dominant colors per shot, transcript with word times, words-per-minute, silence beats
  shots.jpg        one frame from the middle of EVERY shot, in order (the edit at a glance)
  frames-NN.jpg    full coverage: the whole video sampled at --fps, 24 frames per sheet (look at ALL of them)
Rhythm and devices are what you take from a reference; never its footage, music, logos or people.
"""
import json, math, pathlib, re, shutil, subprocess, sys
import numpy as np

args = sys.argv[1:]
if len(args) < 2: sys.exit(__doc__)
src, out = args[0], pathlib.Path(args[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
FPS = float(args[args.index("--fps") + 1]) if "--fps" in args else 4.0
if re.match(r"https?://", src):
    # social links go through fetch_media.cjs: public -> the user's saved session -> cookies -> in-session capture
    fm = pathlib.Path(__file__).resolve().parent / "fetch_media.cjs"
    extra = [a for k in ("--cookies", "--browser-cookies") if k in args for a in (k, args[args.index(k) + 1])]
    r = subprocess.run(["node", str(fm), src, str(out), *extra], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode == 3: sys.exit(3)          # LOGIN_REQUIRED — the message above says what to ask the user
    if r.returncode != 0: sys.exit(f"could not fetch {src}: {r.stderr.strip()[-300:]}")
    src = re.search(r"^OK [^:]+: (.+)$", r.stdout, re.M).group(1).strip()


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", p], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return float(j["format"]["duration"]), s["width"], s["height"], float(n) / float(d)


dur, w, h, fps = probe(src)
# 1 · cuts
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "select='gt(scene,0.28)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
cuts = [round(float(x), 3) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
cuts = [c for i, c in enumerate(cuts) if c > 0.15 and (i == 0 or c - cuts[i - 1] > 0.12)]
bounds = [0.0] + cuts + [dur]
shots = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] > 0.05]
lens = np.array([b - a for a, b in shots])


def frame_rgb(t, size=64):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={size}:{size}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 3) if len(raw) == size * size * 3 else None


def palette(px, k=3):
    if px is None: return []
    q = (px // 32) * 32 + 16; u, c = np.unique(q, axis=0, return_counts=True)
    return ["#%02X%02X%02X" % tuple(int(v) for v in u[i]) for i in np.argsort(-c)[:k]]


shot_info = [{"start": round(a, 3), "end": round(b, 3), "len": round(b - a, 3), "colors": palette(frame_rgb((a + b) / 2))} for a, b in shots]
# 2 · sheets: one frame per shot, and full coverage at FPS
tile = (320, 180) if w >= h else (180, 320)


def sheet(times, path, cols):
    tmp = out / "_t"; tmp.mkdir(exist_ok=True)
    for i, t in enumerate(times):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={tile[0]}:{tile[1]}:force_original_aspect_ratio=decrease,pad={tile[0]}:{tile[1]}:(ow-iw)/2:(oh-ih)/2",
                        str(tmp / f"{i:04d}.png")], check=False)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "%04d.png"), "-vf", f"tile={cols}x{math.ceil(len(times) / cols)}:padding=4:color=black",
                    "-frames:v", "1", "-q:v", "3", str(path)], check=False)
    shutil.rmtree(tmp, ignore_errors=True)


sheet([(a + b) / 2 for a, b in shots][:120], out / "shots.jpg", 8 if w >= h else 12)
allt = list(np.arange(0, dur, 1 / FPS)); pages = 0
for p in range(0, len(allt), 24):
    sheet(allt[p:p + 24], out / f"frames-{pages:02d}.jpg", 6 if w >= h else 8); pages += 1
# 3 · sound: loudness contour + silences
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32); win = 4000
contour = [round(float(20 * np.log10(np.sqrt((a[i:i + win] ** 2).mean()) + 1e-9)), 1) for i in range(0, max(0, len(a) - win), win)]
silences = [round(i * .5, 1) for i, v in enumerate(contour) if v < -45]
# 4 · words
transcript, wpm = [], None
if "--no-transcript" not in args and len(a):
    try:
        from faster_whisper import WhisperModel
        raw16 = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw16, np.float32), word_timestamps=True, vad_filter=True)
        transcript = [{"w": x.word.strip(), "s": round(x.start, 2), "e": round(x.end, 2)} for s in segs for x in s.words]
        speech = sum(x["e"] - x["s"] for x in transcript); wpm = round(len(transcript) / (dur / 60), 1) if dur else None
    except Exception as e:
        transcript = [{"error": f"transcription skipped: {e}"}]
rep = {"source": src, "duration": round(dur, 2), "size": [w, h], "aspect": "9:16" if h > w * 1.4 else "16:9" if w > h * 1.4 else "1:1/4:5",
       "fps": round(fps, 2), "cuts": cuts, "shots": shot_info,
       "cadence": {"shots": len(shots), "avg": round(float(lens.mean()), 2) if len(lens) else None, "median": round(float(np.median(lens)), 2) if len(lens) else None,
                   "fastest": round(float(lens.min()), 2) if len(lens) else None, "longest": round(float(lens.max()), 2) if len(lens) else None,
                   "cuts_per_10s": round(len(cuts) / dur * 10, 1) if dur else None},
       "loudness_db_per_0.5s": contour, "silent_beats_s": silences, "words_per_minute": wpm, "transcript": transcript,
       "sheets": {"shots": "shots.jpg", "coverage": [f"frames-{i:02d}.jpg" for i in range(pages)], "coverage_fps": FPS}}
(out / "reel.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(f"{dur:.1f}s {w}x{h} · {len(shots)} shots (avg {rep['cadence']['avg']}s, {rep['cadence']['cuts_per_10s']} cuts/10s) · {pages} coverage sheets @ {FPS}fps · wpm {wpm}")
print("-> look at shots.jpg and EVERY frames-NN.jpg, then read reel.json")

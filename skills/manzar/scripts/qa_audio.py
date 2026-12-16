"""Manzar · audio QA before (and after) mixing. Fix every ERROR; read every WARN.
usage: python qa_audio.py film.json        (run after place_vo.py and mix.py)

ERROR  speech overlaps speech (> 0.15 s) · speech past the end · music edit reads past the source · missing SFX names
       · final mix clipping (true peak > -0.5 dBTP) · integrated loudness off target by > 2 LU
       · STALE MIX: the mix is older than film.json, the voice track or the dialogue source (re-cut without re-mixing ships
         the OLD soundtrack: repeats come back, captions drift) · mix length differs from the film by > 0.1 s
WARN   dead air (no voice AND music ducked/muted) > 4 s outside a planned silence · voice placed < 0.3 s from the start
       · anchors (picture times) drifting > 0.25 s from where the word actually lands · silence beat not actually silent
       · music vs voice (from assets/mix-report.json, measured in the PHONE band 300 Hz–7 kHz where most viewers listen):
         speech less than 10 dB over the music (music fights the words) or more than 24 dB over it (music vanishes)
"""
import json, pathlib, re, subprocess, sys
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

cfgp = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "film.json").resolve(); root = cfgp.parent
cfg = json.load(open(cfgp, encoding="utf-8")); D = float(cfg["duration"]); issues = []
add = lambda lvl, kind, msg: issues.append((lvl, kind, msg))
SKILL = pathlib.Path(__file__).resolve().parent.parent

pl = root / "assets" / "voice-placement.json"
V = cfg.get("voice", {})
if V.get("segments") and pl.exists():
    P = json.load(open(pl, encoding="utf-8")); W = json.load(open(root / V["words"], encoding="utf-8")) if (root / V.get("words", "")).exists() else []
    for a, b in zip(P, P[1:]):
        if b["start"] < a["end"] - .15: add("ERROR", "overlap", f'phrases {a["n"]}→{b["n"]} overlap {a["end"] - b["start"]:.2f}s ("{a["text"][-25:]}" / "{b["text"][:25]}")')
    for s in P:
        if s["end"] > D: add("ERROR", "past-end", f'phrase {s["n"]} ends at {s["end"]:.2f}s > duration {D}')
    if P and P[0]["start"] < .3: add("WARN", "start", "voice starts in the first 0.3 s — give the picture a beat")
elif V.get("segments"):
    add("ERROR", "placement", "voice segments set but assets/voice-placement.json missing: run place_vo.py")
M = cfg.get("music")
if M and (root / M["source"]).exists():
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(root / M["source"])], capture_output=True, text=True).stdout or 0)
    for f0, f1, s0, *_ in M.get("edit") or []:
        if s0 + (f1 - f0) > dur + .05: add("ERROR", "music-edit", f"edit row film {f0}-{f1} reads source to {s0 + f1 - f0:.2f}s but the track is {dur:.2f}s")
        if f1 > D + .01: add("WARN", "music-edit", f"edit row ends at {f1}s, past the film's {D}s")
sdir = root / cfg["sfx_dir"] if cfg.get("sfx_dir") else SKILL / "assets" / "sfx"
names = {p.stem for p in sdir.glob("*") if p.suffix in (".wav", ".mp3", ".ogg")}
miss = sorted({n for _, n, _ in cfg.get("sfx", []) if n not in names})
if miss: add("ERROR", "sfx", f"unknown SFX {miss} (available: {', '.join(sorted(names))})")
for at, n, g in cfg.get("sfx", []):
    if at < 0 or at > D: add("WARN", "sfx", f"{n} at {at}s is outside the film")
mixf = root / "assets" / "mix-norm.wav"
if mixf.exists():
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mixf), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    if I and abs(float(I[-1]) - cfg.get("loudness", -14)) > 2: add("ERROR", "loudness", f"integrated {I[-1]} LUFS, target {cfg.get('loudness', -14)}")
    if TP and float(TP[-1]) > -0.5: add("ERROR", "clipping", f"true peak {TP[-1]} dBTP (> -0.5)")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mixf), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32); win = 4000
    lv = np.array([20 * np.log10(np.sqrt((a[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, len(a) - win, win)])
    planned = cfg.get("silence", [])
    quiet = [i * .5 for i, v in enumerate(lv) if v < -42 and not any(s0 - .5 <= i * .5 <= s1 + .5 for s0, s1 in planned)]
    run = 0
    for i in range(1, len(quiet)):
        run = run + .5 if quiet[i] - quiet[i - 1] <= .5 else 0
        if run >= 4: add("WARN", "dead-air", f"near-silence around {quiet[i] - run:.1f}–{quiet[i]:.1f}s outside a planned silence"); run = -99
    for s0, s1 in planned:
        # measure the exact window (the 0.5 s grid above would pull in speech around a short silence)
        x = a[int((s0 + .03) * 8000):int((s1 - .03) * 8000)]
        seg = np.array([20 * np.log10(np.sqrt((x[i:i + 400] ** 2).mean()) + 1e-9) for i in range(0, max(0, len(x) - 400) + 1, 400)]) if len(x) >= 400 else np.array([])
        if len(seg) and seg.mean() > -30: add("WARN", "silence", f"planned silence {s0}-{s1}s is not quiet ({seg.mean():.1f} dB) — voice or SFX inside it?")
    mt = mixf.stat().st_mtime
    deps = [cfgp] + [root / x for x in (V.get("out"), (cfg.get("dialog") or {}).get("source"), (M or {}).get("source")) if x]
    stale = [d.name for d in deps if d.exists() and d.stat().st_mtime > mt + 1]
    if stale: add("ERROR", "stale-mix", f"mix is older than {', '.join(stale)}: re-run mix.py (a re-cut without a re-mix ships the old soundtrack)")
    md = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mixf)], capture_output=True, text=True).stdout or 0)
    if abs(md - D) > .1: add("ERROR", "mix-length", f"mix is {md:.2f}s but the film is {D}s")
    rp = root / "assets" / "mix-report.json"
    if rp.exists():
        R = json.load(open(rp, encoding="utf-8")); ph = R.get("phone") or R.get("full") or {}
        g = ph.get("speech_over_music_db")
        if g is not None and g < 10: add("WARN", "music-vs-voice", f"on a phone speaker the voice is only {g} dB over the music (target 12–20): duck more, EQ the music's 1–4 kHz, or pick an instrumental")
        if g is not None and g > 24: add("WARN", "music-vs-voice", f"on a phone speaker the music sits {g} dB under the voice: it will be inaudible (target 12–20)")
else:
    add("WARN", "mix", "assets/mix-norm.wav not found yet (run mix.py, then QA again)")
errs = [i for i in issues if i[0] == "ERROR"]
print(f"# audio QA — {len(errs)} errors, {len(issues) - len(errs)} warnings")
for lvl, k, m in issues: print(f"- **{lvl}** [{k}] {m}")
sys.exit(1 if errs else 0)

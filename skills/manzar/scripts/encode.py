"""Frames + soundtrack -> final MP4 (H.264 high, yuv420p, faststart, AAC 256k).
usage: python encode.py <film dir> <out.mp4> [fps=60] [crf=15]
Expects <film dir>/frames/f%05d.png and <film dir>/assets/mix-norm.wav (silent film if the mix is missing).

Guards (each one is a real shipped mistake):
- every frame index 0..N-1 present and non-empty (a crashed render worker leaves gaps) -> stops and prints the --from/--to to re-render
- frame 0 black while frame 1 is not (footage not decoded yet at capture) -> frame 1 is copied over frame 0, and it says so
- the mix is OLDER than film.json / the cut / the voice, or its length differs from the frames -> stops: re-run mix.py
- the output file is open in a player (locked) -> writes <name>-v2.mp4 instead of failing
Then run `verify <out.mp4> --film film.json --words <captions words.json>` on the result.
"""
import json, pathlib, shutil, subprocess, sys, wave
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

d = pathlib.Path(sys.argv[1]).resolve(); out = pathlib.Path(sys.argv[2]).resolve()
fps = sys.argv[3] if len(sys.argv) > 3 else None; crf = sys.argv[4] if len(sys.argv) > 4 else "15"
cfgp = d / "film.json"; cfg = json.load(open(cfgp, encoding="utf-8")) if cfgp.exists() else {}
fps = fps or str(cfg.get("fps", 60))
fr = d / "frames"; files = sorted(fr.glob("f[0-9][0-9][0-9][0-9][0-9].png"))
if not files: sys.exit(f"no frames in {fr}")
idx = sorted(int(f.stem[1:]) for f in files); N = idx[-1] + 1
missing = sorted(set(range(N)) - set(idx)) + [int(f.stem[1:]) for f in files if f.stat().st_size < 1000]
if missing:
    runs, a = [], missing[0]
    for i, m in enumerate(missing):
        if i + 1 == len(missing) or missing[i + 1] != m + 1: runs.append((a, m + 1)); a = missing[i + 1] if i + 1 < len(missing) else 0
    sys.exit("MISSING/EMPTY FRAMES — re-render: " + "  ".join(f"render export <page> --from {x} --to {y}" for x, y in runs))
def mean_luma(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return sum(r) / max(1, len(r))
if N > 1:
    l0, l1 = mean_luma(fr / "f00000.png"), mean_luma(fr / "f00001.png")
    if l0 < 6 and l1 > 20:
        shutil.copy(fr / "f00001.png", fr / "f00000.png"); print(f"frame 0 was black (luma {l0:.0f}) but frame 1 is not ({l1:.0f}): footage wasn't decoded yet — copied frame 1 over frame 0")
mix = d / "assets" / "mix-norm.wav"
if mix.exists():
    mt = mix.stat().st_mtime
    deps = [cfgp] + [d / x for x in ((cfg.get("voice") or {}).get("out"), (cfg.get("dialog") or {}).get("source"), (cfg.get("music") or {}).get("source")) if x]
    stale = [p.name for p in deps if p.exists() and p.stat().st_mtime > mt + 1]
    if stale: sys.exit(f"STALE MIX: assets/mix-norm.wav is older than {', '.join(stale)} — run mix.py again before encoding")
    with wave.open(str(mix)) as w: md = w.getnframes() / w.getframerate()
    if abs(md - N / float(fps)) > .1: sys.exit(f"mix is {md:.2f}s but the frames are {N / float(fps):.2f}s — re-run mix.py (or the render)")
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", str(fr / "f%05d.png")]
if mix.exists(): cmd += ["-i", str(mix)]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", crf, "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart"]
if mix.exists(): cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
tmp = out.with_name(out.stem + ".encoding.mp4")
subprocess.run(cmd + [str(tmp)], check=True)
try:
    tmp.replace(out)
except PermissionError:
    k = 2
    while out.with_name(f"{out.stem}-v{k}.mp4").exists(): k += 1
    alt = out.with_name(f"{out.stem}-v{k}.mp4"); tmp.replace(alt)
    print(f"{out.name} is open in another program (locked) — wrote {alt.name} instead"); out = alt
print("film ->", out)

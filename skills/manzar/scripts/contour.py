"""Loudness contour of a music track: RMS dB every 0.5 s plus the big jumps (hits, drops, re-entries).
Generated music rarely follows the structure you asked for; read this, then cut it with film.json "music.edit".
usage: python contour.py music.mp3"""
import subprocess, sys
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "1", "-ar", "8000", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32); n = 4000
r = [20 * np.log10(np.sqrt((a[i:i + n] ** 2).mean()) + 1e-9) for i in range(0, len(a) - n, n)]
print(f"duration {len(a) / 8000:.1f}s")
print(" ".join(f"{i * .5:.1f}:{max(v, -99):.0f}" for i, v in enumerate(r)))
d = np.diff(r)
print("jumps (t, +dB):", [(round((i + 1) * .5, 1), round(float(d[i]), 1)) for i in range(len(d)) if d[i] > 5])
print("silent stretches (< -50 dB):", [round(i * .5, 1) for i, v in enumerate(r) if v < -50][:40])

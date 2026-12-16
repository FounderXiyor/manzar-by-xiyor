"""Manzar · synthesized, license-free music bed (fallback when no ElevenLabs/user track is available).
Used by mix.py when film.json has "bed" and no "music"; or standalone: python music_bed.py film.json out.wav

"bed": {"key": "D", "minor": true, "bpm": 96, "gain_db": -6,
        "sections": [[start, end, kind], ...]}   kinds: drone · pulse · drive · swell · silence · hit · tick
Sections map to the edit: drone under the cold open, pulse/drive under mechanisms, silence for the held breath,
swell into a reveal, hit on the logo. Chords cycle i-VI-III-VII in the chosen key.
"""
import json, sys, wave
import numpy as np

NOTES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)


def render_bed(spec, dur, sr=48000):
    rng = np.random.default_rng(7); N = int(dur * sr); bus = np.zeros((N, 2), np.float32)
    root = 36 + NOTES.get(spec.get("key", "D"), 2); minor = spec.get("minor", True); beat = 60 / spec.get("bpm", 96)
    third = 3 if minor else 4
    prog = [[0, third, 7], [8 if minor else 9, 12, 15], [third, 7, 10 if minor else 11], [10 if minor else 7, 14, 17]]

    def add(x, at, g=1.0):
        i = int(at * sr)
        if i >= N: return
        x = x[:N - i] * g; bus[i:i + len(x)] += x if x.ndim == 2 else np.stack([x, x], 1)

    def tone(f, d, harm=4, a=.6, r=.8):
        t = np.arange(int(d * sr)) / sr; s = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.4 for h in range(1, harm + 1))
        e = np.minimum(1, t / a) * np.minimum(1, (d - t) / r); return (s * e).astype(np.float32)

    def kick(at, g=1.0):
        t = np.arange(int(.35 * sr)) / sr; ph = 2 * np.pi * np.cumsum(42 + 68 * np.exp(-t * 28)) / sr; add(np.sin(ph) * np.exp(-t * 9), at, g)

    def hat(at, g=.15):
        n = int(.05 * sr); s = np.diff(rng.standard_normal(n), prepend=0) * np.exp(-np.arange(n) / sr * 70); add(s.astype(np.float32), at, g)

    for s0, s1, kind in spec.get("sections", [[0, dur, "drone"]]):
        d = s1 - s0
        if kind == "silence": continue
        if kind in ("drone", "swell"):
            x = sum(tone(mtof(root + i), d, 3, a=min(2, d / 2), r=min(1.5, d / 3)) for i in (0, 7, 12)) * .25
            if kind == "swell": x *= np.linspace(.2, 1.4, len(x)) ** 2
            add(x, s0, .6)
        if kind in ("pulse", "drive"):
            bar = 4 * beat; nb = int(np.ceil(d / bar))
            for b in range(nb):
                ch = prog[b % 4]; at = s0 + b * bar; bd = min(bar + .4, s1 - at)
                if bd <= 0: break
                add(sum(tone(mtof(root + 12 + c), bd, 3, .3, .4) for c in ch) * .12, at)
                for e in range(8):
                    te = at + e * beat / 2
                    if te < s1: add(tone(mtof(root + ch[0] + (12 if e % 2 else 0)), .3, 2, .005, .25) * .35, te)
                for q in range(4):
                    tq = at + q * beat
                    if tq < s1:
                        if kind == "drive" or q % 2 == 0: kick(tq, .7)
                        if kind == "drive": hat(tq + beat / 2)
        if kind == "tick":
            t = s0
            while t < s1: hat(t, .25); t += beat / 2
        if kind == "hit":
            kick(s0, 1.2); add(sum(tone(mtof(root + 12 + c), max(d, 2.5), 5, .01, 2.0) for c in prog[0]) * .3, s0)
    peak = np.abs(bus).max()
    return bus / peak * .8 if peak > 0 else bus


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 1)
    cfg = json.load(open(sys.argv[1], encoding="utf-8")); b = render_bed(cfg["bed"], float(cfg["duration"]))
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((b * 32767).astype("<i2").tobytes())
    print("bed ->", sys.argv[2])

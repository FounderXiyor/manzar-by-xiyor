"""Manzar · synthesize the sound-effects kit from code (license-clean, deterministic, 48 kHz stereo WAV).
usage: python make_sfx.py [out dir]   (default: <skill>/assets/sfx)
Kit: whoosh whoosh-short whoosh-cinematic impact-bass-1 impact-bass-2 hit-metal click click-soft key-press pop
     glitch-1 glitch-2 glitch-3 riser riser-short ping chime sparkle error typing notification heartbeat tick
     sub-drop swell-reverse data-burst shutter
"""
import pathlib, sys, wave
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

SR = 48000
rng = np.random.default_rng(1130)
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "assets" / "sfx"
out.mkdir(parents=True, exist_ok=True)
T = lambda d: np.arange(int(d * SR)) / SR


def save(name, x, pan=0.0, width=0.0):
    x = np.asarray(x, np.float64); x = x / (np.abs(x).max() + 1e-9) * 0.9
    l = x * (1 - max(0, pan)); r = x * (1 + min(0, pan))
    if width:   # tiny decorrelation for width
        d = int(width * SR); r = np.concatenate([np.zeros(d), r[:-d]]) if d else r
    st = np.stack([l, r], 1)
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes())


def lp(x, a):  # one-pole low-pass, a in (0,1]
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y


def sweep_noise(d, f0, f1, shape=2.0):
    t = T(d); n = rng.standard_normal(len(t)); p = t / d
    cut = f0 + (f1 - f0) * p ** shape
    a = np.clip(2 * np.pi * cut / SR, 0.001, 1)
    y = np.zeros_like(n); acc = 0.0
    for i in range(len(n)): acc += a[i] * (n[i] - acc); y[i] = acc
    return y


def envelope(t, a, d):
    e = np.minimum(1, t / max(a, 1e-4)); return e * np.exp(-np.maximum(0, t - a) / d)


def bell(f, d, partials=((1, 1), (2.76, .4), (5.4, .2), (8.9, .1))):
    t = T(d); return sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k)) for k, g in partials)


# whooshes: band-swept noise with a swell/decay envelope
for name, d, f0, f1 in [("whoosh", .9, 300, 5000), ("whoosh-short", .45, 600, 7000), ("whoosh-cinematic", 1.8, 120, 3500)]:
    t = T(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    x = sweep_noise(d, f0, f1) * e
    if name == "whoosh-cinematic": x += .5 * np.sin(2 * np.pi * (40 + 30 * t / d) * t) * e
    save(name, x, width=.004)
# impacts: pitched sine drop + noise transient + tail
for name, f, d in [("impact-bass-1", 70, 1.6), ("impact-bass-2", 52, 1.2), ("sub-drop", 45, 2.4)]:
    t = T(d); ph = 2 * np.pi * np.cumsum(f * 0.55 + f * 1.5 * np.exp(-t * 9)) / SR
    x = np.sin(ph) * np.exp(-t * (2.2 if name != "sub-drop" else 1.2))
    x[:int(.03 * SR)] += rng.standard_normal(int(.03 * SR)) * np.exp(-T(.03) * 120) * .8
    save(name, x)
t = T(1.4); save("hit-metal", sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(180, 4), (412, 5), (733, 6), (1190, 8)]) + rng.standard_normal(len(t)) * np.exp(-t * 60) * .6)
# clicks & keys
for name, f, d, nz in [("click", 2200, .05, .6), ("click-soft", 1400, .06, .25), ("key-press", 3200, .035, .9), ("tick", 4200, .02, .2)]:
    t = T(d); save(name, np.sin(2 * np.pi * f * t) * np.exp(-t * 180) + rng.standard_normal(len(t)) * np.exp(-t * 400) * nz)
t = T(.18); save("pop", np.sin(2 * np.pi * (900 * np.exp(-t * 18) + 220) * t) * np.exp(-t * 30))
t = T(.12); save("shutter", rng.standard_normal(len(t)) * (np.exp(-t * 80) + .6 * np.exp(-np.abs(t - .07) * 300)))
# glitches: bit-crushed, gated noise + square blips
for i, (d, rate) in enumerate([(.25, 40), (.4, 25), (.18, 70)], 1):
    t = T(d); g = (np.sin(2 * np.pi * rate * t) > 0).astype(float)
    x = np.round(rng.standard_normal(len(t)) * 4) / 4 * g * .7 + np.sign(np.sin(2 * np.pi * (300 + 900 * i) * t)) * (1 - g) * .4
    save(f"glitch-{i}", x * np.exp(-t * 3), width=.003)
t = T(.5); save("data-burst", np.sign(np.sin(2 * np.pi * (2000 + 3000 * np.sin(t * 90)) * t)) * np.exp(-t * 7) * (rng.random(len(t)) > .3))
# risers & swells
for name, d in [("riser", 3.0), ("riser-short", 1.4)]:
    t = T(d); p = t / d
    x = sweep_noise(d, 200, 9000, 2.5) * p ** 2 + .5 * np.sin(2 * np.pi * np.cumsum(120 + 900 * p ** 2) / SR) * p ** 2
    save(name, x * (1 - np.exp(-(d - t) * 40)), width=.005)
t = T(2.0); r = bell(220, 2.0)[::-1] + sweep_noise(2.0, 200, 3000, 3)[::-1] * .4; save("swell-reverse", r * np.linspace(0, 1, len(t)) ** 2)
# tonal
save("ping", bell(1760, 1.2, ((1, 1), (2, .3))))
save("chime", bell(880, 2.2) + .6 * np.concatenate([np.zeros(int(.12 * SR)), bell(1318.5, 2.2)])[:int(2.2 * SR)])
sp = np.zeros(int(1.6 * SR))
for k in range(9):
    o = int(rng.uniform(0, .9) * SR); b = bell(rng.uniform(2500, 6000), .7, ((1, 1), (2.4, .3))); sp[o:o + len(b)] += b[:len(sp) - o] * rng.uniform(.3, 1)
save("sparkle", sp, width=.006)
t = T(.5); e = np.zeros(len(t)); e[:int(.18 * SR)] = 1; e[int(.25 * SR):int(.43 * SR)] = 1
save("error", np.sign(np.sin(2 * np.pi * 180 * t)) * e * .5 + np.sin(2 * np.pi * 90 * t) * e)
save("notification", np.concatenate([bell(1046.5, .35, ((1, 1),)), bell(1568, .9, ((1, 1), (2, .2)))]))
ty = np.zeros(int(1.6 * SR))
for k in range(14):
    o = int((k * .11 + rng.uniform(-.02, .02)) * SR); c = T(.03); clk = np.sin(2 * np.pi * rng.uniform(2500, 3800) * c) * np.exp(-c * 200) + rng.standard_normal(len(c)) * np.exp(-c * 500) * .8
    ty[o:o + len(c)] += clk[:max(0, len(ty) - o)]
save("typing", ty)
hb = np.zeros(int(1.0 * SR))
for o, g in [(0, 1), (.22, .7)]:
    t = T(.3); th = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 14) * g; i = int(o * SR); hb[i:i + len(th)] += th
save("heartbeat", hb)
print("sfx ->", out, sorted(p.stem for p in out.glob("*.wav")))

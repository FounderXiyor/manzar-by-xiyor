"""Manzar · music: use the user's own track, or turn a taste into a score, and make the edit land on the music.

usage:
  python music.py analyze <track>                       tempo (bpm), every beat, downbeats (bars), energy sections, hits, drops
                                                        -> <track>.music.json   (works for a user's track or a generated one)
  python music.py taste "<words>" [--duration 30] [--write film.json]
                                                        words like "dark cyber", "warm lo-fi", "epic orchestral trailer",
                                                        "upbeat pop", "luxury minimal", "like a Nolan trailer" (a FEEL, never a copy)
                                                        -> a sound-only prompt for ElevenLabs music + a matching `bed` for the
                                                           free synthesizer (and writes them into film.json with --write)
  python music.py fit <track> --duration 30 [--hit-at 25.8] [--start-at-beat]
                                                        picks where in the track to start so its biggest hit lands at --hit-at,
                                                        and prints the film.json music.edit row(s) (+ a tail fade)
  python music.py grid <track> [--from 0 --to 30]       beat times (and bars) to cut/slam on, as a simple list

The user's own track: they must own or license it (their song, a licensed library track, a creator's track with permission).
Never imitate a specific copyrighted song; a reference becomes tempo / instruments / energy only.
"""
import json, pathlib, re, subprocess, sys
import numpy as np

SR = 22050


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def analyze(p):
    x = load(p); dur = len(x) / SR; hop, win = 512, 2048
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop] * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1)); fr = SR / hop
    flux = np.maximum(0, np.diff(np.log1p(mag), axis=0)).sum(1); flux = np.concatenate([[0], flux])
    flux = (flux - np.convolve(flux, np.ones(16) / 16, mode="same")).clip(0)
    # tempo: autocorrelation of the onset envelope, 70–180 bpm, with a gentle prior around 110
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1:]
    lags = np.arange(len(ac)); bpm_of = lambda l: 60 * fr / l
    lo, hi = int(fr * 60 / 180), int(fr * 60 / 70)
    score = ac[lo:hi] * np.exp(-0.5 * (np.log2(bpm_of(lags[lo:hi]) / 110) / 0.9) ** 2)
    lag = lo + int(np.argmax(score)); bpm = bpm_of(lag)
    # beat phase: the grid offset that collects the most onset energy
    period = fr * 60 / bpm; phases = np.arange(0, period, 1)
    best = max(phases, key=lambda ph: flux[np.clip((ph + np.arange(0, len(flux) - ph, period)).astype(int), 0, len(flux) - 1)].sum())
    beats = [round((best + k * period) / fr, 3) for k in range(int((len(flux) - best) / period))]
    # downbeats: which of the 4 beat positions is strongest
    strength = [sum(flux[int(b * fr)] for b in beats[o::4] if int(b * fr) < len(flux)) for o in range(4)]
    o = int(np.argmax(strength)); bars = beats[o::4]
    rms = np.array([np.sqrt((x[i:i + SR // 2] ** 2).mean() + 1e-12) for i in range(0, len(x), SR // 2)]); db = 20 * np.log10(rms)
    jumps = [(round(i * .5, 2), round(float(db[i] - db[i - 1]), 1)) for i in range(1, len(db)) if db[i] - db[i - 1] > 5]
    drops = [(round(i * .5, 2), round(float(db[i] - db[i - 1]), 1)) for i in range(1, len(db)) if db[i] - db[i - 1] < -8]
    # sections: split where smoothed energy changes by > 4 dB for at least 2 s
    sm = np.convolve(db, np.ones(4) / 4, mode="same"); sec, start = [], 0
    for i in range(4, len(sm)):
        if abs(sm[i] - sm[start:i].mean()) > 4 and (i - start) >= 4:
            sec.append({"start": start * .5, "end": i * .5, "level_db": round(float(sm[start:i].mean()), 1)}); start = i
    sec.append({"start": start * .5, "end": round(dur, 2), "level_db": round(float(sm[start:].mean()), 1)})
    loud = int(np.argmax(np.convolve(db, np.ones(2) / 2, mode="same")))
    res = {"track": str(p), "duration": round(dur, 2), "bpm": round(bpm, 1), "beat": round(60 / bpm, 3), "beats": beats, "bars": bars,
           "sections": sec, "hits": jumps, "drops": drops, "loudest_at": round(loud * .5, 2), "silent_stretches": [round(i * .5, 1) for i, v in enumerate(db) if v < -50][:60]}
    return res


TASTES = [  # keyword → (sound prompt, bed spec)
    (r"cyber|hacker|tech.?noir|dark synth|mysterious", "dark minimal electronic, deep sub bass drone, muffled analog pulses, glitch textures, cold arpeggio, tense, no vocals", ("D", True, 100, "drive")),
    (r"lo.?fi|chill|study|cozy|warm", "warm lo-fi hip hop, dusty drums, soft Rhodes chords, vinyl crackle, relaxed head-nod groove, no vocals", ("C", False, 82, "pulse")),
    (r"epic|orchestral|trailer|nolan|cinematic|hans", "cinematic hybrid orchestral trailer score, low brass swells, ticking strings ostinato, big percussion hits, rising tension into a final impact, no vocals", ("D", True, 90, "drive")),
    (r"upbeat|pop|happy|fun|bright|energetic|youth", "bright upbeat pop instrumental, punchy drums, plucky synths, claps, feel-good energy, no vocals", ("G", False, 120, "drive")),
    (r"luxury|premium|elegant|fashion|minimal", "minimal luxury ambient, slow warm pads, sparse piano, soft sub pulse, spacious and expensive-feeling, no vocals", ("A", True, 88, "pulse")),
    (r"corporate|clean|saas|startup|explainer", "clean modern corporate tech instrumental, light drums, plucked synth melody, optimistic, steady, no vocals", ("F", False, 112, "drive")),
    (r"trap|hip.?hop|street|drill", "dark trap instrumental, 808 bass, crisp hi-hat rolls, sparse piano motif, confident, no vocals", ("F", True, 140, "drive")),
    (r"ambient|calm|meditat|nature|documentary", "calm ambient documentary score, evolving pads, soft piano, gentle texture, contemplative, no vocals", ("E", False, 70, "drone")),
    (r"rock|guitar|indie|garage", "driving indie rock instrumental, overdriven guitars, live drums, bass groove, raw energy, no vocals", ("E", True, 128, "drive")),
    (r"house|edm|dance|club|festival", "melodic house instrumental, four-on-the-floor kick, warm bass, airy synth stabs, uplifting build and drop, no vocals", ("A", True, 124, "drive")),
]


def taste(words, dur):
    for rx, prompt, (key, minor, bpm, kind) in TASTES:
        if re.search(rx, words, re.I): break
    else:
        prompt, (key, minor, bpm, kind) = f"{words}, instrumental, no vocals", ("D", True, 100, "drive")
    d = float(dur)
    arc = f" {int(d)} seconds: starts sparse, builds steadily, one short drop to near-silence around {d * .7:.0f}s, then a strong final hit near {d * .88:.0f}s with a reverb tail."
    bed = {"key": key, "minor": minor, "bpm": bpm, "gain_db": -6,
           "sections": [[0, round(d * .18, 2), "drone"], [round(d * .18, 2), round(d * .68, 2), kind], [round(d * .68, 2), round(d * .74, 2), "silence"],
                        [round(d * .74, 2), round(d * .86, 2), "swell"], [round(d * .86, 2), d, "hit"]]}
    return prompt + "." + arc, bed


A = sys.argv[1:]
if not A: sys.exit(__doc__)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
if A[0] == "analyze":
    r = analyze(A[1]); f = pathlib.Path(A[1]).with_suffix(".music.json"); f.write_text(json.dumps(r, indent=1), encoding="utf-8")
    print(f"{r['duration']}s · {r['bpm']} bpm (beat {r['beat']}s) · {len(r['beats'])} beats, {len(r['bars'])} bars · sections {[(s['start'], s['end'], s['level_db']) for s in r['sections']]}")
    print(f"hits {r['hits'][:8]} · drops {r['drops'][:6]} · loudest at {r['loudest_at']}s -> {f}")
elif A[0] == "taste":
    prompt, bed = taste(A[1], opt("--duration", "30"))
    print("ElevenLabs music prompt:\n  " + prompt + "\nbed (free synth):\n  " + json.dumps(bed))
    if opt("--write"):
        fj = pathlib.Path(opt("--write")); cfg = json.load(open(fj, encoding="utf-8")); cfg["bed"] = bed; cfg["music_prompt"] = prompt
        fj.write_text(json.dumps(cfg, indent=1), encoding="utf-8"); print("written into", fj)
elif A[0] == "fit":
    r = analyze(A[1]); D = float(opt("--duration", "30")); hit_at = float(opt("--hit-at", str(D * .88)))
    hit = max(r["hits"], key=lambda h: h[1])[0] if r["hits"] else r["loudest_at"]
    if hit >= hit_at:          # the hit comes later in the track: start the track that much in
        start = hit - hit_at
        if "--start-at-beat" in A and r["beats"]:
            start = min(r["beats"], key=lambda b: abs(b - start)); start = max(0.0, start)
        usable = r["duration"] - start
        rows = [[0, D, round(start, 3), 0.8 if start > 0 else 0.0, 1.5]] if usable >= D else \
               [[0, round(D - usable, 3), 0.0, 0.8, 0.4], [round(D - usable, 3), D, round(start, 3), 0.4, 1.5]]
    else:                      # the hit comes too early: the track enters later; its own intro fills the gap, crossfaded
        off = hit_at - hit
        rows = [[0, round(off + .6, 3), 0.0, 1.0, 0.6], [round(off, 3), D, 0.0, 0.6, 1.5]]
    print(f"track hit at {hit}s -> lands at {hit_at}s in the film · bpm {r['bpm']}\n\"music\": {{\"source\": \"{A[1]}\", \"gain_db\": -8, \"edit\": {json.dumps(rows)}}}")
elif A[0] == "grid":
    r = analyze(A[1]); a, b = float(opt("--from", "0")), float(opt("--to", str(r["duration"])))
    bars = set(r["bars"]); print(f"{r['bpm']} bpm · cut on these (B = bar start):")
    print(" ".join(f"{t:.2f}{'B' if t in bars else ''}" for t in r["beats"] if a <= t <= b))
else:
    sys.exit(__doc__)

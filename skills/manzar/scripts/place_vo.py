"""Cut ONE narration take into phrases and pin each phrase's anchor word to the second its visual lands.
Reads film.json "voice"; writes voice.out (default assets/voice-placed.wav), a full-length stereo track.

film.json:
  "voice": {
    "take": "assets/vo.mp3",                     # one continuous take (consistent delivery)
    "words": "assets/vo.words.json",             # from words.py
    "segments": [                                 # in spoken order
      ["eleven", null, 0.55],                     # [first word, anchor word or null, picture time of the anchor]
      ["two", "collide", 6.84],                   # phrase starts at "two"; "collide" lands at 6.84 s
      ["the|lab", "process", 39.6],               # "a|b" = first word a followed by b (disambiguates repeats)
      ["a", "freezes", 5.4, "freezes"]            # optional 4th = last word: drop the rest ("waiting on itself")
    ]}
Words match by lowercase alphanumerics and prefix, searched forward, so "35" matches "35" and "nova" matches "NovaPay".
Prints a table; OVERLAP means the phrase starts before the previous one ended (tails of ~0.3 s are harmless —
anything longer: move an anchor time, or merge the two phrases into one segment)."""
import json, pathlib, re, subprocess, sys, wave
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

cfg_path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "film.json").resolve()
root = cfg_path.parent; cfg = json.load(open(cfg_path, encoding="utf-8"))
SR, DUR = 48000, float(cfg["duration"]); V = cfg["voice"]
W = json.load(open(root / V["words"], encoding="utf-8"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(root / V["take"]), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def match(i, key):
    if "|" in key:
        k1, k2 = key.split("|")
        return i + 1 < len(W) and norm(W[i]["w"]).startswith(k1) and norm(W[i + 1]["w"]).startswith(k2)
    return norm(W[i]["w"]).startswith(norm(key))


SEGS = [list(s) + [None] * (4 - len(s)) for s in V["segments"]]; idx = 0; firsts = []
for f, _, _, _ in SEGS:
    while idx < len(W) and not match(idx, f): idx += 1
    if idx >= len(W): sys.exit(f"could not find segment start '{f}' after word {firsts[-1] if firsts else 0}")
    firsts.append(idx); idx += 1

out = np.zeros(int(SR * DUR), np.float32); prev_end = -1.0; placed = []
for k, (f, anc, t, last) in enumerate(SEGS):
    i0 = firsts[k]; i1 = (firsts[k + 1] - 1) if k + 1 < len(SEGS) else len(W) - 1
    if last: i1 = next(j for j in range(i0, len(W)) if match(j, last))
    ia = i0 if not anc else next((j for j in range(i0, i1 + 1) if match(j, anc)), None)
    if ia is None: sys.exit(f"anchor '{anc}' not inside segment starting '{f}'")
    s0 = max(0, W[i0]["s"] - 0.08); s1 = W[i1]["e"] + 0.28
    if k + 1 < len(SEGS) and i1 + 1 < len(W): s1 = min(s1, W[i1 + 1]["s"] - 0.04)
    place = t - (W[ia]["s"] - s0)
    clip = a[int(s0 * SR):int(s1 * SR)].copy(); n = len(clip); fd = int(.015 * SR)
    clip[:fd] *= np.linspace(0, 1, fd); clip[-fd:] *= np.linspace(1, 0, fd)
    if place < 0: clip, n, place = clip[int(-place * SR):], n - int(-place * SR), 0.0
    p = int(place * SR); out[p:p + n] += clip[:max(0, len(out) - p)]
    sp0, sp1 = place + (W[i0]["s"] - s0), place + (W[i1]["e"] - s0)      # actual speech, without padding
    flag = f"OVERLAP {prev_end - sp0:.2f}s of speech" if sp0 < prev_end - 0.05 else ""
    if sp1 > DUR: flag += f"  PAST END by {sp1 - DUR:.2f}s"
    if not last and k + 1 < len(SEGS) and sp1 > SEGS[k + 1][2] - 0.2 and any(re.search(r"[.?!]$", x["w"]) for x in W[i0:i1]):
        flag += "  <- runs past a sentence end into the next phrase; add a 4th 'last word' to end it earlier"
    print(f"{k + 1:>2} {sp0:6.2f}-{sp1:6.2f}  {' '.join(x['w'] for x in W[i0:i1 + 1])}  {flag}")
    placed.append({"n": k + 1, "start": round(sp0, 3), "end": round(sp1, 3), "anchor": anc, "anchor_at": t,
                   "text": " ".join(x["w"] for x in W[i0:i1 + 1]), "flag": flag.strip()})
    prev_end = sp1
out /= max(1e-6, np.abs(out).max()) / 0.7
dst = root / V.get("out", "assets/voice-placed.wav"); dst.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(dst), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.repeat(out[:, None], 2, 1) * 32767).astype("<i2").tobytes())
(dst.parent / "voice-placement.json").write_text(json.dumps(placed, indent=1), encoding="utf-8")   # read by qa_audio.py
print("voice ->", dst, "| placement ->", dst.parent / "voice-placement.json")

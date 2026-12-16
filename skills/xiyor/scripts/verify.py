"""XIYOR · verify the FINAL MP4 itself (not the project): what the viewer gets is what gets checked.

usage: python verify.py <film.mp4> [--film film/film.json] [--words film/assets/cut.words.json] [--lang en|ur|auto]
                        [--model small|large-v3] [--phone] [--frames 1.2,4.8,…]

Checks:
  ERROR  video/audio length differ by > 0.1 s · length differs from film.json · black first frame (footage not decoded yet)
         · black stretch > 0.5 s anywhere not planned · loudness off target by > 1 LU · true peak > -1 dBTP
  WARN   frozen picture > 2.5 s · fps differs from film.json
  --words: transcribes the MP4's OWN audio and compares it to the caption/expected words → word agreement %, and every
           spot where the words drift > 0.25 s from the captions (a stale mix or a wrong cut shows up here, not in QA).
           If the captions are in another script or language than the speech (Roman Urdu or English captions for Urdu
           speech), words can't be compared: it switches to a TIMING check (every caption phrase must start where speech
           starts in the final audio, and no speech burst may be left without a caption). Force it with --timing-only.
  --phone: the same transcription through a simulated phone speaker (mono, 300 Hz – 7 kHz): if words get lost there,
           the music is too loud or too bright under the voice.
  --frames: pulls those frames from the MP4 into <mp4 dir>/verify/ — look at every one (transitions, first, last).
"""
import difflib, json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audiokit import band, bursts, decode, norm, whisper

A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A and A.index(k) + 1 < len(A) else d
if not A or A[0].startswith("--"): print(__doc__); sys.exit(1)
mp4 = pathlib.Path(A[0]).resolve(); issues = []
add = lambda lvl, k, m: issues.append((lvl, k, m))
cfg = json.load(open(opt("--film"), encoding="utf-8")) if opt("--film") else {}

def probe(stream):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration,r_frame_rate,nb_frames",
                        "-of", "json", str(mp4)], capture_output=True, text=True).stdout
    s = (json.loads(r).get("streams") or [{}])[0]; return s
v, a = probe("v:0"), probe("a:0")
vd, ad = float(v.get("duration", 0) or 0), float(a.get("duration", 0) or 0)
fps = eval(v.get("r_frame_rate", "0/1")) if v.get("r_frame_rate") else 0
print(f"{mp4.name}: video {vd:.3f}s @ {fps:.2f} fps · audio {ad:.3f}s")
if not a: add("WARN", "audio", "no audio stream")
elif abs(vd - ad) > .1: add("ERROR", "av-length", f"video {vd:.2f}s vs audio {ad:.2f}s")
if cfg.get("duration") and abs(vd - float(cfg["duration"])) > .1: add("ERROR", "length", f"MP4 is {vd:.2f}s, film.json says {cfg['duration']}s")
if cfg.get("fps") and fps and abs(fps - float(cfg["fps"])) > .01: add("WARN", "fps", f"MP4 is {fps:.2f} fps, film.json says {cfg['fps']}")

# black frames / freezes
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-vf", "blackdetect=d=0.03:pix_th=0.06:pic_th=0.98,freezedetect=n=0.002:d=2.5",
                    "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
planned = cfg.get("black", [])
for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r):
    s, e = float(s), float(e)
    if s < .05: add("ERROR", "black-first-frame", f"black from 0 to {e:.2f}s: footage was not decoded when frame 0 was captured (re-render frame 0, or start on a fade-in on purpose and list it in film.json \"black\")")
    elif e - s > .5 and not any(p0 - .1 <= s and e <= p1 + .1 for p0, p1 in planned): add("ERROR", "black", f"black {s:.2f}–{e:.2f}s")
for s, d in re.findall(r"freeze_start: ([\d.]+)[\s\S]*?freeze_duration: ([\d.]+)", r):
    add("WARN", "freeze", f"picture frozen {float(s):.2f}s for {float(d):.1f}s")

# loudness
if a:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    tgt = float(cfg.get("loudness", -14))
    if I:
        print(f"loudness {I[-1]} LUFS (target {tgt}) · true peak {TP[-1] if TP else '?'} dBTP")
        if abs(float(I[-1]) - tgt) > 1: add("ERROR", "loudness", f"{I[-1]} LUFS, target {tgt}")
    if TP and float(TP[-1]) > -1: add("ERROR", "true-peak", f"{TP[-1]} dBTP (> -1)")

# what is actually said vs the captions
HEARD = {}


def latin(ws):
    t = "".join(w["w"] for w in ws); L = sum(c.isascii() and c.isalpha() for c in t)
    return L / max(1, sum(c.isalpha() for c in t)) > .8


def timing(exp, got, label="final audio"):
    """Script-independent: compare caption phrase starts with where Whisper hears words start in the final audio
    (Whisper's word times, not loudness, so music and breaths don't count as speech)."""
    got = [w for w in got if w.get("p", 1) >= .3]
    if any("c" in w for w in exp):
        starts = [w["s"] for k, w in enumerate(exp) if k == 0 or w.get("c") != exp[k - 1].get("c")]
    else:
        starts = [w["s"] for k, w in enumerate(exp) if k == 0 or w["s"] - exp[k - 1]["e"] >= .2]
    heard = [w["s"] for w in got]; off = []
    for t in starts:
        d = min(heard, key=lambda o: abs(o - t)) - t if heard else 9
        if abs(d) > .25: off.append((t, d))
    spans = [(w["s"] - .3, w["e"] + .3) for w in exp]
    bare = [w for w in got if not any(a <= w["s"] <= b or a <= w["e"] <= b for a, b in spans)]
    runs = []
    for w in bare:
        if runs and w["s"] - runs[-1][1] < .6: runs[-1][1] = w["e"]; runs[-1][2].append(w["w"])
        else: runs.append([w["s"], w["e"], [w["w"]]])
    runs = [r for r in runs if len(r[2]) >= 2]
    print(f"timing: {len(starts)} caption phrases · {len(off)} start > 0.25 s away from a heard word · {len(runs)} stretches of speech without captions")
    for t, d in off[:12]: print(f"   caption phrase at {t:7.2f}s: nearest heard word starts {d:+.2f}s away")
    for a, b, ws in runs[:8]: print(f"   {a:.2f}–{b:.2f}s heard \"{' '.join(ws)}\" with no caption (a retake, an outro, or the old soundtrack?)")
    HEARD[label] = len(got)
    if label != "final audio":
        full = HEARD.get("final audio") or 0
        if full and len(got) < full * .85: add("WARN", "phone", f"a phone speaker loses {100 - 100 * len(got) // full}% of the words heard on full range: music too loud or bright under the voice")
        return
    big = [o for o in off if abs(o[1]) > .5]
    if len(big) >= max(2, len(starts) * .05): add("ERROR", "sync", f"{len(big)} of {len(starts)} caption phrases are > 0.5 s off the speech (captions from another cut?)")
    elif off: add("WARN", "sync", f"{len(off)} of {len(starts)} caption phrases are 0.25–{max(abs(o[1]) for o in off):.2f} s off the heard speech — check those by eye and ear (Whisper's own times can be ~0.3 s off)")
    if runs: add("WARN", "uncaptioned", f"{len(runs)} stretches of speech have no caption — intended (outro, music vocals) or a leftover?")


def compare(label, x):
    exp = json.load(open(opt("--words"), encoding="utf-8")); lang = opt("--lang", "en"); lang = None if lang == "auto" else lang
    got, _ = whisper(x, lang=lang, model=opt("--model", "small" if lang == "en" else "large-v3"))
    if latin(exp) != latin(got):
        print(f"{label}: captions and speech are in different scripts — checking timing instead of words"); return timing(exp, got, label)
    if "--timing-only" in A: return timing(exp, got, label)
    e, g = [norm(w["w"]) for w in exp], [norm(w["w"]) for w in got]
    sm = difflib.SequenceMatcher(a=e, b=g, autojunk=False); match = sum(b.size for b in sm.get_matching_blocks())
    pct = 100 * match / max(1, len(e)); drift = []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            d = got[blk.b + k]["s"] - exp[blk.a + k]["s"]
            if abs(d) > .25: drift.append((exp[blk.a + k]["s"], exp[blk.a + k]["w"], d))
    print(f"{label}: {pct:.0f}% of the caption words heard in the final audio · {len(drift)} words drift > 0.25 s")
    for t, w, d in drift[:12]: print(f"   {t:7.2f}s '{w}' is heard {d:+.2f}s off")
    extra = [" ".join(w["w"] for w in got[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("insert", "replace") and j2 - j1 >= 3]
    for t in extra[:6]: print(f"   heard but not in captions: \"{t}\"  (a retake or old soundtrack?)")
    lim = 92 if label == "final audio" else 85
    if pct < lim: add("ERROR" if label == "final audio" else "WARN", "words", f"{label}: only {pct:.0f}% of caption words heard (expect ≥ {lim}%)")
    if len(drift) > max(3, len(e) * .05): add("ERROR", "sync", f"{label}: {len(drift)} words drift > 0.25 s from their captions")
if opt("--words") and a:
    x = decode(mp4, 16000); compare("final audio", x)
    if "--phone" in A: compare("phone speaker", band(x, 16000, 300, 7000))

if opt("--frames"):
    out = mp4.parent / "verify"; out.mkdir(exist_ok=True)
    for t in opt("--frames").split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", str(mp4), "-frames:v", "1", str(out / f"t{float(t):07.2f}.png")])
    print(f"frames -> {out} — look at every one")

errs = [i for i in issues if i[0] == "ERROR"]
print(f"# MP4 verify — {len(errs)} errors, {len(issues) - len(errs)} warnings")
for lvl, k, m in issues: print(f"- **{lvl}** [{k}] {m}")
sys.exit(1 if errs else 0)

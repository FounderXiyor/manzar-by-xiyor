"""Manzar · hunt retakes, false starts and stutters burst by burst, and check that every cut lands in silence.

usage:
  python retakes.py scan  <clip> [--lang ur|en|auto] [--model large-v3] [--out bursts.json] [--prompt "terms"]
  python retakes.py joints <edl.json> [--src-dir dir]        # every cut must start and end in silence

Why: a whole-file transcript HIDES false starts. Whisper stretches one word over a restarted phrase ("we ship… we ship
to 12 cities" comes back as "we ship to 12 cities"), so a transcript-only check passes a cut that still has the repeat.
`scan` splits the audio into speech bursts by loudness and transcribes EACH burst on its own, then flags:
  REPEAT   a burst that restarts the words of the burst before it (keep the later, cleaner take)
  STUTTER  a word or 2–3-word phrase said twice in a row inside a burst
  TAIL     a burst of only 1–2 short tokens between longer ones (a swallowed syllable like "-ta hai")
Read EVERY burst line yourself too; the flags are a floor, not a ceiling.
`joints` reads an edl.json ({"segments":[{"src","in","out"}]}) and measures the loudness 40 ms either side of every
in/out point: a cut inside speech clicks and chops words. Move those points into the nearest silence.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audiokit import bursts, decode, envelope, norm, whisper

A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A and A.index(k) + 1 < len(A) else d
if len(A) < 2 or A[0] not in ("scan", "joints"): print(__doc__); sys.exit(1)

if A[0] == "scan":
    clip = A[1]; x = decode(clip, 16000); lang = opt("--lang", "auto"); lang = None if lang == "auto" else lang
    model = opt("--model", "large-v3"); B, thr = bursts(x, 16000)
    print(f"{len(B)} speech bursts (threshold {thr:.1f} dBFS); transcribing each one alone with {model}…")
    rows = []
    for i, (a, b) in enumerate(B):
        seg = x[int(max(0, a - .08) * 16000):int((b + .08) * 16000)]
        ws, _ = whisper(seg, lang=lang, model=model, vad=False, prompt=opt("--prompt"))
        text = " ".join(w["w"] for w in ws).strip()
        rows.append({"n": i, "s": a, "e": b, "text": text, "words": [norm(w["w"]) for w in ws if norm(w["w"])]})
    flags = []
    for i, r in enumerate(rows):
        w = r["words"]
        for k in range(1, 4):
            for j in range(len(w) - 2 * k + 1):
                if w[j:j + k] == w[j + k:j + 2 * k] and (k > 1 or len(w[j]) > 2):
                    flags.append(("STUTTER", r["n"], " ".join(w[j:j + 2 * k]))); break
        if i:
            p = rows[i - 1]["words"]
            if len(w) >= 2 and len(p) >= 2 and (w[:2] == p[:2] or (len(w) >= 3 and " ".join(w[:3]) in " ".join(p))):
                flags.append(("REPEAT", r["n"], f'burst {r["n"]} restarts burst {rows[i - 1]["n"]}: "{" ".join(w[:4])}…" — keep the later take'))
        if 0 < len(w) <= 2 and sum(map(len, w)) <= 7 and 0 < i < len(rows) - 1:
            flags.append(("TAIL", r["n"], f'"{r["text"]}" — a swallowed syllable or fragment between takes?'))
    for r in rows: print(f'[{r["n"]:03d}] {r["s"]:7.2f}–{r["e"]:7.2f}  {r["text"]}')
    print(f"\n{len(flags)} flags:")
    for kind, n, msg in flags: print(f"  {kind:8s} burst {n:03d}  {msg}")
    out = opt("--out") or str(pathlib.Path(clip).with_suffix("")) + ".bursts.json"
    json.dump({"clip": clip, "bursts": rows, "flags": [{"kind": k, "burst": n, "note": m} for k, n, m in flags]},
              open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("->", out)
else:
    edl = json.load(open(A[1], encoding="utf-8")); base = pathlib.Path(opt("--src-dir") or pathlib.Path(A[1]).parent)
    segs = edl.get("segments", edl if isinstance(edl, list) else []); cache = {}; bad = 0
    for k, s in enumerate(segs):
        src = s.get("src") or s.get("clip") or s.get("file"); p = pathlib.Path(src) if pathlib.Path(src).is_absolute() else base / src
        if src not in cache: x = decode(p, 16000); cache[src] = (x, envelope(x, 16000, .01))
        x, env = cache[src]; floor = sorted(env)[len(env) // 10]
        for edge in ("in", "out"):
            t = float(s[edge]); i = int(t / .01); win = env[max(0, i - 4):i + 5]
            lvl = float(max(win)) if len(win) else -120
            ok = lvl < floor + 12
            if not ok: bad += 1
            print(f"seg {k:02d} {edge:3s} {t:8.3f}s  {lvl:6.1f} dBFS  {'ok (silence)' if ok else 'CUT INSIDE SPEECH — move it to the nearest pause'}")
    print(f"\n{bad} joint(s) inside speech" if bad else "\nall joints land in silence")
    sys.exit(1 if bad else 0)

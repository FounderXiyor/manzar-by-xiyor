"""Manzar · bring in a transcript from ANY source, so nobody is forced to install a local Whisper model.

usage:
  python transcript.py import <subs.srt|.vtt|scribe.json|words.json> --audio <clip> [--out clip.words.json] [--no-snap]
  python transcript.py snap   <words.json> --audio <clip>                 # fix early word starts after pauses
  python transcript.py check  <words.json> --audio <clip>                 # coverage + sanity report

Sources this accepts (see manzar-talking-head/references/transcription.md for when to use which):
  - the user's own SRT/VTT (CapCut, Premiere, YouTube Studio, TurboScribe, a transcriber they paid for…)
  - a transcription connector's export: ElevenLabs Scribe JSON (real word times), WhisperAI / other SRT or VTT
  - a Manzar words.json from words.py
SRT/VTT have only cue times, so word times are spread inside each cue by character length and then SNAPPED to the audio
(each cue's first word moves to the real speech onset). That is good enough for line-level captions; for word-by-word
karaoke or retake hunting, prefer a word-timed source (Scribe JSON or words.py).
Writes [{"w","s","e"}] — the format captions.py, place_vo.py and rough_cut.py read.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audiokit import decode, envelope, parse_subs, snap_words, speech_threshold

A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A and A.index(k) + 1 < len(A) else d
if len(A) < 2 or A[0] not in ("import", "snap", "check"): print(__doc__); sys.exit(1)
cmd, src, audio = A[0], A[1], opt("--audio")
words, kind = parse_subs(src)
if not words: sys.exit(f"no words found in {src}")
x = decode(audio, 16000) if audio else None


def report(ws):
    dur = len(x) / 16000 if x is not None else ws[-1]["e"]
    env = envelope(x, 16000, .05) if x is not None else None
    print(f"{len(ws)} words · {ws[0]['s']:.2f}–{ws[-1]['e']:.2f} s of {dur:.2f} s audio")
    if env is not None:
        thr = speech_threshold(env); speech = env > thr
        covered = sum(1 for i, on in enumerate(speech) if on and any(w["s"] - .3 <= i * .05 <= w["e"] + .3 for w in ws))
        total = int(speech.sum()) or 1
        print(f"speech covered by words: {100 * covered / total:.0f}% (below ~90% = missing lines or the wrong file)")
        if ws[-1]["e"] > dur + .5: print("WARNING: words run past the end of the audio — subtitles from a different cut?")
    gaps = [(a["e"], b["s"]) for a, b in zip(ws, ws[1:]) if b["s"] < a["e"] - .05]
    if gaps: print(f"WARNING: {len(gaps)} overlapping word times (bad source timing)")


if cmd == "check": report(words); sys.exit(0)
if x is None: sys.exit("--audio <clip> is required to snap word times")
moved = 0
if "--no-snap" not in A: words, moved = snap_words(words, x, 16000)
out = opt("--out") or (str(pathlib.Path(audio).with_suffix("")) + ".words.json" if cmd == "import" else src)
json.dump(words, open(out, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(f"{src} ({kind}) -> {out}  ({moved} word starts snapped to speech onset)")
report(words)

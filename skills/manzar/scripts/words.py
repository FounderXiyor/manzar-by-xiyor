"""Word-level timestamps (faster-whisper, local). Writes <audio>.words.json next to each file and prints `word@start`.
usage: python words.py take-a.mp3 [take-b.mp4 ...] [--lang en|ur|ar|hi|auto] [--model small|medium|large-v3|distil-large-v3]
                       [--prompt "names, terms, spellings"] [--no-snap]

Before transcribing a speaker, ASK where the transcript should come from (manzar-talking-head/references/transcription.md):
the user's own SRT/VTT, a transcription connector (ElevenLabs Scribe, WhisperAI, …), or this local model.
If they already have subtitles: `transcript import their.srt --audio clip.mp4` instead of this tool.

- Audio is decoded with ffmpeg (never PyAV, which crashes on some Windows builds).
- Only one Whisper model runs at a time on the machine (a lock in ~/.cache/manzar), so parallel runs never run out of memory.
- Words that follow a pause are snapped to the real speech onset (Whisper starts them ~0.1 s early; captions would pop
  before the word). --no-snap keeps Whisper's raw times.
- Model choice: small = fast, fine for clear English narration. Non-English speech, religious or technical terms, accents:
  large-v3 (~3 GB, first download) or distil-large-v3 (~1.5 GB, English only). Pass --prompt with the names and terms.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audiokit import decode, whisper, snap_words

A = sys.argv[1:]
def opt(k, d=None):
    return A[A.index(k) + 1] if k in A and A.index(k) + 1 < len(A) else d
files = [a for i, a in enumerate(A) if not a.startswith("--") and (i == 0 or A[i - 1] not in ("--lang", "--model", "--prompt"))]
if not files: print(__doc__); sys.exit(1)
lang = opt("--lang", "en"); lang = None if lang == "auto" else lang
model = opt("--model", "small" if lang == "en" else "large-v3")
for p in files:
    x = decode(p, 16000)
    ws, info = whisper(x, lang=lang, model=model, prompt=opt("--prompt"))
    moved = 0
    if "--no-snap" not in A: ws, moved = snap_words(ws, x, 16000)
    out = str(pathlib.Path(p).with_suffix("")) + ".words.json"
    json.dump(ws, open(out, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    low = [w for w in ws if w.get("p", 1) < 0.5]
    print(f"{p} -> {out}  ({len(ws)} words, language {info.language}, model {model}, {moved} starts snapped to speech onset)")
    if low: print(f"  {len(low)} low-confidence words — read them: " + ", ".join(f"{w['w']}@{w['s']:.2f}" for w in low[:20]))
    print(" ".join(f"{x_['w']}@{x_['s']:.2f}" for x_ in ws))

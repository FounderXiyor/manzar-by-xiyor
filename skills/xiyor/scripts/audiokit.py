"""XIYOR · shared audio helpers for the speech tools (words, transcript, retakes, verify, mix reports).

- decode():      any audio/video -> float32 PCM through ffmpeg (PyAV builds crash on some Windows setups, so we never use it)
- envelope():    RMS in dBFS per hop, for silence / speech-burst detection
- bursts():      speech bursts split by silence
- snap_words():  Whisper often starts a word ~0.1 s EARLY after a pause; move each such word to the real speech onset
- band():        FFT band filter (e.g. the phone-speaker band 300 Hz – 7 kHz)
- whisper():     faster-whisper with a machine-wide lock (two models at once = out of memory), word timestamps
- parse_subs():  SRT / VTT / ElevenLabs-Scribe JSON / plain words.json -> [{"w","s","e"}]
"""
import json, os, pathlib, re, subprocess, time
import numpy as np

CACHE = pathlib.Path.home() / ".cache" / "xiyor"


def decode(path, sr=16000, mono=True, start=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None: cmd += ["-ss", f"{start:.3f}"]
    if dur is not None: cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(path), "-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(sr), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return x if mono else x.reshape(-1, 2)


def envelope(x, sr, hop=0.01):
    h = max(1, int(sr * hop)); n = len(x) // h
    if n == 0: return np.array([-120.0])
    r = np.sqrt((x[: n * h].reshape(n, h).astype(np.float64) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r)


def speech_threshold(env):
    """Adaptive: halfway between the noise floor (10th pct) and speech level (90th pct), never below -55 dBFS."""
    lo, hi = np.percentile(env, 10), np.percentile(env, 90)
    return max(-55.0, lo + (hi - lo) * 0.35)


def bursts(x, sr, min_sil=0.25, min_len=0.12, hop=0.01):
    env = envelope(x, sr, hop); thr = speech_threshold(env); on = env > thr
    out, i, n, gap = [], 0, len(on), int(min_sil / hop)
    while i < n:
        if not on[i]: i += 1; continue
        j = i; last = i
        while j < n:
            if on[j]: last = j
            elif j - last > gap: break
            j += 1
        if (last - i + 1) * hop >= min_len: out.append((round(i * hop, 3), round((last + 1) * hop, 3)))
        i = j
    return out, thr


def snap_words(words, x, sr, min_gap=0.15, window=0.3, hop=0.005):
    """Move the start of every word that follows a pause (or starts the clip) to where speech energy actually rises."""
    env = envelope(x, sr, hop); thr = speech_threshold(env); moved = 0
    for k, w in enumerate(words):
        prev_end = words[k - 1]["e"] if k else -1.0
        if w["s"] - prev_end < min_gap: continue
        a = max(0, int((w["s"] - window) / hop)); b = min(len(env) - 1, int((w["s"] + window) / hop))
        seg = env[a:b + 1]
        if not len(seg): continue
        above = np.nonzero(seg > thr)[0]
        if not len(above): continue
        t = round((a + above[0]) * hop, 3)
        if prev_end >= 0: t = max(t, round(prev_end + 0.02, 3))
        if abs(t - w["s"]) >= 0.02 and t < w["e"] - 0.03:
            w["s"] = t; moved += 1
    return words, moved


def band(x, sr, lo=300.0, hi=7000.0):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / sr)
    g = (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    X *= g if X.ndim == 1 else g[:, None]
    return np.fft.irfft(X, len(x), axis=0).astype(np.float32)


class _Lock:
    """One Whisper model per machine at a time: two large models in RAM at once is the classic out-of-memory crash."""
    def __init__(self): CACHE.mkdir(parents=True, exist_ok=True); self.p = CACHE / "whisper.lock"
    def __enter__(self):
        t0 = time.time()
        while True:
            try:
                fd = os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); return self
            except FileExistsError:
                try:
                    pid = int(self.p.read_text() or 0)
                    alive = pid and _alive(pid)
                except Exception: alive = False
                if not alive: self.p.unlink(missing_ok=True); continue
                if time.time() - t0 > 3: print(f"waiting: another Whisper run (pid {pid}) is using the model…", flush=True); t0 = time.time() + 57
                time.sleep(2)
    def __exit__(self, *a): self.p.unlink(missing_ok=True)


def _alive(pid):
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in r
    try: os.kill(pid, 0); return True
    except OSError: return False


_DEVICE = None
_MODELS = {}


def _pick_device():
    """cuda only if a GPU exists AND its cuBLAS/cuDNN libraries load. A failed GPU attempt leaves memory in a state where
    the CPU retry dies with 'mkl_malloc: failed to allocate memory', so never try the GPU blindly.
    Force with XIYOR_WHISPER_DEVICE=cpu|cuda."""
    forced = os.environ.get("XIYOR_WHISPER_DEVICE")
    if forced: return forced
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() < 1: return "cpu"
    except Exception:
        return "cpu"
    import ctypes
    names = ["cublas64_12.dll", "cudnn64_9.dll"] if os.name == "nt" else ["libcublas.so.12", "libcudnn.so.9"]
    try:
        for n in names: ctypes.CDLL(n)
        return "cuda"
    except OSError:
        return "cpu"


def whisper(x, lang=None, model="small", vad=True, beam=5, prompt=None):
    """x: 16 kHz mono float32. lang: 'en', 'ur', 'ar', … or None for auto. Returns (words, info)."""
    from faster_whisper import WhisperModel
    name = model + (".en" if lang == "en" and model in ("tiny", "base", "small", "medium") else "")
    global _DEVICE
    with _Lock():
        for dev in ([_DEVICE] if _DEVICE else [_pick_device()] + (["cpu"] if _pick_device() != "cpu" else [])):
            try:
                if (name, dev) not in _MODELS:          # load once per process, reuse for every burst / file
                    _MODELS.clear(); import gc; gc.collect()
                    _MODELS[(name, dev)] = WhisperModel(name, device=dev, compute_type="int8")
                m = _MODELS[(name, dev)]
                segs, info = m.transcribe(x, language=lang, word_timestamps=True, vad_filter=vad, beam_size=beam, initial_prompt=prompt)
                words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)} for s in segs for w in s.words]
                _DEVICE = dev; return words, info
            except RuntimeError as e:   # an NVIDIA GPU without the CUDA/cuBLAS/cuDNN libraries: fall back to CPU
                if dev == "cpu" or not re.search(r"cublas|cudnn|cuda|CUDA", str(e)): raise
                print("GPU libraries missing (" + str(e).split(":")[0][:60] + ") — using CPU", flush=True); _DEVICE = "cpu"
                _MODELS.clear(); import gc; gc.collect()
    raise RuntimeError("whisper failed")


def _ts(s):
    s = s.strip().replace(",", "."); p = s.split(":")
    return float(p[-1]) + (int(p[-2]) * 60 if len(p) > 1 else 0) + (int(p[-3]) * 3600 if len(p) > 2 else 0)


def parse_subs(path):
    """SRT / VTT cues get word times spread by character length inside each cue (then snap them to the audio).
    ElevenLabs Scribe JSON ({"words":[{"text","start","end","type"}]}) and XIYOR words.json keep their real word times."""
    p = pathlib.Path(path); txt = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() == ".json":
        d = json.loads(txt)
        if isinstance(d, list) and d and "w" in d[0]: return d, "words.json"
        items = d.get("words") if isinstance(d, dict) else None
        if items is None and isinstance(d, dict) and "segments" in d: items = [w for s in d["segments"] for w in s.get("words", [])]
        out = []
        for w in items or []:
            if w.get("type", "word") != "word": continue
            t = (w.get("text") or w.get("word") or "").strip()
            if t: out.append({"w": t, "s": round(float(w["start"]), 3), "e": round(float(w["end"]), 3)})
        return out, "word-timed json"
    out = []; cue = 0
    for block in re.split(r"\n\s*\n", txt.replace("\r", "")):
        m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)", block)
        if not m: continue
        a, b = _ts(m.group(1)), _ts(m.group(2))
        body = block[m.end():].strip()
        body = re.sub(r"<[^>]+>", "", body); body = re.sub(r"\{[^}]+\}", "", body)
        toks = body.split()
        if not toks: continue
        L = sum(len(t) + 1 for t in toks); t = a
        for tok in toks:
            d = (b - a) * (len(tok) + 1) / L
            out.append({"w": tok, "s": round(t, 3), "e": round(t + d * 0.92, 3), "c": cue}); t += d
        cue += 1
    return out, "cue-timed subtitles (word times estimated inside each cue)"


def norm(w):
    return re.sub(r"[^\w']+", "", w.lower())

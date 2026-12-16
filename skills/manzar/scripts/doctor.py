"""Manzar · doctor: what can this machine do right now, and what to fix. Run at the start of every film.
usage: python doctor.py [--json]

Checks: python + venv packages, ffmpeg/ffprobe, node + puppeteer-core, Chrome/Edge, yt-dlp, GPU (CUDA),
voice providers (ElevenLabs API key, Qwen3-TTS local, Kokoro + model files), music (ElevenLabs key or the synth bed),
SFX kit generated, Google Fonts / CDN reachability, learnings present.
The ElevenLabs *connector* (MCP tools like creative_generate_speech) can't be seen from a script — the agent checks its
own tool list for it and prefers it when present.
"""
import importlib.util as iu, json, os, pathlib, shutil, subprocess, sys, urllib.request
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)
for _s in (sys.stdout, sys.stderr):   # never crash on a console that cannot show a character
    try: _s.reconfigure(errors="replace")
    except Exception: pass

SK = pathlib.Path(__file__).resolve().parent.parent
R = {}


def ok(k, v, fix=None): R[k] = {"ok": bool(v), "value": v if not isinstance(v, bool) else None, "fix": None if v else fix}


ok("python", sys.version.split()[0])
for pkg, fix in [("numpy", "setup"), ("faster_whisper", "setup (word timing)"), ("soundfile", "setup"), ("kokoro_onnx", "setup (free local voice)")]:
    ok(f"py:{pkg}", bool(iu.find_spec(pkg)), f"run setup ({fix})")
ok("py:qwen_tts", bool(iu.find_spec("qwen_tts")), "optional: setup --qwen (Qwen3-TTS, Ryan voice, voice design)")
try:
    import torch
    ok("gpu", torch.cuda.get_device_name(0) if torch.cuda.is_available() else False, "no CUDA GPU: Qwen3-TTS will be slow on CPU; Kokoro is fine")
except Exception:
    ok("gpu", False, "torch not installed (only needed for Qwen3-TTS)")
for b in ("ffmpeg", "ffprobe", "node"):
    ok(b, shutil.which(b) or False, f"install {b} and put it on PATH (Windows: winget install Gyan.FFmpeg / OpenJS.NodeJS)")
# social fetching: yt-dlp freshness (platforms change weekly) + sessions the user created with fetch_media --login
import datetime
yt = next((p for p in [pathlib.Path(sys.executable).parent / ("yt-dlp.exe" if os.name == "nt" else "yt-dlp"),
                       pathlib.Path.home() / ".cache" / "manzar" / "venv" / ("Scripts/yt-dlp.exe" if os.name == "nt" else "bin/yt-dlp")] if p.exists()), None)
if yt:
    try:
        v = subprocess.run([str(yt), "--version"], capture_output=True, text=True, timeout=20).stdout.strip()
        age = (datetime.date.today() - datetime.date(*map(int, v.split(".")[:3]))).days
        ok("yt-dlp-fresh", v if age <= 45 else False, f"yt-dlp {v} is {age} days old — social sites break old versions: {yt.parent / 'python'} -m pip install -U yt-dlp")
    except Exception:
        ok("yt-dlp-fresh", False, "could not read yt-dlp version")
jar = pathlib.Path.home() / ".cache" / "manzar" / "cookies"
prof = pathlib.Path.home() / ".cache" / "manzar" / "browser-profile"
ok("social-sessions", ", ".join(sorted(p.stem for p in jar.glob("*.txt"))) or ("profile exists" if prof.exists() else False),
   "none yet (fine): when a reel link hits a login wall, run fetch_media --login <platform> and sign in yourself; --status lists sessions")
ok("yt-dlp", shutil.which("yt-dlp") or (pathlib.Path(sys.executable).parent / ("yt-dlp.exe" if os.name == "nt" else "yt-dlp")).exists(), "setup (needed only to download reference reels)")
ok("puppeteer-core", (SK / "scripts" / "node_modules" / "puppeteer-core").exists(), "run setup (npm i puppeteer-core in scripts/)")
try:
    out = subprocess.run(["node", "-e", f"require('{(SK / 'scripts' / 'lib' / 'browser.cjs').as_posix()}').chromePath && console.log(require('{(SK / 'scripts' / 'lib' / 'browser.cjs').as_posix()}').chromePath())"],
                         capture_output=True, text=True, timeout=20)
    ok("browser", out.stdout.strip() or False, "install Google Chrome (or set CHROME=<path>)")
except Exception:
    ok("browser", False, "node missing")
ok("broll:keys", ", ".join(k for k in ("PEXELS_API_KEY", "PIXABAY_API_KEY") if os.environ.get(k)) or False, "optional: free PEXELS_API_KEY / PIXABAY_API_KEY for stock b-roll (footage mode); without them Manzar uses your footage or motion graphics")
ok("voice:elevenlabs-api", bool(os.environ.get("ELEVENLABS_API_KEY")), "optional: set ELEVENLABS_API_KEY (or connect the ElevenLabs connector in your agent)")
kok = [pathlib.Path.home() / ".cache" / "manzar" / "kokoro", pathlib.Path.home() / ".cache" / "hyperframes" / "tts"]
ok("voice:kokoro-models", any(d.exists() and any(d.rglob("kokoro-v1.0.onnx")) for d in kok), "run setup (downloads Kokoro models, ~330 MB)")
ok("sfx-kit", len(list((SK / "assets" / "sfx").glob("*.wav"))) >= 20, "python scripts/make_sfx.py")
for name, url in [("net:google-fonts", "https://fonts.googleapis.com/css2?family=Inter"), ("net:jsdelivr", "https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js")]:
    try: urllib.request.urlopen(url, timeout=8); ok(name, True)
    except Exception: ok(name, False, "offline or blocked: films need fonts + GSAP from the CDN (or vendor them locally)")
ok("learnings", (SK / "learnings").exists(), "created on first `learn.py add`")
# transcription: which Whisper models are already downloaded (no download needed), and the device they'd run on
hub = pathlib.Path(os.environ.get("HF_HOME", pathlib.Path.home() / ".cache" / "huggingface")) / "hub"
cached = sorted(p.name.split("faster-whisper-")[-1] for p in hub.glob("models--*faster-whisper-*")) if hub.exists() else []
ok("whisper:models", ", ".join(cached) or None, "none downloaded yet: ask the user first (their own SRT/VTT, a transcription connector, or a local download: small ≈ 0.5 GB, large-v3 ≈ 3 GB)")
try:
    sys.path.insert(0, str(SK / "scripts")); from audiokit import _pick_device
    ok("whisper:device", _pick_device())
except Exception as e:
    ok("whisper:device", None, f"faster-whisper not importable ({str(e)[:60]})")
best = ("ElevenLabs connector (if your agent shows creative_generate_speech)", "elevenlabs-api" if R["voice:elevenlabs-api"]["ok"] else None,
        "qwen3 (local)" if R["py:qwen_tts"]["ok"] else None, "kokoro (local)" if R["voice:kokoro-models"]["ok"] and R["py:kokoro_onnx"]["ok"] else None)
summary = {"voice_ladder": [b for b in best if b], "music": "ElevenLabs connector/API, a user track, or the synthesized bed (always available)",
           "blocking": [k for k, v in R.items() if not v["ok"] and k in ("ffmpeg", "ffprobe", "node", "puppeteer-core", "browser", "py:numpy", "py:faster_whisper")]}
if "--json" in sys.argv: print(json.dumps({"checks": R, "summary": summary}, indent=1)); sys.exit(0)
for k, v in R.items(): print(f"{'OK ' if v['ok'] else '-- '} {k:24} {v['value'] or ''}{'' if v['ok'] else '  -> ' + v['fix']}")
print("\nvoice ladder:", " > ".join(summary["voice_ladder"])); print("music:", summary["music"])
print("BLOCKING:", summary["blocking"] or "none — ready to make films")
sys.exit(1 if summary["blocking"] else 0)

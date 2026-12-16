"""Manzar · one narration interface over every voice provider.

usage:
  python tts.py providers                                  # what is available on this machine right now
  python tts.py voices <provider>                          # voice list (kokoro | qwen3 | elevenlabs)
  python tts.py say <provider> <script.txt> <out.wav> [--voice V] [--instruct "low, muffled, mysterious"] [--speed 1.0]
                [--pron film.json] [--model M] [--takes 2]

providers (best first; the ElevenLabs *connector* is used by the agent through its MCP tools, not this script):
  elevenlabs  needs ELEVENLABS_API_KEY            eleven_v3 (tags like [whispers]); IPA in /slashes/ for names
  qwen3       local, needs `pip install qwen-tts torch` (setup --qwen); GPU recommended
              speakers: Ryan (dynamic EN male), Aiden (sunny US male), Vivian, Serena, Uncle_Fu, Dylan, Eric, Ono_Anna, Sohee
              --instruct steers style ("speak low, slow and mysterious, almost whispering")
              --voice design:"<description>" uses the VoiceDesign model to invent a voice from words
  kokoro      local, free, CPU; voices am_michael, am_adam, am_onyx, af_heart, af_nova, bm_george, bf_emma ...
The script text may contain [pause] / [long pause] (all providers: turned into silence or punctuation), and delivery
tags in [brackets] (kept only for elevenlabs v3; others get them stripped, qwen3 receives them via --instruct).
Pronunciation: film.json "pronounce": {"NUVORA": {"ipa": "nuːˈvɔːrə", "say": "noo-VOR-ah"}} -> IPA for elevenlabs, "say" for the rest.
Each take is written as <out>-take-N.wav; transcribe them with words.py and keep the one whose name sounds right.
"""
import json, os, pathlib, re, subprocess, sys, urllib.request
import numpy as np

HOME = pathlib.Path.home() / ".cache" / "manzar"
KOKORO = [HOME / "kokoro", pathlib.Path.home() / ".cache" / "hyperframes" / "tts"]
SR = 24000


def write_wav(path, audio, sr):
    import soundfile as sf
    sf.write(str(path), np.asarray(audio, dtype=np.float32), sr)


def kokoro_files():
    for d in KOKORO:
        m = next(d.rglob("kokoro-v1.0.onnx"), None) if d.exists() else None
        v = next(d.rglob("voices-v1.0.bin"), None) if d.exists() else None
        if m and v: return m, v
    return None, None


def providers():
    have = {}
    have["elevenlabs"] = bool(os.environ.get("ELEVENLABS_API_KEY"))
    try:
        import importlib.util as u
        have["qwen3"] = bool(u.find_spec("qwen_tts")) and bool(u.find_spec("torch"))
        have["kokoro"] = bool(u.find_spec("kokoro_onnx")) and all(kokoro_files())
    except Exception:
        pass
    try:
        import torch; have["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        have["gpu"] = None
    return have


def prep(text, provider, pron):
    for word, p in (pron or {}).items():
        rep = f"/{p['ipa']}/" if provider == "elevenlabs" and p.get("ipa") else p.get("say", word)
        text = re.sub(rf"\b{re.escape(word)}\b", rep, text)
    if provider == "elevenlabs":
        return text
    text = re.sub(r"\[long pause\]", " ... ", text, flags=re.I); text = re.sub(r"\[pause\]", " , ", text, flags=re.I)
    return re.sub(r"\[[^\]]+\]", "", text).strip()


def say_kokoro(text, voice, speed, out):
    from kokoro_onnx import Kokoro
    m, v = kokoro_files(); k = Kokoro(str(m), str(v))
    a, sr = k.create(text, voice=voice or "am_michael", speed=speed, lang="en-gb" if (voice or "").startswith("b") else "en-us")
    write_wav(out, a, sr)


_QWEN = {}
def say_qwen(text, voice, instruct, out, model=None):
    import torch
    from qwen_tts import Qwen3TTSModel
    design = (voice or "").startswith("design:")
    name = model or ("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign" if design else "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")
    if name not in _QWEN:
        cuda = torch.cuda.is_available()
        major = torch.cuda.get_device_capability(0)[0] if cuda else 0
        dtype = torch.bfloat16 if major >= 8 else torch.float16 if cuda else torch.float32   # Pascal/Turing: no bf16
        kw = {"attn_implementation": "flash_attention_2"} if major >= 8 else {}
        _QWEN[name] = Qwen3TTSModel.from_pretrained(name, device_map="cuda:0" if cuda else "cpu", dtype=dtype, **kw)
    mdl = _QWEN[name]
    if design:
        wavs, sr = mdl.generate_voice_design(text=text, language="English", instruct=voice[7:] + (". " + instruct if instruct else ""))
    else:
        wavs, sr = mdl.generate_custom_voice(text=text, language="English", speaker=voice or "Ryan", instruct=instruct or "")
    write_wav(out, wavs[0], sr)


def say_eleven(text, voice, out, model=None):
    key = os.environ["ELEVENLABS_API_KEY"]; vid = voice or "3YzGaTGef0x5PLEK9yGq"
    body = json.dumps({"text": text, "model_id": model or "eleven_v3"}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_192", data=body,
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    mp3 = pathlib.Path(str(out) + ".mp3"); mp3.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", str(out)], check=True); mp3.unlink()


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "providers":
        p = providers(); print(json.dumps(p, indent=1))
        print("ladder: ElevenLabs connector (agent tools) > elevenlabs API > qwen3 (" + ("GPU" if p.get("gpu") else "CPU: slow") + ") > kokoro"); return
    if a[0] == "voices":
        prov = a[1] if len(a) > 1 else "kokoro"
        if prov == "kokoro":
            from kokoro_onnx import Kokoro; m, v = kokoro_files(); print(sorted(Kokoro(str(m), str(v)).get_voices()))
        elif prov == "qwen3":
            print("Ryan (dynamic EN male, strong rhythm) · Aiden (sunny US male) · Vivian · Serena · Uncle_Fu (low mellow male) · Dylan · Eric · Ono_Anna · Sohee"
                  "\nor --voice 'design:<describe the voice>' (VoiceDesign model)")
        elif prov == "elevenlabs":
            req = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]})
            for v in json.load(urllib.request.urlopen(req))["voices"]: print(v["voice_id"], v["name"], v.get("labels"))
        return
    if a[0] == "say":
        prov, script, out = a[1], pathlib.Path(a[2]), pathlib.Path(a[3])
        o = lambda k, d=None: a[a.index(k) + 1] if k in a else d
        pron = json.load(open(o("--pron"), encoding="utf-8")).get("pronounce", {}) if o("--pron") else {}
        text = prep(script.read_text(encoding="utf-8"), prov, pron); takes = int(o("--takes", "1"))
        out.parent.mkdir(parents=True, exist_ok=True)
        for t in range(takes):
            dst = out if takes == 1 else out.with_name(f"{out.stem}-take-{t + 1}{out.suffix}")
            if prov == "kokoro": say_kokoro(text, o("--voice"), float(o("--speed", "1.0")), dst)
            elif prov == "qwen3": say_qwen(text, o("--voice"), o("--instruct"), dst, o("--model"))
            elif prov == "elevenlabs": say_eleven(text, o("--voice"), dst, o("--model"))
            else: sys.exit(f"unknown provider {prov}")
            print("voice ->", dst)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()

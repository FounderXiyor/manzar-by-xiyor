#!/usr/bin/env bash
# Manzar · one-time setup on macOS / Linux (idempotent).   usage: bash setup.sh [--qwen]
#  · venv -> ~/.cache/manzar/venv (numpy, soundfile, faster-whisper, kokoro-onnx, yt-dlp)
#  · Kokoro models -> ~/.cache/manzar/kokoro · puppeteer-core next to the scripts (uses installed Chrome/Edge/Chromium)
#  · SFX kit synthesized, doctor run. --qwen adds Qwen3-TTS (+ torch; CUDA if nvidia-smi exists)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; CACHE="$HOME/.cache/manzar"; VENV="$CACHE/venv"; PY="$VENV/bin/python"
need() { command -v "$1" >/dev/null 2>&1 || { echo "missing $1 — install it ($2) and re-run"; exit 1; }; }
need ffmpeg "macOS: brew install ffmpeg · Debian/Ubuntu: sudo apt install ffmpeg"
need node "https://nodejs.org or brew install node"
need python3 "https://python.org"
mkdir -p "$CACHE"
[ -x "$PY" ] || python3 -m venv "$VENV"
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet --upgrade numpy soundfile onnxruntime faster-whisper kokoro-onnx "yt-dlp[default]"
KDIR="$CACHE/kokoro"; mkdir -p "$KDIR"
if ! find "$HOME/.cache" -name 'kokoro-v1.0.onnx' 2>/dev/null | grep -q .; then
  BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
  curl -L -o "$KDIR/kokoro-v1.0.onnx" "$BASE/kokoro-v1.0.onnx"; curl -L -o "$KDIR/voices-v1.0.bin" "$BASE/voices-v1.0.bin"
fi
if [ "${1:-}" = "--qwen" ]; then
  if command -v nvidia-smi >/dev/null; then "$PY" -m pip install --quiet torch torchaudio --index-url https://download.pytorch.org/whl/cu126; else "$PY" -m pip install --quiet torch torchaudio; fi
  "$PY" -m pip install --quiet qwen-tts
fi
if [ ! -d "$HERE/node_modules/puppeteer-core" ]; then (cd "$HERE" && [ -f package.json ] || npm init -y >/dev/null; cd "$HERE" && PUPPETEER_SKIP_DOWNLOAD=1 npm i puppeteer-core --silent); fi
"$PY" -I -X utf8 "$HERE/make_sfx.py" >/dev/null
"$PY" -I -X utf8 "$HERE/doctor.py" || true
echo "Manzar ready. Python: $PY"

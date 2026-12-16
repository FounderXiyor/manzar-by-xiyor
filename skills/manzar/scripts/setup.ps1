# Manzar · one-time setup on Windows (idempotent: safe to re-run).   usage: powershell -ExecutionPolicy Bypass -File setup.ps1 [-Qwen]
#  · checks/installs ffmpeg + Node via winget when missing
#  · Python venv  -> $HOME\.cache\manzar\venv   (numpy, soundfile, faster-whisper, kokoro-onnx, yt-dlp)
#  · Kokoro voice models -> $HOME\.cache\manzar\kokoro  (~330 MB, reused from other installs when found)
#  · puppeteer-core next to the scripts (uses your installed Chrome/Edge; no browser download)
#  · synthesizes the SFX kit, then runs the doctor
#  · -Qwen: adds Qwen3-TTS (Ryan voice, voice design) with CUDA torch when an NVIDIA GPU is present
param([switch]$Qwen)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$cache = Join-Path $HOME '.cache\manzar'; $venv = Join-Path $cache 'venv'; $py = Join-Path $venv 'Scripts\python.exe'
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
function Need($cmd, $winget) { if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
  Write-Host "installing $cmd ..."; winget install --silent --accept-package-agreements --accept-source-agreements -e --id $winget | Out-Null
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') } }
Need ffmpeg Gyan.FFmpeg; Need node OpenJS.NodeJS.LTS
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Need python Python.Python.3.12 }
New-Item -ItemType Directory -Force $cache | Out-Null
if (-not (Test-Path $py)) { python -m venv $venv }
& $py -m pip install --quiet --upgrade pip
& $py -m pip install --quiet --upgrade numpy soundfile onnxruntime faster-whisper kokoro-onnx 'yt-dlp[default]'
$kdir = Join-Path $cache 'kokoro'; New-Item -ItemType Directory -Force $kdir | Out-Null
$found = Get-ChildItem -Path (Join-Path $HOME '.cache') -Recurse -Filter 'kokoro-v1.0.onnx' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $found) {
  $base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0'
  Invoke-WebRequest "$base/kokoro-v1.0.onnx" -OutFile (Join-Path $kdir 'kokoro-v1.0.onnx')
  Invoke-WebRequest "$base/voices-v1.0.bin" -OutFile (Join-Path $kdir 'voices-v1.0.bin')
}
if ($Qwen) {
  if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { & $py -m pip install --quiet torch torchaudio --index-url https://download.pytorch.org/whl/cu126 }
  else { & $py -m pip install --quiet torch torchaudio }
  & $py -m pip install --quiet qwen-tts
}
if (-not (Test-Path (Join-Path $here 'node_modules\puppeteer-core'))) {
  Push-Location $here; if (-not (Test-Path package.json)) { npm init -y | Out-Null }; $env:PUPPETEER_SKIP_DOWNLOAD = '1'; npm i puppeteer-core --silent; Pop-Location
}
& $py -I -X utf8 (Join-Path $here 'make_sfx.py') | Out-Null
& $py -I -X utf8 (Join-Path $here 'doctor.py')
Write-Host "`nManzar ready. Python: $py"

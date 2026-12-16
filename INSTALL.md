# Installing Manzar

## Quick install (recommended)
```bash
bash install.sh            # macOS / Linux   (add --qwen for local Qwen3-TTS, --no-setup to skip setup)
```
```powershell
powershell -ExecutionPolicy Bypass -File install.ps1      # Windows   (-Qwen, -NoSetup)
```
The installer:
1. Copies **every skill in `skills/`** (the core `manzar` plus `manzar-brand-film`, `manzar-talking-head`, `manzar-captions`, `manzar-sound`, `manzar-audit`, `manzar-teaser`) to **`~/.claude/skills/<name>`** (Claude Code, Claude desktop) and **`~/.agents/skills/<name>`** (Codex CLI and IDE, ChatGPT desktop, Gemini CLI, and other Agent-Skills tools). The specialists run on the core skill's tools, so they must sit next to it. `-Only manzar,manzar-captions` installs a subset (the core is always included).
2. Adds a `/manzar` command where the agent supports custom commands:
   - Gemini CLI: `~/.gemini/commands/manzar.toml`
   - Codex: `~/.codex/prompts/manzar.md`, which gives `/prompts:manzar`
   - Cursor: `~/.cursor/commands/manzar.md`
3. Runs setup:
   - a Python venv in `~/.cache/manzar/venv`, with faster-whisper, kokoro-onnx, numpy, soundfile and yt-dlp (Whisper models download only when first used; you're asked first, and you can use your own SRT or a connector instead);
   - Kokoro voice models;
   - `puppeteer-core`, using your installed Chrome or Edge;
   - the synthesized SFX kit;
   - then the doctor.

## Claude Code plugin (alternative)
```text
/plugin marketplace add FounderXiyor/manzar-by-xiyor
/plugin install manzar@manzar
```
This loads all seven skills from the plugin. Then run `/manzar setup` once (it builds the venv and renderer the installer would).

## Per agent
| Agent | Where the skill lives | How to call it |
|---|---|---|
| **Claude Code** (CLI, desktop, IDE) | `~/.claude/skills/manzar*` (or `.claude/skills/` in a repo) | `/manzar …`, or just ask for a video |
| **Claude.ai / Cowork** | zip each folder in `skills/` and upload it in Settings → Capabilities → Skills (always include `manzar`) | ask for a video; scripts run in the sandbox (no local GPU, so use the ElevenLabs connector or Kokoro) |
| **Codex CLI / IDE / ChatGPT desktop** | `~/.agents/skills/manzar*` (or `$REPO/.agents/skills`) | `$manzar …` or `/skills`; `/prompts:manzar` |
| **Gemini CLI** | `~/.agents/skills/manzar*` (alias of `~/.gemini/skills`) | `/manzar …` (custom command) or ask; approve activation once |
| **Cursor** | `~/.agents/skills/manzar*` + `~/.cursor/commands/manzar.md` | `/manzar` |
| **Anything else** | point the agent at `skills/manzar/SKILL.md` ("read skills/manzar/SKILL.md and follow it") | — |

`gemini skills install https://github.com/FounderXiyor/manzar-by-xiyor --consent` and Codex's `$skill-installer` also work straight from the repo.

## Manual setup (if you skipped the installer)
```bash
python skills/manzar/scripts/run.py doctor           # shows what's missing
bash skills/manzar/scripts/setup.sh [--qwen]         # or: powershell -File skills/manzar/scripts/setup.ps1 [-Qwen]
```

## Optional power-ups
- **ElevenLabs:** connect the ElevenLabs connector in your agent (best), or set `ELEVENLABS_API_KEY`. The free tier is 10k credits a month: roughly one 30 s film's voice and music.
- **Transcription:** local faster-whisper works out of the box (`small` for English, `large-v3` ≈ 3 GB for other languages, downloaded on first use). If you'd rather not download, connect a transcription connector (ElevenLabs, WhisperAI) or bring your own SRT/VTT. An NVIDIA GPU is used only when its CUDA libraries are installed; otherwise it runs on CPU automatically.
- **Stock b-roll (footage mode):** free keys from [Pexels](https://www.pexels.com/api/) and/or [Pixabay](https://pixabay.com/api/docs/). Set `PEXELS_API_KEY` / `PIXABAY_API_KEY` as environment variables yourself (e.g. `setx PEXELS_API_KEY "…"` on Windows), and never paste keys into chat. Without them Manzar uses your own footage or builds the shot as motion graphics.
- **Qwen3-TTS:** `setup -Qwen` / `--qwen`. An NVIDIA GPU with 6 GB or more is recommended. Older cards (Pascal or Turing) run in float16 automatically.
- **Offline rendering:** films load Google Fonts, GSAP and Three.js from CDNs. To render offline, download those files next to the film and point the `<link>`/`<script>` tags at them.

## Updating
`git pull` in the repo, then re-run the installer. Your learnings (`~/.claude/skills/manzar/learnings/preferences.md`, `projects.md`, `films.md`) are kept, because the installer never overwrites `learnings/`.

## Uninstall
Delete the `manzar*` folders in `~/.claude/skills` and `~/.agents/skills`, the command files listed above, and `~/.cache/manzar`.

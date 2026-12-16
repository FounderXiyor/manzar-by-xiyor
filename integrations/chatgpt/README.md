# Manzar as a ChatGPT GPT (chatgpt.com)

ChatGPT on the web runs in a sandbox (no browser engine, no ffmpeg, no internet for scripts), so this edition **plans and builds**
the film (research, 3 concepts, script, voice/music/SFX plan, and the ready `index.html` + `film.json`) but does not render the MP4.
Render it with the full skill: Claude Code `/manzar`, Codex `$manzar`, Gemini CLI or Cursor → "render this film".

## Create the GPT
chatgpt.com → Explore GPTs → Create → Configure:

| Field | Value |
|---|---|
| Name | Manzar |
| Description | AI video director: any URL, brand or idea → a cinematic film plan and ready-to-render film page |
| Instructions | paste all of `INSTRUCTIONS.txt` (≈4,600 of 8,000 characters) |
| Conversation starters | `/manzar 30s promo for mybrand.com` · `/manzar reel about my business` · `/manzar help` |
| Knowledge (up to 20 files) | from `skills/`: `manzar/references/` mistakes, intake, engine, formats · `manzar-brand-film/references/` analysis, brand-voice, ideation, decision-matrix, story-shapes, script, voice, page-recipes · `manzar-sound/references/` music, speech-mix · `manzar-captions/references/` caption-design · `manzar-audit/references/` qa · `manzar-teaser/references/teaser.md` · `manzar/templates/` film.html, STYLE-BRIEF.md · `manzar/USAGE.md` (20) |
| Capabilities | Web Search ✓ · Code Interpreter & Data Analysis ✓ |
| Profile picture | `skills/manzar/assets/brand/manzar-icon.png` |

## ChatGPT desktop app / Codex
No upload needed: run `install.ps1` / `install.sh` from the repo root. The skills land in `~/.agents/skills/manzar*` and work
with `$manzar …`, including rendering.

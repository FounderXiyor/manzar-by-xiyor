# XIYOR as a ChatGPT GPT (chatgpt.com)

ChatGPT on the web runs in a sandbox (no browser engine, no ffmpeg, no internet for scripts), so this edition **plans and builds**
the film (research, 3 concepts, script, voice/music/SFX plan, and the ready `index.html` + `film.json`) but does not render the MP4.
Render it with the full skill: Claude Code `/xiyor`, Codex `$xiyor`, Gemini CLI or Cursor → "render this film".

## Create the GPT
chatgpt.com → Explore GPTs → Create → Configure:

| Field | Value |
|---|---|
| Name | XIYOR |
| Description | AI video director: any URL, brand or idea → a cinematic film plan and ready-to-render film page |
| Instructions | paste all of `INSTRUCTIONS.txt` (≈4,600 of 8,000 characters) |
| Conversation starters | `/xiyor 30s promo for mybrand.com` · `/xiyor reel about my business` · `/xiyor help` |
| Knowledge (up to 20 files) | from `skills/`: `xiyor/references/` mistakes, intake, engine, formats · `xiyor-brand-film/references/` analysis, brand-voice, ideation, decision-matrix, story-shapes, script, voice, page-recipes · `xiyor-sound/references/` music, speech-mix · `xiyor-captions/references/` caption-design · `xiyor-audit/references/` qa · `xiyor-teaser/references/teaser.md` · `xiyor/templates/` film.html, STYLE-BRIEF.md · `xiyor/USAGE.md` (20) |
| Capabilities | Web Search ✓ · Code Interpreter & Data Analysis ✓ |
| Profile picture | `skills/xiyor/assets/brand/xiyor-mark.png` |

## ChatGPT desktop app / Codex
No upload needed: run `install.ps1` / `install.sh` from the repo root. The skills land in `~/.agents/skills/xiyor*` and work
with `$xiyor …`, including rendering.

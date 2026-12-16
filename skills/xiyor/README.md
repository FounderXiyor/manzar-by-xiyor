# xiyor: the core skill (director + engine)

The director that every XIYOR job starts with. It reads your taste and the known-mistakes list, checks the machine, picks the specialist skills a job needs, and runs the pipeline from research to a verified MP4.

## What's inside
| Folder | Contents |
|---|---|
| `SKILL.md` | commands, routing to the specialist skills, the P1–P10 pipeline, hard rules, learned rules |
| `scripts/` | every tool, run through `python scripts/run.py <tool>` (it picks the private venv and Node, and forces UTF-8) |
| `templates/` | `film.html` (the render engine page) and `STYLE-BRIEF.md` |
| `references/` | `mistakes.md` (by video type), `engine.md`, `formats.md`, `intake.md`, `lessons.md` |
| `assets/` | brand mark, fonts list, the generated SFX kit |
| `learnings/` | your taste (private, git-ignored) and shareable lessons |
| `agents/openai.yaml` | Codex / ChatGPT display metadata |

## Main tools
| Area | Tools |
|---|---|
| Understand | `scan_project`, `crawl_site`, `capture_site`, `analyze_footage`, `analyze_reel`, `fetch_media`, `brand` |
| Words | `words` (local Whisper, any language), `transcript` (import SRT/VTT/Scribe JSON, snap, check), `retakes` (burst-level scan, joints) |
| Build | `new_film`, `render` (snap/export, auto workers), `sheet`, `matte`, `captions`, `broll`, `rough_cut` |
| Sound | `place_vo`, `music`, `mix` (stem report and phone preview), `qa_audio` |
| Deliver | `qa_film`, `encode` (gap, stale-mix, black-frame and locked-file guards), `verify` (checks the final MP4) |
| Setup | `setup.ps1` / `setup.sh`, `doctor`, `learn` |

## Commands
`/xiyor <request>` · `edit` · `captions` · `autopilot` · `audit` · `verify` · `music` · `teaser` · `setup` · `doctor` · `voices` · `login` · `fix` · `learn`

---
Part of **[XIYOR](../../README.md)**. Install all skills with `install.ps1` / `install.sh` from the repo root. This skill runs on the core [`xiyor`](../xiyor) skill's tools, so keep both installed.

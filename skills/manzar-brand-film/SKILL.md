---
name: manzar-brand-film
description: Make a cinematic film ABOUT something, such as a website, product, app, code project, company, person or idea. It crawls and reads every source, extracts the brand voice, invents a fresh concept, writes and voices the script, and builds motion graphics with real footage. Covers launch films, promos, ads, explainers, brand films, product demos and pitch videos. Use for "make a promo for mysite.com", "launch video for this repo", "brand film for my company", "explainer for X". Runs on the manzar core skill.
license: MIT
metadata:
  author: XIYOR
  version: "2.0.0"
---

# Manzar · Brand film, promo, launch film, explainer

A film **about** a subject, built from what is true about it. Every fact comes from a source; every film gets a new idea.

**Engine:** the sibling `manzar` skill. **S** = `../manzar/scripts`; run tools as `python S/run.py <tool> …` with the absolute path. First do the core Boot (`../manzar/SKILL.md`): `learn show`, read `../manzar/references/mistakes.md` (*Every video* and *Brand film*), then `doctor`.
Also read: `../manzar-sound/SKILL.md`, `../manzar-audit/SKILL.md`, and `../manzar-captions/SKILL.md` if it's captioned.

## Workflow
| Phase | Do | Reference |
|---|---|---|
| **P1 Understand** | `scan_project`, `crawl_site --max 30` (read `coverage.txt`), `capture_site` on 1–3 pages, `analyze_reel` for references, then `brand` → `brand.json` and `brand.md`. | `references/analysis.md`, `references/brand-voice.md` |
| **P2 Ask** | Pronunciation always. Goal, format, length, CTA and music only if the sources don't settle them. | `../manzar/references/intake.md` |
| **P3 Concept** | `learn recent`, then 3 concepts from 3 families, scored. Pick one; fill in `STYLE-BRIEF.md` (through-line, palette, two kinds of transition, one special moment, rundown). **No Three.js by default.** | `references/ideation.md`, `references/decision-matrix.md`, `references/story-shapes.md` |
| **Style frames** | 2–3 stills of the look. Get a yes before the full build. | |
| **P4 Script** | In the brand's words, within the word budget, with one silence beat and a `pronounce` map. | `references/script.md` |
| **P5 Voice** | Provider ladder; estimate credits; one take; `words` each take; voice FX. | `references/voice.md` |
| **P6 Build** | `new_film film --format 16x9 --duration 30 --brand analysis/brand.json`. Scenes from recipes. Snap, sheet, look after each section. | `references/page-recipes.md`, `../manzar/references/engine.md`, `references/threejs.md` (only if 3D was agreed) |
| **P7 Sound → P10** | `../manzar-sound`, `../manzar-audit`, then offer `../manzar-teaser`. | |

## Never
- Put a claim, number, client name or quote on screen without a source you read.
- Reuse a past film's concept, through-line, signature moment or look.
- Make slides: a film needs a through-line, camera moves and depth layers.
- Use 3D because it's available. Motion graphics and 2.5D come first.
- Leave black or empty backgrounds behind type or objects.

## Always audit
- Facts vs sources.
- Every word or stat appears when it's spoken.
- The silence beat is really silent.
- The first frame works as a thumbnail; the last frame lands.
- `verify` on the MP4.

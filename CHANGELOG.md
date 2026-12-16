# Changelog


## 2.0.0 (2026-12-16): XIYOR's video director is now **Manzar**
Manzar (منظر, "MUN-zur": *scene*, *view*) is the new name of the skill. XIYOR stays the maker: **Manzar by XIYOR**.
- **Commands:** `/manzar` (Claude Code, Gemini CLI, Cursor) and `$manzar` (Codex, ChatGPT desktop). Skill folders are `skills/manzar` and `skills/manzar-*`; the cache is `~/.cache/manzar`; `MANZAR_WHISPER_DEVICE` (the old `XIYOR_WHISPER_DEVICE` still works). The repo is `FounderXiyor/manzar-by-xiyor`; the old URL redirects.
- **Upgrading keeps everything.** The installers copy your `learnings/` (preferences, projects, films) from the old `xiyor` skill, move downloaded models, voices and browser sessions from `~/.cache/xiyor`, and retire the old skill folders and command files to `~/.cache/manzar/retired-xiyor` (moved, never deleted). Only the Python environment is rebuilt by setup.
- **`qa_audio` measures a planned silence exactly.** It used half-second blocks, so a short silence beat (under ~1 s) picked up the speech just before it and warned falsely.

## 1.7.1 (2026-12-16): fixes
- **Reinstall keeps the SFX kit.** `install.ps1` and `install.sh` mirror each skill but no longer delete the generated `assets/sfx/*.wav`, so a reinstall with `-NoSetup` / `--no-setup` leaves `doctor`'s `sfx-kit` check green. `learnings/` and `scripts/node_modules` are still kept.
- **`--help` never does work.** `capture_site`, `crawl_site`, `fetch_media`, `render` and `qa_film` print their usage and exit 0 on `-h`/`--help` (even before setup installs puppeteer), and `capture_site`/`crawl_site` reject a first argument that isn't an http(s) or file URL. The Python tools that used to treat `--help` as a path (`brand`, `new_film`, `make_sfx`, `scan_project`, `doctor`, `mix`, `place_vo`, `qa_audio`, `encode`, `sheet`, `contour`, `matte`, `music_bed`) now print their usage instead.
- **`brand --site` accepts a single captured page.** It takes `crawl_site`'s `site.json`, a `capture_site` `page.json` (one page, with its `shot-NN.png` stills), or a folder holding either. When no name is given or found, it takes the brand name from the logo (alt text, aria-label or SVG text), then from the page titles (the part matching the domain, else the part shared by most titles, else the first). `capture_site` now records the logo's alt text.
- **`scan_project --exclude`.** Repeatable; skips folders by name, relative path or glob (`--exclude backups --exclude "tools/*"`) so unrelated folders don't pollute `project.json` or the brand voice. Excluded patterns are listed in `project.json`.
- **Brand font names are cleaned before use.** `new_film` turns self-hosted build names into the real family (`Inter Variable`, `Inter VF` → Inter, next/font `__Inter_a1b2c3` → Inter) for the Google Fonts link and the CSS variables; mono families go to the mono slot only, and the brand's own body font (even Inter or Roboto) is used for text. `qa_film` now reports a font that never loaded as an ERROR even when no `@font-face` was declared for it at all (a wrong Google Fonts name used to pass).

## 1.7.0: seven skills, talking-head lessons, verified delivery
**Repo layout:** XIYOR is now split like a studio. One core skill (`skills/xiyor`: the director, engine, tools and memory) and six specialists: `xiyor-brand-film`, `xiyor-talking-head`, `xiyor-captions`, `xiyor-sound`, `xiyor-audit` and `xiyor-teaser`. Each has its own `SKILL.md` and `README.md`. The repo is also a Claude Code plugin marketplace (`.claude-plugin/`), and the installers copy every skill.

**Known mistakes by video type:** `references/mistakes.md` lists what to avoid, check and ask for every kind of video. Boot reads it on every run.

**Talking head:**
- asks where the transcript comes from (your SRT/VTT, a connector, or local Whisper);
- new `transcript` tool (import SRT, VTT or ElevenLabs Scribe JSON, snap to speech onsets, check coverage);
- `words` takes any language and model, with `--prompt` terms;
- new `retakes` tool (burst-level scan for false starts, and a joints-in-silence check);
- breathing-room rules;
- new b-roll guide (Wikimedia API, contact sheets, right-place checks, living photos, sensitive depiction).

**Whisper hardening:**
- audio is decoded with ffmpeg;
- one model per machine at a time (a lock);
- the model is loaded once and reused;
- the GPU is used only when its libraries load (a failed GPU attempt used to crash the CPU retry with `mkl_malloc`);
- word starts after pauses are snapped to the real onset.

**Sound:**
- `mix` reports voice vs music in the full, phone and speech bands and writes a phone-speaker preview;
- `qa_audio` flags a stale mix, a mix-length mismatch, and music too loud or too quiet for a phone;
- new `speech-mix.md`.

**Captions:** script and language rules (RTL, romanized, bilingual), honorifics, contrast over bright areas, card spacing. Pill chips are no longer the default list device.

**Delivery:**
- `render` uses auto workers and warms up before each worker's first frame;
- `encode` stops on missing frames (and prints the ranges to redo), repairs a black frame 0, refuses a stale or wrong-length mix, and writes `-v2` when the output is locked;
- new `verify` checks the MP4 itself: lengths, black or frozen frames, loudness, words heard vs captions (or timing when the scripts differ), phone intelligibility, and transition frames.

**Repo:** a new minimal README with the official XIYOR logo and mark (`skills/xiyor/assets/brand/`) and three quiet animated diagrams in light and dark versions (`assets/readme/`), and a Memory section.

**Intake:** style frames before the full build; questions on caption script, where it's watched, music type, and what must never be shown.

## 1.6.0 — 2026-12-15
- **No 3D by default.** Films are built from motion graphics (GSAP/CSS, 2.5D parallax, masks, light sweeps, kinetic type) and real footage. Three.js is used only when the user asks for 3D, or when a concept cannot work without it and the user agrees (`SKILL.md` P3/P6, `references/decision-matrix.md`, `references/ideation.md`).
- **`qa_film`** now waits for footage to load (`clipsReady()`) before judging it, as the renderer does, so it no longer reports false "not decodable" errors.
- New lesson: overlays above footage need an explicit z-index; a GSAP filter tween from `none` passes brightness through 0 (use `fromTo`).

## 1.5.0 — 2026-12-15
- **Designed captions**, built from frame-by-frame research of professional talking-head edits (`references/caption-design.md`):
  - one hero word per line, picked from meaning and from how hard the speaker stresses it;
  - small words aligned to the hero (Z-lockups: top-right → **HERO** → bottom-left, or mirrored);
  - devices chosen per line by `--style director`: lockup, **depth** (the word sits behind the speaker's head), flank (contrasts either side of the face, angled in 3D), cascade, label, orbit (a build-up around the head) and quiet;
  - a quiet/loud rhythm; never the same loud device twice in a row;
  - looks: `bold`, `editorial`, `documentary`, `clean`, or a brand look.
- **`matte`:** a per-frame person cut-out (Robust Video Matting, ONNX, on CPU). It writes a VP9 alpha webm plus a head track (crown, chin, width) and the brightness behind the head. The engine's `subject(base, fg)` stacks it as footage → text → person → front text.
- **Face-safe placement:** text never covers the face. Lockups move below the chin or into the headroom above it, and stay inside the platform-safe band.
  - Depth words are sized to at least 2.4× the head width and sit with about 58 % above the crown.
  - The depth ink switches to dark on bright backgrounds.
  - Depth only happens while a person is actually on screen.
- **Fonts:** caption fonts are loaded and awaited before any frame renders.
- **QA:** a designed lockup counts as one block, so its words may touch, while collisions between separate pieces are still caught.

## 1.4.0 — 2026-12-15
- **Footage mode** (`/xiyor edit`):
  - `analyze_footage`: transcript, fillers, retakes, pauses, loudness, shots, full frame coverage, **burned-in text detection**, and a first edit plan.
  - `rough_cut`: clean cut with click-free joins, remapped word timings and a cut map.
  - Engine helpers `footage()`, `broll()`, `punch()`, `lowerThird()`, `callout()`, `numberPop()`; a dialogue track in the mix with light clean-up.
- **Stock b-roll:** `broll search/get` (Pexels and Pixabay with free API keys), thumbnail sheets to choose from, and a license log.
- **Captions:**
  - 8 styles (karaoke, pop, kinetic, clean, boxed, highlight, typewriter, minimal), drawn frame-exact by the engine.
  - Match a reference reel's style with `--style-json`; avoid burned-in text; reel-safe positions; `.srt`/`.vtt`.
- **Music choice:** the user's own track (`music analyze/fit/grid`: bpm, beats, bars, sections, hits; place the big hit exactly), a described taste turned into an ElevenLabs prompt and a free bed (`music taste`), or none.
- **Sub-agent audit** (`references/audit.md`): 4 independent auditors (picture, captions and sync, sound, facts and brand), run in parallel where sub-agents exist, with fix-and-re-audit until clean, written to `AUDIT.md`.
- **Autopilot:** fully autonomous runs that ask only pronunciation and anything costly, and log every decision.
- **Fixes:**
  - QA catches more text overlaps.
  - Lower thirds avoid the caption line.
  - The launcher forces UTF-8 (Windows consoles no longer crash on IPA or arrows).
  - Fallback palettes and fonts vary per film.

## 1.3.0 — 2026-11-30
- **New idea every film.**
  - `references/ideation.md`: mine the subject, then draft 3 concepts from 16 families, each with a borrowed form and a creative constraint. Score them and reject generic or repeated ones.
  - `learn film` saves each delivered film's fingerprint; `learn recent` is read before ideation, so concepts, through-lines, signature moments and looks never repeat.
- Removed the bundled example films and every reference to them, so nothing nudges the skill toward copying a past structure. `page-recipes.md` is now a generic technique library.
- "One hero object" is no longer a law. A film needs a *through-line* (object, continuous camera move, type system, colour or sound motif) chosen fresh from the subject.
- The 3D template's sphere is now a hidden placeholder, to be replaced with the concept's own object.

## 1.2.0 — 2026-11-30
- `fetch_media` is smarter for YouTube and long videos:
  - `--section a-b` downloads only part of a video, `--subs` grabs captions, `--items` takes playlist entries, and `--max-height` caps resolution.
  - Node is used as yt-dlp's JS runtime, and setup installs `yt-dlp[default]`, which includes the challenge solver.
- Fixes:
  - Caption errors (YouTube HTTP 429 on auto-translated tracks) no longer abort the video download; captions now come in a separate, non-fatal pass.
  - "Login required" is reported only on real login, rate-limit or private signals.

## 1.1.0 — 2026-11-30
- `fetch_media.cjs`: social links (Instagram, TikTok, X, Facebook, LinkedIn, YouTube, Threads, Reddit, Pinterest, Vimeo) fetched through ordered routes: public → the user's own session in XIYOR's browser profile → cookies file → browser cookies (with OK) → in-session capture. LOGIN_REQUIRED exit code with one clear question instead of stalling on a login page. `--login`, `--status`, `--logout`.
- `analyze_reel` uses it automatically; `/xiyor login <platform>` command; doctor shows sessions and yt-dlp freshness.

## 1.0.0 — 2026-11-30
First public release.
- Standalone pipeline: analyze → intake → concept → script → voice → picture → sound → QA → render → learn.
- Analyzers: `scan_project`, `crawl_site` (multi-page with coverage list), `capture_site` (hero + eased scroll, inner scrollers, popup guard), `analyze_reel` (every shot + full frame coverage + cadence + transcript), `brand` (palette from pixels, tone, vocabulary, facts with sources, pronunciation list).
- Voice: ElevenLabs connector/API, Qwen3-TTS (Ryan, instruct, voice design), Kokoro; pronunciation map (IPA / spelling); one-take slicing with `place_vo`; character FX presets (hacker, radio, deep, ghost, robot) + custom parameters.
- Engine: one HTML template for 16:9 / 9:16 / 1:1 / 4:5 with text doors, transitions, camera, hero helpers, counters, footage clips and an optional Three.js world; `new_film` scaffolds it from the brand profile.
- Sound: music editing to picture (`contour` + `music.edit`), synthesized music bed fallback, generated SFX kit (27 sounds), loudness mastering.
- QA: `qa_film` (determinism, fonts, footage, text size/clipping/overlap, safe zones, black/frozen frames) and `qa_audio` (overlaps, past-end, edit bounds, SFX, loudness, clipping, dead air, silence beats).
- Learning loop: `learn add|rate|promote` feeds preferences and lessons back into `SKILL.md`.
- Cross-agent install for Claude Code, Codex/ChatGPT, Gemini CLI, Cursor.

# P3 · What to use, decided by the material and the goal

## Render stack (all inside the XIYOR engine: one HTML page, GSAP timeline, frame-exact export)
**Default: no Three.js.** Motion graphics (GSAP/CSS, 2.5D) plus real footage cover almost every film. 3D is opt-in: the user asks for it, or the concept is impossible without it and the user says yes.

| If the material / brand has… | Use | Why |
|---|---|---|
| a physical, glowing or spatial subject (product, logo mark, material, data, a space) | **2.5D motion graphics**: the user's photos and footage cut into layers with parallax, CSS 3D tilts, masks, light sweeps and a camera push; vector or line drawings of the object | depth without the CG look; Three.js only if the user asked for 3D (`new_film --3d`, `threejs.md`), after a yes |
| a flat, editorial or typographic identity | **CSS/GSAP only** (CSS 3D for flips and cards) | faster, crisper, on-brand |
| a live website with motion or 3D | **real footage** from `capture_site` (hero.mp4 / scroll.mp4) inside `clip()` layers | their own work is the best b-roll |
| an app or dashboard UI | rebuild the key UI in DOM (cards, lists, counters) + real screen captures | rebuilt UI animates cleanly; captures prove it's real |
| a CLI, library or backend | real terminal output + code type-on + diagrams of the mechanism | proof beats decoration |
| only words (no assets) | kinetic typography + one hero shape from the name or logo + texture | never empty: two background layers minimum |
| photos of people or products (user-supplied) | cut-out portraits (background removed) with parallax, product on a turntable feel | keep faces untouched; no AI faces |
| a reference video to match closely | **rebuild its structure** (shot list from `analyze_reel`), reskinned with the user's brand | rhythm yes, footage/music/logos no |

**Other engines, only when asked:**
- **Remotion / React + Framer Motion:** the user wants a React codebase or programmatic variants (100 personalised videos). Port the scenes; keep XIYOR's script, voice and mix.
- **Blender / After Effects:** when they will hand the project to a human motion designer.

The default is always the XIYOR engine, because it renders deterministically and passes QA.

## Concept
Use `ideation.md`: 16 concept families, borrowed forms and creative constraints. Draft 3 cards from 3 different families, score them, and check them against `learn recent`. This file only decides which render stack fits which material.

## Transitions (at least 2 kinds per film, at least 1 with depth; push-through and light leak at most once each)
whip + directional blur · hard cut on a beat · object-carried wipe (the hero fills the frame) · shape mask reveal · iris from the hero · 3D flip · camera push-through · rack focus · match cut (3D object → real footage) · flash.

## Voice provider ladder
ElevenLabs connector (MCP tools) → ElevenLabs API key → Qwen3-TTS local (GPU) → Kokoro local. See `voice.md`. Tell the user which one and why in one line.

## Music ladder
ElevenLabs music (connector or API) → a track the user provides (they must own or license it) → `bed` synthesized in `film.json` (always available, license-free). Generated music always gets edited to the picture.

---
name: xiyor-teaser
description: Cut a 9:16 vertical teaser (15–25 s reel, Short or TikTok) from a finished XIYOR film, reusing its palette, fonts, footage, voice take and score, so it costs no new credits. It hooks in under 1 s, uses a word-slam montage, a silence beat, a reveal, a feature sizzle and a logo slam with CTA, all inside reel safe zones. Use for "make a reel version", "vertical teaser", "cut-down for Instagram/TikTok/Shorts". Runs on the xiyor core skill.
license: MIT
metadata:
  author: XIYOR
  version: "1.7.1"
---

# XIYOR · Vertical teaser

**Engine:** the sibling `xiyor` skill. **S** = `../xiyor/scripts`; run tools as `python S/run.py <tool> …` with the absolute path. Boot: `learn show`, read `../xiyor/references/mistakes.md` (*Every video*).

## Workflow
1. `new_film film/teaser --format 9x16 --duration 20 --brand analysis/brand.json`, and point asset paths at `../assets/`.
2. Build the shape in `references/teaser.md`: hook < 1 s, montage, silence, reveal, sizzle, proof, logo and CTA. **Re-lay out** for 9:16; never just crop the 16:9.
3. Use the safe zone in `../xiyor/references/formats.md` (key text y 260–1480; nothing in the right 160 px below y 1300; clear of the top bar).
4. `mix film/teaser/film.json` reuses the take and score. Put the biggest hit on the last montage word.
5. `qa_film`, `qa_audio`, then `render export`, `encode`, and `verify <teaser.mp4> --film film/teaser/film.json`.

## Never
- Spend new credits (voice or music) on a teaser unless the user asks.
- Put text where the reel UI covers it.

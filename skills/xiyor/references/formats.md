# Formats, safe zones, exports

| Format | Stage | Use | Safe zone for key text | Min text |
|---|---|---|---|---|
| `16x9` | 1920×1080 | YouTube, website hero, LinkedIn, pitch | inside 96 px margins | 28 px |
| `9x16` | 1080×1920 | Reels, TikTok, Shorts, Stories | y 260–1480; nothing in the right 160 px below y 1300 (buttons); bottom 20 % is caption/UI | 40 px |
| `1x1` | 1080×1080 | feed posts, ads | 80 px margins | 32 px |
| `4x5` | 1080×1350 | Instagram/Facebook feed | 80 px margins; bottom 12 % is UI | 36 px |

- `new_film --format 9x16` sets the stage. `render.cjs` and `qa_film.cjs` read the size from the page.
- **Platform UI:** Reels/TikTok/Shorts put the account name and caption at the bottom, buttons on the right and a top bar of about 120 px. Logos, captions and key text stay out of all three. Before delivering, look at a frame with a UI overlay mock in mind.
- **Reels:** hook in under 1 s, captions on (they autoplay muted), 15–25 s, the first frame works as a thumbnail, and the last frame loops into the first.
- **Encode:** `encode <film dir> <out.mp4> [fps] [crf]` gives H.264 High, yuv420p, faststart and AAC 256k. CRF 15 is the default; use 18 for social, where platforms re-encode anyway.
- **Loudness:** −14 LUFS integrated, true peak ≤ −1 dBTP (YouTube, Instagram, TikTok and Spotify all normalize around −14). For speech over music, also judge the music against the voice on a phone speaker (`../../xiyor-sound/references/speech-mix.md`).
- **Same film, other formats:** don't just crop. Re-lay out the scenes for the new stage (a copy of the page with new positions), reuse the voice placement and mix, and run QA again for the new safe zones.

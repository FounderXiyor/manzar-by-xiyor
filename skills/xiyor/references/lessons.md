# Lessons already paid for

## Creative
- **The first attempt was a 13-scene HyperFrames slideshow, and the user rejected it.** What worked: a clear through-line, real footage, words timed to the voice, a silence beat, and one special moment. The *form* of those must be new in every film (see ../../xiyor-brand-film/references/ideation.md). Slides that fade in and out read as PowerPoint.
- **Use references for rhythm, not skin.** Copy cut cadence (0.3–0.5 s in montages), silence, and where words sit in negative space. Never copy a reference's palette, font or layout.
- **Facts only.** Every number on screen came from the real test output (35 checks, races=0, the PIDs). Hospital names came from the app's constants.
- **One emphasis color per line at most.** Red on busy footage needs a brighter tint (#FF6B70) and a dark radial "pocket" behind the text.
- **On-screen headlines echo the voice and don't transcribe it.** Two text levels at most: headline + UI/label.

## Narration
- One continuous take beats per-line takes, because the delivery, room tone and pacing match. Then slice it with `place_vo.py`.
- eleven_v4 reads "11:47 p.m." correctly, and tags like `[intense]`, `[softly]` and `[long pause]` shape the beats.
- Whisper can hallucinate a leading word ("The 11:47"). Compare the takes' transcripts and pick the clean one.
- Free tier: 10,000 credits/month. Two takes of 150 words ≈ 1,930; a 68 s score ≈ 900. Always run `estimate_only` first.
- Never call a generate tool again to "retry". It charges again. Poll with `creative_get_generations`.

## Music
- Generated music ignores timing requests. Measure it with `contour.py` and **edit** it (film.json `music.edit`). Hits that land on word slams feel intentional, while a random structure feels like stock music.
- Mute the music fully for the pre-pivot silence beat (`silence`). The SFX drop to 15 % there.
- Duck the music about 7 dB under the voice. Loudness-normalize the final mix to −14 LUFS.

## Page / rendering
- `split()` must keep `<span class="em">` and `<br>`, because the stock splitter throws markup away. Make spaces plain text nodes so wrapping only happens at `<br>`.
- Initial state lives in CSS (`opacity:0`). Use `immediateRender:false` on fromTo tweens, or elements flash on frame 0.
- Text that changes per frame (counters, ranks, scores, readouts) is computed in `render(t)` from t. `tl.set` textContent does not reverse when scrubbing.
- SVG `marker-end` arrowheads show even while the stroke is dash-hidden. Set opacity 0 until the line draws.
- Elements meant to sit above a sibling scene must live inside that scene. A later sibling with its own stacking context covers them (the "COMPATIBLE" pill hid behind the cell SVG).
- CSS `mask` on a video with a drop/logo SVG data URI makes a great reveal. Tween a CSS variable (`'--m'`) for the mask size, and keep the hero element's scale in sync so the edges match.
- A filled-object wipe has to cover the corners. Compute the scale and y so the shape's round part reaches all four corners (scale≈18 for a 200 px drop).
- When a push-through (`camThrough`) follows a `breathe`, end the breathe before the push starts. Overlapping rig tweens jump.
- Footage seeks need short GOPs (`-g 6`). Otherwise frames lag behind the timeline during export.
- Render with system Chrome via puppeteer-core and `--use-angle=d3d11` on Windows. File URLs work, so no server is needed. Use `pathToFileURL`, and don't hand-build `file:///` strings.
- 3 export workers ≈ 3× faster. 4,080 frames took about 12 min.

## Windows shell traps
- Git Bash may not have ffmpeg on PATH while PowerShell does (winget Links). Prefix the PATH refresh shown in SKILL.md.
- Bash heredocs mangle `\\` inside JS/Python. Write files with the Write tool instead.
- faster-whisper's PyAV decode breaks on Windows. Always decode with ffmpeg to f32le 16 kHz (words.py does this).
- ffmpeg `drawtext` segfaults without fontconfig. sheet.py tiles without labels; frames are in time order.
- Run Python on downloaded media with `-I`, and keep scripts outside the download folders.

## Teaser (9:16)
- `place_vo.py` segments run to the next segment's first word by default. When a teaser skips lines, give a 4th "last word", or the skipped speech comes along. The script warns when a phrase runs past a sentence end.
- Whisper glues tokens like ".47pm." together. Match on the glued form ("47pm").
- Landscape stills cover-cropped to portrait show only their middle third. Pin the shot you want under each word slam instead of trusting the cut cycle.
- Cards re-sorting in a narrow frame cross each other. Slide the new top card in from the side while the others step down.

## Website capture (XIYOR)
- Many sites scroll an inner container (`#main-scroll-container`, snap sections), not the window: document height = one screen. capture_site finds the real scroller and turns scroll-snap off.
- Popups arrive late (newsletter modal ~10 s in, consent bar re-shown). A one-time dismissal is not enough; the guard sweeps every 250 ms and hides them locally. It never accepts or subscribes.
- Hero 3D scenes on sites can take 10+ s to assemble. Look at the hero recording across its whole length before choosing an in-point (one site's 3D emblem took about 12 s to assemble).
- Computed CSS colors come back as `lab()`/`oklab()`. Sample the brand accent from the stills' saturated pixels instead.
- `waitUntil:'networkidle0'` never settles on pages with streaming video or sockets. Load, then wait for `OPENER.ready`.

## Voice
- Brand names: always ask how they're said, then write IPA in the script. One brand name was read as separate letters in one take and as an unclear word in the other, which cost a full re-record.
- ffmpeg filter graphs can't read `[0:a]` twice. Use `asplit` before parallel chains (the hacker whisper double).

## Three.js
- ACES tone mapping + strong bloom turned a saturated glowing object into a white blob. Use NoToneMapping, colors below 1, bloom ≤0.9, and a pure-black clear color.
- Seed all randomness: export workers each load the page.
- A `tl.set` that dims an element while its staggered entrance tween is still running gets overwritten when that tween finishes. Schedule the set after the entrance ends.

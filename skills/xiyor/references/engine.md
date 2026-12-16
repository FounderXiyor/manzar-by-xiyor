# P6 · The XIYOR film engine (templates/film.html)

A film is one HTML file that plays in a browser and renders frame-exact to MP4. `new_film` creates it from the template with the brand's palette, fonts, format and duration filled in. You write five blocks: `CSS`, `SCENES`, `TIMELINE`, `RENDER` and `CLIPS`, which are marked in the file.

## The contract (QA enforces it)
- **One clock:** `tl` (a GSAP timeline) with **absolute seconds**: `tl.to(x, {...}, 12.4)`, never `"+=0.3"`. `render(t)` receives `t = tl.time()`.
- **Nothing random or wall-clock at render time.** Use the seeded `rng()` at setup; drive motion with `Math.sin(t*…)`.
- **Initial state in CSS** (`.scene{opacity:0}`, `.ch{opacity:0}`), and `immediateRender:false` on `fromTo`.
- **Per-frame text is a function of t:** counters via `counter(sel, t0, dur, from, to, fmt)`; clocks and ranks in `render`.
- **Footage only through `clip(video, {at, in, rate})`**, so the video follows the timeline, not its own clock. Encode clips with H.264, yuv420p, `-g 6`.
- `window.OPENER = {tl, DURATION, W, H, FORMAT, seek, seekFrame, ready, clipsReady}` is what `render.cjs` and `qa_film.cjs` use.

## Toolbox in the template
| Group | Tools |
|---|---|
| Text entrances (pick by meaning; never the same twice in a row) | `inUp` · `inDown` · `inLeft` · `inRight` · `inDepth` · `inMask(…,{from})` · `inWords` · `typeOn` |
| Text exits | `outUp` · `outDown` · `outLeft` · `outDepth` |
| Emphasis | `<span class="em">word</span>` (one per line) · `glitch(el, at)` |
| Transitions | `whipOut/whipIn` · `iris(el, at, x, y)` · `rack(out, in, at)` · `flip3d(out, in, at)` · `flash(at)` · `sweep(at)` (light leak, once) · `camThrough(atCut, {oOut})` (push-through, once) |
| Camera | `breathe(a, b, {z1, origin})` across calm stretches (never overlapping a `camThrough`) |
| Worlds | `toPaper(at)` / `toDark(at)`: swap the background behind a transition |
| Through-line object (DOM) | `hset(at, {x, y, scale, autoAlpha})` / `hto(at, {…}, dur, ease)`: x/y = centre on the stage, scale 1 = 200 px |
| Through-line object (3D) | tween the state `S` (`heroX, heroY, heroS, heroO, energy, camZ, dust, net, netDraw, bloom`), e.g. `tl.to(S, {camZ: 1.8}, 3.5)` |
| Helpers | `T('#id')` returns `[chars, el]` after splitting, keeping `.em` spans and `<br>` · `show/hide(el, at)` |

## Craft laws (what separates a film from a slideshow)
1. **A through-line.** Something holds the film together: an object changing roles, one continuous camera move, a type system, a colour, a sound motif. Choose it fresh from the subject (`../../xiyor-brand-film/references/ideation.md`). A cut between unrelated slides is the #1 failure.
2. **At most two text levels on screen** (headline + label). Sentence case. Weight 500–700. No full stops on titles, except deliberate ones.
3. **Every scene moves:** camera breathe, a drifting background, a live counter or footage. QA warns on more than 2.5 s of frozen picture.
4. **Backgrounds have at least two layers** (gradient + glow + grain + vignette). Never flat.
5. **Text appears when it is said**, within ±0.15 s of its anchor word.
6. **Readable:** ≥28 px at 1080 (≥30 for body labels), held ≥0.6 s (montage words excepted), with contrast pockets behind text on footage.
7. **Transition variety:** at least 2 kinds and at least 1 with depth; push-through and light leak at most once each.
8. **One special moment** people would screenshot: a match cut, a mask reveal, the hero becoming the logo.
9. **The ending earns the logo:** the through-line resolves into the mark, then the wordmark, tagline and CTA, then a fade or loop point.

## Working loop
Write one section, `render snap film/index.html 4.2,5.1,6.8 …`, `sheet film/snaps film/sheet.jpg`, **look**, fix, repeat. Snap the moments just after entrances, mid-transitions, and every counter's start and end. Debug in a browser with `index.html?debug=1` (scrub bar, Space, R, H).

## Pitfalls already paid for
- A `tl.set` that dims an element while its staggered entrance tween is still running gets overwritten when that tween ends. Schedule it after the entrance.
- SVG `marker-end` arrowheads show while the stroke is dash-hidden. Hide the element until it draws.
- Elements that must sit above a later sibling with its own stacking context (3D, filters) belong inside that sibling.
- When the same `<video>` file is used twice at different in-points, use two `<video>` elements.
- Landscape stills cover-cropped to portrait show only their middle third; choose crops deliberately.

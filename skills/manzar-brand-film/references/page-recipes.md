# Technique library

These are building blocks, not a structure to copy. Combine them in service of the concept card from `ideation.md`. If a film starts to resemble a past fingerprint (`learn recent`), swap the technique.

## Picture
| Technique | How (template helpers in brackets) |
|---|---|
| Through-line object | One element outside the scenes, above them [`#hero`, `hset`, `hto`]. It changes role per beat, or hand off to a look-alike when it must deform. |
| Locked words over hard cuts | `.shot` layers cut with `tl.set` on a cadence array, each shot drifting slowly. Words enter in about 0.35 s with a colour-split `glitch()` and a 0.14 s `flash()`. |
| Shape mask reveal | A video or scene layer with CSS `mask` of the brand shape (an SVG data URI). Tween a `--m` size variable from small to about 6000 px with `expo.inOut`. |
| Through-line wipe | The object scales up to cover the frame (check that all four corners are covered), the background swaps behind it (`toPaper`/`toDark`), and it shrinks into its next role. |
| One continuous take | No cuts. A long camera path (tween `rig` origin and scale, or `S.camZ/camX` in 3D) through stacked depth layers, with scenes placed along the path. |
| Data as landscape (3D, only if 3D was asked for) | Instanced bars or displaced terrain driven by real numbers; the camera flies over; labels projected from 3D to DOM each frame. |
| Blueprint → real | An outline/edge version of a scene (CSS `filter` or an edge shader) crossfaded or wiped into the textured version or real footage. |
| Interface as stage | Rebuilt UI (cards, lists, counters) at large scale. The camera moves between panels; a cursor element performs actions on beat. |
| Typographic film | Only type: `split()` letters assemble, break and re-flow. Weight and size changes on beats; the last word becomes the wordmark. |
| Split-screen converge | Two `.scene` halves with their own timelines, `clip-path` dividers that move, merging on the pivot. |
| Macro world | Real stills or footage at 2–4× scale with slow drift, soft-focus edges, light sweeps (`sweep`). |
| Rebuilt live UI | DOM cards positioned by `y` rows. Re-sorts are tweens at the voice times; counters via `counter()`. |
| Mechanism diagrams | SVG shapes with tweened attributes; lines with `pathLength=1` + dash offset. Hide arrowheads until their line draws. |
| 3D flip between worlds | `flip3d(out, in, at)`: the through-line object stays in front and doesn't turn. |
| Match cut into footage | Push the camera into an object (3D `S.camZ`, or `camThrough`), flash, then cut to real footage where the same shape sits at the same screen position, starting zoomed in and settling. |
| Footage card + info column | A video in a tilted card (rotationY 4–10°) with headline, slots or counters beside it. |
| Iris / rack focus / whip | `iris(el, at, x, y)` from a meaningful point · `rack(out, in, at)` · `whipOut/whipIn` with directional blur. |
| HUD over footage | A glass panel, mono readouts computed in `render(t)`, a gauge marker, a tinted vignette. |
| Proof terminal | Real command output lines popping in order; big counters in `render`. |
| End card | The through-line resolves into the logo, then wordmark, tagline and CTA; then a fade or a loop point back to frame 1. |

## Motion grammar
- Choose an entrance by meaning: rising claims `inUp`, arrivals `inLeft/inRight`, revelations `inDepth`, reading pace `inWords`, systems `typeOn`, cuts `inMask`. Never use the same entrance twice in a row.
- Every beat has a camera breath or a moving background; nothing holds still for more than 2.5 s.
- Use at most one push-through and one light leak per film.

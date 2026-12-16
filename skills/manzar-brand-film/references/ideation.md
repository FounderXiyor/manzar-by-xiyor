# P3 · Ideation: a new idea every time

The job is a film nobody has seen before, built from **this** subject's material. Never reuse a structure because it worked last time. Before you draft, run `python S/run.py learn recent`. It lists the fingerprints of the last films (concept, through-line, signature moment, transitions, look). **None of your 3 concepts may repeat any of those elements**, unless the user asked for "the same style as …".

## 1. Mine the subject (10 minutes of real thinking, written down)
From P1, list:
- **Objects and materials** that exist in their world: a scalpel, a shipping carton, a receipt, a circuit trace, a hairpin, a ledger, a key, a seed.
- **Actions and verbs** their product performs: sorts, guards, waits, translates, heals, routes, remembers, cuts.
- **Places and spaces:** a warehouse at 3 a.m., a salon chair, a server aisle, a city map, a kitchen pass.
- **Their visual DNA:** shapes in the logo, UI patterns, photography style, the motion already on their site.
- **The tension:** what breaks, waits or hurts without them.
- **The single truest fact.**

The best idea usually comes from crossing two items on that list ("the receipt *routes*", "the waiting room *remembers*").

## 2. Diverge: one concept from three DIFFERENT families
| Family | The idea in one line | Good for |
|---|---|---|
| Object relay | one thing from their world changes job each beat | products, systems |
| One continuous take | a single unbroken camera move through one space (no cuts, only depth) | places, platforms, studios |
| Data as landscape | their numbers become terrain, weather, a city, a tide | analytics, finance, scale stories |
| Typographic film | type is the only actor: it builds, breaks, assembles the logo | brands with a strong voice, manifestos |
| Macro world | everything shot extreme-close: textures, edges, light on a surface | craft, beauty, food, hardware |
| Split-screen / before ↔ after | two timelines side by side converge | transformations, services |
| Blueprint → real | wireframe or sketch states resolve into the real product or footage | engineering, architecture, software |
| Interface as stage | the UI itself is the set; the camera flies through panels, cursors act | apps, dashboards, SaaS |
| Documentary voice | a calm narrator over real footage, observational, few graphics | people, local businesses, causes |
| Countdown / clock | time drives the cut (deadline, a day in 30 seconds, a launch T-minus) | events, logistics, launches |
| Map / journey | a route across a map, a network or a building | delivery, travel, multi-location |
| Glitch / signal | the picture is a transmission that locks into clarity | security, AI, tech-noir tones |
| Paper / analog | cut paper, stamps, film grain, hand-made motion | warm, artisanal, education |
| Rhythm-first | the music's beat structure drives every cut and word | energetic brands, youth, sport |
| Anti-ad | silence, one line, one image held too long, then the logo | premium, confident brands |
| Character POV | the product's point of view ("I wait at gate 4…") | playful, consumer apps |

**Forms to borrow** (pick one per concept, never the same as the last films): film-noir opening titles, nature documentary, heist planning board, sports broadcast graphics, museum exhibit labels, flight-instrument HUD, recipe card, lab notebook, news ticker, train-station departure board, X-ray or scan, receipt printer, terminal session, architectural fly-through, music-video kinetic lyrics.

**Constraints that spark** (add one): one color only · no text until 10 s · one shot · everything in two words · the logo never appears until the last frame · only real footage · only type · reverse order (ending first) · everything moves left-to-right like reading.

## 3. Write each concept as a card
```
Name        : (2–4 words)
Family/form : …  ·  constraint: …
Through-line: what holds the film together (an object, a camera move, a type system, a colour, a sound motif)
Hook (0–1.5s): …
Special moment: the one shot people screenshot
Ending      : how the logo is earned
Why THIS brand: one line tying it to a mined fact or object
Feasibility : what real material it needs; what must be built (rebuilt UI? footage? motion graphics?). A concept that needs Three.js is off the table unless the user asked for 3D.
```

## 4. Converge: score and pick
Score each card 1–5 on each criterion:
- **Fit:** it says something true about them.
- **Surprise:** the viewer couldn't predict the next beat.
- **Memorability:** you could describe it in one sentence a day later.
- **Feasibility:** the material exists, and the engine can do it within the length.

Reject any card that:
- could be reskinned for a competitor unchanged;
- is the first idea you had;
- matches a past film's fingerprint.

Pick the highest total and tell the user in one line why it beat the other two. If two cards tie, the one with the higher Surprise wins.

## 5. Record it (after delivery)
`python S/run.py learn film <project> --concept "<family/form>" --through "<through-line>" --moment "<special moment>" --transitions "<kinds>" --look "<palette/type/texture in 5 words>"`. This stops future films from repeating it.

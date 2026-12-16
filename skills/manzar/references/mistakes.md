# Known mistakes, by video type: read before you build

Each line is a mistake that has really shipped (or nearly shipped), followed by what prevents it. Each skill's own
checklist links here; the auditors check these too.

## Every video
- **Building the whole film before the look is agreed.** A rejected direction costs hours. → Show 2–3 **style frames** (stills of the look: type, colour, one key scene) and get a yes before the full build. Autopilot skips this and logs it.
- **Black or empty backgrounds behind type, cards or objects** read as unfinished. → Every frame sits in a world: footage, a photo plate, texture, a gradient with depth.
- **3D by default.** Browser 3D easily looks cheap ("pasted on"). → Motion graphics, 2.5D and real footage first; Three.js only when asked or truly required.
- **Pills and chips** (rounded labels) look cheap and template-like. → Typographic devices: kickers, hairlines, italic heroes, numerals, labels placed in the image's own space.
- **Copying a reference.** → Take a reference apart, list its weaknesses (frozen screens, captions in UI zones, no SFX, low bitrate, placeholder CTAs) and beat each one in your own design language. Never copy its footage, music, layout or audio levels.
- **"Fast-forward" feel.** → Breathing room: transitions land in pauses, motion eases, one thing moves at a time (`manzar-talking-head/references/retakes-and-pacing.md`).
- **Overlays hidden behind footage** (a layer with its own z-index). → Give overlays an explicit z-index above footage layers, and check rendered frames, not just the DOM.
- **A filter tween from `none`** dips through black (brightness 0). → `fromTo` with an explicit start (`blur(0px) brightness(1)`).
- **Unreadable text on bright areas** (sky, marble, snow, white walls). → A feathered shade or gradient behind the text, then check the frames.
- **Logo or text under platform UI.** → Keep inside the safe zones (`formats.md`). Near the top bar is a deliberate choice; say so.

## Talking head / your own footage (`manzar-talking-head`)
- **Transcription without asking.** A 3 GB local model download was the wrong first move when the user had SRTs or a connector. → Ask: own SRT/VTT, a transcription connector, or local Whisper (`transcription.md`).
- **Trusting a whole-file transcript for retakes.** Whisper hides false starts, so v1 shipped with the opening said twice. → `retakes scan` burst by burst, and read every burst.
- **Cuts inside speech.** → `retakes joints edl.json`: every joint lands in silence.
- **Captions popping before the word** (Whisper starts words ~0.1 s early after pauses). → Word starts are snapped to the speech onset; check a few by ear and frame.
- **Re-cut without re-mixing.** The old soundtrack shipped: the repeat came back and captions drifted. → `encode`/`qa_audio` refuse a stale mix; `verify --words` on the final MP4.
- **No breathing room.** → Lengthen natural pauses on the timeline, never freeze the speaker, open on a real pre-roll breath.
- **Wrong place or wrong subject in b-roll** (a same-name landmark elsewhere), TV logos, tiny files, faces. → Research wide, pick on contact sheets, check captions and coordinates (`broll.md`).
- **Depicting what the audience's tradition forbids,** or AI-inventing details of holy or real places. → Ask; use real licensed photos with living-photo parallax; no AI video of real sacred places.

## Brand film from a site, project or idea (`manzar-brand-film`)
- **Claims without a source** (big numbers, client names, testimonials). → Only what you read; ask before using borderline claims.
- **Slides, not a film.** → A through-line, camera moves, depth layers, transitions with depth.
- **Reusing the last film's idea.** → `learn recent` before ideation.

## Captions (`manzar-captions`)
- **Wrong script or language** (English captions for Urdu speech, or Roman vs native script not agreed). → Ask; keep sacred terms in their proper script and spelling.
- **Honorifics and formulas** (ﷺ, رضی اللہ عنہا, and equivalents in other traditions) too big, or alone on a line. → Smaller than the name they follow, on the same line, fade only.
- **Every line the same.** → One hero word per line, devices chosen per line (`caption-design.md`).
- **Cards or captions crowding each other** (tight frames, empty space under a card, rows too tight). → Air around cards; centre captions in the free space; generous row spacing.

## Sound (`manzar-sound`)
- **Music inaudible on phones,** or turned to hiss under the voice. → Judge music vs voice in the phone band (`speech-mix.md`); `mix-report.json`; `verify --phone`.
- **A singer in the music fighting the speaker.** → An instrumental or no-vocal version, or muffle the music while they talk.
- **Copying a reference's dB levels.** → Use published targets plus your own measurements.

## Render and delivery (`manzar-audit`)
- **A black first frame** (footage not decoded). → The renderer warms up; `encode` repairs frame 0; `verify` checks it.
- **Gaps from a crashed render worker.** → `encode` stops and prints the ranges to re-render.
- **The MP4 locked by a player.** → `encode` writes `-v2`.
- **A `set` that lands while a tween on the same property is still running.** Snapshots seek straight to each time and look right, but the export renders frames in order: the set fires once, the unfinished tween keeps rendering and overwrites it, and the wrong value sticks for the rest of that worker's range (a whole scene stays collapsed, hidden or offset). → Let every tween end before a `set`/`fromTo` on the same property starts; `verify` the MP4 (black or frozen stretches) and look at frames pulled from the file, never only snapshots.
- **Checking the project, not the file.** → `verify` the MP4: lengths, black frames, loudness, words heard vs captions, frames at every transition.

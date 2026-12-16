# Footage mode: from raw clips to a finished edit

Use this when the user gives **their own footage**: talking heads, vlogs, interviews, podcasts, product demos, event clips, phone videos. The engine, QA, captions, music and audits are the same as for every other film; only the first steps differ.

## F0 · Ask before you touch the footage (in the one intake round)
- **Transcript source:** their own SRT/VTT, a transcription connector (ElevenLabs Scribe, WhisperAI…), or local Whisper (`transcription.md`). Never start a multi-GB model download without asking.
- **Caption language and script** (native script, romanized, English, bilingual), plus the spelling of names and special terms.
- **Where it will be watched** (phone-first means the mix is judged on a phone speaker, `../../xiyor-sound/references/speech-mix.md`).
- **Music:** none, vocal-only, or instrumental (some audiences avoid instruments).
- **What must never be shown** (sensitive-depiction rules, faces, places).

Then show **2–3 style frames** (stills of the caption look and one b-roll/graphic beat) before building the whole edit.

## F1 · Understand every clip
`analyze_footage <clip or folder> analysis/footage --fps 2 [--lang ur --model large-v3 --prompt "terms"]`
(an existing `<clip>.srt` / `.words.json` next to the clip is used instead of Whisper)
- **Retakes:** `retakes scan <clip> --lang <lang>` transcribes burst by burst and flags repeats, stutters and stray fragments that a whole-file transcript hides. Read every burst line (`retakes-and-pacing.md`).
- **Read** every `transcript.json` and `clip.json`: sentences, fillers, long pauses, retakes, speech rate, loudness and noise floor, and **burned-in text bands** (existing captions or titles you must avoid).
- **Look at** `shots.jpg` and **every** `frames-NN.jpg`. Note who's on screen, framing (wide, medium, close), what they show or point at, moments of energy (gestures, laughs), bad bits (blur, someone walking through, mic bumps) and reusable cutaways.
- Write the **footage brief:** the strongest line (the hook), the story in 3–6 beats, lines to cut, and moments that need b-roll (abstract statements, jump cuts, lists, places or things mentioned).

## F2 · Edit plan (`edl.json`)
The analyzer's `edl.json` already drops fillers and retakes and tightens pauses. Now *direct* it:
- **Open on the hook:** move the strongest 3–8 s line to the front if the story allows.
- Cut anything that repeats a point, and anything that only works with context the viewer doesn't have.
- **Pacing targets:**

  | Platform | Pace |
  |---|---|
  | Reels / Shorts / TikTok | a cut, b-roll or graphic beat every 1.5–3 s; total 20–60 s |
  | YouTube / LinkedIn | 3–6 s; keep breathing room |
  | Interviews / documentary | slower; let a strong answer land |
- Keep 0.15–0.25 s of air after sentences; never chop the last word.
- **Prefer the later, cleaner take** of a repeated line. When several clips cover the same script, build from the best take of each section.
- `retakes joints edl.json`: every in/out point must sit in silence.
- **Breathing room** (`retakes-and-pacing.md`): transitions land in pauses; if the speech has no pauses, lengthen the natural ones on the timeline. Never freeze the speaker; open on a real pre-roll breath.

## F3 · Rough cut
`rough_cut analysis/footage/edl.json film/assets/cut.mp4 --size 1080x1920 --fit crop|pad|blur`
You get `cut.mp4` (seek-friendly), `cut.words.json` (every word at its new time) and `cut.map.json` (segment boundaries, the jump cuts to cover). For 16:9 to 9:16, use `crop` when the subject is centred, `blur` when the framing is wide.

## F4 · Enhancement plan (write it as a table before building)
| t (s) | what's said | what the viewer sees | device |
|---|---|---|---|
| 0.0 | the hook line | speaker, punch-in 1.12 | kinetic caption emphasis |
| 4.2 | "we ship to 12 cities" | map b-roll / number pop "12 cities" | b-roll + `numberPop` |
| 9.8 | jump cut | stock b-roll 2.5 s | `broll()` covering the cut |

**Devices:**
- `punch(base, t)`: 1.08–1.18 zoom on emphasis lines; it hides jump cuts too.
- `broll(src, {at, dur, move})`: covers cuts and abstract lines, 2–4 s, cut on the word. Never over the speaker's key emotional beat.
- `lowerThird(at, dur, name, role)`: the first time a person appears (only real names they gave you).
- `numberPop` and `callout`: when a number or key phrase is said, not before.
- Kinetic transitions between sections: whip, flash or iris (`../../xiyor/references/engine.md`), at most one style family per film.
- Full-screen motion-graphics beats (engine scenes) for lists, steps and comparisons; they hand back to the speaker on a cut.

## F5 · B-roll (full rules: `broll.md`: Wikimedia via API, contact sheets, right-place checks, living photos, sensitive depiction)
1. **The user's own extra footage first** (it's real, and always the best).
2. **Licensed stock:** `broll search film/assets/broll --q "<what the shot shows>" …`, look at each `q-NN.jpg`, then `broll get film/assets/broll --pick 1:2 --pick 2:1`. Every pick is written to `licenses.json`. It needs the free `PEXELS_API_KEY` and/or `PIXABAY_API_KEY`; the user creates these themselves.
3. **AI-generated clips** (ElevenLabs connector video models), only with the cost stated and approved.
4. **Motion graphics instead of footage** when nothing fits. That's often better than a generic stock shot.

Never take b-roll from YouTube, Instagram, TikTok or other people's videos; that's copyrighted footage. Write queries as *shots*, e.g. "close-up hands packing a cardboard box", not "logistics".

## F6 · Build
`new_film film --format 9x16 --duration <cut length> --brand …`, then in the TIMELINE block:
```js
const base = footage('assets/cut.mp4', {at: 0});
punch(base, 6.2, {scale: 1.12, hold: 2.4});
broll('assets/broll/clips/q1-2.mp4', {at: 9.8, dur: 2.6, move: 'push'});
lowerThird(1.0, 3.2, 'Name', 'Role');      // auto-placed above the caption line
numberPop(14.0, '12 cities', {y: H * .3});
```
Captions come from `../../xiyor-captions/references/captions.md`. Add `<script src="captions.js"></script>` to the head.

## F7 · Sound
`film.json`:
- `"dialog": {"source": "assets/cut.mp4", "gain_db": -1, "clean": true}` brings the speech in with light cleaning (rumble cut, gentle noise reduction, compression). Add `"fx"` for a character.
- **Music:** the user's track, a taste, or none (`../../xiyor-sound/references/music.md`), mixed for the phone (`../../xiyor-sound/references/speech-mix.md`): music 12–20 dB under speech in the phone band, ducked in the speech band, singer muffled under speech. Check `assets/mix-report.json` and listen to `assets/mix-phone.wav`.
- **SFX:** pops on number pops, whooshes on transitions, a soft click on lower thirds. Keep them quieter than in a narrated film.

## F8 · Audit and deliver
`qa_film` + `qa_audio` + the **sub-agent audit** (`../../xiyor-audit/references/audit.md`), then render and encode.
**After any re-cut, re-run captions → mix → render → encode** (a stale mix ships the old soundtrack; `encode` refuses it).
Then `verify <mp4> --film film/film.json --words film/assets/cut.words.json --lang <lang> --phone --frames <transitions>`
(`../../xiyor-audit/references/delivery-checks.md`). Deliver the MP4, plus `captions.srt` for the platform and `licenses.json` / a credits block if stock or Commons photos were used.

---
name: manzar-talking-head
description: Edit a person's own footage into a finished video. Covers talking heads, "headshot" videos, vlogs, interviews, podcasts, testimonials, religious or educational talks, and reels from phone clips. Asks where the transcript comes from (your SRT, an ElevenLabs/WhisperAI connector, or local Whisper). Hunts retakes burst by burst, cuts on silence and gives the edit breathing room. Adds licensed b-roll and living photos, designed captions in the right script, and a phone-first mix, then verifies the final MP4. Use for "edit my footage", "make a reel from these clips", "talking head video", "headshot video", "clean up my recording". Runs on the manzar core skill.
license: MIT
metadata:
  author: XIYOR
  version: "2.0.0"
---

# Manzar · Talking head and your own footage

The user hands you **their own clips** to edit. The words are already spoken; your job is to choose them, cut them cleanly, give them air, show what's said, and make it sound right on a phone.

**Engine:** the sibling `manzar` skill. **S** = `../manzar/scripts`; run every tool as `python S/run.py <tool> …` with the absolute path. First do the core Boot (`../manzar/SKILL.md`): `learn show`, read `../manzar/references/mistakes.md` (sections *Every video* and *Talking head*), then `doctor`.
Also read: `../manzar-captions/SKILL.md`, `../manzar-sound/SKILL.md`, `../manzar-audit/SKILL.md`.

## Workflow
| Step | Do | Reference |
|---|---|---|
| **F0 Ask** | In one round: the transcript source, the caption script and spellings, where it's watched, music (none, vocal or instrumental), what must never be shown, and pronunciation of names. | `references/transcription.md`, `../manzar/references/intake.md` |
| **F1 Understand** | `analyze_footage <clips> analysis/footage [--lang ur --model large-v3 --prompt "terms"]`. An SRT or words.json next to a clip is used instead of Whisper. Read every transcript; look at every frame sheet. | `references/footage.md` |
| **F1b Retakes** | `retakes scan <clip> --lang <lang>`: burst by burst. Read every line; prefer the later take. | `references/retakes-and-pacing.md` |
| **F2 Edit plan** | Edit `edl.json`: open on the hook, drop repeats, best take per section. Then `retakes joints edl.json`, so every cut lands in silence. | `references/footage.md` |
| **F3 Rough cut** | `rough_cut edl.json film/assets/cut.mp4 --size 1080x1920 --fit crop\|blur`. You get `cut.words.json` and `cut.map.json`. | |
| **Style frames** | 2–3 stills of the caption look and one graphic or b-roll beat. Get a yes. | |
| **F4 Enhance** | A table of t, what's said, what's seen, device. Transitions land in pauses; lengthen pauses if there are none; never freeze the speaker. | `references/retakes-and-pacing.md` |
| **F5 B-roll** | The user's own footage first, then licensed stock or Wikimedia via API. Pick on contact sheets; check it's the right place. Use living photos (depth parallax) for stills; keep credits. | `references/broll.md` |
| **F6 Build** | `new_film film --format 9x16 --duration <cut>`, then `footage()`, `broll()`, `punch()`, `lowerThird()`, captions. | `../manzar/references/engine.md` |
| **F7 Sound** | `dialog` with `clean`, music mixed for the phone, then `mix`. Read `mix-report.json` and listen to `mix-phone.wav`. | `../manzar-sound/references/speech-mix.md` |
| **F8 QA, audit, verify** | `qa_film`, `qa_audio`, the 4 auditors, then render, encode and `verify --words cut.words.json --phone`. | `../manzar-audit/SKILL.md` |

## Never
- Start a multi-GB model download without asking. Ask about the user's SRT or a connector first.
- Trust a whole-file transcript to find retakes.
- Cut inside a word, freeze the speaker, or slow the whole film to make room.
- Ship a re-cut with the old mix: re-run captions → mix → render → encode → verify.
- Use other creators' clips, the wrong place with the same name, TV-logo footage, AI video of real sacred places, or forbidden depictions.
- Copy a reference's design or audio levels. Beat its weaknesses instead.

## Always audit
- Burst transcript vs the cut (no repeats left).
- Joints in silence.
- Captions on time with the voice (snapped starts).
- Music vs voice in the phone band (12–20 dB).
- Black first frame, lengths, loudness, and the words heard in the final MP4.

## Tools this skill uses
`analyze_footage`, `transcript` (import/snap/check an SRT, VTT or Scribe JSON), `words`, `retakes` (scan/joints), `rough_cut`, `broll`, `sheet`, `matte`, `captions`, `mix`, `qa_film`, `qa_audio`, `render`, `encode`, `verify`.

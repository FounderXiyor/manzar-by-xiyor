---
name: manzar-sound
description: The soundtrack of a video: voice placement, the user's own track or a described taste turned into a score, edits on the beat, SFX on every cut and reveal, a planned silence beat, and a mix judged on a phone speaker (music 12–20 dB under speech in the phone band, ducked in the speech band, singers muffled under talk). Normalizes to −14 LUFS and true peak ≤ −1 dBTP. Use for "add music", "the music is too loud or quiet", "fix the audio", "sound design", "mix this". Runs on the manzar core skill.
license: MIT
metadata:
  author: XIYOR
  version: "2.0.0"
---

# Manzar · Sound: voice, music, SFX, the mix

Most viewers listen on a phone speaker. A mix is right when the words are clear **and** the music is still there on a phone.

**Engine:** the sibling `manzar` skill. **S** = `../manzar/scripts`; run tools as `python S/run.py <tool> …` with the absolute path. Boot: `learn show`, read `../manzar/references/mistakes.md` (*Sound*).

## Workflow
1. **Speech:**
   - narration: `place_vo film/film.json`;
   - footage: `"dialog": {"source": "assets/cut.mp4", "clean": true}`.
2. **Music**, the user's choice (ask: their track, a taste, or none, and for speech-heavy or religious content, instrumental vs vocal):
   - **Their track:** `music analyze`, then `music fit --hit-at <t>`, then cut on `music grid` beats.
   - **A taste:** `music taste "<words>" --write film/film.json`. That gives an ElevenLabs prompt (estimate credits first) or the free `bed`.
   - Generated music ignores timing: measure it and edit it to the picture.
3. **SFX** on every cut, reveal, counter, pop and slam (fewer under dialogue), plus the planned silence beat.
4. **Mix:** `mix film/film.json`. Read the printed voice-over-music numbers and `assets/mix-report.json`, then listen to `assets/mix-phone.wav`.
5. **QA:** `qa_audio film/film.json`. It reports a stale mix, mix length, loudness, peaks, dead air, and music vs voice in the phone band.
6. **Final:** `verify <mp4> --words <captions words> --phone`. The words must survive a phone speaker.

## Targets
| | Target |
|---|---|
| Integrated loudness | −14 LUFS (±1) |
| True peak | ≤ −1 dBTP |
| Speech over music, phone band, while talking | 12–20 dB |
| Music in pauses | can rise to 6–10 dB under speech level |
| Music EQ under speech | −6 to −10 dB at 1–4 kHz; cut hiss and wash at 4 and 12 kHz, mud at 200–400 Hz |

## Never
- Judge the music by total LUFS alone.
- Copy a reference's levels.
- Put a singer under a talking person at full presence.
- Re-mix without re-checking after a re-cut, or ship a mix older than the cut.
- Imitate a copyrighted song ("like X" means its feel).

## References
- `references/speech-mix.md`: phone-first mixing, ducking in the speech band, vocal music, cleanup, how to check.
- `references/music.md`: track analysis, fitting and editing to picture, tastes and prompts, SFX palette.

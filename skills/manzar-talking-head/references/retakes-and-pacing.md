# Retakes, joints and breathing room

## 1. Hunt retakes burst by burst, not from the whole transcript
A whole-file Whisper pass **hides** false starts: it stretches one word over a restarted phrase, so the transcript
reads clean while the audio says the line twice. That is how a cut ships with a repeat in its first 5 seconds.

1. `retakes scan <clip> --lang <lang> --model large-v3`
   - It splits the audio into speech bursts by loudness and transcribes **each burst alone**.
   - It flags REPEAT (a burst restarts the previous one), STUTTER (a word or phrase said twice) and TAIL (a stray fragment like "-ta hai").
2. **Read every burst line yourself.** The flags are a floor, not a ceiling.
3. **Prefer the later take** of a repeated line (the speaker usually fixed something). If two clips cover the same lines, build the cut from the best take of each section, not one whole clip.
4. `retakes joints edl.json` checks that every in/out point is in silence. A cut inside speech clicks, chops a syllable, or leaves a tail. Move it to the nearest pause.

## 2. Pace for the viewer, not for the timeline
"Snappy" quickly turns into "fast-forward." Talking-head edits need **air**:
- **Scene changes land in a pause.** A transition (push, map flight, b-roll change) happens while the speaker breathes, and the next scene has settled before the next word.
- **Motion eases with the speech.** Inside a pause, graphics ease down, rest and ease back up. Caption words rise in ~0.3 s with a soft overshoot, never a snap.
- **One thing moves at a time** during speech. Markers or highlights switch only after their sweep finishes.
- **If the raw footage has no pauses,** lengthen the natural ones on the edit timeline. Every spoken word stays in sync; only the gaps grow (+0.3 to +0.8 s each).
  - Keep real-time layers (grain, background video, slow photo drift) running through them so nothing looks frozen.
  - Never freeze the speaker; a frozen face looks broken.
  - Never slow the whole film; it bends the voice.
- **The opening breath:** use 0.5 to 1 s of the speaker's real footage from just before the first word (settling, a breath, eyes to camera) instead of starting mid-syllable or on a freeze.

## 3. After ANY re-cut, everything downstream is stale
A re-cut changes every time after the first joint. The classic ship-blocker is a new picture with the **old soundtrack** (the repeat comes back, captions drift).
- Re-run in order: `rough_cut` → captions (`cut.words.json`) → `mix` → render → `encode`.
- `qa_audio` and `encode` refuse a mix older than its sources.
- `verify <mp4> --words <cut.words.json>` transcribes the final MP4's own audio and compares it to the captions. Do it on every delivery.

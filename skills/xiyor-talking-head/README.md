# xiyor-talking-head

Edit **your own footage**: talking heads ("headshot" videos), vlogs, interviews, podcasts, testimonials, talks and phone clips.

## What it does differently
- **Asks where the transcript comes from:** your SRT/VTT, a transcription connector (ElevenLabs Scribe, WhisperAI…), or a local Whisper model. No surprise 3 GB downloads.
- **Hunts retakes burst by burst.** Whisper hides false starts inside one stretched word, so a whole-file transcript looks clean while the audio repeats itself.
- **Cuts only in silence**, and checks every joint.
- **Gives the edit air:** transitions land in pauses, pauses can be lengthened without breaking lip sync, and the speaker is never frozen.
- **Uses licensed b-roll only:** your clips, Pexels/Pixabay, or Wikimedia Commons through its API.
  - It checks the place really is the right place, picks shots on contact sheets, and turns stills into living photos.
  - It keeps a credits list.
- **Respects what must not be shown,** and never uses AI imagery of real sacred places.
- **Mixes for the phone**, then verifies the final MP4 against the captions.

| Reference | What it covers |
|---|---|
| `footage.md` | the F0–F8 workflow |
| `transcription.md` | which source to use when, and the known Whisper failures and fixes |
| `retakes-and-pacing.md` | burst-level retakes, joints, breathing room, re-cut discipline |
| `broll.md` | sources, Wikimedia API, choosing, living photos, placement |

**Example:** `/xiyor edit ./clips: 45 s reel, Roman Urdu captions, no music, I have SRTs`

---
Part of **[XIYOR](../../README.md)**. Install all skills with `install.ps1` / `install.sh` from the repo root. This skill runs on the core [`xiyor`](../xiyor) skill's tools, so keep both installed.

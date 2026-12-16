# xiyor-sound

The soundtrack, mixed for where people actually listen: a **phone speaker**.

- **Voice:** voice placement for narration; dialogue clean-up for footage.
- **Music:** your track cut to the beat, a described taste turned into a score (ElevenLabs or a free synthesized bed), or none.
- **SFX:** on every cut, reveal and pop, plus a planned silence beat.
- **The mix:**
  - reports voice vs music in the full, phone and speech bands;
  - targets 12–20 dB of speech over music on a phone, ducks only the speech frequencies, and muffles a singer under talk;
  - writes a phone-speaker preview;
  - −14 LUFS, true peak ≤ −1 dBTP.
- **QA** refuses a mix older than the cut.

| Reference | What it covers |
|---|---|
| `speech-mix.md` | phone-first rules, targets and how to check |
| `music.md` | analysis, fitting and editing to picture, tastes, SFX |

**Example:** `/xiyor music ./track.mp3: land the drop on the logo`

---
Part of **[XIYOR](../../README.md)**. Install all skills with `install.ps1` / `install.sh` from the repo root. This skill runs on the core [`xiyor`](../xiyor) skill's tools, so keep both installed.

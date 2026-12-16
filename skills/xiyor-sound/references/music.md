# P7 · Music and sound design

## First: what does the user want? (ask in P2 if they haven't said)
| Choice | What you do |
|---|---|
| **Their own track** (a file or link they own or licensed) | `music analyze <track>` (bpm, every beat, bars, sections, hits, drops), then `music fit <track> --duration D --hit-at <logo s>` for the `music.edit` rows, then `music grid` to put cuts and slams on beats. |
| **A taste** ("dark cyber", "warm lo-fi", "epic trailer", "like a Nolan trailer") | `music taste "<words>" --duration D --write film/film.json` writes an ElevenLabs music prompt *and* a matching free `bed`. Generate (estimate first) or use the bed. "Like <song>" becomes its feel only. |
| **Generate, no preference** | derive the taste from the brand tone (../../xiyor-brand-film/references/brand-voice.md), then as above |
| **No music** | dialogue or voice plus SFX only; keep a soft room tone so cuts don't feel dead |

## Sources (ladder)
1. **ElevenLabs music:** connector `creative_generate_in_flow` with node_type `music`, model `eleven_music_v2_5`, `generations_count:1`, `estimate_only` first (~900 credits). Describe the **sound** (genre, instruments, tempo, energy arc) and the timed structure.
2. **A track the user owns or licensed.**
3. **`bed` in film.json:** synthesized by `music_bed.py`, license-free, always available. Sections are `drone · pulse · drive · swell · silence · hit · tick`, in a key and bpm you choose.

## Edit it to the picture (this is what makes it feel scored)
Generated tracks **ignore requested timing**: they come back the wrong length, with dead gaps or hits in random places. So:
1. `contour film/assets/music.mp3` gives RMS per 0.5 s, the jumps (hits, drops, re-entries) and the silent stretches.
2. Map them in `music.edit` rows `[film_start, film_end, source_start, fade_in, fade_out]`:
   - **the biggest hit** goes on the key word slam (source_start = hit_time − film_time_of_slam + film_start);
   - **a re-entry swell** goes under the title or reveal;
   - **a natural drop-out** goes before the logo, and **the loudest hit** on the logo;
   - **a hard `silence`** goes before the pivot line (music muted, SFX at 15 %).
3. Fade into the first row (0.6–1.2 s) unless the hook is a hit.

## SFX (generated kit in `assets/sfx`, from `make_sfx.py`)
whoosh · whoosh-short · whoosh-cinematic · impact-bass-1/2 · sub-drop · hit-metal · click · click-soft · key-press · tick · pop · shutter · glitch-1/2/3 · data-burst · riser · riser-short · swell-reverse · ping · chime · sparkle · error · notification · typing · heartbeat

| Moment | Cue | Gain |
|---|---|---|
| Every whip | whoosh / whoosh-short | −8 to −12 dB |
| Each word slam in a montage | impact + glitch | −8 / −14 |
| Each montage cut | key-press | −24 to −26 |
| A reveal or match cut | riser ending on it + impact-bass + whoosh-cinematic | |
| Counters and stats | click + ping | |
| Locks and UI states | click | |
| A failure | error | |
| Logo | riser ending on the slam + impact-bass-1 (−3 to −4 dB) + sparkle | |

Density: well-scored films land around 1.2–1.6 cues per second. A cue should exist for every visible event.

## Mix (`mix film/film.json`)
- Voice at −2 dB; music ducked −7 dB under the voice.
- Loudness −14 LUFS, true peak −1.5 dBTP (the streaming standard).
- `qa_audio film/film.json` checks overlaps, past-end speech, edit rows past the source, missing SFX, loudness, clipping, dead air and whether the silence beat is actually silent.

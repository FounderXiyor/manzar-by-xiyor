# P5 · Voice: providers, pronunciation, character

## Ladder (say which one you're using and why, in one line)
| # | Provider | When | How |
|---|---|---|---|
| 1 | **ElevenLabs connector** (MCP tools in the agent) | the agent lists `creative_generate_speech` | `creative_create_flow` → `account_get_usage` → `creative_list_voices` (languages `["en"]` plus a search such as "deep mysterious narrator", "warm friendly", "young energetic") → `creative_generate_speech` with `estimate_only:true`, then for real, on `eleven_v4`, **whole script in one call** → `creative_get_generations` → `curl` each `full_res_url` into `film/assets/eleven/` |
| 2 | **ElevenLabs API** | `ELEVENLABS_API_KEY` is set | `tts say elevenlabs script.txt film/assets/eleven/vo.wav --voice <id> --takes 2 --pron film/film.json` (model `eleven_v3`, tags work) |
| 3 | **Qwen3-TTS** (local, Apache-2.0) | `doctor` shows `py:qwen_tts` (setup `-Qwen`); a GPU is strongly preferred | `tts say qwen3 script.txt out.wav --voice Ryan --instruct "speak low, slow and mysterious, close to the mic"`, or invent a voice: `--voice "design:a deep, gravelly middle-aged male narrator, calm and cold"` |
| 4 | **Kokoro** (local, free, CPU) | always after setup | `tts say kokoro script.txt out.wav --voice am_michael` (am_adam, am_onyx, bm_george, af_heart, af_nova …) |

**Pick the voice fresh for each brand** from `creative_list_voices`, searching by the brand's stance and tone. Don't default to the last voice used. Qwen3 speakers: Ryan (dynamic English male), Aiden (sunny US male), Uncle_Fu (low and mellow), Vivian and Serena (female), or invent one with `design:`.

**Costs:** ElevenLabs is about 1 credit per character per take, and the free tier has 10k credits a month. Always estimate, say the number, and remember that two takes cost double.

## One take, then slice
Generate the whole script in one call; the tone, room and pacing stay consistent. Then run:
- `words film/assets/eleven/vo-a.mp3 film/assets/eleven/vo-b.mp3` for word times.
- **Pick the take:** names right, no invented words, cleanest pacing.
- `place_vo film/film.json`, with segments `[first word, anchor or null, picture time, optional last word]`. Use `"a|b"` when the first word repeats. Whisper glues tokens like ".47pm.", so match on the glued form.

## Character FX (`film.json → voice.fx`), applied after placement so timing never moves
| Preset | Sound | Recipe |
|---|---|---|
| `clean` | as recorded | — |
| `hacker` | low, muffled, mysterious "operator in the dark" | pitch −2.5 st, low-pass 3.6 kHz, warm low-mids, tape grit, octave-down whisper double, dark room |
| `deep` | slightly lower and warmer, cinematic | pitch −1.1 st, warmth, gentle compression |
| `radio` | intercepted comms | band-pass 350 Hz–3 kHz, bit-crush, hard compression, slap |
| `ghost` | breathy, wide, airy | pitch −1, whisper double −9 dB, big room |
| `robot` | vocoder-ish | pitch −2, crush, 30 Hz tremolo |

To customise, combine a preset with your own values: `{"preset": "hacker", "pitch": -3.5, "muffle": 3000, "whisper": -12, "room": 0.7, "grit": 1.4}`.

The user only hears the result, so describe the character in words when you deliver ("low, muffled, with a whisper layer") and offer one adjustment ("darker? less muffled?").

## Never
- Re-call a paid generation to "retry". Poll with `creative_get_generations` instead.
- Clone a real person's voice without their explicit consent and recording.
- Present the narrator as a specific real person.

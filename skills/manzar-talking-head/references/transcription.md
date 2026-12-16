# Transcription: get the words right before anything else

Every later step depends on the transcript: the cut, the retake hunt, caption sync and the final check. A bad or slow
transcript costs more time than any other mistake. So **ask first, install last.**

## Ask the user (one question, in the intake round)
> "Where should the transcript come from?"

| Option | When it's best | Trade-off |
|---|---|---|
| **1. Your own SRT/VTT** (CapCut auto-captions, Premiere, YouTube Studio, TurboScribe, a paid transcriber) | they already have one, or can make one in 2 minutes | cue-level times only; we snap words to the audio |
| **2. A transcription connector** the agent already has (ElevenLabs Scribe, WhisperAI, AssemblyAI, Deepgram…) | no local install, strong on many languages, word timings | uploads the clip; may cost credits (state the cost first) |
| **3. Local Whisper** (`words` / `analyze_footage`, faster-whisper) | private footage, no credits, offline | first run downloads a model (small ≈ 0.5 GB; large-v3 ≈ 3 GB); slow on CPU |

Recommend by situation:
- **Private or sensitive footage** → local Whisper or their own SRT. Never upload without saying so.
- **Non-English, mixed languages, religious or technical terms, strong accents** → ElevenLabs Scribe, or local `large-v3` with `--prompt "names, terms, spellings"`. `small` mangles them.
- **Clear English narration** → local `small` is fine and fast.
- **The user is in a hurry and has a connector** → the connector; it avoids a 3 GB download.

Check before recommending: look at your own tool list for connector transcription tools (e.g. `creative_transcribe_audio`
for ElevenLabs, a WhisperAI connector); run `doctor` to see if faster-whisper and a model are already cached.

## Bringing a transcript in
- Their SRT/VTT, or a connector's export: `transcript import <file> --audio <clip>`, which writes `<clip>.words.json`.
  - SRT has only cue times, so words are spread inside each cue and then snapped to the speech onset.
  - Put `<clip>.srt` (or `.words.json` / `.scribe.json`) next to the clip and `analyze_footage` uses it instead of Whisper.
- **Local:** `words <clip> --lang ur --model large-v3 --prompt "<names, places, terms as you want them spelled>"`, or `analyze_footage … --lang ur --model large-v3`.
- **Always run `transcript check <words.json> --audio <clip>`.** It reports speech coverage below ~90 % (missing lines, or the wrong file) and words that run past the audio (subtitles from a different cut).

## Known failures and the fix built in
| What goes wrong | Fix |
|---|---|
| Whisper crashes loading a video (PyAV `TypeError`) | the tools decode audio with ffmpeg and never use PyAV |
| Non-Latin text crashes the Windows console (`UnicodeEncodeError`) | `run.py` forces UTF-8; if calling Python directly, use `python -X utf8` |
| Out of memory: two Whisper runs at once | a machine-wide lock: the second run waits for the first |
| Model download stalls or corrupts (two downloads into one file) | never start a second download of the same model. Resume with `curl -C -` or `huggingface-cli download` (with `hf_transfer`), then check the size/sha. Or use `distil-large-v3` (half the size, English only), or a connector. |
| Word starts land ~0.1 s **early** after pauses (captions pop before the word) | words after a pause are snapped to the real speech onset automatically. For word-perfect karaoke, use a forced aligner (WhisperX, stable-ts) or Scribe JSON. |
| Whisper merges a false start into one long word, so the transcript looks clean while the audio has the repeat | never trust a whole-file transcript for retakes: run `retakes scan` (see `retakes-and-pacing.md`) |
| Mixed-language speech (Urdu + Arabic + English) | `--lang auto` misdetects. Force the main language and pass the other-language terms in `--prompt`. |

## Caption language and script: ask, don't assume
For non-English speech, ask which script the captions use: native script (اردو), romanized (Roman Urdu), English
translation, or bilingual. Keep sacred or foreign terms in their proper script and spelling (and ask for the
spelling list). A translated caption is a new script: check every line with the user.

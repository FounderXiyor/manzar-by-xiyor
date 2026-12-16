---
name: manzar-captions
description: Designed, burned-in captions for any video, plus .srt/.vtt sidecars. It cuts out the speaker, gives each line one hero word and places it around the head (lockups, text behind the head, flank, cascade, label). It handles any language and script, including RTL Urdu/Arabic, Roman Urdu and bilingual, with sacred terms and honorifics set properly. It times captions to the real speech onset and checks contrast, safe zones and sync. Use for "add captions", "subtitles", "karaoke captions", "caption this reel", "Urdu/Arabic captions". Runs on the manzar core skill.
license: MIT
metadata:
  author: XIYOR
  version: "2.0.0"
---

# Manzar · Captions

Captions are part of the design, and they must also be exactly right: the right words, script and moment.

**Engine:** the sibling `manzar` skill. **S** = `../manzar/scripts`; run tools as `python S/run.py <tool> …` with the absolute path. Boot: `learn show`, read `../manzar/references/mistakes.md` (*Captions*).

## Workflow
1. **Ask** (if not given):
   - the caption **script** (native, romanized, English or bilingual) and the spelling of names and terms;
   - where the transcript comes from (the user's SRT/VTT, a connector, or local Whisper: `../manzar-talking-head/references/transcription.md`).
2. **Words:** `transcript import <their.srt> --audio <clip>`, or `words <clip> --lang <lang> --model <model> --prompt "<terms>"`. Then `transcript check`. Word starts after pauses are snapped to the real speech onset.
3. **Cut-out:** `matte <clip>` gives the person cut-out and `subject.json` (head box per frame).
4. **Design:** `captions <words.json> --style director --look bold|editorial|documentary|clean|brand --subject <clip>.subject.json --audio <clip>`. One hero word per line, devices chosen per line. Use basic one-line styles only for narration-only films or when asked.
5. **Style frame first:** render 2–3 caption lines as stills and get a yes.
6. **Check:**
   - `qa_film` (contrast, safe zones, collisions);
   - frames over bright areas (add a shade);
   - honorifics small and on the same line;
   - RTL direction and fonts;
   - `verify <mp4> --words <words.json>` for sync. Captions in a different script are checked by timing.

## Never
- Assume English captions for non-English speech.
- Show a word before it's audible.
- Use pill or chip boxes as decoration.
- Put white text on sky, marble or snow without a shade.
- Let captions or the logo sit under the platform UI.

## References
- `references/caption-design.md`: the design logic, devices, looks, language and script rules, layout traps.
- `references/captions.md`: styles, timing, chunking, sidecars, matching a reference.

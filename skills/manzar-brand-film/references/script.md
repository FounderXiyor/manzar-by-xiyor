# P4 · The script

## Budget (spoken words ≈ 2.2 per second, leaving music-only beats)
| Length | Words | Lines |
|---|---|---|
| 15 s | 20–28 | 4–5 |
| 30 s | 45–60 | 7–9 |
| 60 s | 110–135 | 12–16 |
| 90 s | 170–200 | 18–24 |

## Shape (see story-shapes.md for subject-specific versions)
1. **Hook (≤1.5 s):** a concrete moment, number or tension in their world. Never a greeting, never the logo first.
2. **Turn:** the problem or the old way, in 2–4 one-idea lines.
3. **Silence beat (0.6–1.2 s)**, then the pivot: one short line in their voice that turns the film.
4. **Name + claim:** their own tagline if it's strong.
5. **Proof beats:** one mechanism or fact per line, each *shown* on screen when said.
6. **Creed or quote:** their own line, or an exact attributed testimonial (on screen, not voiced as if it were the narrator's).
7. **Slam:** name + tagline + CTA.

## Writing rules
- One idea per line. Declarative. Their vocabulary (brand-voice.md).
- Numbers: write them so the TTS reads them right. ElevenLabs v3/v4 reads "99.9%" and "11:47 p.m." correctly; Kokoro and Qwen read words more safely ("ninety-nine point nine percent").
- Tags (ElevenLabs v3/v4): `[deep voice]`, `[whispers]`, `[intense]`, `[softly]`, `[dramatically]`, `[pause]`, `[long pause]`. One tag holds until the next.
- Mark the anchor word of every line: the word whose visual must land with it (a verb, the brand name, a number).

## Pronunciation map (`film.json`)
```json
"pronounce": {
  "NUVORA":  {"ipa": "nuːˈvɔːrə", "say": "noo-VOR-ah"},
  "Siobhan": {"ipa": "ʃɪˈvɔːn",   "say": "shi-VAWN"}
}
```
`tts.py` swaps in IPA for ElevenLabs and the `say` spelling for Qwen3 and Kokoro. With the ElevenLabs **connector**, write `/nuːˈvɔːrə/` directly in the prompt.

**Verify after generation:** `words.py` on the take. A transcript close to the intended sound is right; the name spelled out letter by letter, or an unrelated word, means a wrong take.

## Director's check before spending credits
- [ ] Every claim is in `brand.json → facts` or `project.json` (with source).
- [ ] The hook works with the sound off (on-screen text carries it).
- [ ] No line could be pasted onto a competitor's site.
- [ ] Word count within budget; one silence beat planned.

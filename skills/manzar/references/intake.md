# P2 · Intake: ask little, ask well

You ask **after** P1, because by then most answers are already in the sources. Ask in ONE round with at most 4 questions. Use the agent's structured question tool when it exists (Claude: AskUserQuestion; others: a numbered list with suggested defaults). Every question offers your recommended answer first.

## Always ask (unless already given)
1. **Pronunciation** of the brand name, and of any person or product names in the script. Offer your best guess, e.g. "NUVORA → *noo-VOR-ah*?". A wrong name means a full re-record and wasted credits.

## Ask only if the sources don't settle it
| Unknown | Question | Default when "do as you please" |
|---|---|---|
| Goal | What should viewers do after watching? (buy, book, hire, try, follow) | the site's main CTA |
| Format | Where will it play? 16:9 (YouTube/site), 9:16 (Reels/TikTok/Shorts), 1:1 or 4:5 (feed) | 16:9, plus offer a 9:16 teaser |
| Length | 15 / 30 / 60 / 90 s | 30 s for businesses and people; 60–70 s for products with mechanisms |
| CTA | URL, handle, command or phrase for the end card | domain or repo name |
| Music | Your own track (send the file), a taste I turn into a score ("dark cyber", "warm lo-fi"…), or none? | a taste derived from the brand tone |
| Voice feel | e.g. deep documentary, low muffled hacker, warm friendly, young energetic | derived from the brand tone |
| Music feel | e.g. dark cyber, cinematic orchestral, lo-fi, upbeat | derived from the brand tone |
| Missing must-haves | logo (SVG), portrait, product photos | work around them; don't block |

## Talking head / your own footage: also ask (pick the ones the sources don't settle)
| Unknown | Question | Default when "do as you please" |
|---|---|---|
| Transcript | Your own SRT/VTT, a transcription connector (ElevenLabs Scribe, WhisperAI), or a local Whisper model (private, free, big download)? | their SRT if one exists, else a connector if present, else local `small` (English) / `large-v3` (other languages) |
| Caption script | Native script, romanized, English, or bilingual? And the spelling of names and terms. | the language spoken, in its usual social-media script |
| Watched where | Mostly phones (Reels/Shorts), or desktop/TV? | phones: the mix is judged on a phone speaker |
| Music | None, vocal-only (nasheed, a cappella), or instrumental? | none for religious content; otherwise a soft instrumental |
| Never show | Anything that must not be depicted (faces, figures, places)? | the strictest norm of the subject's tradition |

**Before the full build, show 2–3 style frames** (the caption look plus one graphic/b-roll beat) and get a yes. It costs a minute and saves a rebuild.

## Never ask
- Things you can read yourself: colors, fonts, services, numbers, clients.
- Permission to do the obvious next step.
- More than one round, unless the user's answer opens something genuinely new.

## Answer handling
Write the answers into `STYLE-BRIEF.md` (intake block) and `film.json` (`pronounce`, `format`, `duration`). If the user says "you decide", state your assumptions in one line and continue.

## Subject-specific must-checks
- **Business or agency:** real client names and testimonials (exact quotes), service names as the site writes them, locations, CTA.
- **Local business:** address, hours, booking method, signature offers, real reviews, photos of the place.
- **Person or personal brand:** their portrait (supplied), 3–6 work samples, one sentence in their own voice, handle.
- **Product or app:** the 3 mechanisms worth showing, the proof (tests, metrics, users), where to get it.
- **Event:** date, place, confirmed names only, RSVP link.

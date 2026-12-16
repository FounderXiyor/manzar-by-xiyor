# The audit: independent eyes on every inch before export

The agent that built the film is the worst judge of it. Before the final render, run **four independent auditors**. Each one gets only the brief below and the files (not your reasoning), so they see what a viewer sees.

## How to run them
- **Claude Code / agents with sub-agents:** launch all four **in parallel**, one message with four sub-agent calls (Claude Code: the Agent tool, general-purpose type). Give each the film folder path and its brief verbatim. Run them in the background if supported; you're notified when each finishes.
- **Agents without sub-agents (Gemini CLI, Cursor, ChatGPT):** run the four briefs **one after another yourself**. Start each with a fresh read of the files, and don't reuse your memory of building the film.
- **Before launching:** run `render snap film/index.html every:0.5`, then `sheet`, so the auditors have frames. Make sure `qa/qa.md` and the `qa_audio` output exist.

Each auditor returns **findings only**, as JSON lines:
`{"auditor": "...", "severity": "blocker|major|minor", "t": 12.4, "issue": "...", "fix": "..."}`
Then you fix every blocker and major issue, re-render the touched ranges, and re-run the auditor(s) that found them until they come back clean. Minor issues: fix them or justify them in one line.

## Auditor 1 · Picture (frame by frame)
> You are a senior motion-graphics director auditing a film before delivery. Folder: <film>. Look at EVERY image in `snaps/` (one per 0.5 s, in time order) and `qa/qa.md`. Report every frame where:
> - text is clipped, overlapping, too small or low-contrast;
> - anything sits in the platform UI zones (9:16: bottom 20 %, right 160 px);
> - a face is covered;
> - a transition frame looks broken (blur trails over text, half-faded overlaps);
> - the picture is static for more than 2.5 s;
> - a scene reads like a slide;
> - the through-line disappears;
> - b-roll doesn't match what is said;
> - the first frame is weak as a thumbnail, or the last frame doesn't land.
>
> Give the time, what's wrong and the exact fix. Findings only, as JSON lines.

## Auditor 2 · Captions and sync
> You audit captions and timing. Folder: <film>. Read `captions.json`, the words file (`assets/*.words.json` or `voice-placement.json`) and `STYLE-BRIEF.md`, and look at `snaps/`. Report:
> - caption words that don't match the speech;
> - chunks that start more than 0.1 s late or end before the word;
> - lines over 22 characters (9:16) or 44 (16:9);
> - chunks shorter than 0.6 s;
> - emphasis on the wrong words;
> - a caption style that doesn't fit the content, brand or platform;
> - collisions with faces, burned-in text, lower thirds or reel UI;
> - any on-screen number, name or label that appears before the voice says it;
> - the wrong caption script or language, inconsistent spelling of names or terms, honorifics too big or alone on a line;
> - captions over bright areas without a shade, or crowding a photo card.
>
> Findings only, as JSON lines.

## Auditor 3 · Sound
> You audit the soundtrack. Folder: <film>. Run `python <skill>/scripts/run.py qa_audio film.json` and read it, then read `film.json`. Check:
> - loudness (−14 LUFS ±1), true peak ≤ −1.5 dBTP;
> - speech overlaps and speech past the end;
> - music edits outside the source;
> - whether the music's hits land on visual hits (compare `music.json` beats and hits, or `contour`, with the cue times);
> - whether the silence beat is really silent;
> - SFX density (every visible event has a cue, about 1.2–1.6 per second for a graphic-heavy film, fewer for dialogue);
> - SFX not masking words;
> - the music ducking under the voice;
> - for footage, whether the dialogue clean-up is too strong (watery or robotic);
> - voice vs music in `assets/mix-report.json` (phone band: speech 12–20 dB over music), a singer in the music fighting the speaker, hiss or wash in the music;
> - a mix older than the cut (`qa_audio` stale-mix error).
>
> Findings only, as JSON lines.

## Auditor 4 · Facts, brand and story
> You audit truth and fit. Folder: <film>, plus `analysis/`. Compare every on-screen and spoken claim, number, name and quote against `analysis/brand.json` → facts, `project.json` and the transcripts. Report:
> - anything without a source, and quotes that aren't exact or attributed;
> - names spelled or pronounced inconsistently with the `pronounce` map;
> - off-brand words (compare with brand.md's signature words);
> - a hook that needs sound to work;
> - a concept that repeats a past fingerprint (`learn recent`);
> - a CTA that's missing or wrong;
> - licensed b-roll without an entry in `licenses.json`.
>
> Findings only, as JSON lines.

## After the final encode: verify the MP4 itself
The auditors look at the project. The delivered file gets its own check: `verify <mp4> --film film/film.json --words <captions words.json> [--phone]` (`delivery-checks.md`). Lengths, black frames, loudness, the words actually heard vs the captions, and frames at every transition.

## After the audit
Write `film/AUDIT.md`: each finding, the fix applied, and the re-audit result. Report the counts to the user at delivery ("4 auditors, 11 findings, all fixed; 2 minor kept on purpose: …").

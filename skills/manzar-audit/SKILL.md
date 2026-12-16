---
name: manzar-audit
description: Independent quality control for a video before delivery. Automated QA of the page and the mix, then four parallel sub-agent auditors (picture frame by frame, captions and sync, sound, facts and brand), then a check of the final MP4 itself. The final check covers video and audio length, black or frozen frames, loudness and true peak, the words actually heard vs the captions (also through a simulated phone speaker), and frames at every transition. Use for "audit this", "check the video", "is it ready to post", "QA", "verify the MP4". Runs on the manzar core skill.
license: MIT
metadata:
  author: XIYOR
  version: "2.0.0"
---

# Manzar · Audit and delivery checks

The agent that built the film is the worst judge of it. Check the project, have independent eyes audit it, then check **the file the viewer gets**.

**Engine:** the sibling `manzar` skill. **S** = `../manzar/scripts`; run tools as `python S/run.py <tool> …` with the absolute path. Boot: `learn show`, read `../manzar/references/mistakes.md` (all sections: the auditors check them).

## Three gates
1. **Automated QA** (`references/qa.md`):
   - `qa_film film/index.html` and `qa_audio film/film.json` must report **0 errors**; justify every warning in one line.
   - `qa_audio` catches stale mixes, mix length, loudness, overlaps, dead air, and music vs voice in the phone band.
2. **Sub-agent audit** (`references/audit.md`):
   - Run `render snap film/index.html every:0.5` and `sheet` first.
   - Launch the **4 auditors in parallel**, each with its brief verbatim: picture, captions and sync, sound, facts and brand. Agents without sub-agents run the briefs one by one from a fresh read.
   - Fix every blocker and major finding, re-render the touched ranges, re-audit, and write `AUDIT.md`.
3. **The final MP4** (`references/delivery-checks.md`):
   - `encode` itself refuses missing frames and a stale or wrong-length mix. It repairs a black frame 0 and falls back to `-v2` if the output is locked.
   - Then run `verify <mp4> --film film/film.json --words <captions words.json> [--lang …] [--phone] --frames <every transition>`:
     - lengths, black or frozen frames, loudness and true peak;
     - the words heard vs the captions (or timing, if the captions use another script);
     - phone intelligibility;
     - frames to look at.

## Report at delivery
- QA counts.
- Auditor findings: fixed, or kept with a reason.
- `verify` results (word agreement % or timing, loudness, black frames).
- That the user should listen once on a phone and once on headphones.

## Never
- Export with QA errors, or with open blocker or major findings.
- Deliver without `verify` on the actual MP4.
- Patch a crashed render by hand: re-render the printed `--from/--to` ranges.

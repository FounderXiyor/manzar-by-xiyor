# xiyor-audit

Independent quality control, in three gates:

1. **Automated QA** of the page and the mix: text, safe zones, fonts, frozen or black frames, loudness, overlaps, dead air, stale mix, music vs voice.
2. **Four sub-agent auditors in parallel:** picture (frame by frame), captions and sync, sound, facts and brand. Every blocker and major finding is fixed and re-audited, and logged in `AUDIT.md`.
3. **The final MP4**, with `verify`:
   - video, audio and film lengths;
   - black or frozen frames;
   - loudness and true peak;
   - the words actually heard vs the captions, also through a simulated phone speaker (captions in another script are checked by timing);
   - frames at every transition.

| Reference | What it covers |
|---|---|
| `qa.md` | the automated checks |
| `audit.md` | the four auditor briefs |
| `delivery-checks.md` | encode guards, `verify`, render-speed and practical traps |

**Example:** `/xiyor verify ./final.mp4`

---
Part of **[XIYOR](../../README.md)**. Install all skills with `install.ps1` / `install.sh` from the repo root. This skill runs on the core [`xiyor`](../xiyor) skill's tools, so keep both installed.

# xiyor-captions

Captions designed like an editor would design them, and exactly right.

- **Designed lockups:** the person is cut out of every frame, and each line gets one hero word placed around the head (Z-lockup, text behind the head, flank, cascade, label, orbit), with quiet lines between the loud ones.
- **Any language and script:** native, romanized or bilingual, and right-to-left (Urdu, Arabic) with proper fonts.
  - Names and sacred terms keep one agreed spelling.
  - Honorifics are set small and stay on the same line.
- **On time:** word starts are snapped to where the speech really begins. You can import your own SRT instead of transcribing.
- **Checked:** contrast over bright areas, platform safe zones, and sync with the final MP4.
- **Delivered** burned in, plus `.srt` / `.vtt`.

| Reference | What it covers |
|---|---|
| `caption-design.md` | the design logic, devices, looks, language rules, layout traps |
| `captions.md` | the one-line styles, timing, chunking, sidecars, matching a reference |

**Example:** `/xiyor captions ./interview.mp4 --look editorial`

---
Part of **[XIYOR](../../README.md)**. Install all skills with `install.ps1` / `install.sh` from the repo root. This skill runs on the core [`xiyor`](../xiyor) skill's tools, so keep both installed.

# P8 · QA: no export until it's clean

## 1. Automatic checks
- `qa_film film/index.html [--step 0.25]` samples the whole film. The report goes to `film/qa/qa.md`; exit code 1 means errors.
  - **ERROR:**
    - a script error, fonts not loaded, or `Math.random`/`Date.now`/`performance.now` in `render`;
    - a `<video>` that isn't bound or can't be decoded;
    - the timeline running longer than `DURATION`;
    - text that's too small, clipped by the frame edge, or overlapping other text (persisting);
    - a black stretch over 1 s mid-film.
  - **WARN:** frozen picture over 2.5 s · text in a reel's UI zones · text readable for less than 0.6 s · `setInterval` in the page.
- `qa_audio film/film.json` after `place_vo` and `mix`.
  - **ERROR:** speech overlapping speech · speech past the end · a music edit reading past the source · unknown SFX · loudness off target by more than 2 LU · true peak above −0.5 dBTP.
  - **WARN:** dead air · voice in the first 0.3 s · a planned silence that isn't silent.

Fix every ERROR. For each WARN, fix it or write one line explaining why it's intended (e.g. "montage words flash on purpose").

## 2. Look at every second
`render snap film/index.html every:1` → `sheet film/snaps film/sheet.jpg` → read the image. Then snap again at every transition midpoint and every word slam. Look for:
- a beat that looks like a slide (static, centered text on a flat background);
- the through-line lost in a beat;
- repeated shots under consecutive word slams;
- text fighting footage (add a dark pocket or move it);
- anything on screen before the voice says it (stats, names, labels);
- ugly mid-transition frames (blur trails over text, a half-faded overlap).

## 3. Director's pass (write it down, then fix)
List the **5 weakest moments** as a demanding creative director would. Typical:
1. A hook that needs the sound to work.
2. A dead second between beats.
3. A word slam landing off its word.
4. A scene with two competing focal points.
5. An ending that just fades instead of landing.

Fix them, then repeat steps 1–2 for the touched ranges.

## 4. After encoding
Pull frames from the **MP4** at every transition (`ffmpeg -ss t -i film.mp4 -frames:v 1 …`), sheet them and look. The export can differ from snaps when footage seeks or a worker loads differently. `render export` exits with code 2 if frames are missing; re-run the range it names.

## 5. Report honestly
You can't hear audio. Say which checks passed (QA reports, loudness numbers), and ask the user to listen once and tell you about voice level, character FX intensity and music balance.

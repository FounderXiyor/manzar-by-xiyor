# Delivery checks: verify the file the viewer gets

`qa_film` and `qa_audio` check the **project**. A project can pass while the MP4 is wrong: stale soundtrack, black
first frame, gaps from a crashed render worker, drift after a re-cut. So the last gate checks **the MP4 itself**.

## Before encoding
- **After any re-cut, re-run everything downstream:** captions → `mix` → render → `encode`. `encode` refuses a mix older than `film.json`, the cut or the voice, and a mix whose length differs from the frames.
- **The render must be complete.** `encode` stops on missing or empty frames and prints the exact `render export --from/--to` ranges to redo. A worker that crashes mid-render leaves silent gaps; never patch them by hand.
- **Frame 0:** the renderer warms up before the first capture of each worker, so footage is decoded. `encode` also replaces a black frame 0 with frame 1 if it still happens.

## After encoding, run this on every delivery
`verify <film.mp4> --film film/film.json --words <captions words.json> [--lang …] [--phone] --frames <every transition>`
- **Lengths:** video = audio = `film.json` duration (±0.1 s).
- **Black frames:** none at the start, none > 0.5 s unplanned. A frozen picture > 2.5 s is a warning.
- **Loudness:** −14 LUFS ±1, true peak ≤ −1 dBTP.
- **Words:** the final audio is transcribed and compared to the captions.
  - Expect ≥ 92 % of caption words heard.
  - Any word heard > 0.25 s away from its caption is drift.
  - "Heard but not in captions" phrases are usually a retake or the old soundtrack.
- **Phone:** the same through a phone-speaker band (`--phone`); expect ≥ 85 %.
- **Frames:** pulled from the MP4 at every transition. Look at every one.

## Render speed (so checks don't get skipped for time)
- `render export` defaults to half the CPU cores (max 6) as workers. Start with enough workers; adding workers mid-render to split unfinished ranges is fragile.
- After a small fix, re-render only the affected range (`--from/--to`) and re-encode.

## Practical traps
- **The output MP4 is open in a player** (file locked): `encode` writes `<name>-v2.mp4` and says so. Close the player and rename, or keep the version number.
- **Windows shells reject very long inline commands:** put the code in a script file and run that.
- **A sandboxed agent may block network calls** (downloads, APIs): ask the user to allow that one command. Don't work around the sandbox.

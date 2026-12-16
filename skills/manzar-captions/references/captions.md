# Captions that suit the film

Captions are a design element, not a subtitle afterthought. Most social video is watched muted, so the captions carry the hook. Build them with `captions <words.json> <film dir> --style … --format …` and load `captions.js` in the page. The engine draws them frame-exact from the word timings.

## Designed captions: the default for talking heads and footage
Read `caption-design.md` first. It holds the research and the logic: one hero per line, small words aligned to the hero, placement from the speaker's head, depth as a *moment*, and quiet/loud rhythm.
```
python S/run.py matte film/assets/cut.mp4                       # person cut-out + head positions (once per clip)
python S/run.py captions film/assets/cut.words.json film --style director --format 9x16 --look bold \
       --subject film/assets/cut.subject.json --audio film/assets/cut.mp4 [--avoid 0.72-0.80] [--accent "#hex"] [--emph "word,word"]
```
Then add these to the page:
- `<script src="captions.js"></script>` in `<head>`;
- `const base=footage('assets/cut.mp4'); subject(base,'assets/cut.fg.webm');`

**Devices:**
- `director` picks the device per line. It never repeats a loud device twice in a row and gives the hook the depth moment.
- Force one device with `--style lockup|depth|flank|cascade|label|orbit|quiet`.

**Looks:** `bold` (creator, yellow), `editorial` (italic serif with tracked sans), `documentary` (serif with red box), `clean` (rounded sans with gradient), or a brand look (`--brand analysis/brand.json`).

The look changes colour and type; the device logic stays.

**Check after building:**
- snap every line;
- the face is never covered;
- in depth moments, the head covers at most about a third of the word;
- lockups sit inside the safe band.

Use the basic styles below for narration-only films, screen recordings, or when the user asks for simple subtitles.

## Basic styles: choose one (in one line, say why)
| Content / platform | Style | Why |
|---|---|---|
| Talking head on Reels/TikTok/Shorts, tutorials | **karaoke** | the eye follows the spoken word; high retention |
| Hype, fast creators, energetic voices | **pop** | 1–3 words land on the beat of the speech |
| Ads, manifestos, trailers, key claims | **kinetic** | big words; emphasis words grow and change colour |
| Documentary, interviews, brand films | **clean** | calm, readable, doesn't fight the picture |
| Busy or noisy footage, TikTok-native look | **boxed** | a solid pill guarantees contrast |
| Explainers, education, step-by-step | **highlight** | a marker sweep teaches what matters |
| Tech, hacker, terminal, code | **typewriter** | characters type with the voice |
| Luxury, editorial, art, fashion | **minimal** | small lowercase mono stays out of the way |

**Match the brand:** use the brand font if it reads well at size, otherwise the style's default, and the brand accent for `active`. **Match the voice:** a slow, deep voice suits fewer and bigger words; a fast talker suits karaoke or boxed with 4–5 words.

## Match a reference ("captions like this reel")
Run `analyze_reel` on the reference, look at its frame sheets, and write a `style.json`:
```json
{"font": "Montserrat", "size": 72, "weight": 800, "case": "upper", "color": "#FFFFFF", "active": "#FFE14D",
 "stroke": "#000000", "shadow": true, "y": 0.62, "align": "center", "maxWords": 3}
```
How to read the reference:
- **Size:** measure the cap height against the frame height and multiply by the stage height.
- **Font:** name the closest Google Font (heavy geometric sans like Montserrat or Poppins; condensed like Anton or Bebas Neue; rounded like Nunito).
- **Case:** upper or sentence.
- **Colours:** base and highlight.
- **Background:** pill or outline.
- **Position:** y as a fraction of the height.
- **Grouping:** words per screen.
- **Motion:** pop or karaoke.

Then run `captions … --style <closest> --style-json style.json`. You copy the *style*, never their words.

## Rules
- **Never cover:**
  - faces (look at the frames, and move `y` if the speaker's chin sits at the caption line);
  - burned-in text (`--avoid` the `burned_in_text_bands` from `analyze_footage`);
  - the 9:16 reel UI (bottom 20 % and the right-hand buttons; handled by default);
  - lower thirds (they place themselves above the caption line).
- **Readability:**
  - at least 28 px at 1080 (QA enforces this);
  - ≤22 characters per line on 9:16 and ≤44 on 16:9;
  - each chunk on screen ≥0.6 s (the script holds chunks until the next one starts).
- **Filler words** are dropped from captions automatically. Numbers, brand words (`--emph`) and ALL-CAPS words get emphasis.
- **Deliver `captions.srt`/`.vtt` too.** YouTube and LinkedIn use them for accessibility and search, even when captions are burned in.
- **QA:** `qa_film` flags caption collisions with other on-screen text. Also check one snapshot per chunk type: a long chunk, a number, the last line.

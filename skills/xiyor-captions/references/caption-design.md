# Caption design: the logic behind creative captions

This is research-based. Sources:
- **Three professional talking-head edits**, captured frame by frame across their full length: a 15 s "clean text" reel, a 68 s editorial-collage reel and a 32 s documentary-style reel (Behance, 2026).
- **About 12 more professional stills.**
- **The style systems of caption tools:** Captions.ai (30+ presets), Submagic (Hormozi variants), Blitzcut's 2026 trend guide.
- **The Netflix timed-text guide.**
- **The "Dynamik" study** (Nishida et al., IUI '25). Content words were shown big and function words at 2/3 size. This improved self-rated comprehension and readability and lowered effort, mostly for non-native viewers. Quiz scores didn't change.

The generic look ("every word the same size, a bottom block, the spoken word turns yellow") is what *tools* do by default. Professional editors do something different: they **design each line as a small typographic composition placed around the speaker's body.** The rules below are what they consistently do.

## 1. Every line has ONE hero
- The **hero** is the word that would survive if you texted the line in one word. Usually that's the noun, verb, number or adjective carrying the point ("Denied", "Credit", "Care", "Family", "END", "Brand").
- **Function words** (articles, pronouns, auxiliaries, prepositions) become **small**.

Pro ratios are far stronger than the study's 2/3:

| Role | Size | Notes |
|---|---|---|
| hero | 3–4.5× the small text, about 8–14 % of frame height on 9:16 | |
| small | about 2.6–3.4 % of frame height (≈ 50–64 px on 1920) | never under 28 px |

How XIYOR picks the hero, in order:
1. a user emphasis word;
2. a number, money or percentage;
3. the word spoken **loudest** relative to its line (audio stress);
4. the longest content word;
5. a position bonus near the end of the line, where punchlines land.

A line with no strong content word gets **no hero** and becomes a quiet line.

## 2. The reading path is designed
Small words are **aligned to the hero's edges**, so the whole line reads as one block (a "lockup"). The eye never jumps back up-left.
- **Z-lockup:**
  - lead-in words small, top-left, aligned to the hero's left edge;
  - the hero;
  - tail words small, bottom-right, aligned to the hero's right edge.

  Example: "Tired of getting / **Denied** / for". Lead-ins can also sit top-right, tucked into the hero's corner ("When was … the / **Last**").
- **Staircase (cascade):** each line steps right and down ("They / wouldn't / **Care**", "If / You are not doing / Digital Marketing / for your / *Brand*"). It suits serif and editorial looks; it reads like a sentence being set.
- **Masthead:** small lead-in stacked above a huge word ("CITY IN THE / **AIR**", "I TRAVEL / **ALONE**").

## 3. Placement comes from the body, not a fixed y
The face is sacred: no text over eyes or mouth, ever. The person's head box decides placement, using five zones:

| Zone | Where | Used for |
|---|---|---|
| **chest** | below the chin, above the hands (≈ 58–72 % height on 9:16 talking heads) | the default for lockups; the strongest reading spot because it's right under the eyes |
| **masthead / behind** | upper third, behind the head | the depth moment (see 4) |
| **flank** | left and right of the head at eye height | contrasts and pairs ("Attention is \| head \| Currency"); orbit build-ups |
| **negative space** | the largest empty area (often above the head when the person is small in frame) | cascades and editorial lines |
| **lower band** | lower third, over a soft dark gradient | documentary lines when the chest is busy |

Platform UI is excluded every time: 9:16 keeps the bottom about 20 %, the top about 10 % and the right-hand button column clear.

## 4. Depth (text behind the person) is a *moment*, not a mode
**What pros do:**
- a **short** word (3–6 letters is ideal, 8 at most);
- **tall and condensed**, so it reads with letters hidden;
- placed in the upper third so the **head covers at most about a third of it**, usually one middle letter;
- often a vertical fade so the letters dissolve toward the shoulders.

**When:** once to three times per video, on the hook, the turn or the punchline ("END"). It works because it breaks the 2D plane exactly when the story turns.

**Build-up:** right before it, small words appear **orbiting the head** ("But … it's … not … the"), then the big word lands behind.

**Technique:** a per-frame alpha matte of the person (`matte` tool). The layers are footage → text → the person cut out → front text.

## 5. Rhythm: quiet and loud
Pros alternate:
- **quiet lines:** small, one line, low motion;
- **loud lines:** a lockup, depth, a label or a cascade, on the hook, problem, turn, numbers and CTA.

About one loud moment every 3–5 s. Never the same loud device twice in a row. Not every word needs dressing; a line can even skip captions while a graphic (a card or chips) tells it.

## 6. Motion follows role
| Role | Entry | Duration |
|---|---|---|
| small words | rise 30–40 % plus fade, each as it's spoken | 100–140 ms |
| hero | lands with weight: scale 1.35→1 with blur 10→0, or a fast mask wipe | 180–250 ms |
| depth word | rises from behind the shoulders (y +35 % → 0), slow drift after | 300–400 ms |
| label box | the box wipes in left to right, then the word | 200 ms |
| exit | the whole lockup cuts or fades out together | ≤ 100 ms |

There's a gentle "life" drift on the hero while it holds (scale 1→1.03). No spinning, no flashing; the trend guides call those out as cheap.

## 7. Colour and type
- **One accent per video.** It's used only on heroes and label boxes, and comes from the brand, or yellow, red or orange-gold. Small text is white. A gradient is allowed on the hero (orange→gold, red→transparent for depth).
- **The hero is set in a contrasting family** from the small text. That contrast is what makes captions look *designed*:

| Hero | Small |
|---|---|
| condensed sans (Anton, Bebas) | neutral sans (Inter, Montserrat) |
| italic serif (Instrument Serif, Playfair) | sans small caps |
| heavy rounded sans (Poppins 800) | light sans |
| serif in a box | serif |

- Always add a shadow or stroke on footage. "Any style that works without an outline on one background fails on another."

## 8. Devices: when to use which
| Content of the line | Device |
|---|---|
| hook or punchline with one dominant short word | **depth** (masthead behind the head), preceded by an **orbit** build-up when the setup is 2–4 words |
| an ordinary statement with a clear hero | **lockup** (Z-tier) at the chest |
| a number, price or percentage | **lockup** with the number as hero (biggest size) |
| a contrast or pair (X vs Y, before/after, "not A, B") | **flank**: one side of the head each |
| a reflective, editorial or quote-like line, or calm brand films | **cascade** (staircase, serif look) |
| a CTA, label or verdict ("Care", "Brand", "Book now") | **label** (hero in a solid accent box) |
| a list of 2–4 items | a stacked typographic list (kicker + items, hairline rules) beside the person; avoid pill/chip boxes, which read as a template |
| a filler or transition line | **quiet** (one small line, no hero) |

## 9. Readability limits (all formats)
- On screen at least 0.6 s (Netflix allows 5/6 s) and at most 7 s per lockup.
- At most about 6 words per lockup. Small rows hold up to about 4 words.
- The hero is fitted to at most 86 % of frame width (depth words may reach 96 %).
- Never split a name, number or noun from its article across tiers.
- Deliver `.srt`/`.vtt` alongside: designed captions are for the picture; the sidecar is for accessibility.

## 10. Looks (`--look`)
| Look | Hero | Small | Accent | Feel |
|---|---|---|---|---|
| `bold` | Anton (upper) | Montserrat 700 | #FFD23F yellow | creator, business, energy |
| `editorial` | Instrument Serif italic | Inter 500 upper, tracked | #FFFFFF or brand | luxury, personal brand, essays |
| `documentary` | Libre Caslon (in an accent box) | Libre Caslon | #E0303A red | news, stories, explainers |
| `clean` | Poppins 800, gradient | Inter 600 | orange→gold | coaches, SaaS, friendly |
| `brand` | brand display font | brand body font | brand accent | anything with a brand kit |

The look sets colours and type; the **device logic stays the same**. Change colours freely; the layout logic is what makes it work.

## 11. Language, script and sacred terms
- **Ask which script** the captions use: native script, romanized (e.g. Roman Urdu), English, or bilingual. Never assume English for non-English speech. A translated line is new copy: show it to the user.
- **Right-to-left scripts** (Urdu, Arabic, Persian, Hebrew): set `dir="rtl"`, use a font that has the script (Noto Nastaliq Urdu, Noto Naskh Arabic, Amiri), and check the word order in the frame, not only in the file.
- **Names and special terms** keep one agreed spelling everywhere (ask for the list). Keep sacred formulas in their proper script, even inside romanized captions.
- **Honorifics and formulas** (ﷺ, رضی اللہ عنہ / عنہا, and equivalents in other traditions): smaller than the name they follow (about 0.6×), on the same line, never alone on a line, and fade-only (no bounce or pop).

## 12. Layout traps that shipped before
- **Bright backgrounds** (sky, marble, snow, white walls) behind white text: add a feathered shade or gradient under the line. `qa_film` contrast warnings catch most of them; check the frames anyway.
- **Cards and photos:** leave air around a photo card, and centre the caption in the free space below it, not stuck to the card's edge.
- **Rows:** generous line spacing between caption tiers (≥ 0.25 em); cramped rows read as one blob on a phone.
- **Timing:** the word must already be audible when it appears. Word starts are snapped to the speech onset (`transcript snap`); spot-check three lines by frame and ear.
- **The logo** stays inside the platform safe zone (`../../xiyor/references/formats.md`), and never under the top bar or the like/comment buttons.

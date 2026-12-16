# Vertical teaser (9:16 reel, 15–25 s)

It reuses everything (palette, fonts, through-line, footage, narration take, score), so it costs **no new credits**. Scaffold it with `new_film film/teaser --format 9x16 --duration 20 --brand analysis/brand.json`, then point asset paths at `../assets/`. **Shape:**
- hook in under 1 s;
- a montage of 3 locked words at 0.25–0.34 s cuts (pin a different shot under each word slam);
- a silence beat, then the pivot and the hero's reveal;
- a 4-panel feature sizzle, 0.85 s each: a mini animation plus one mono label (a kicker or numeral, no pill box);
- proof counters, then the logo slam with tagline and CTA.

**Safe zone:** key text between y 260 and 1480, nothing in the right 160 px below y 1300. Captions help, because reels autoplay muted.

**Audio:** `teaser/film.json` reuses the take. Use a 4th "last word" on segments to cut phrases short ("released twice"). Put the music's biggest hit on the last montage word, right before the silence.

**Commands:**
- `python S/run.py render snap|export teaser/index.html` (size comes from FORMAT 9x16)
- `python S/run.py mix teaser/film.json`
- `python S/run.py encode teaser <Name>-teaser-9x16.mp4`

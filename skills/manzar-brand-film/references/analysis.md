# P1 · Understanding the input completely

The film is only as good as what you understood. Every analyzer writes a file, and you **read it**. Being "pressured to check everything" means the coverage rules below are not optional.

## Code project (`scan_project <dir> analysis`)
- If the folder also holds things that aren't the project (other tools, backups, old renders), skip them: `scan_project <dir> analysis --exclude backups --exclude "tools/*"` (repeatable; folder name or relative path/glob).
- Read `project.json` → `docs` (README first), `run`, `tests`, `media`, `facts`, `ui_surface`, `git`.
- Open and read the key source files: the entry point, the core module, and anything named after the product's main idea. You need to understand the *mechanisms* well enough to show them as visuals (e.g. a queue that re-sorts, a lock, a hand-off between processes).
- **Proof:** test names, test output and benchmarks. If the project can run safely (it has a documented run or test command), run the tests and capture the real terminal output. That beats any claim.
- **Footage:** for a web or desktop UI, run it (dev server or build) and record it with `capture_site` against localhost, or with puppeteer screencasts of real flows. For a CLI or library, use real terminal output and code.
- **Coverage rule:** `all_files` is the inventory. Nothing important may be unread just because it wasn't in the README.

## Website (`crawl_site <url> analysis/site --max 30`, then `capture_site`)
- **Coverage rule:** read `coverage.txt`. Every same-origin page is either crawled or listed with a reason (file, auth, cart, over the limit). If useful pages were cut off by `--max`, raise it.
- Read every page's `h1`, headings, CTAs and text in `site.json`. Facts and client names come from there, each with its URL.
- Look at the stills (`pages/<slug>/s-NN.png`) of the pages you'll quote. Note visual signatures: 3D heroes, illustrations, grids, motion.
- **Footage:** `capture_site <page> film/capture --hero 10 --scroll 24` for the home page and 1–2 key pages. **Watch the whole `hero.mp4`** before choosing an in-point; 3D heroes often assemble 10+ s in.
- The capture scripts already handle loaders, late popups (newsletter, consent, chat), inner scroll containers and scroll-snap. They never accept or submit anything.

## Reference videos (`analyze_reel <file|url> analysis/reel-N`)
- **Ask before downloading** someone else's video. Social links are fetched by `fetch_media.cjs`, trying routes in order:

  | # | Route | Notes |
  |---|---|---|
  | 1 | public (yt-dlp) | YouTube, Vimeo, most TikTok and X, Instagram when it isn't rate-limiting |
  | 2 | **the user's own session** in Manzar's browser profile | cookies → a private cookies.txt → yt-dlp |
  | 3 | `--cookies <file>` | a file the user exported themselves |
  | 4 | `--browser-cookies firefox` | only with the user's explicit OK; Chrome and Edge on Windows encrypt cookies, Firefox works |
  | 5 | capture | in the signed-in profile: take the media the page loads, or record the playing video (no audio) |

- **Smart options:**
  - `--section 1:20-1:50` downloads only the part you study; use it for long YouTube videos.
  - `--subs` adds captions as a fast transcript, in a separate pass that can never block the video.
  - `--items 1-3` takes several playlist, channel or carousel entries.
  - `--max-height 1080` caps the resolution.
  - YouTube uses the bundled Node as its JS runtime.
- **Not offered:** disguising an automated browser to slip past a login wall ("download without authentication by extracting streams"). That circumvents the platform's access control. When a platform gates content, use the user's own session or their file.
- **Exit 3 = LOGIN_REQUIRED.** Instagram now gates reels behind login, including the embed page. Ask the user ONE question:
  - (a) run `/manzar login instagram`. A Manzar window opens and they sign in themselves; a secondary account is recommended. It closes once the session exists.
  - (b) save or screen-record the reel and send the path.

  Don't open the link in your own browser and stall on the login page. `fetch_media --status` shows saved sessions; `--logout <platform>` forgets one.
- Sessions live in `~/.cache/manzar/browser-profile` and `~/.cache/manzar/cookies/` (private to this machine, never in the repo). Manzar is read-only on every platform.
- **Coverage rule:** look at `shots.jpg` (one frame per shot) **and every `frames-NN.jpg`** (the whole video at 4 fps). Then read `reel.json`: cadence (average and fastest shot), cuts per 10 s, silent beats, words per minute, palette per shot, transcript.
- Write down for each reel:
  - aspect;
  - hook (first 1.5 s);
  - cut rhythm;
  - type: family, case, size and where it sits;
  - text motion;
  - transitions;
  - b-roll kind;
  - color treatment;
  - sound: silence beats, risers, hits;
  - ending and end-card layout;
  - and if it's a tutorial, the **method** it teaches.
- Extract 6–10 shared rules. You take **rhythm and devices**, never footage, music, logos, faces or the exact look.

## User files
Look at every image and clip. Note the logo: SVG is best, otherwise the largest PNG; never redraw a logo by hand. Note portraits (only people the user supplied), product shots and brand guides. Feed images to `brand --images <dir>` for palette sampling.

## Brand profile (always): `brand analysis --site … --project … --images … [--text notes.md] [--name "Brand"]`
`brand.md` gives you palette (dominant and accents), fonts, tone guess, signature words and phrases, taglines, CTAs, the facts list with sources, and the **names to ask pronunciation for**. Treat `brand.json → facts` as the only numbers the film may show.

## The P1 gate, written down before moving on
```
What it is (one line): …
Who it's for / what they want: …
Strongest true facts (3–8, each with its source): …
Tone (3 adjectives + 3 signature words): …
Palette / fonts: …
Names to pronounce: …
Best real footage available: …
What the references teach (if any): …
```

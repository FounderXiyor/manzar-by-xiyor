# Using XIYOR

XIYOR makes finished, cinematic videos: launch films, promos, ads, reels and shorts, teasers, explainers and brand intros. Tell it what you want; it does the research, script, voice, music, animation, sound effects, quality checks and the final MP4.

## Commands
| Command | What it does |
|---|---|
| `/xiyor <request>` | Makes the video. Examples below. |
| `/xiyor setup` | First-time install of tools: Python venv, local voice, renderer, sound kit. Add `-Qwen` for local Qwen3-TTS. |
| `/xiyor doctor` | Shows what works on this machine and which voice providers are available. |
| `/xiyor voices` | Lists and suggests voices for your brand. |
| `/xiyor edit ./clips` | **Footage mode**: turns your raw clips into a tight edit with captions, b-roll, graphics and sound. |
| `/xiyor captions video.mp4` | Designed captions: one big hero word per line, small words around it, text that goes *behind* your head on the big moments. Looks: bold, editorial, documentary, clean or your brand. Plus an `.srt` file. |
| `/xiyor autopilot <request>` | Fully hands-off: it only asks name pronunciation and anything that costs money. |
| `/xiyor music <your file / a taste / none>` | Your own track (it cuts to the beat), a described taste turned into a score, or no music. |
| `/xiyor audit` | Four independent reviewers check picture, captions, sound and facts before export. |
| `/xiyor teaser` | Makes a 9:16 reel from your last film (no new voice or music credits). |
| `/xiyor login instagram` | Opens a XIYOR browser window so **you** can sign in once (Instagram, TikTok, X, Facebook, LinkedIn, YouTube…). Social reference links then work. A secondary account is recommended. |
| `/xiyor fix <what>` | Changes something in the last film and re-renders only what changed. |
| `/xiyor learn <feedback>` | Teaches it your taste ("loved the hacker voice", "never use serif fonts"). |
| `/xiyor credits` / `/xiyor help` | Credits, or this guide. |

In Codex use `$xiyor …`. In Gemini CLI and Cursor, `/xiyor …` works after install, or just ask for a video.

## Examples
```
/xiyor 30s promo for mybrand.com, low mysterious voice, end on the URL
/xiyor launch film for this repo (60s) + 9:16 teaser
/xiyor reel about me for Instagram, portfolio in ./work, my name is pronounced "Ay-zah"
/xiyor ad for my salon Luna Studio, photos in ./photos, CTA "book on WhatsApp"
/xiyor make it feel like ./refs/inspo.mp4 but for my bakery
/xiyor hiring video for our studio, 45s, warm voice
```

## What it asks you (only what it can't find itself)
1. **How to pronounce names.** Always, because a wrong name wastes a re-record.
2. Goal, format and length, but only if your site or project doesn't make them obvious.
3. Missing must-haves (a logo, a portrait), only when they matter.

Say "do as you please" and it decides everything else, telling you what it assumed.

## Give it great input, get a great film
- **A URL:** it crawls every page, records your site's motion, and uses your real numbers, services and clients.
- **A project folder:** it reads the whole project, runs your tests for proof, and records your app.
- **Reference videos:** it studies their rhythm frame by frame. It never copies footage or music. For Instagram and other login-walled links it asks you to sign in once (`/xiyor login instagram`) or to send the file. It never types your password.
- **Photos and logos:** it uses yours, never invented people.
- **A voice feel:** "deep documentary", "low muffled hacker", "warm", "energetic". **A music feel:** "dark cyber", "orchestral", "lo-fi"…

## Voice styles
| Say | You get |
|---|---|
| (nothing) | a voice matched to your brand's tone |
| "hacker voice" | low, muffled, mysterious, with a whisper layer and a dark room |
| "radio / intercepted" | band-limited, crushed comms |
| "deeper" | lower and warmer |
| "ghostly" | breathy, airy, wide |
| "robotic" | vocoder-like |

**Providers:**
- the ElevenLabs connector or API key: best quality;
- **Qwen3-TTS:** local, including the *Ryan* voice, and it can design a voice from a description;
- **Kokoro:** local and free.

## Costs
ElevenLabs free tier = 10,000 credits a month. A 30 s film is about 900 credits for voice (two takes) plus about 900 for music. XIYOR always shows the estimate first. Local voices (Qwen3, Kokoro) and the synthesized music bed cost nothing.

## What you get back
- An MP4 (1080p, 60 fps, mixed to −14 LUFS), and on request a 9:16 teaser.
- Which facts it used and where each came from.
- The editable film folder (`index.html`, `film.json`, `STYLE-BRIEF.md`).

## It learns
After each film it asks for a 1–5 rating and a line of feedback, and remembers it (`learnings/`). Things you consistently like or dislike become rules in its `SKILL.md`. Run `/xiyor learn "<note>"` any time.

## Prompt that gets the best results
```
/xiyor [length] [format] video for [what/who] at [URL or folder].
Goal: [what viewers should do]. Audience: [who].
Pronounce: [names → how]. Voice: [feel]. Music: [feel]. End with: [CTA].
Give me 3 concepts, pick the strongest, run the harsh director's pass before rendering. Also make a 9:16 teaser.
```

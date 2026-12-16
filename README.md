<p align="center">
  <img src="skills/xiyor/assets/brand/xiyor-logo.png" width="380" alt="XIYOR">
</p>

<h3 align="center">An AI video director for coding agents</h3>

<p align="center">Give it a link, a repo, raw footage or one sentence. Get back a finished, verified MP4.</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#memory">Memory</a> ·
  <a href="INSTALL.md">Docs</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

<p align="center"><sub>Claude Code · Codex · ChatGPT desktop · Gemini CLI · Cursor · MIT licensed</sub></p>

<br>

```text
/xiyor 30 second launch film for mybrand.com, calm voice, end on the URL
```

XIYOR works like a small studio inside your agent:
- **It researches** your site, code or footage before it writes a word.
- **It invents** a new concept for every film, writes and voices the script, scores it, and builds the picture.
- **It audits** every frame and the mix with independent reviewers.
- **It verifies** the final file before handing it over.

Everything runs on your machine. Paid services are optional and always estimated first.

## Skills

XIYOR is a set of [Agent Skills](https://agentskills.io): one core skill that holds the engine, plus specialists that each know one craft. Your agent loads only what a job needs.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/skills-dark.svg">
    <img src="assets/readme/skills-light.svg" width="100%" alt="The core xiyor skill connected to six specialist skills">
  </picture>
</p>

| Skill | Purpose |
|---|---|
| [xiyor](skills/xiyor) | The core: commands, the pipeline, the render engine, all tools, memory and hard rules. Routes each job to the specialists. |
| [xiyor-brand-film](skills/xiyor-brand-film) | Promos, launch films, ads and explainers made from a website, product, repo or idea. |
| [xiyor-talking-head](skills/xiyor-talking-head) | Editing your own footage: talking heads, interviews, vlogs, podcasts. |
| [xiyor-captions](skills/xiyor-captions) | Designed, burned-in captions in any language or script, plus `.srt` / `.vtt`. |
| [xiyor-sound](skills/xiyor-sound) | Voice, music, sound effects, and a mix that holds up on a phone speaker. |
| [xiyor-audit](skills/xiyor-audit) | Automated QA, four independent sub-agent auditors, and verification of the final MP4. |
| [xiyor-teaser](skills/xiyor-teaser) | A 9:16 cut-down of a finished film, with no new credits. |

## Install

```bash
# macOS / Linux
git clone https://github.com/FounderXiyor/skill-by-xiyor
bash skill-by-xiyor/install.sh
```

```powershell
# Windows
git clone https://github.com/FounderXiyor/skill-by-xiyor
powershell -ExecutionPolicy Bypass -File skill-by-xiyor\install.ps1
```

The installer copies all skills to `~/.claude/skills` and `~/.agents/skills`, adds a `/xiyor` command where your agent supports one, and sets up a private Python environment, a free local voice, the renderer and a sound-effects kit.

**Claude Code plugin:** the same skills, without the installer.

```text
/plugin marketplace add FounderXiyor/skill-by-xiyor
/plugin install xiyor@xiyor
```

Then run `/xiyor setup` once.

**Requirements:** Python 3.10+, Node 18+, ffmpeg, Chrome or Edge.

**Optional:**
- ElevenLabs (connector or API key), for premium voice and music;
- free Pexels or Pixabay keys, for stock b-roll;
- an NVIDIA GPU, for fast local voices.

See [INSTALL.md](INSTALL.md) for per-agent details.

## Usage

| Command | What it does |
|---|---|
| `/xiyor <request>` | The full pipeline, from research to a verified MP4. |
| `/xiyor edit <footage>` | Turns raw clips into a finished edit. |
| `/xiyor captions <video>` | Captions only, burned in, plus sidecar files. |
| `/xiyor autopilot <request>` | Hands-off. Asks only about pronunciation, money and logins. |
| `/xiyor audit` · `/xiyor verify <mp4>` | Independent review · a check of the final file. |
| `/xiyor music <file \| taste \| none>` | Your track cut to the beat, a described taste, or no music. |
| `/xiyor teaser` | A 9:16 reel from the last film. |
| `/xiyor fix <issue>` | Changes one thing and re-renders only the affected frames. |
| `/xiyor learn <note>` | Teaches it your taste for next time. |
| `/xiyor setup` · `/xiyor doctor` | Installs everything · shows what works on this machine. |

In Codex and ChatGPT desktop, type `$xiyor`; in Gemini CLI and Cursor, `/xiyor`.

```text
/xiyor launch film for this repo, plus a 9:16 teaser
/xiyor edit ./clips — 45 s reel, Urdu speech with Roman Urdu captions, I have SRT files
/xiyor captions ./interview.mp4 --look editorial
/xiyor autopilot 60 s explainer for this API, decide everything
```

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/pipeline-dark.svg">
    <img src="assets/readme/pipeline-light.svg" width="100%" alt="The ten steps: understand, ask, concept, style frames, script, picture, sound, audit, verify, learn">
  </picture>
</p>

1. **Understand.** It crawls every page, scans the code, and transcribes and frame-reads the footage. Every fact is tied to its source.
2. **Ask.** One round of at most four questions: name pronunciation, music, and for footage, the transcript source and caption script.
3. **Concept.** It drafts three ideas from different families and picks one. It never repeats a past film.
4. **Style frames.** Two or three stills of the look, for your approval before the full build.
5. **Script and voice.** Written in your brand's vocabulary, voiced with ElevenLabs, Qwen3-TTS or Kokoro.
6. **Picture.** Motion graphics and your footage on a frame-exact HTML/GSAP timeline, rendered at 60 fps. 3D only when you ask for it.
7. **Sound.** A score edited to the picture, effects on every cut, and a mix judged on a phone speaker.
8. **Audit.** Automated QA, then four independent reviewers: picture, captions and sync, sound, facts and brand.
9. **Verify.** It checks the MP4 itself:
   - lengths and loudness;
   - black or missing frames;
   - the words actually heard against the captions.
10. **Learn.** It asks for a rating and remembers your taste locally.

## What it gets right

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/verify-dark.svg">
    <img src="assets/readme/verify-light.svg" width="100%" alt="Final checks on the MP4: length, frames, loudness, captions, phone playback">
  </picture>
</p>

- **Footage edits:**
  - Retakes are found burst by burst, because a whole-file transcript hides false starts.
  - Every cut lands in silence, and pauses are given room instead of being crushed.
- **Captions:**
  - one hero word per line, placed around the speaker, never over the face;
  - native, romanized and right-to-left scripts;
  - timed to where the speech actually starts.
- **Sound:** music sits 12–20 dB under speech in the band a phone actually plays; loudness is −14 LUFS with a true peak of −1 dBTP or lower.
- **Delivery:** a stale soundtrack, a missing frame, a black first frame or a locked output file stops the export instead of shipping.
- **Known mistakes:** a list of what to avoid, check and ask, per type of video, read at the start of every job ([mistakes.md](skills/xiyor/references/mistakes.md)).

## Memory

XIYOR remembers how you like your films and gets better with every project. Everything is stored as plain Markdown on your machine, which you can read or edit any time.

- **Your taste:** likes, do's and don'ts, from your feedback or `/xiyor learn <note>`. For example, "no stats before the voice says them".
- **Your films:** each one's rating, and its concept, look and signature moment, so the next film is always a new idea.
- **Lessons:** fixes for problems it has already solved, so they never happen twice.

It reads all of this at the start of every job. A lesson that repeats, or a rule from a film you rated 4 or 5, is promoted into the skill's permanent rules.

Your taste and your film history are private: they never leave your computer and are excluded from git. Only the general lessons are meant to be shared back to the project.

## Principles

- **Facts:** every on-screen fact, number and quote comes from a source it read.
- **People:** faces only come from footage or photos you provide. It never generates real people.
- **Media:** licensed only: your own, Pexels, Pixabay or Wikimedia Commons, all logged. It never takes footage or music from other people's posts.
- **References:** they inform rhythm and style, never content.
- **Privacy:** nothing is uploaded to a cloud service without your knowledge.
- **Honest reports:** what was checked, what wasn't, and what was spent.

## Cost

Rendering, local voices, local transcription, the synthesized score, QA and verification are free and run locally.

**Optional paid services:**
- ElevenLabs uses your credits: roughly 1 per character of voice, about 900 per music track.
- AI-generated video clips are used only with your explicit approval of the cost.

<details>
<summary><b>FAQ</b></summary>
<br>

**Does it really watch my footage?** It reads footage the way an editor scrubs it: a word-level transcript plus frame sheets covering every second. Very subtle expressions can be missed, so it checks the frames around every line it keeps.

**I already have subtitles.** Give it the SRT or VTT. It imports the file, aligns the timings to the audio, and skips transcription.

**Can I edit the result?** Every film is a readable `index.html` and `film.json`. `/xiyor fix make the logo bigger` re-renders only what changed.

**Which agent works best?** Any agent with shell access. Agents with sub-agents, like Claude Code, run the four audits in parallel.

**Does it work offline?** Rendering loads fonts and GSAP from CDNs; everything else is local.

</details>

## Contributing

Each skill lives in `skills/<name>` with a `SKILL.md` and a `README.md`. The tools are in `skills/xiyor/scripts`, run through `run.py`. Lessons from real projects go in `skills/xiyor/learnings/lessons.md`; mistakes by video type go in `skills/xiyor/references/mistakes.md`. Pull requests are welcome.

## License

MIT. Built on GSAP, Puppeteer, FFmpeg, faster-whisper, Kokoro, Qwen3-TTS and more. See [CREDITS](skills/xiyor/CREDITS.md).

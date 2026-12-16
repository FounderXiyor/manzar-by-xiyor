# Mixing music under speech, for the phone first

Most viewers of reels, shorts and talking-head videos listen on a **phone speaker**. A phone plays almost nothing below
~300 to 400 Hz and is loudest at 1 to 5 kHz, exactly where speech intelligibility lives. A mix that sounds right on
headphones can lose the music entirely on a phone, or turn it into hiss that fights the words.

## Rules
1. **Judge the music against the voice, never total loudness alone.**
   - A film can hit −14 LUFS with the music 30 dB under the voice, which means inaudible. `mix` writes `assets/mix-report.json` with voice-over-music in three bands (full, phone 300 Hz–7 kHz, speech 1–4 kHz).
   - `qa_audio` warns below 10 dB or above 24 dB in the phone band.
2. **Targets, from published guidance, not from copying a reference's numbers:**
   - music 12 to 20 dB under speech while the person talks;
   - music up to ~6 to 10 dB under speech level in the pauses (let it breathe back up);
   - final mix −14 LUFS integrated, true peak ≤ −1 dBTP (Reels, TikTok, Shorts, YouTube).
3. **Duck in the speech band, not across the whole spectrum.**
   - Plain ducking makes music vanish on a phone.
   - Instead, pull the music's 1 to 4 kHz down under the voice (−6 to −10 dB) and keep its lows and highs. The melody survives and the words stay clear.
4. **Music with a singer (nasheed, song with lyrics) under a talking person is two voices at once.**
   - Best: an instrumental or no-vocal version (ask for it).
   - Otherwise, while the speaker talks, muffle the music (lowpass ~1.5 to 2 kHz, or −10 dB on mids and highs) and open it back up in the breaths.
   - AI vocal removal (Demucs) works but is a heavy install and can leave artefacts.
5. **Clean the source music.**
   - Lo-fi and reverb-heavy tracks carry hiss and wash at 4 kHz and 12 kHz, where phones are loudest. A gentle EQ cut there (−3 to −5 dB) removes the "noise under the voice."
   - Cut mud at 200 to 400 Hz too.
6. **Clean and even out the voice:** rumble cut (high-pass ~80 Hz), gentle de-noise, a compressor for even level, a light de-ess. `film.json` `"dialog": {"clean": true}` does this.
7. **Respect the audience.** Some audiences avoid instruments in religious content. Ask: "Music: none, nasheed/vocal only, or instrumental?"

## Check it like a viewer
- Listen to `assets/mix-phone.wav` (written by `mix`): the mix through a phone-speaker band in mono.
- `verify <mp4> --words <captions words.json> --phone` transcribes the final MP4 through the same phone band. Fewer than ~90 % of words recognised means the music is too loud or too bright under the voice.
- Still ask the user to listen once on a real phone and once on headphones. You can't hear it.

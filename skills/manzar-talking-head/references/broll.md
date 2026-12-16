# B-roll and photos: licensed, right, respectful

## Source order
1. **The user's own footage and photos**: the most authentic. Ask for them first ("Do you have your own shots of X?").
2. **Licensed stock with an API:**
   - Pexels or Pixabay through `broll search` / `broll get` (the free `PEXELS_API_KEY` / `PIXABAY_API_KEY` the user creates).
   - Wikimedia Commons for real places, landmarks and history.
3. **Motion graphics instead of footage** when nothing fits: maps, diagrams, typography. Often better than a generic stock shot.
4. **AI-generated images or video** only with the cost stated and approved. **Never for real holy places, real events, real people or real products**: generators invent details, and a wrong detail in a sacred or real place is worse than no shot.

Never take clips from other creators' YouTube, Instagram or TikTok videos. Their footage is theirs.

## Wikimedia Commons (when the commons website is blocked or slow)
- Use the APIs, not the website:
  - `https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch=<query>&format=json`
  - `…&prop=imageinfo&iiprop=url|extmetadata|size&titles=File:<name>`
  - download from `upload.wikimedia.org`.
- Send a descriptive User-Agent with no personal data. Pace requests; on HTTP 429, back off and retry.
- Article and file names are often spelled differently (transliterations, "al-" prefixes, apostrophes). Search, don't guess the title.
- Record the license, author and URL of every file from `extmetadata`. Write them to `licenses.json` plus a plain-text credits block the user can paste into the video description. CC BY / BY-SA need attribution; skip NC/ND for commercial use.

## Choosing: research wide, pick on a contact sheet
- **Gather 20 to 40 candidates per film,** tile them on contact sheets (`sheet`) and pick by looking.
- **Reject:**
  - the wrong place with the same name (check coordinates and captions);
  - TV logos or watermarks;
  - files under 1080 px on the short side (or 720 px for small inserts);
  - other creators' branded clips;
  - any recognisable face you don't have rights to.
- **Respect the subject's rules.** For religious content, never depict figures the tradition forbids depicting (for example, in Islam: the Prophet ﷺ, the Companions, the Mothers of the Believers). Avoid music or imagery the audience finds inappropriate, and ask the user when unsure.
- **Match b-roll to the exact words** being said (the place named, the action described), cut on the word.

## Making stills move
- **Living photos (depth parallax) beat a flat Ken Burns:**
  - make a depth map with Depth Anything V2 Small (ONNX, CPU, ~100 MB);
  - render a 2.5D camera move (a parallax shader with a small dolly and depth-of-field);
  - keep the move small (2 to 4 % travel) so edges don't tear.
- **Plain Ken Burns** is fine for short inserts: slow, one direction, eased.
- **Avoid AI image-to-video for real places.** It hallucinates architecture.

## Placing b-roll and cards
- Cover jump cuts and abstract lines, 2 to 4 s, never over the speaker's key emotional beat.
- Put labels on the photo itself (a tag in the image's own space), not in a floating pill.
- Leave air around the photo card. Centre the caption in the free space under the card, not jammed against it.
- Bright skies, marble or snow behind white text need a feathered shade behind the text; `qa_film` contrast warnings catch most cases. Look anyway.

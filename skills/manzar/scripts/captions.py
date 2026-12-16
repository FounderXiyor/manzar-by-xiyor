"""Manzar · captions that fit the film: chunked, timed to the word, styled, and exported.

usage: python captions.py <words.json> <film dir> [--style karaoke|pop|kinetic|clean|boxed|highlight|typewriter|minimal]
                          [--format 16x9|9x16|1x1|4x5] [--emph "brand,word"] [--case upper|sentence|lower|asis]
                          [--style-json style.json] [--offset 0] [--max-words N] [--avoid "0.70-0.82,0.05-0.12"]
--avoid: vertical bands (fractions of the frame) that already hold text — e.g. analyze_footage's burned_in_text_bands.
         Captions move to the nearest free position. 9:16 also keeps clear of the reel UI (bottom 20 %, right-hand buttons).
input  words.json: [{w, s, e}] — from words.py, rough_cut.py (*.words.json) or place_vo (voice-placement + words)
writes <film dir>/captions.js   window.CAPS = {style, chunks} — add <script src="captions.js"></script> to the page head;
                                the engine's renderCaps(t) draws them frame-exact (no clock of their own)
       <film dir>/captions.srt + captions.vtt  (for YouTube/LinkedIn uploads, accessibility, or burn-in elsewhere)
       <film dir>/captions.json (the chunks, for QA and edits)

DESIGNED captions (manzar-captions/references/caption-design.md): each line becomes a composition around the speaker's head, one hero word:
  director   picks the device per line from its content (default for talking heads)  · lockup · depth · flank · cascade · label · orbit · quiet
  extra flags: --look bold|editorial|documentary|clean|brand  --subject cut.subject.json (from matte)  --audio cut.mp4 (stress -> hero)
               --accent "#hex"  --brand analysis/brand.json  --seed N
basic styles (one line, same size words):
  karaoke    whole line visible, the spoken word lights up            reels/shorts, talking heads, tutorials
  pop        words pop in one by one, 1–3 per screen                  fast social, hype, energetic voices
  kinetic    1–2 BIG words, key words bigger + coloured               ads, manifestos, trailers
  clean      two calm lines, sentence case, fade                      documentary, brand films, interviews
  boxed      line on a solid pill, active word inverted               TikTok-native look, noisy footage
  highlight  marker bar sweeps behind the spoken word                 explainers, education
  typewriter characters type on with the voice                        tech, hacker, terminal moods
  minimal    small lowercase mono, lower-left                         editorial, luxury, art films
--style-json overrides any field: {"font":"Anton","size":96,"weight":800,"case":"upper","color":"#fff","active":"#FFE14D",
  "bg":"#000000cc","stroke":"#000","shadow":true,"y":0.72,"align":"center","maxWords":3} — use it to MATCH a reference
  reel's captions (read its frames: font class, case, size vs frame height, colours, position, motion).
"""
import json, pathlib, re, sys

A = sys.argv[1:]
if len(A) < 2: sys.exit(__doc__)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
words = json.load(open(A[0], encoding="utf-8")); film = pathlib.Path(A[1]).resolve(); film.mkdir(parents=True, exist_ok=True)
style, fmt, off = opt("--style", "karaoke"), opt("--format", "16x9"), float(opt("--offset", "0"))
PRESET = {
  "karaoke":    {"font": "Montserrat", "size": 64, "weight": 800, "case": "upper", "color": "#FFFFFF", "active": "#FFE14D", "stroke": "#000", "shadow": True, "y": .74, "maxWords": 5},
  "pop":        {"font": "Anton", "size": 92, "weight": 400, "case": "upper", "color": "#FFFFFF", "active": "#FFFFFF", "stroke": "#000", "shadow": True, "y": .62, "maxWords": 2},
  "kinetic":    {"font": "Archivo Black", "size": 120, "weight": 400, "case": "upper", "color": "#FFFFFF", "active": "#FF4D4D", "shadow": True, "y": .5, "maxWords": 2},
  "clean":      {"font": "Inter Tight", "size": 46, "weight": 500, "case": "sentence", "color": "#FFFFFF", "active": "#FFFFFF", "shadow": True, "y": .84, "maxWords": 10},
  "boxed":      {"font": "Poppins", "size": 54, "weight": 700, "case": "sentence", "color": "#111111", "active": "#FFFFFF", "bg": "#FFFFFF", "activeBg": "#111111", "y": .72, "maxWords": 5},
  "highlight":  {"font": "DM Sans", "size": 58, "weight": 700, "case": "sentence", "color": "#FFFFFF", "active": "#111111", "marker": "#FFE14D", "shadow": True, "y": .76, "maxWords": 5},
  "typewriter": {"font": "JetBrains Mono", "size": 48, "weight": 600, "case": "asis", "color": "#C8FFD4", "active": "#FFFFFF", "bg": "#000000aa", "y": .8, "maxWords": 7},
  "minimal":    {"font": "IBM Plex Mono", "size": 34, "weight": 500, "case": "lower", "color": "#FFFFFFdd", "active": "#FFFFFF", "y": .88, "align": "left", "maxWords": 7},
}
DESIGN = ("director", "lockup", "depth", "flank", "cascade", "label", "orbit", "quiet")
if style in DESIGN:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import caption_design; caption_design.run(A, words, film, style, fmt, off, opt); sys.exit(0)
if style not in PRESET: sys.exit(f"unknown style {style}: {', '.join([*PRESET, *DESIGN])}")
S = dict(PRESET[style]); S["style"] = style
if opt("--case"): S["case"] = opt("--case")
if opt("--max-words"): S["maxWords"] = int(opt("--max-words"))
if opt("--style-json"): S.update(json.load(open(opt("--style-json"), encoding="utf-8")))
user_y = opt("--style-json") and "y" in json.load(open(opt("--style-json"), encoding="utf-8"))
if fmt == "9x16":
    S["size"] = int(S["size"] * 1.05); S.setdefault("maxWidth", 74)
    if not user_y: S["y"] = min(S["y"], .64)            # reel UI covers the bottom ~20 % and the right-hand column
S.setdefault("maxWidth", 88)
if opt("--avoid"):
    bands = [tuple(map(float, b.split("-"))) for b in opt("--avoid").split(",") if "-" in b]
    pad = S["size"] / {"16x9": 1080, "9x16": 1920, "1x1": 1080, "4x5": 1350}.get(fmt, 1080) * 1.4
    clash = lambda y: any(a - pad <= y <= b + pad for a, b in bands)
    if clash(S["y"]):
        for y in sorted([.62, .55, .46, .36, .28, .72, .80], key=lambda v: abs(v - S["y"])):
            if not clash(y) and not (fmt == "9x16" and y > .7): S["y"] = y; break
MAXCH = {"16x9": 44, "9x16": 22, "1x1": 28, "4x5": 26}.get(fmt, 40)
FILL = re.compile(r"^(um+|uh+|erm+|er|ah+|hmm+|mm+|uhm)$", re.I)
emph_set = {e.strip().lower() for e in (opt("--emph") or "").split(",") if e.strip()}
clean = [dict(w, w=w["w"].strip()) for w in words if w.get("w", "").strip() and not FILL.match(re.sub(r"[^a-z]", "", w["w"].lower()))]
def is_emph(w):
    b = re.sub(r"[^\w%$€£+.-]", "", w).lower()
    return bool(re.search(r"\d", b)) or b in emph_set or (w.isupper() and len(w) > 2)
chunks, cur = [], []
for i, w in enumerate(clean):
    cur.append(w)
    nxt = clean[i + 1] if i + 1 < len(clean) else None
    text = " ".join(x["w"] for x in cur)
    brk = (nxt is None or len(cur) >= S["maxWords"] or re.search(r"[.?!,;:]$", w["w"]) or (nxt and nxt["s"] - w["e"] > .35)
           or (nxt and len(text) + 1 + len(nxt["w"]) > MAXCH * (2 if style == "clean" else 1)))
    if brk:
        chunks.append({"s": round(cur[0]["s"] + off, 3), "e": round(cur[-1]["e"] + off, 3),
                       "words": [{"w": x["w"], "s": round(x["s"] + off, 3), "e": round(x["e"] + off, 3), "emph": is_emph(x["w"])} for x in cur]})
        cur = []
for a, b in zip(chunks, chunks[1:]):   # hold each chunk until the next starts (max 0.6 s), never overlap
    a["e"] = round(min(b["s"] - 0.02, a["e"] + 0.6), 3)
if chunks: chunks[-1]["e"] = round(chunks[-1]["e"] + 0.6, 3)
cap = lambda t: t.upper() if S["case"] == "upper" else t.lower() if S["case"] == "lower" else t
def ts(t, sep): h, r = divmod(max(0, t), 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s % 1) * 1000)) % 1000:03d}"
srt = [f"{i}\n{ts(c['s'], ',')} --> {ts(c['e'], ',')}\n{' '.join(w['w'] for w in c['words'])}\n" for i, c in enumerate(chunks, 1)]
vtt = ["WEBVTT\n"] + [f"{ts(c['s'], '.')} --> {ts(c['e'], '.')}\n{' '.join(w['w'] for w in c['words'])}\n" for c in chunks]
(film / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
(film / "captions.vtt").write_text("\n".join(vtt), encoding="utf-8")
(film / "captions.json").write_text(json.dumps({"style": S, "chunks": chunks}, indent=1), encoding="utf-8")
(film / "captions.js").write_text("window.CAPS = " + json.dumps({"style": S, "chunks": [dict(c, words=[dict(w, w=cap(w["w"])) for w in c["words"]]) for c in chunks]}) + ";\n", encoding="utf-8")
print(f"{len(chunks)} caption chunks · style {style} · font {S['font']} {S['size']}px · {MAXCH} chars/line ({fmt}) -> captions.js / .srt / .vtt")
print(f"page: add <script src=\"captions.js\"></script> in <head> and load the font: family={S['font'].replace(' ', '+')}:wght@{S.get('weight', 700)}")

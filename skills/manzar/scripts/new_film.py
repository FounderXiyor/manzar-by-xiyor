"""Manzar · scaffold a film folder from the engine template, pre-filled from the brand profile.

usage: python new_film.py <film dir> [--format 16x9|9x16|1x1|4x5] [--duration 30] [--title "Brand — 30s"]
                          [--brand analysis/brand.json] [--3d] [--main #7C3AED --accent #D946EF --base #050507]
                          [--display "Geist"] [--text "Geist"] [--mono "Geist Mono"]
creates <film dir>/index.html (runs immediately: a placeholder title card), film.json, STYLE-BRIEF.md, assets/{vid,img,eleven}/
Then replace the SCENES / TIMELINE / RENDER / CLIPS blocks with the real film (see manzar/references/engine.md).
"""
import json, pathlib, re, shutil, sys
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

A = sys.argv[1:]
if not A: sys.exit(__doc__)
SKILL = pathlib.Path(__file__).resolve().parent.parent
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
film = pathlib.Path(A[0]).resolve(); film.mkdir(parents=True, exist_ok=True)
for d in ("assets/vid", "assets/img", "assets/eleven", "assets/voice"): (film / d).mkdir(parents=True, exist_ok=True)
brand = json.load(open(opt("--brand"), encoding="utf-8")) if opt("--brand") else {}


def font_name(f):   # the family Google Fonts knows: "Inter Variable" / "Inter VF" -> Inter, next/font "__Inter_a1b2c3" -> Inter
    f = f.strip().strip("'\"")
    m = re.match(r"^__(.+?)(?:_Fallback)?_[0-9a-f]{4,10}$", f)
    if m: f = m.group(1).replace("_", " ")
    return re.sub(r"(\s+(variable|var|vf|web|webfont|fallback))+$", "", f, flags=re.I).strip() or f


pal = brand.get("palette", {}); raw = brand.get("fonts", []); fonts = list(dict.fromkeys(font_name(f) for f in raw))
if [font_name(f) for f in raw] != raw: print("fonts:", ", ".join(f"{a} -> {font_name(a)}" for a in raw if font_name(a) != a))
fmt = opt("--format", "16x9"); dur = float(opt("--duration", "30"))
# Fallbacks only when the brand gives nothing: picked per film (hash of its name) so no two films share a default look.
import zlib
seed = zlib.crc32(film.name.encode())
PALETTES = [("#FF5A36", "#FFC857"), ("#2EC4B6", "#E71D73"), ("#4F7DF3", "#F2B544"), ("#C6F432", "#7A5CFA"), ("#FF8FAB", "#3A86FF"),
            ("#F4A261", "#2A9D8F"), ("#E9C46A", "#E76F51"), ("#00B4D8", "#FB5607"), ("#B5E48C", "#F72585"), ("#FFD60A", "#003566")]
PAIRS = [("Fraunces", "Manrope", "IBM Plex Mono"), ("Syne", "DM Sans", "DM Mono"), ("Bricolage Grotesque", "Figtree", "Space Mono"),
         ("DM Serif Display", "Outfit", "IBM Plex Mono"), ("Unbounded", "Albert Sans", "Martian Mono"), ("Playfair Display", "Karla", "Fira Code"),
         ("Space Grotesk", "Work Sans", "Space Mono"), ("Bodoni Moda", "Mulish", "DM Mono"), ("Archivo Black", "Archivo", "Azeret Mono"),
         ("Cormorant Garamond", "Nunito Sans", "Fira Code")]
dpal, dpair = PALETTES[seed % len(PALETTES)], PAIRS[(seed // 7) % len(PAIRS)]
main = opt("--main") or (pal.get("accents") or [dpal[0]])[0]
accent = opt("--accent") or ((pal.get("accents") or [main, dpal[1]]) + [dpal[1]])[1]
dark = pal.get("base", "dark") != "light"
base = opt("--base") or ("#060608" if dark else "#F4F5F7"); ink = "#F4F3F7" if dark else "#0E1116"; mute = "#8C8A96" if dark else "#5B606B"
system = {"system-ui", "arial", "helvetica", "times new roman", "-apple-system", "blinkmacsystemfont", "segoe ui", "sans-serif", "serif"}
generic = system | {"inter", "roboto"}   # fine for body text (the brand's own), too plain for display
disp = font_name(opt("--display") or "") or next((f for f in fonts if f.lower() not in generic and "mono" not in f.lower()), dpair[0])
text = font_name(opt("--text") or "") or next((f for f in fonts if f.lower() not in system and "mono" not in f.lower() and f != disp), dpair[1])
mono = font_name(opt("--mono") or "") or next((f for f in fonts if "mono" in f.lower()), dpair[2])
SERIF_ITAL = {"Fraunces", "Playfair Display", "DM Serif Display", "Bodoni Moda", "Cormorant Garamond"}
fam = lambda f: "family=" + f.replace(" ", "+") + (":ital,wght@0,400;0,600;0,700;1,400" if f in SERIF_ITAL else ":wght@400;500;600;700;800")
fq = "&".join(dict.fromkeys(fam(f) for f in (disp, text, mono)))
lit = lambda h: "#" + "".join(f"{min(255, int(h[i:i + 2], 16) + 60):02X}" for i in (1, 3, 5)) if re.match(r"^#[0-9a-fA-F]{6}$", h) else h
name = brand.get("name") or film.name
W, H = {"16x9": (1920, 1080), "9x16": (1080, 1920), "1x1": (1080, 1080), "4x5": (1080, 1350)}[fmt]
T = (SKILL / "templates" / "film.html").read_text(encoding="utf-8")
fill = {
    "TITLE": opt("--title", f"{name} — film"), "SUBJECT": name, "HERO": "(choose in STYLE-BRIEF.md)", "SPECIAL": "(choose in STYLE-BRIEF.md)",
    "MAIN": main, "MAIN_LIT": lit(main), "ACCENT": accent, "BASE": base, "INK": ink, "MUTE": mute,
    "DISPLAY": disp, "TEXT": text, "MONO": mono, "DISPLAY_CSS": f'"{disp}",system-ui,sans-serif', "TEXT_CSS": f'"{text}",system-ui,sans-serif',
    "MONO_CSS": f'"{mono}",ui-monospace,monospace', "FONT_QUERY": fq, "FORMAT": fmt, "USE_3D": "true" if "--3d" in A else "false",
    "DURATION": str(dur),
    "CSS": "#s0 .line{top:%dpx;font-size:%dpx}" % (int(H * .44), int(min(W, H) * .085)),
    "SCENES": '      <section class="scene" id="s0"><h1 class="abs cx display line">%s</h1></section>' % name,
    "HERO_MARKUP": "",
    "TIMELINE": "show('#s0',0);{const [c,e]=T('#s0 .line');inDepth(c,e,.3);outUp(c,e,DURATION-.8);}" + (
        "\ntl.set(S,{heroS:0,dust:0},0);tl.to(S,{dust:.6,duration:1.4,ease:'expo.out'},.2);   // 3D scaffold on; build THIS concept's object (manzar-brand-film/references/threejs.md)" if "--3d" in A else ""),
    "RENDER": "", "CLIPS": "",
}
for k, v in fill.items(): T = T.replace("{{" + k + "}}", v)
left = re.findall(r"\{\{[A-Z_0-9]+\}\}", T)
if left: sys.exit(f"template placeholders not filled: {left}")
(film / "index.html").write_text(T, encoding="utf-8")
if not (film / "film.json").exists():
    (film / "film.json").write_text(json.dumps({
        "duration": dur, "fps": 60, "format": fmt,
        "pronounce": {}, "voice": {"take": "assets/eleven/vo.mp3", "words": "assets/eleven/vo.words.json", "out": "assets/voice-placed.wav", "fx": "clean", "segments": []},
        "music": {"source": "assets/music.mp3", "gain_db": -8, "edit": []},
        "bed": {"key": "D", "minor": True, "bpm": 96, "sections": [[0, dur * .2, "drone"], [dur * .2, dur * .85, "drive"], [dur * .85, dur, "hit"]]},
        "silence": [], "duck_db": -7, "loudness": -14, "sfx": []}, indent=1), encoding="utf-8")
if not (film / "STYLE-BRIEF.md").exists():
    shutil.copy(SKILL / "templates" / "STYLE-BRIEF.md", film / "STYLE-BRIEF.md")
print(f"film scaffold -> {film} ({fmt} {W}x{H}, {dur}s, 3D={'--3d' in A}, fonts {disp}/{text}/{mono}, main {main})")

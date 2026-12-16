"""Manzar · designed captions: the logic layer (see manzar-captions/references/caption-design.md).

Turns word timings into compositions: each line gets ONE hero word (meaning + loudness), a device chosen from its
content (lockup, depth, flank, cascade, label, orbit, quiet) and a position derived from where the speaker's head is.
Called by captions.py for --style director|lockup|depth|flank|cascade|label|orbit|quiet. Writes the same files
(captions.js / .srt / .vtt / .json); the film engine draws them frame-exact.
"""
import json, pathlib, re, subprocess
import numpy as np

STOP = set("""a an the and or but so if of to in on at by for from with as is are was were be been being am do does did
have has had i you he she it we they me him her us them my your his its our their this that these those there here
what which who whom whose when where why how not no yes just very really so too also then than only about into over
under up down out off again once all any both each few more most other some such own same can will would should could
may might must shall let lets let's it's i'm you're we're they're that's there's don't doesn't didn't isn't aren't wasn't
won't can't i've you've we've i'll you'll we'll gonna wanna like um uh oh okay ok yeah""".split())
CTA = re.compile(r"^(follow|comment|subscribe|book|dm|save|share|link|buy|call|join|download|sign|try|order|visit|click|tap|apply)\b", re.I)
CONTRAST = re.compile(r"\b(vs\.?|versus|instead|rather|not|but|or|before|after|without|than)\b", re.I)
NUM = re.compile(r"(\d|[$€£%]|\bhundred|\bthousand|\bmillion|\bbillion|\bpercent)", re.I)
FILL = re.compile(r"^(um+|uh+|erm+|er|ah+|hmm+|mm+|uhm)$", re.I)

LOOKS = {
  "bold":        {"hero": "Anton", "heroW": 400, "heroCase": "upper", "small": "Montserrat", "smallW": 700, "smallCase": "upper",
                  "accent": "#FFD23F", "color": "#FFFFFF", "shadow": True, "stroke": False, "heroItalic": False, "fade": False,
                  "fonts": ["Anton", "Montserrat:wght@600;700;800"]},
  "editorial":   {"hero": "Instrument Serif", "heroW": 400, "heroCase": "asis", "small": "Inter", "smallW": 500, "smallCase": "upper",
                  "accent": "#FFFFFF", "color": "#FFFFFF", "shadow": True, "heroItalic": True, "tracking": .14, "fade": True,
                  "fonts": ["Instrument Serif:ital@0;1", "Inter:wght@400;500;600"]},
  "documentary": {"hero": "Libre Caslon Text", "heroW": 700, "heroCase": "asis", "small": "Libre Caslon Text", "smallW": 400, "smallCase": "asis",
                  "accent": "#E0303A", "color": "#FFFFFF", "shadow": True, "heroBox": True, "heroItalic": False, "fade": False,
                  "fonts": ["Libre Caslon Text:ital,wght@0,400;0,700;1,400"]},
  "clean":       {"hero": "Poppins", "heroW": 800, "heroCase": "asis", "small": "Inter", "smallW": 600, "smallCase": "asis",
                  "accent": "#FF8A1F", "accent2": "#FFD23F", "color": "#FFFFFF", "shadow": True, "heroItalic": False, "fade": True,
                  "fonts": ["Poppins:wght@700;800", "Inter:wght@500;600"]},
}
SAFE = {"9x16": {"x0": .07, "x1": .84, "y0": .11, "y1": .70}, "16x9": {"x0": .05, "x1": .95, "y0": .07, "y1": .88},
        "1x1": {"x0": .06, "x1": .94, "y0": .07, "y1": .86}, "4x5": {"x0": .06, "x1": .90, "y0": .08, "y1": .80}}
SIZE = {"9x16": (56, 210), "16x9": (40, 150), "1x1": (46, 170), "4x5": (50, 186)}      # small px, hero px
HEIGHT = {"9x16": 1920, "16x9": 1080, "1x1": 1080, "4x5": 1350}
DEFAULT_HEAD = {"9x16": [.36, .22, .64, .40], "16x9": [.42, .14, .58, .44], "1x1": [.40, .16, .60, .42], "4x5": [.39, .17, .61, .40]}

def clamp(v, a, b): return max(a, min(b, v))
def bare(w): return re.sub(r"[^\w'%$€£+.-]", "", w).lower().strip(".")

def stress_of(words, audio):
    """loudness of each word relative to its neighbours: the word the speaker hits hardest."""
    if not audio: return [1.0] * len(words)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if not len(x): return [1.0] * len(words)
    rms = []
    for w in words:
        a, b = int(w["s"] * 16000), max(int(w["s"] * 16000) + 160, int(w["e"] * 16000))
        seg = x[a:b]; rms.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    out = []
    for i, r in enumerate(rms):
        nb = [v for v in rms[max(0, i - 4):i + 5] if v > 0]
        out.append(r / (np.median(nb) or 1) if nb else 1.0)
    return out

def chunk(words, maxw=6):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
        if (nxt is None or len(cur) >= maxw or re.search(r"[.?!;:]$", w["w"]) or (re.search(r",$", w["w"]) and len(cur) >= 2)
                or (nxt and nxt["s"] - w["e"] > .3)):
            hard = nxt is None or re.search(r"[.?!;:,]$", w["w"]) or (nxt and nxt["s"] - w["e"] > .3)
            carry = []
            if not hard:                                   # don't strand "in the" at the end of a line: carry it forward
                while len(cur) > 2 and bare(cur[-1]["w"]) in STOP: carry.insert(0, cur.pop())
            out.append(cur); cur = carry
    if cur: out.append(cur)
    # merge 1-word orphans into a neighbour unless they are strong on their own
    merged = []
    for c in out:
        if merged and len(c) == 1 and len(merged[-1]) < maxw and bare(c[0]["w"]) in STOP:
            merged[-1] = merged[-1] + c
        else: merged.append(c)
    return merged

def pick_hero(c, emph):
    best, bi = -9, None
    n = len(c)
    for i, w in enumerate(c):
        b = bare(w["w"])
        if not b: continue
        sc = 0.0
        if b in emph: sc += 10
        if NUM.search(w["w"]): sc += 6
        if b in STOP: sc -= 6
        sc += min(len(b), 10) * .28
        sc += 3.2 * clamp(w.get("stress", 1) - 1, -.4, 1.2)
        sc += .9 * (i / max(1, n - 1))
        if re.search(r"[!?]$", w["w"]): sc += 1.0
        if w["w"][:1].isupper() and i > 0 and b not in STOP: sc += .8
        if sc > best: best, bi = sc, i
    return bi, best

def bg_lum(subject, s, e):
    if not subject: return None
    v = [x["bgLum"] for x in subject["samples"] if x.get("bgLum") is not None and s - .05 <= x["t"] <= e + .05]
    return round(float(np.median(v)), 3) if v else None

def side_room(head, safe):
    """free width on the narrower side of the head: flank needs >= 20 % of the frame each side or the hero shrinks to nothing"""
    return min(head[0] - safe["x0"], safe["x1"] - head[2])

def head_at(subject, s, e, fmt):
    if subject:
        win = [x for x in subject["samples"] if s - .05 <= x["t"] <= e + .05]
        ss = [x for x in win if x.get("head")]
        if ss and len(ss) >= .8 * len(win): return [float(np.median([x["head"][j] for x in ss])) for j in range(4)], True
        # nobody on screen during this line (b-roll, graphics): keep the usual position but never put text "behind" anyone
        if subject["summary"].get("head") and subject["summary"]["head"][0] is not None: return subject["summary"]["head"], False
    return DEFAULT_HEAD[fmt], False

def run(A, words, film, style, fmt, off, opt):
    seed = int(opt("--seed", "7")); rng = np.random.default_rng(seed)
    look_name = opt("--look", "bold")
    L = dict(LOOKS.get(look_name, LOOKS["bold"]))
    if look_name == "brand" or opt("--brand"):
        try:
            b = json.load(open(opt("--brand"), encoding="utf-8"))
            fo, co = b.get("fonts", {}), b.get("colors", b.get("palette", {}))
            if fo.get("display"): L["hero"] = fo["display"]; L["fonts"] = [fo["display"]] + L["fonts"][1:]
            if fo.get("body"): L["small"] = fo["body"]; L["fonts"] = L["fonts"][:1] + [fo["body"] + ":wght@500;600;700"]
            acc = co.get("accent") or co.get("main") if isinstance(co, dict) else None
            if acc: L["accent"] = acc
        except Exception as ex: print("brand look skipped:", ex)
    if opt("--accent"): L["accent"] = opt("--accent")
    small_px, hero_px = SIZE.get(fmt, SIZE["16x9"])
    safe = SAFE.get(fmt, SAFE["16x9"])
    subject = None
    if opt("--subject"):
        subject = json.load(open(opt("--subject"), encoding="utf-8"))
    soff = float(opt("--subject-offset", str(off)))
    bands = [tuple(map(float, b.split("-"))) for b in (opt("--avoid") or "").split(",") if "-" in b]
    emph = {e.strip().lower() for e in (opt("--emph") or "").split(",") if e.strip()}

    ws = [dict(w, w=w["w"].strip()) for w in words if w.get("w", "").strip() and not FILL.match(re.sub(r"[^a-z]", "", w["w"].lower()))]
    st = stress_of(ws, opt("--audio"))
    for w, s in zip(ws, st): w["stress"] = round(s, 3)
    groups = chunk(ws, int(opt("--max-words", "6")))
    chunks, prev_dev, last_depth = [], None, -99
    for gi, c in enumerate(groups):
        s, e = c[0]["s"] + off, c[-1]["e"] + off
        text = " ".join(w["w"] for w in c)
        hi, hs = pick_hero(c, emph)
        hero = c[hi] if hi is not None else None
        head, real = head_at(subject, s - soff, e - soff, fmt)
        headroom = head[1] - safe["y0"]
        hlen = len(bare(hero["w"])) if hero else 0
        if style != "director":
            dev = style
            if dev == "flank" and side_room(head, safe) < .2: dev = "lockup"
        else:
            strong = hero is not None and hs >= 2.4
            if not strong: dev = "quiet"
            elif NUM.search(hero["w"]): dev = "lockup"
            elif CTA.match(bare(c[0]["w"])) or CTA.match(bare(hero["w"])): dev = "label"
            elif CONTRAST.search(text) and len(c) >= 3 and hi > 0 and side_room(head, safe) >= .2: dev = "flank"
            elif (real and hlen <= 7 and gi <= 1 and headroom > .05) and s < 4: dev = "depth"       # the hook
            elif (real and hlen <= 7 and headroom > .05 and s - last_depth > 6 and
                  (len(c) <= 4 or hero.get("stress", 1) > 1.25 or re.search(r"[!.]$", c[-1]["w"]))): dev = "depth"
            elif look_name in ("editorial", "documentary") and len(c) >= 4: dev = "cascade"
            else: dev = "lockup"
            editorial = look_name in ("editorial", "documentary")
            if dev == prev_dev and dev != "quiet":
                if editorial: dev = {"lockup": "cascade", "cascade": "lockup"}.get(dev, "lockup")
                elif dev == "lockup" and chunks and s - chunks[-1]["e"] < .25 and hs < 4.2: dev = "quiet"   # breathe between loud lines
                elif dev != "lockup": dev = "lockup"
            # a short setup line right before a depth word orbits the head (the build-up)
            if dev == "depth" and chunks and chunks[-1]["device"] in ("quiet", "lockup") and len(groups[gi - 1]) <= 4 and s - chunks[-1]["e"] < .5:
                chunks[-1]["device"] = "orbit"
        if dev == "depth": last_depth = s
        if dev != "quiet" and hero is None: hi = max(range(len(c)), key=lambda i: len(bare(c[i]["w"])))
        prev_dev = dev
        hx0, hy0, hx1, hy1 = head
        cx = clamp((hx0 + hx1) / 2, .3, .7)
        chest = clamp(hy1 + (.13 if fmt == "9x16" else .1), .45, safe["y1"] - .06)
        for a, b in bands:                                    # keep the lockup off text burned into the footage
            if a - .06 <= chest <= b + .06: chest = clamp(a - .09 if a > .5 else b + .09, .4, safe["y1"] - .06)
        nlock = sum(1 for x in chunks if x["device"] in ("lockup", "label"))
        place = {"cx": round(cx, 4), "chest": round(chest, 4), "head": [round(v, 4) for v in head], "real": real,
                 "variant": nlock % 2}
        if dev == "depth":
            lum = bg_lum(subject, s - soff, e - soff)
            place["bgLum"] = lum
            place["ink"] = "dark" if (lum is not None and lum > .58) else "accent"   # yellow on a pale wall disappears
        if dev == "cascade": place["zone"] = "above" if headroom > .26 else "chest"
        roles = []
        for i, w in enumerate(c):
            r = "hero" if i == hi and dev != "quiet" else ("lead" if hi is not None and i < hi else "tail")
            roles.append(r)
        chunks.append({"s": round(s, 3), "e": round(e, 3), "device": dev, "place": place,
                       "words": [{"w": w["w"], "s": round(w["s"] + off, 3), "e": round(w["e"] + off, 3), "r": r, "stress": w["stress"]}
                                 for w, r in zip(c, roles)]})
    for a, b in zip(chunks, chunks[1:]): a["e"] = round(min(b["s"] - .02, a["e"] + .45), 3)
    if chunks: chunks[-1]["e"] = round(chunks[-1]["e"] + .6, 3)
    for c in chunks:                                          # readability floor: >= 0.6 s on screen when the gap allows
        if c["e"] - c["s"] < .6: c["e"] = round(c["s"] + .6, 3)
    for a, b in zip(chunks, chunks[1:]): a["e"] = round(min(a["e"], b["s"] - .02), 3)

    for c in chunks:
        for w in c["words"]:
            if w["r"] == "hero": w["w"] = re.sub(r"[,.;:]+$", "", w["w"])
    up = lambda t, case: t.upper() if case == "upper" else t.lower() if case == "lower" else t
    for c in chunks:
        for w in c["words"]: w["w"] = up(w["w"], L["heroCase"] if w["r"] == "hero" else L["smallCase"])
    style_obj = {"design": True, "look": look_name, "safe": safe, "fmt": fmt, **L, "smallPx": small_px, "heroPx": hero_px}
    fam = "&".join("family=" + f.replace(" ", "+") for f in L["fonts"])
    faces = [f"{'italic ' if L.get('heroItalic') else ''}{L['heroW']} 100px \"{L['hero']}\"", f"{L['smallW']} 40px \"{L['small']}\""]
    js = ("window.CAPS = " + json.dumps({"style": style_obj, "chunks": chunks}) + ";\n"
          "window.CAPS_FONTS = new Promise(res => { const l = document.createElement('link'); l.rel = 'stylesheet';\n"
          f"  l.href = 'https://fonts.googleapis.com/css2?{fam}&display=block';\n"
          f"  l.onload = () => Promise.all({json.dumps(faces)}.map(f => document.fonts.load(f))).then(res, res); l.onerror = res;\n"
          "  document.head.appendChild(l); });\n")
    (film / "captions.js").write_text(js, encoding="utf-8")
    def ts(t, sep): h, r = divmod(max(0, t), 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s % 1) * 1000)) % 1000:03d}"
    plain = lambda c: " ".join(w["w"] for w in c["words"])
    (film / "captions.srt").write_text("\n".join(f"{i}\n{ts(c['s'], ',')} --> {ts(c['e'], ',')}\n{plain(c)}\n" for i, c in enumerate(chunks, 1)), encoding="utf-8")
    (film / "captions.vtt").write_text("WEBVTT\n\n" + "\n".join(f"{ts(c['s'], '.')} --> {ts(c['e'], '.')}\n{plain(c)}\n" for c in chunks), encoding="utf-8")
    (film / "captions.json").write_text(json.dumps({"style": style_obj, "chunks": chunks}, indent=1), encoding="utf-8")
    from collections import Counter
    cnt = Counter(c["device"] for c in chunks)
    print(f"{len(chunks)} designed lines · look {look_name} · " + " · ".join(f"{k} {v}" for k, v in cnt.most_common()))
    print("heroes: " + ", ".join(next((w["w"] for w in c["words"] if w["r"] == "hero"), "-") + f"({c['device'][:3]})" for c in chunks[:14]) + (" …" if len(chunks) > 14 else ""))
    if not subject: print("note: no --subject (run matte first) — depth/flank use a default head position and depth text will not be occluded")
    print('page: <script src="captions.js"></script> in <head>; for depth: subject(footage(...), "assets/cut.fg.webm")')

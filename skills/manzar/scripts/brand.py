"""Manzar · build a brand profile from everything gathered, so the script sounds like THEM and the film looks like THEM.

usage: python brand.py <out dir> [--site site/site.json] [--project analysis/project.json] [--images dir] [--text file ...] [--name "Brand"]
  --site takes crawl_site's site.json, capture_site's page.json (one page), or a folder holding either.
writes <out>/brand.json and <out>/brand.md (human-readable profile for the brief).

What it measures (all from real material, nothing invented):
  palette        dominant + accent colors sampled from screenshots/stills/logo pixels (saturated accents ranked separately)
  fonts          font families the site actually renders
  voice          sentence length, person (we/you/I), imperative share, question/exclamation rate, jargon density,
                 formality, superlatives, signature words and phrases (distinctive vs. common English)
  taglines       H1s and short punchy headings; CTA verbs from buttons/links
  facts          numbers with their sentence and source URL/file  -> the ONLY numbers a film may show
  names          proper nouns / product & client names; ALL-CAPS and unusual tokens -> pronunciation check list
"""
import collections, json, pathlib, re, sys
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

A = sys.argv[1:]
if not A: sys.exit(__doc__)
out = pathlib.Path(A[0]); out.mkdir(parents=True, exist_ok=True)
opt = lambda k: A[A.index(k) + 1] if k in A else None
texts, sources, images, fonts, h1s, heads, ctas = [], [], [], collections.Counter(), [], [], collections.Counter()
titles, logos = [], []


def site_pages(arg):   # site.json {"pages": [...]}, a page.json from capture_site, or a folder holding either
    p = pathlib.Path(arg)
    files = [p] if p.is_file() else [p / "site.json"] if (p / "site.json").exists() else sorted(p.rglob("page.json")) or sorted(p.rglob("site.json"))
    if not files: sys.exit(f"--site: no site.json or page.json in {p}")
    for f in files:
        s = json.load(open(f, encoding="utf-8"))
        if "pages" in s:
            for pg in s["pages"]: yield pg, sorted((f.parent / "pages" / pg.get("slug", "")).glob("*.png")) if pg.get("slug") else []
        else: yield s, sorted(f.parent.glob("shot-*.png"))


if opt("--site"):
    for p, shots in site_pages(opt("--site")):
        texts.append(p.get("text", "")); sources.append(p.get("url", opt("--site"))); h1s += p.get("h1", []); heads += [h.split(": ", 1)[-1] for h in p.get("headings", [])]
        for f in p.get("fonts", []): fonts[f] += 1
        for c in p.get("ctas", []): ctas[c.strip().lower()] += 1
        images += shots; titles.append((p.get("title") or "", p.get("url", ""))); logos.append((p.get("logo"), p.get("images", [])))
if opt("--project"):
    pj = json.load(open(opt("--project"), encoding="utf-8"))
    for k, v in pj.get("docs", {}).items(): texts.append(v); sources.append(k)
    heads += re.findall(r"^#+\s*(.+)$", "\n".join(pj.get("docs", {}).values()), re.M)
if opt("--images"): images += [p for p in pathlib.Path(opt("--images")).rglob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
for i, k in enumerate(A):
    if k == "--text":
        for t in A[i + 1:]:
            if t.startswith("--"): break
            texts.append(pathlib.Path(t).read_text(encoding="utf-8", errors="ignore")); sources.append(t)

# ---------- palette from real pixels ----------
def load_px(p, n=96):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"scale={n}:{n}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(int) if len(raw) == n * n * 3 else None

px = [x for x in (load_px(p) for p in images[:60]) if x is not None]
palette = {}
if px:
    a = np.concatenate(px); q = (a // 24) * 24 + 12; u, c = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-c); hexs = lambda v: "#%02X%02X%02X" % tuple(int(x) for x in v)
    sat = u.max(1) - u.min(1); lum = u.mean(1)
    palette["dominant"] = [hexs(u[i]) for i in order[:6]]
    acc = [i for i in order if sat[i] > 70 and 60 < lum[i] < 235][:6]
    palette["accents"] = [hexs(u[i]) for i in acc]
    palette["base"] = "dark" if lum[order[0]] < 70 else "light" if lum[order[0]] > 190 else "mid"

# ---------- voice ----------
full = "\n".join(texts)
sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", full) if len(s.split()) >= 3]
words = re.findall(r"[A-Za-z][A-Za-z'-]+", full)
lw = [w.lower() for w in words]
COMMON = set("""the be to of and a in that have i it for not on with he as you do at this but his by from they we say her she or an will my one all would there
their what so up out if about who get which go me when make can like time no just him know take people into year your good some could them see other than then
now look only come its over think also back after use two how our work first well way even new want because any these give day most us is are was were been has
had more very here more such through where much those own same should still each while down off why let made under never may might must every""".split())
cnt = collections.Counter(w for w in lw if w not in COMMON and len(w) > 3)
bigr = collections.Counter(" ".join(p) for p in zip(lw, lw[1:]) if not (p[0] in COMMON and p[1] in COMMON))
nsent = max(1, len(sents))
voice = {
    "avg_sentence_words": round(sum(len(s.split()) for s in sents) / nsent, 1),
    "short_sentence_share": round(sum(len(s.split()) <= 6 for s in sents) / nsent, 2),
    "person": {"we": lw.count("we") + lw.count("our") + lw.count("us"), "you": lw.count("you") + lw.count("your"), "i": lw.count("i") + lw.count("my")},
    "imperative_share": round(sum(bool(re.match(r"^(get|start|build|book|try|join|discover|explore|see|enter|let|make|call|contact|learn|join)\b", s, re.I)) for s in sents) / nsent, 2),
    "questions_per_100": round(full.count("?") / nsent * 100, 1), "exclaims_per_100": round(full.count("!") / nsent * 100, 1),
    "superlatives": [w for w, _ in collections.Counter(w for w in lw if re.match(r".+(est)$|^(best|first|only|leading|premier|#1|ultimate|elite)$", w)).most_common(10)],
    "signature_words": [w for w, _ in cnt.most_common(40)], "signature_phrases": [b for b, n in bigr.most_common(40) if n > 1][:25],
    "allcaps_share": round(sum(w.isupper() and len(w) > 2 for w in words) / max(1, len(words)), 3),
}
voice["tone_guess"] = ", ".join(t for t, ok in [
    ("terse/declarative", voice["avg_sentence_words"] < 11 or voice["short_sentence_share"] > .35),
    ("conversational", voice["person"]["you"] > voice["person"]["we"] and voice["questions_per_100"] > 3),
    ("authoritative/'we'-led", voice["person"]["we"] > voice["person"]["you"] * 1.3),
    ("energetic", voice["exclaims_per_100"] > 4), ("premium/understated", voice["exclaims_per_100"] < 1 and not voice["superlatives"]),
    ("technical", sum(1 for w in lw if re.match(r"(api|latency|system|pipeline|deploy|infra|data|model|ai|cloud|stack|sdk)$", w)) / max(1, len(lw)) > .01),
    ("bold/caps-heavy", voice["allcaps_share"] > .05)] if ok) or "neutral"

# ---------- taglines, ctas, facts, names ----------
taglines = sorted({h.strip() for h in h1s + heads if 2 <= len(h.split()) <= 9}, key=lambda x: (x not in h1s, len(x)))[:25]
facts = []
for t, src in zip(texts, sources):
    for m in re.finditer(r"[^.\n]{0,80}(?<![\w.])(\d[\d,.]*\s?(%|ms|s|x|k|m|\+|/7|hrs?|years?|clients|projects|systems|industries|countries|users|orders|tests)?)[^.\n]{0,80}", t, re.I):
        s = " ".join(m.group(0).split())
        if 10 < len(s) < 180 and not re.match(r"^[\d\s.,:/-]+$", s): facts.append({"text": s, "source": src})
seen = set(); facts = [f for f in facts if not (f["text"].lower() in seen or seen.add(f["text"].lower()))][:200]
caps = collections.Counter(w for w in words if (w.isupper() and len(w) >= 3) or re.match(r"^[A-Z][a-z]+[A-Z]\w*$", w))
proper = collections.Counter(m for m in re.findall(r"\b([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+){0,2})\b", full) if m.lower() not in COMMON)


def logo_name(l, imgs):   # alt text, aria-label, <title> or <text> of the logo: the wordmark as the site spells it
    if isinstance(l, dict): l = l.get("alt") or l.get("svg") or l.get("img") or ""
    if not isinstance(l, str) or not l: return None
    if l.lstrip().startswith("<"):
        m = re.search(r'aria-label="([^"]+)"', l) or re.search(r"<title[^>]*>([^<]+)<", l)
        t = m.group(1) if m else " ".join(re.findall(r"<text[^>]*>([^<]+)<", l))
    else: t = next((i.get("alt", "") for i in imgs if i.get("src") == l), "") if re.match(r"\w+:", l) else l
    t = re.sub(r"\s+(logo|logotype|home)$", "", " ".join(t.split()), flags=re.I)
    return t if 1 < len(t) <= 40 and t.lower() not in ("logo", "home", "homepage") else None


def title_name(titles):   # "Dashboard · Acme Co": the segment matching the domain, else shared by most titles, else the first
    from urllib.parse import urlparse
    segs = [[x.strip() for x in re.split(r"\s+[·|•–—-]\s+|:\s+", t) if x.strip()] for t, _ in titles if t.strip()]
    if not segs: return None
    hosts = {h for _, u in titles for h in (urlparse(u).hostname or "").split(".")[:-1] if len(h) >= 3 and h not in ("www", "app")}
    for x in (x for ss in segs for x in ss):
        c = re.sub(r"[^a-z0-9]", "", x.lower())
        if any(c == h or (len(h) >= 4 and (h in c or c in h)) for h in hosts): return x
    best = collections.Counter(x for ss in segs for x in set(ss)).most_common(1)[0]
    return best[0] if len(segs) > 1 and best[1] > 1 else segs[0][0]


name = opt("--name") or (h1s[0] if h1s else None) or next(filter(None, (logo_name(l, i) for l, i in logos)), None) or title_name(titles)
pron = [w for w, _ in caps.most_common(25) if not re.match(r"^(AI|API|CEO|CTO|UI|UX|USA|UK|FAQ|SEO|ERP|SaaS|CSS|HTML|SQL|AWS|IT|PC)$", w)]
profile = {"name": name, "palette": palette, "fonts": [f for f, _ in fonts.most_common(6)], "voice": voice, "taglines": taglines,
           "ctas": [c for c, _ in ctas.most_common(20)], "facts": facts, "names": [p for p, _ in proper.most_common(40)],
           "pronunciation_check": pron, "sources": sources}
(out / "brand.json").write_text(json.dumps(profile, indent=1), encoding="utf-8")
md = [f"# Brand profile — {name or 'unnamed'}", "",
      f"**Palette** dominant {palette.get('dominant')} · accents {palette.get('accents')} · base {palette.get('base')}",
      f"**Fonts** {profile['fonts']}", f"**Tone** {voice['tone_guess']} · avg sentence {voice['avg_sentence_words']} words · person {voice['person']}",
      f"**Signature words** {', '.join(voice['signature_words'][:20])}", f"**Signature phrases** {', '.join(voice['signature_phrases'][:12])}",
      "**Taglines**", *[f"- {t}" for t in taglines[:12]], f"**CTAs** {', '.join(profile['ctas'][:12])}",
      "**Ask how to pronounce** " + (", ".join(pron[:12]) or "(nothing unusual found; still confirm the brand name)"),
      f"**Facts found** {len(facts)} (each with its source in brand.json — the film may only use these)"]
(out / "brand.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md[:9])); print("->", out / "brand.json")

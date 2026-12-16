"""Manzar · find and download licensed stock b-roll (Pexels, Pixabay) for what is being said.

usage:
  python broll.py search <out dir> --q "city traffic night" --q "hands typing laptop" [--n 6] [--orientation landscape|portrait|square]
                         [--min 3] [--max 30] [--provider all|pexels|pixabay]
       -> <out>/candidates.json + <out>/q-NN.jpg (a thumbnail sheet per query — LOOK at them, pick by number)
  python broll.py get <out dir> --pick 1:2 --pick 2:1,3      (query 1 → candidate 2; query 2 → candidates 1 and 3)
       -> <out>/clips/q1-2.mp4 … (re-encoded H.264, -g 6, no audio) + <out>/licenses.json (source, author, page, license)

keys (free, the user creates them; never commit them):
  PEXELS_API_KEY   https://www.pexels.com/api/            Pexels License: free to use, no attribution required
  PIXABAY_API_KEY  https://pixabay.com/api/docs/          Pixabay Content License: free to use, no attribution required
Only these licensed libraries (or the user's own footage, or AI-generated clips with an approved cost). Never take b-roll
from YouTube/Instagram/TikTok or other people's videos — that is copyrighted footage.
Placement tips: cover jump cuts and abstract lines, 2–4 s each, cut on the spoken word, never over the speaker's key emotional beat.
"""
import json, os, pathlib, subprocess, sys, urllib.parse, urllib.request

A = sys.argv[1:]
if len(A) < 2 or A[0] not in ("search", "get"): sys.exit(__doc__)
mode, out = A[0], pathlib.Path(A[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
vals = lambda k: [A[i + 1] for i, x in enumerate(A) if x == k and i + 1 < len(A)]
opt = lambda k, d=None: (vals(k) or [d])[0]
UA = {"User-Agent": "manzar-broll/1.4"}


def get_json(url, headers=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(headers or {})}), timeout=40))


def pexels(q, n, orient):
    key = os.environ.get("PEXELS_API_KEY")
    if not key: return [], "PEXELS_API_KEY not set"
    p = {"query": q, "per_page": n}; p.update({"orientation": orient} if orient else {})
    j = get_json("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(p), {"Authorization": key})
    res = []
    for v in j.get("videos", []):
        files = sorted([f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width")], key=lambda f: f["width"])
        hd = next((f for f in files if f["width"] >= 1280), files[-1] if files else None)
        if hd: res.append({"provider": "pexels", "id": v["id"], "duration": v.get("duration"), "w": hd["width"], "h": hd["height"], "url": hd["link"],
                           "thumb": v.get("image"), "page": v.get("url"), "author": (v.get("user") or {}).get("name"), "license": "Pexels License (free, no attribution required)"})
    return res, None


def pixabay(q, n, orient):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key: return [], "PIXABAY_API_KEY not set"
    j = get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q, "per_page": max(3, n), "safesearch": "true"}))
    res = []
    for h in j.get("hits", []):
        v = h.get("videos", {}); f = v.get("large") if (v.get("large") or {}).get("url") else v.get("medium")
        if not f or not f.get("url"): continue
        if orient == "portrait" and f["width"] > f["height"]: continue
        if orient == "landscape" and f["width"] < f["height"]: continue
        res.append({"provider": "pixabay", "id": h["id"], "duration": h.get("duration"), "w": f["width"], "h": f["height"], "url": f["url"],
                    "thumb": f.get("thumbnail") or (v.get("tiny") or {}).get("thumbnail"), "page": h.get("pageURL"), "author": h.get("user"),
                    "license": "Pixabay Content License (free, no attribution required)"})
    return res[:n], None


if mode == "search":
    qs, n, orient, prov = vals("--q"), int(opt("--n", "6")), opt("--orientation"), opt("--provider", "all")
    lo, hi = float(opt("--min", "3")), float(opt("--max", "30"))
    if not qs: sys.exit("give at least one --q \"what the shot shows\"")
    allc, notes = [], []
    for qi, q in enumerate(qs, 1):
        cands = []
        for name, fn in (("pexels", pexels), ("pixabay", pixabay)):
            if prov in ("all", name):
                try:
                    r, note = fn(q, n, orient); cands += r
                    if note: notes.append(note)
                except Exception as e: notes.append(f"{name}: {e}")
        cands = [c for c in cands if c.get("duration") is None or lo <= c["duration"] <= hi][:n * 2]
        for i, c in enumerate(cands, 1): c["n"] = i
        allc.append({"q": q, "candidates": cands})
        thumbs = []
        for c in cands:
            if c.get("thumb"):
                tp = out / f"_t{qi}-{c['n']}.jpg"
                try: tp.write_bytes(urllib.request.urlopen(urllib.request.Request(c["thumb"], headers=UA), timeout=30).read()); thumbs.append(tp)
                except Exception: pass
        if thumbs:
            ins = sum((["-i", str(t)] for t in thumbs), [])
            fc = "".join(f"[{i}]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,drawbox=x=0:y=0:w=34:h=30:color=black@0.7:t=fill[v{i}];" for i in range(len(thumbs)))
            cols = min(4, len(thumbs)); rows = -(-len(thumbs) // cols)
            lay = "|".join(f"{(i % cols) * 320}_{(i // cols) * 180}" for i in range(len(thumbs)))
            graph = fc + "".join(f"[v{i}]" for i in range(len(thumbs))) + (f"xstack=inputs={len(thumbs)}:layout={lay}:fill=black[o]" if len(thumbs) > 1 else "copy[o]")
            subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph, "-map", "[o]", "-q:v", "3", str(out / f"q-{qi:02d}.jpg")])
            for t in thumbs: t.unlink(missing_ok=True)
        print(f"q{qi} \"{q}\": {len(cands)} candidates -> q-{qi:02d}.jpg (left→right, top→bottom = 1, 2, 3 …)")
    (out / "candidates.json").write_text(json.dumps(allc, indent=1), encoding="utf-8")
    if notes: print("notes:", "; ".join(sorted(set(notes))))
    if not any(c["candidates"] for c in allc):
        print("NO_BROLL: no keys or no results. Options: ask the user for a free PEXELS_API_KEY / PIXABAY_API_KEY (they create it and set it as an env var themselves), "
              "use their own footage, build the shot as motion graphics, or generate a clip (state the credit cost first).")
else:
    cand = json.load(open(out / "candidates.json", encoding="utf-8")); (out / "clips").mkdir(exist_ok=True)
    lic = json.load(open(out / "licenses.json", encoding="utf-8")) if (out / "licenses.json").exists() else []
    for p in vals("--pick"):
        qi, picks = p.split(":"); qi = int(qi)
        for k in map(int, picks.split(",")):
            c = next(x for x in cand[qi - 1]["candidates"] if x["n"] == k)
            raw = out / "clips" / f"_q{qi}-{k}.mp4"; dst = out / "clips" / f"q{qi}-{k}.mp4"
            raw.write_bytes(urllib.request.urlopen(urllib.request.Request(c["url"], headers=UA), timeout=180).read())
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-an", "-vf", "scale='min(1920,iw)':-2,fps=30", "-c:v", "libx264", "-crf", "18",
                            "-g", "6", "-keyint_min", "6", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)], check=True)
            raw.unlink(missing_ok=True)
            lic.append({"file": f"clips/{dst.name}", "query": cand[qi - 1]["q"], **{k2: c[k2] for k2 in ("provider", "id", "author", "page", "license", "duration")}})
            print("b-roll ->", dst)
    (out / "licenses.json").write_text(json.dumps(lic, indent=1), encoding="utf-8")
    print("licenses ->", out / "licenses.json")

"""Manzar · scan a project folder end to end so nothing is missed.

usage: python scan_project.py <project dir> <out dir> [--exclude <dir name | glob | rel/path> ...]
  --exclude  (repeatable) skip folders that are not part of the project (other tools, backups, old renders);
             matched against each folder's name and its path relative to <project dir>, e.g. --exclude backup --exclude "tools/*"
writes <out>/project.json and prints a readable summary.

It walks EVERY file (skipping dependency/build/VCS folders), and records:
  - inventory: counts by language/extension, total lines of code, largest files
  - key docs: README*, docs/*, CHANGELOG, proposal PDFs, LICENSE (first 6000 chars of each text doc)
  - how it runs: package.json scripts, Makefile targets, pyproject scripts, Dockerfile, launch commands
  - UI surface: web entry points (index.html, src/app, pages/), mobile, desktop, CLI-only
  - tests: test files and test names (real proof for the film)
  - media: logos, icons, screenshots, images, videos, audio, fonts already in the repo
  - facts: numbers with their sentence and file (only real, quotable claims)
  - brand hints: names in package.json / README title, colors from CSS/tailwind config
  - git: commit count, first/last commit dates, contributors (if git is available)
Nothing is executed from the project; files are only read.
"""
import fnmatch, json, os, re, subprocess, sys, collections, pathlib
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build", ".next", ".nuxt", "out", "target",
             ".cache", ".idea", ".vscode", "coverage", ".turbo", ".parcel-cache", "vendor", "Pods", ".gradle", "bin", "obj", "frames", "snaps"}
TEXT_EXT = {".md", ".txt", ".rst", ".adoc"}
CODE_EXT = {".c": "C", ".h": "C", ".cpp": "C++", ".hpp": "C++", ".cc": "C++", ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript",
            ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript/React", ".jsx": "JavaScript/React", ".go": "Go", ".rs": "Rust",
            ".java": "Java", ".kt": "Kotlin", ".swift": "Swift", ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".dart": "Dart", ".vue": "Vue",
            ".svelte": "Svelte", ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL",
            ".lua": "Lua", ".r": "R", ".m": "Objective-C/Matlab", ".scala": "Scala", ".ex": "Elixir", ".zig": "Zig"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".avif"}
VID_EXT = {".mp4", ".mov", ".webm", ".mkv", ".avi"}
AUD_EXT = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2"}
NUM_RX = re.compile(r"[^.\n]{0,90}\b\d[\d,.]*\s?(%|ms|s|x|k|m|\+|users|requests|tests|assertions|fps|mb|gb|hours|days|clients|projects|countries|languages)?[^.\n]{0,90}", re.I)


def read(p, n=6000):
    try:
        return p.read_text(encoding="utf-8", errors="ignore")[:n]
    except Exception:
        return ""


def main():
    A = sys.argv[1:]; excl = [re.sub(r"^\./", "", A[i + 1].replace("\\", "/")).strip("/") for i, a in enumerate(A[:-1]) if a == "--exclude"]
    pos = [a for i, a in enumerate(A) if not a.startswith("--") and (i == 0 or A[i - 1] != "--exclude")]
    if not pos: sys.exit(__doc__)
    root = pathlib.Path(pos[0]).resolve(); out = pathlib.Path(pos[1] if len(pos) > 1 else "analysis").resolve()
    skip = lambda rel, d: any(fnmatch.fnmatch(d, x) or fnmatch.fnmatch(rel, x) for x in excl)
    out.mkdir(parents=True, exist_ok=True)
    langs, exts, loc = collections.Counter(), collections.Counter(), collections.Counter()
    files, docs, media, tests, styles = [], [], collections.defaultdict(list), [], []
    for dp, dns, fns in os.walk(root):
        dr = pathlib.Path(dp).relative_to(root).as_posix(); dr = "" if dr == "." else dr + "/"
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".venv") and not skip(dr + d, d)]
        for fn in fns:
            p = pathlib.Path(dp) / fn; rel = str(p.relative_to(root)).replace("\\", "/"); ext = p.suffix.lower()
            try: size = p.stat().st_size
            except OSError: continue
            files.append((rel, size)); exts[ext] += 1
            if ext in CODE_EXT:
                langs[CODE_EXT[ext]] += 1
                if size < 2_000_000:
                    n = read(p, 2_000_000).count("\n"); loc[CODE_EXT[ext]] += n
                if re.search(r"(^|/)(test|tests|spec|__tests__)(/|_)|(_test|\.test|\.spec|test_)", rel, re.I):
                    tests.append(rel)
                if ext in {".css", ".scss"} or "tailwind" in fn.lower(): styles.append(rel)
            if ext in TEXT_EXT or fn.lower().startswith(("readme", "changelog", "license", "proposal", "spec")):
                docs.append(rel)
            if ext in IMG_EXT:
                kind = "logo" if re.search(r"logo|brand|mark|favicon|icon", rel, re.I) else "screenshot" if re.search(r"screen|shot|capture|demo|preview", rel, re.I) else "image"
                media[kind].append(rel)
            elif ext in VID_EXT: media["video"].append(rel)
            elif ext in AUD_EXT: media["audio"].append(rel)
            elif ext in FONT_EXT: media["font"].append(rel)
            elif ext == ".pdf": media["pdf"].append(rel)
    # how it runs
    run = {}
    pj = root / "package.json"
    if pj.exists():
        try:
            d = json.loads(read(pj, 200000)); run["package.json"] = {"name": d.get("name"), "description": d.get("description"),
                "scripts": d.get("scripts", {}), "deps": sorted(list((d.get("dependencies") or {}).keys()))[:60]}
        except Exception: pass
    mk = root / "Makefile"
    if mk.exists(): run["Makefile targets"] = sorted(set(re.findall(r"^([A-Za-z0-9_.-]+):", read(mk, 100000), re.M)))[:60]
    for f in ["pyproject.toml", "Dockerfile", "docker-compose.yml", "Cargo.toml", "go.mod", "requirements.txt"]:
        if (root / f).exists(): run[f] = read(root / f, 1500)
    shells = [r for r, _ in files if r.endswith((".sh", ".ps1", ".bat")) and "/" not in r]
    if shells: run["top-level scripts"] = shells
    # UI surface guess
    rels = [r for r, _ in files]
    ui = []
    if any(r.endswith("index.html") for r in rels) or any(re.search(r"(^|/)(src/app|app/|pages/|src/pages)/", r) for r in rels): ui.append("web")
    if any(r.endswith((".swift", ".kt", ".dart")) for r in rels): ui.append("mobile")
    if any(re.search(r"electron|tauri", r, re.I) for r in rels): ui.append("desktop")
    if not ui: ui.append("cli/library (use real terminal output as footage)")
    # test names
    test_names = []
    for t in tests[:80]:
        txt = read(root / t, 60000)
        test_names += re.findall(r"(?:def (test_\w+)|it\(['\"]([^'\"]{4,80})|test\(['\"]([^'\"]{4,80})|TEST\s*\d+[^\n]{0,60})", txt)[:20]
    test_names = [next((x for x in (n if isinstance(n, tuple) else (n,)) if x), "") for n in test_names][:120]
    # facts with their source
    facts = []
    for d in docs[:60]:
        txt = read(root / d, 40000)
        for m in NUM_RX.finditer(txt):
            s = " ".join(m.group(0).split())
            if 12 < len(s) < 200 and not re.match(r"^[\d\s.,-]+$", s): facts.append({"text": s, "source": d})
    seen = set(); facts = [f for f in facts if not (f["text"] in seen or seen.add(f["text"]))][:150]
    # brand colors from styles
    colors = collections.Counter()
    for s in styles[:40]:
        for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", read(root / s, 200000)): colors[c.lower()] += 1
    # git
    git = {}
    try:
        g = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, timeout=20).stdout.strip()
        if g("rev-parse", "--is-inside-work-tree") == "true":
            git = {"commits": g("rev-list", "--count", "HEAD"), "first": g("log", "--reverse", "--format=%ad", "--date=short", "-1"),
                   "last": g("log", "--format=%ad", "--date=short", "-1"), "authors": g("shortlog", "-sn", "HEAD").splitlines()[:10],
                   "recent": g("log", "--format=%s", "-15").splitlines()}
    except Exception: pass
    doc_text = {d: read(root / d, 6000) for d in sorted(docs, key=lambda x: (0 if "readme" in x.lower() else 1, len(x)))[:25]}
    report = {"root": str(root), "excluded": excl, "files_total": len(files), "languages_by_files": langs.most_common(), "lines_of_code": loc.most_common(),
              "top_extensions": exts.most_common(25), "largest_files": sorted(files, key=lambda x: -x[1])[:15], "ui_surface": ui,
              "run": run, "tests": {"files": tests[:200], "count": len(tests), "names": test_names}, "media": {k: v[:200] for k, v in media.items()},
              "docs": doc_text, "facts": facts, "css_colors": colors.most_common(20), "git": git,
              "all_files": [r for r, _ in files][:5000]}
    (out / "project.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"scanned {len(files)} files in {root}")
    print("languages:", ", ".join(f"{k} {v}" for k, v in langs.most_common(6)), "| LOC:", ", ".join(f"{k} {v}" for k, v in loc.most_common(4)))
    print("ui:", ", ".join(ui), "| tests:", len(tests), "| docs:", len(docs), "| media:", {k: len(v) for k, v in media.items()})
    print("run:", ", ".join(run.keys()) or "none found")
    print(f"facts with sources: {len(facts)} | css colors: {[c for c, _ in colors.most_common(6)]}")
    print("->", out / "project.json", "(read docs + facts; open key source files it lists before writing the script)")


if __name__ == "__main__":
    main()

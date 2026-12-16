"""XIYOR · the learning loop: remember what this user likes, and promote general lessons into the skill itself.

usage:
  python learn.py show                                   # print everything learned (read at the START of every run)
  python learn.py add pref  "Likes low, muffled hacker narration for tech brands"   [--project xiyor]
  python learn.py add dont  "Never show stats before the voice says them"           [--project xiyor]
  python learn.py add do    "Match-cut a 3D hero into the real product footage"     [--project xiyor]
  python learn.py add lesson "puppeteer networkidle0 never settles on pages streaming video; wait on OPENER.ready"
  python learn.py rate <project> <1-5> "what worked / what didn't"
  python learn.py promote                                # move repeated/confirmed lessons into SKILL.md "Learned rules"
  python learn.py film <project> --concept "..." --through "..." --moment "..." --transitions "..." --look "..."
                                                          # fingerprint of a delivered film (so the next one is different)
  python learn.py recent [n]                             # last n fingerprints (default 8) — read before ideation

storage (plain markdown, safe to edit by hand):
  learnings/preferences.md   personal taste: pref / do / dont, per user (gitignored by default — private)
  learnings/lessons.md       general, reusable lessons (shareable; good PRs for the open-source repo)
  learnings/projects.md      one line per delivered film with rating and notes
  learnings/films.md         creative fingerprints of delivered films: concept, through-line, moment, transitions, look
promote: a lesson added 2+ times (same first 40 chars), or any `do`/`dont` rated with a 4-5 project, is copied into the
"## Learned rules" block of SKILL.md (max 20 rules, newest first) so every future run follows it without reading this folder.
"""
import datetime, pathlib, re, sys

SK = pathlib.Path(__file__).resolve().parent.parent; L = SK / "learnings"; L.mkdir(exist_ok=True)
F = {"pref": L / "preferences.md", "do": L / "preferences.md", "dont": L / "preferences.md", "lesson": L / "lessons.md"}
P = L / "projects.md"
now = lambda: datetime.date.today().isoformat()


def append(path, line, header):
    if not path.exists(): path.write_text(header + "\n\n", encoding="utf-8")
    with open(path, "a", encoding="utf-8") as f: f.write(line + "\n")


a = sys.argv[1:]
if not a or a[0] == "show":
    for f in (L / "preferences.md", L / "lessons.md", P):
        print(f"\n===== {f.name} =====\n" + (f.read_text(encoding="utf-8") if f.exists() else "(empty)"))
    sys.exit(0)
if a[0] == "add":
    kind, text = a[1], a[2]; proj = a[a.index("--project") + 1] if "--project" in a else "-"
    tag = {"pref": "PREF", "do": "DO", "dont": "DON'T", "lesson": "LESSON"}[kind]
    append(F[kind], f"- [{tag}] {text}  _(project: {proj}, {now()})_", "# Preferences (this user's taste)" if kind != "lesson" else "# Lessons (general)")
    print("learned:", tag, text)
elif a[0] == "rate":
    append(P, f"- {now()} · **{a[1]}** · {a[2]}/5 · {a[3] if len(a) > 3 else ''}", "# Delivered films")
    print("rated", a[1], a[2])
elif a[0] == "film":
    g = lambda k: a[a.index(k) + 1] if k in a else "-"
    append(L / "films.md", f"- {now()} · **{a[1]}** · concept: {g('--concept')} · through-line: {g('--through')} · moment: {g('--moment')} · transitions: {g('--transitions')} · look: {g('--look')}",
           "# Film fingerprints (never repeat these elements unless the user asks for the same style)")
    print("fingerprint saved:", a[1])
elif a[0] == "recent":
    f = L / "films.md"; n = int(a[1]) if len(a) > 1 else 8
    rows = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("- ")] if f.exists() else []
    print(chr(10).join(rows[-n:]) if rows else "(no films recorded yet — everything is open)")
elif a[0] == "promote":
    rules = []
    if (L / "lessons.md").exists():
        ls = re.findall(r"- \[LESSON\] (.+?)  _\(", (L / "lessons.md").read_text(encoding="utf-8"))
        seen = {}
        for x in ls: seen.setdefault(x[:40].lower(), []).append(x)
        rules += [v[-1] for v in seen.values() if len(v) >= 2]
    good = set()
    if P.exists():
        good = {m.group(1).lower() for m in re.finditer(r"\*\*(.+?)\*\* · ([45])/5", P.read_text(encoding="utf-8"))}
    if (L / "preferences.md").exists():
        for tag, text, proj in re.findall(r"- \[(DO|DON'T)\] (.+?)  _\(project: (.+?),", (L / "preferences.md").read_text(encoding="utf-8")):
            if proj.lower() in good: rules.append(("Do: " if tag == "DO" else "Don't: ") + text)
    sk = (SK / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"(## Learned rules[^\n]*\n)(.*?)(\n## |\Z)", sk, re.S)
    if not m: sys.exit("SKILL.md has no '## Learned rules' block")
    existing = [x[2:].strip() for x in m.group(2).strip().splitlines() if x.startswith("- ")]
    merged = list(dict.fromkeys([r for r in rules if r not in existing] + existing))[:20]
    body = "\n".join(f"- {r}" for r in merged) + "\n" if merged else "_(none yet — `learn.py promote` fills this)_\n"
    sk = sk[:m.start(2)] + body + sk[m.end(2):]
    (SK / "SKILL.md").write_text(sk, encoding="utf-8"); print(f"promoted {len(merged)} rules into SKILL.md")
else:
    sys.exit(__doc__)

"""XIYOR · one launcher for every tool, any OS, any agent.
usage: python <skill>/scripts/run.py <tool> [args...]
  python run.py doctor
  python run.py scan_project ./ analysis           python run.py crawl_site https://site.com analysis/site
  python run.py capture_site https://site.com film/capture       python run.py analyze_reel ref.mp4 analysis/reel1
  python run.py brand analysis --site analysis/site/site.json --project analysis/project.json
  python run.py new_film film --format 16x9 --duration 30 --brand analysis/brand.json --3d
  python run.py tts say kokoro script.txt film/assets/voice/vo.wav --takes 2
  python run.py words film/assets/eleven/vo-a.mp3       python run.py place_vo film/film.json
  python run.py contour film/assets/music.mp3           python run.py mix film/film.json
  python run.py qa_film film/index.html                 python run.py qa_audio film/film.json
  python run.py render snap film/index.html every:1     python run.py render export film/index.html --workers 3
  python run.py sheet film/snaps film/sheet.jpg         python run.py encode film Brand-film.mp4
  python run.py analyze_footage ./clips analysis/footage  python run.py rough_cut analysis/footage/edl.json film/assets/cut.mp4 --size 1080x1920
  python run.py matte film/assets/cut.mp4              (person cut-out + head track, for text behind the speaker)
  python run.py captions film/assets/cut.words.json film --style director --look bold --format 9x16 --subject film/assets/cut.subject.json --audio film/assets/cut.mp4
  python run.py broll search film/assets/broll --q "hands packing a box"   python run.py broll get film/assets/broll --pick 1:2
  python run.py music analyze song.mp3   python run.py music taste "warm lo-fi" --write film/film.json   python run.py music fit song.mp3 --duration 30
  python run.py learn show                              python run.py make_sfx
.py tools run in the XIYOR venv (~/.cache/xiyor/venv) when it exists; .cjs tools run with node.
"""
import os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
VENV = pathlib.Path.home() / ".cache" / "xiyor" / "venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"): print(__doc__); sys.exit(0)
tool = sys.argv[1]
js, py = HERE / f"{tool}.cjs", HERE / f"{tool}.py"
env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")   # IPA, arrows, emoji never crash a Windows console
if os.name == "nt":   # winget installs ffmpeg/node into user PATH that older shells may not see
    try:
        import winreg
        for hive, sub in [(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"), (winreg.HKEY_CURRENT_USER, "Environment")]:
            with winreg.OpenKey(hive, sub) as k: env["PATH"] = env.get("PATH", "") + ";" + os.path.expandvars(winreg.QueryValueEx(k, "Path")[0])
    except OSError: pass
if js.exists(): cmd = ["node", str(js), *sys.argv[2:]]
elif py.exists(): cmd = [str(PY) if PY.exists() else sys.executable, "-I", "-X", "utf8", str(py), *sys.argv[2:]]   # -I ignores PYTHON* env vars: force UTF-8 mode here
else: sys.exit(f"unknown tool '{tool}'. Tools: " + ", ".join(sorted({p.stem for p in HERE.glob('*.py')} | {p.stem for p in HERE.glob('*.cjs')} - {'run'})))
sys.exit(subprocess.call(cmd, env=env))

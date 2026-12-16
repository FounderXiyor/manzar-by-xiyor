"""Tile every PNG in a folder into one contact sheet so many frames can be judged in one look.
usage: python sheet.py <snaps dir> <out.jpg> [cols=3]"""
import pathlib, subprocess, sys
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

src, out = pathlib.Path(sys.argv[1]), sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 3
files = sorted(src.glob("*.png"))
if not files:
    sys.exit("no PNGs in " + str(src))
import struct
w0, h0 = struct.unpack(">II", open(files[0], "rb").read(24)[16:24])   # PNG size -> tile keeps the aspect
TW, TH = (640, 360) if w0 >= h0 else (360, 640)
if w0 < h0 and len(sys.argv) <= 3: cols = 5
args, chain, lay = [], "", []
for i, f in enumerate(files):
    args += ["-i", str(f)]
    chain += f"[{i}]scale={TW}:{TH},setsar=1[v{i}];"
    lay.append(f"{(i % cols) * TW}_{(i // cols) * TH}")
ins = "".join(f"[v{i}]" for i in range(len(files)))
if len(files) == 1:
    fc = f"{chain}[v0]copy[o]"
else:
    fc = f"{chain}{ins}xstack=inputs={len(files)}:layout={'|'.join(lay)}:fill=black[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[o]", "-q:v", "3", out], check=True)
print("sheet ->", out, f"({len(files)} frames, in time order, left to right)")

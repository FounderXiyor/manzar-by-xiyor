"""XIYOR · cut the person out of every frame, so text can sit BEHIND them (depth captions, masthead words).

usage: python matte.py <video> [--out <video>.fg.webm] [--ratio 0.25] [--size WxH]
writes <out>                 the person only, with alpha (VP9 webm; Chrome plays alpha natively).
                             Stack it over the same footage: footage -> text -> this -> front text.
       <video>.subject.json  10 samples/s of where the person is (fractions of the frame):
                             body [x0,y0,x1,y1], head [x0,y0(crown),x1,y1(chin)], shoulder y. Used by captions --subject
                             to place text around the head, never over the face.
model: Robust Video Matting (MobileNetV3, ONNX, ~15 MB) by Lin et al. Downloaded once from the official GitHub
       release into ~/.cache/xiyor/models (GPL-3.0 model weights; not bundled with XIYOR). Temporal-recurrent,
       so edges stay stable between frames (no flicker the way per-frame segmenters do).
--ratio: internal downsample (0.25 for 1080p-4K talking heads; 0.4 for small or distant people).
"""
import json, pathlib, subprocess, sys, time, urllib.request
import numpy as np
if sys.argv[1:2] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)

A = sys.argv[1:]
if not A: sys.exit(__doc__)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
src = pathlib.Path(A[0]).resolve()
out = pathlib.Path(opt("--out") or src.with_suffix(".fg.webm"))
ratio = float(opt("--ratio", "0.25"))
MODEL = pathlib.Path.home() / ".cache" / "xiyor" / "models" / "rvm_mobilenetv3_fp32.onnx"
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
if not MODEL.exists():
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    print("downloading the matting model (once, ~15 MB) …"); urllib.request.urlretrieve(URL, MODEL)
import onnxruntime as ort
prov = [p for p in ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()]
sess = ort.InferenceSession(str(MODEL), providers=prov)

pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames:format=duration",
                                "-of", "json", str(src)], capture_output=True, text=True).stdout)
st = pr["streams"][0]; W, H = st["width"], st["height"]
if opt("--size"): W, H = map(int, opt("--size").lower().split("x"))
num, den = map(int, st["r_frame_rate"].split("/")); fps = num / den
dur = float(pr["format"]["duration"]); N = int(st.get("nb_frames") or round(dur * fps))
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", f"{num}/{den}", "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "30", "-deadline", "realtime", "-cpu-used", "8",
                        "-row-mt", "1", "-g", "6", "-auto-alt-ref", "0", "-an", str(out)], stdin=subprocess.PIPE)
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4; dr = np.array([ratio], np.float32)
every = max(1, round(fps / 10)); samples = []; i = 0; t0 = time.time(); fb = W * H * 3

def stats(a, t):
    """head from the silhouette's top outline: crown = highest point of the person, head width measured just below it,
    chin from head proportions. Columns with only a sliver of mask (stray blobs, burned-in text) are ignored."""
    m = a > .5
    if m.sum() < W * H * .003: return {"t": round(t, 3), "body": None, "head": None, "shoulder": None}
    cnt = m.sum(0); valid = cnt > H * .025
    if not valid.any(): return {"t": round(t, 3), "body": None, "head": None, "shoulder": None}
    ytop = np.where(valid, m.argmax(0), H).astype(np.float32)
    k = max(3, W // 90); ytop = np.convolve(np.pad(ytop, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "same")[k:-k]
    cx = int(np.argmin(ytop)); crown = ytop[cx]
    D = H * (.055 if H > W else .07)
    x0 = cx
    while x0 > 0 and ytop[x0 - 1] <= crown + D: x0 -= 1
    x1 = cx
    while x1 < W - 1 and ytop[x1 + 1] <= crown + D: x1 += 1
    hw = min(x1 - x0, W * .62)
    if hw < W * .04: return {"t": round(t, 3), "body": None, "head": None, "shoulder": None}
    chin = min(H - 1, crown + hw * 1.32)
    xs = np.where(valid)[0]; ys = np.where(m[:, xs].any(1))[0]
    f = lambda v, d: round(float(v) / d, 4)
    return {"t": round(t, 3), "body": [f(xs[0], W), f(ys[0], H), f(xs[-1], W), f(ys[-1], H)],
            "head": [f(x0, W), f(crown, H), f(x1, W), f(chin, H)], "shoulder": f(min(H - 1, chin + hw * .25), H)}

while True:
    buf = dec.stdout.read(fb)
    if len(buf) < fb: break
    rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    x = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
    a = np.clip((pha[0, 0] - .06) / .88, 0, 1)                      # firm up the core, keep soft hair edges
    enc.stdin.write(np.dstack([rgb, (a * 255).astype(np.uint8)]).tobytes())
    if i % every == 0:
        smp = stats(a, i / fps)
        if smp["head"]:                                    # brightness where a word behind the head would sit (for contrast)
            hx0, hy0, hx1, hy1 = smp["head"]; hw = hx1 - hx0
            ya, yb = int(max(0, hy0 - .1) * H), int(min(1, hy0 + (hy1 - hy0) * .45) * H)
            xa, xb = int(max(0, hx0 - hw * .8) * W), int(min(1, hx1 + hw * .8) * W)
            reg = rgb[ya:yb:4, xa:xb:4].astype(np.float32); bg = (1 - a[ya:yb:4, xa:xb:4]) > .5
            if bg.any(): smp["bgLum"] = round(float((reg[bg] @ np.array([.299, .587, .114], np.float32)).mean() / 255), 3)
        samples.append(smp)
    i += 1
    if i % 60 == 0: print(f"  {i}/{N} frames · {i / (time.time() - t0):.1f} fps", flush=True)
enc.stdin.close(); enc.wait(); dec.wait()
valid = [s for s in samples if s["head"]]
med = lambda k, j: round(float(np.median([s[k][j] for s in valid])), 4) if valid else None
summary = {"head": [med("head", j) for j in range(4)], "body": [med("body", j) for j in range(4)],
           "shoulder": round(float(np.median([s["shoulder"] for s in valid])), 4) if valid else None,
           "presence": round(len(valid) / max(1, len(samples)), 3)}
sj = src.with_suffix(".subject.json")
sj.write_text(json.dumps({"video": src.name, "fg": out.name, "w": W, "h": H, "fps": fps, "summary": summary, "samples": samples}, indent=0), encoding="utf-8")
print(f"{i} frames matted in {time.time() - t0:.0f}s ({prov[0]}) -> {out.name}")
print(f"subject: head {summary['head']} · shoulders at {summary['shoulder']} · person in {summary['presence']*100:.0f}% of samples -> {sj.name}")
print("page: const base=footage('assets/cut.mp4'); subject(base,'assets/cut.fg.webm')   // text on the 'back' layer now sits behind the person")

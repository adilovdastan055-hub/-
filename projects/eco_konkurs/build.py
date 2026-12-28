"""ЭКО-конкурс: рендер анимации и сведение звуков. python3 projects/eco_konkurs/build.py [--audio-only]
Звуки: tools/sfx и tools/lifesim/sfx (CC0). Таймкоды — fx(...) в film.js, рядом с самой анимацией."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; ROOT = D.parents[1]; W = ROOT / "work/eco_konkurs"; SR = 48000
W.mkdir(parents=True, exist_ok=True); (ROOT / "output").mkdir(exist_ok=True)
subprocess.run(["node", D / "render.mjs", W, "60"] + (["0"] if "--audio-only" in sys.argv else []), check=True)
meta = json.loads((W / "fx.json").read_text()); lib = json.loads((ROOT / "tools/sfx/library.json").read_text())
SWEEP = ("whoosh", "swish", "swipe", "transform", "shimmer", "writing", "data-", "riser", "sting", "move", "foley-paper", "foley-fabric", "props-box")
cache = {}
def load(src):
    if src in cache: return cache[src]
    name, _, cut = src.partition("~")
    f = ROOT / "tools/lifesim/sfx" / f"{name[2:]}.flac" if name.startswith("s:") else ROOT / "tools/sfx" / lib[name]["file"]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    if cut:
        n = int(float(cut) * SR); x = x[:n]; k = int(.06 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
    m = np.abs(x).max(1); pk = m.max()
    w = int(.08 * SR); rms = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w).max())
    x *= min(.16 / rms, .9 / pk)          # одинаковая воспринимаемая громкость до множителя
    hit = int(np.argmax(m > pk * .5)) if not name.startswith("s:") else (0 if name[2:].startswith(SWEEP) else int(np.argmax(m > pk * .5)))
    if name.startswith("whoosh"): hit = int(lib[name]["peak"] * SR * .5)
    cache[src] = x, min(hit, int(.3 * SR)); return cache[src]
N = int(meta["end"] * SR); mix = np.zeros((N + 6 * SR, 2))
for src, at, v in meta["fx"]:
    x, hit = load(src); i = max(0, int(at * SR) - hit); mix[i:i + len(x)] += x * v * 1.5
mix = mix[:N]; k = int(.5 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
(W / "sfx.f32").write_bytes(mix.astype(np.float32).tobytes())
raw = ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", W / "sfx.f32"]
def lufs(af):
    e = subprocess.run(["ffmpeg", "-hide_banner", *raw, "-af", af + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.split("Summary")[1].split("I:")[1].split()[0])
g = -14.5 - lufs(""); af = ""
for _ in range(3):
    af = f"volume={g:.2f}dB,alimiter=limit=0.7:level=0:attack=3:release=60,"; g += -14.5 - lufs(af)
print(len(meta["fx"]), "событий,", len(cache), "разных звуков, LUFS", lufs(af))
if "--audio-only" not in sys.argv:
    out = ROOT / "output/eco_konkurs.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", W / "parts.txt", *raw, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-af", af + "aresample=48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)

"""Сведение звуков (и озвучки, если есть) по cues.json. python3 mix.py <видео.mp4> <cues.json> <выход.mp4>"""
import json, re, sys, subprocess, os, glob
import numpy as np, soundfile as sf
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__))
vid, cj, out = sys.argv[1:4]; d = json.load(open(cj)); n = int(d['dur'] * SR) + SR // 10
idx = {os.path.basename(f)[:-5]: f for f in glob.glob(HERE + '/sfx/*.flac')}; cache = {}
def load(p):
    if p not in cache:
        x = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        cache[p] = np.frombuffer(x, np.float32).reshape(-1, 2)
    return cache[p]
norm = {}
def level(i): # выравниваем громкость: самое громкое окно 100 мс -> -16 дБ, пик не выше -1 дБ
    if i not in norm:
        x = load(idx[i]); m = x.mean(1); w = SR // 10
        e = max(float(np.sqrt((m[a:a + w] ** 2).mean())) for a in range(0, max(1, len(m) - w // 2), w // 2))
        norm[i] = x * min(.16 / max(e, 1e-4), 1.6 / max(float(np.abs(x).max()), 1e-4))
    return norm[i]
def lay(bus, x, t, v):
    a = int(t * SR); x = x[:max(0, n - a)]; bus[a:a + len(x)] += x * v
fx = np.zeros((n, 2), np.float32); vo = np.zeros((n, 2), np.float32); miss = set()
for c in d['cues']:
    if c['id'] not in idx: miss.add(c['id']); continue
    lay(fx, level(c['id']), c['t'], c['v'])
if miss: sys.exit('нет звуков: ' + ', '.join(sorted(miss)))
for c in d.get('voice', []): lay(vo, load(c['f']), c['t'], 1.0)
mix = vo + fx * (.45 if d.get('voice') else 1.0)
mix[-SR // 10:] *= np.linspace(1, 0, SR // 10)[:, None]
w = out + '.wav'; sf.write(w, mix, SR, subtype='FLOAT')
def lufs(f, af=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:a', '-af', af + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
want = -15.0 if d.get('voice') else -18.0; g = want - lufs(w)
LIM = 'alimiter=limit=0.8:attack=4:release=80:level=disabled:latency=1,'
af = lambda g: f'volume={g:.2f}dB,' + LIM
for _ in range(2): g += want - lufs(w, af(g))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af(g).rstrip(','), '-ar', str(SR), '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(w)
print(os.path.basename(out), f'усиление {g:.1f} дБ, итог {lufs(out):.1f} LUFS')

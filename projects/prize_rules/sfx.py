"""Синтез всех звуков ролика (numpy, без музыки): python3 sfx.py <sfx.json> <out.wav>"""
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
N = lambda t: rng.standard_normal(len(t))
def bp(x, lo, hi): return sosfilt(butter(2, [lo, min(hi, 22000)], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def att(x, a=.002): n = int(a * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); return x
def sine(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def partials(t, f, rs, ds, am): return sum(a * np.sin(2 * np.pi * f * r * t + i) * np.exp(-d * t) for i, (r, d, a) in enumerate(zip(rs, ds, am)))
def sweep(t, f0, f1, env, q=.7):  # шум через движущийся полосовой фильтр (блоками, с перекрытием)
    x = N(t); out = np.zeros(len(t)); B = 1024; w = np.hanning(2 * B)
    for i in range(0, len(t) - 2 * B, B):
        k = i / len(t); f = f0 * (f1 / f0) ** k; seg = x[max(0, i - B):i + 2 * B]
        out[i:i + 2 * B] += bp(seg, f * (1 - q / 2), f * (1 + q))[-2 * B:] * w
    return out * env
# каждый звук: (моно-массив, доля реверба)
def whoosh(p): t = T(.75); x = t / .75; return sweep(t, 350 * p, 2600 * p, np.sin(np.pi * x ** .75) ** 2.2) + .35 * lp(N(t), 180) * np.sin(np.pi * x) ** 2, .2
def swish(p): t = T(.36); return sweep(t, 1500 * p, 6500 * p, np.sin(np.pi * (t / .36) ** .6) ** 2), .12
def fall(p): t = T(.42); return sine(np.linspace(1500, 420, len(t))) * (t / .42) * .5 + sweep(t, 3000, 700, t / .42) * .4, .15
def rise(p): t = T(.5); return sine(180 + 520 * (t / .5) ** 2) * np.sin(np.pi * t / .5) * .6, .2
def thud(p): t = T(.6); return att(1.1 * sine(p * (46 + 110 * np.exp(-28 * t))) * np.exp(-8 * t) + .5 * lp(N(t), 1400) * np.exp(-55 * t)), .12
def pop(p): t = T(.16); return att(sine(p * (380 + 900 * (1 - np.exp(-45 * t)))) * np.exp(-30 * t) + .25 * bp(N(t), 2000, 6000) * np.exp(-200 * t), .001), .1
def tick(p): t = T(.05); return att(bp(N(t), 2500, 7000) * np.exp(-170 * t) * .8 + np.sin(2 * np.pi * 1900 * p * t) * np.exp(-130 * t) * .6, .0005), .05
def clock(p): t = T(.14); return att(partials(t, 1150 * p, [1, 2.7, 4.3], [60, 80, 110], [1, .5, .3]) + bp(N(t), 1500, 5000) * np.exp(-150 * t), .0005), .18
def coin(p): t = T(.9); return att(partials(t, 2350 * p, [1, 1.52, 2.31, 3.08, 4.2], [6, 7, 10, 14, 20], [.8, .7, .5, .35, .2]) + .3 * N(t) * np.exp(-300 * t), .0008) * .6, .25
def spin(p): t = T(1.0); return partials(t, 2100, [1, 1.52, 2.3], [2.5, 3, 4], [.5, .4, .3]) * (.5 + .5 * np.sin(2 * np.pi * (5 + 7 * t) * t)) * np.sin(np.pi * t) , .3
def bell(p): t = T(1.6); f = 1046.5 * p; return att(partials(t, f, [1, 2, 2.76, 4.07, 5.4], [3.2, 4.5, 6, 9, 13], [1, .35, .3, .15, .1]) + .45 * partials(np.maximum(t - .09, 0), f * 1.5, [1, 2], [3.4, 5], [1, .25]) * (t > .09)) * .6, .3
def clank(p): t = T(.9); return att(partials(t, 410 * p, [1, 1.47, 2.09, 2.95, 4.11, 5.83, 7.7], [9, 10, 12, 14, 17, 22, 30], [1, .9, .8, .7, .5, .4, .3]) * .45 + bp(N(t), 900, 7000) * np.exp(-60 * t) * .8, .0008), .28
def snap(p):
    t = T(.3); c = lambda d, f: (t >= d) * (bp(N(t), 1800, 8000) * np.exp(-140 * np.maximum(t - d, 0)) + .7 * np.sin(2 * np.pi * f * (t - d)) * np.exp(-60 * np.maximum(t - d, 0)))
    return c(0, 1300) + 1.2 * c(.06, 850), .2
def rattle(p):
    out = np.zeros(int(.9 * SR))
    for i, d in enumerate([0, .08, .16, .25, .35]): x = clank(1.6 + .2 * (i % 2))[0][:int(.3 * SR)] * (1 - i * .16); a = int(d * SR); out[a:a + len(x)] += x
    return out * .6, .2
def buzz(p): t = T(.42); f = 118; s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.06 * t)); g = ((t < .16) | (t > .22)).astype(float); g = np.convolve(g, np.ones(200) / 200, 'same'); return lp(s, 1100) * g * .35 * np.minimum(1, (.42 - t) / .04), .08
def flip(p): t = T(.4); return sweep(t, 900, 3800, np.sin(np.pi * (t / .4) ** .7) ** 2) * .8 + (t > .28) * bp(N(t), 1200, 5000) * np.exp(-90 * np.maximum(t - .28, 0)) * .8, .12
def riser(p): t = T(.75); x = t / .75; return (sweep(t, 400, 6000, x ** 2.2) + .4 * sine(200 + 900 * x ** 2) * x ** 2) * np.minimum(1, (.75 - t) / .02), .15
def burst(p): t = T(.9); return att(bp(N(t), 300, 5000) * np.exp(-16 * t) * 1.2 + sine(60 + 160 * np.exp(-30 * t)) * np.exp(-11 * t)) + sum((t > d) * bp(N(t), 3000, 9000) * np.exp(-120 * np.maximum(t - d, 0)) * .3 for d in rng.uniform(.08, .7, 16)), .3
def sparkle(p):
    out = np.zeros(int(1.5 * SR)); sc = [1568, 1760, 2093, 2349, 2637, 3136, 3520, 4186]
    for i in range(14): t = T(.45); x = att(np.sin(2 * np.pi * sc[int(rng.integers(max(0, i // 2 - 1), min(8, i // 2 + 2)))] * t) * np.exp(-11 * t)) * .32; a = int((i * .06 + rng.uniform(0, .02)) * SR); out[a:a + len(x)] += x
    return out, .4
SND = {f.__name__: f for f in [whoosh, swish, fall, rise, thud, pop, tick, clock, coin, spin, bell, clank, snap, rattle, buzz, flip, riser, burst, sparkle]}
LEVEL = dict(whoosh=.5, swish=.42, fall=.3, rise=.3, thud=.95, pop=.5, tick=.3, clock=.4, coin=.38, spin=.22, bell=.42, clank=.7, snap=.6, rattle=.4, buzz=.4, flip=.42, riser=.42, burst=.75, sparkle=.35)
d = json.load(open(sys.argv[1])); n = int(d['duration'] * SR)
dry, wet = np.zeros((n + 3 * SR, 2)), np.zeros((n + 3 * SR, 2))
for e in d['events']:
    x, rv = SND[e['name']](e.get('pitch', 1)); x = x / np.abs(x).max() * LEVEL[e['name']] * e['vol']
    m = min(len(x), int(.01 * SR)); x[-m:] *= np.linspace(1, 0, m)
    a = (e.get('pan', 0) * .8 + 1) * np.pi / 4; s = x[:, None] * np.array([np.cos(a), np.sin(a)]) * 1.41; i = int(max(0, e['t']) * SR)
    dry[i:i + len(s)] += s; wet[i:i + len(s)] += s * rv
t = T(1.1); ir = np.stack([bp(N(t), 250, 7000) * np.exp(-6 * t) for _ in 'lr'], 1); ir /= np.sqrt((ir ** 2).sum(0))
mix = dry + 1.2 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1)
mix = np.tanh(mix[:n] * 1.25); mix[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
wavfile.write(sys.argv[2], SR, (mix / np.abs(mix).max() * .89 * 32767).astype(np.int16))

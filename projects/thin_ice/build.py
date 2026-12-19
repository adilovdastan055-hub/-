"""МЧС РК: «Тонкий лёд» — Уральск, река Урал. 25 с, история с человечком, без голоса и музыки.

usage: python3 projects/thin_ice/build.py → звуки, фон, projects/thin_ice/edit.json
затем: python3 -m vedit render projects/thin_ice/edit.json [--preview]

Раскадровка (TL — тайминги, общие для шаблона tools/motion/thin_ice_story.html и звуков):
  0–3.2   хук: трещина по экрану, «ТОНКИЙ ЛЁД», «Уральск · река Урал»; рыбак на берегу
  3.4–7.4 инфографика «Толщина льда»: 5 см — опасно, 10 см — по одному, 15 см — группой; выноска «≈ 3–5 см»
  5.6–8.0 рыбак идёт по льду («Да выдержит!»), следы на снегу
  7.9–10  трещина, пролом, всплеск, «ЛЁД ПРОВАЛИЛСЯ!»
  10–18   шаги 1–4: не паникуй → раскинь руки → выкатывайся → ползи назад по своим следам
  18–20.6 на берегу: «Звони 112», согреться и к врачу
  20.6–25 «ТАК НЕЛЬЗЯ!»: первый лёд, в одиночку, промоины и камыш; эмблема МЧС РК, 112, «Ни один улов не стоит жизни»
Звук — только эффекты (синтез ниже). Фон — мазки кистью (paint_bg). Шрифт — Montserrat 800/900, оранжевые плашки.
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vedit.motion import render_motion  # noqa: E402

GEN = ROOT / "input/generated/thin_ice"
EMBLEM = ROOT / "projects/thin_ice/assets/mchs_emblem.png"   # эмблема МЧС РК (ҚР ТЖМ), фон вырезан
SR = 48000
TOTAL = 25.0
ORANGE = "#FF7A1A"
TL = dict(title=.35, kick=.7, sub1=1.3, titleOut=3.2, card=3.4, rows=[3.9, 4.5, 5.1], callout=5.4, cardOut=7.4,
          walk0=5.6, walk1=8.0, sub2=6.3, crackHair=7.9, crackBig=8.35, brk=8.65, alarm=8.75,
          s1=10.0, s2=12.0, s3=14.0, s4=16.0, shore=18.0, standUp=18.15, call=18.7, warn=20.6,
          wrows=[21.3, 21.9, 22.5], fin=23.1, end=TOTAL)
HX, SURF = 0.64, 0.6     # полынья и уровень льда (доли кадра) — как в шаблоне


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def save(name, st):
    st = st / (np.abs(st).max() + 1e-9) * 0.95
    wavfile.write(GEN / name, SR, (st * 32767).astype(np.int16))
    return GEN / name


def ice_crack(dur, n_snaps, seed, boom=True):
    """Треск льда: ускоряющиеся щелчки с резонансами + низкий удар + «поющий» нисходящий свист льда."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    # моменты щелчков: густо в начале, реже к концу
    times = np.sort(rng.power(0.55, n_snaps) * dur * 0.75)
    for k, t0 in enumerate(times):
        i0 = int(t0 * SR)
        m = min(int(0.06 * SR), n - i0)
        tt = np.arange(m) / SR
        amp = rng.uniform(0.3, 1.0) * (1.0 if k < 3 else 0.7)
        burst = rng.standard_normal(m) * np.exp(-tt * rng.uniform(250, 600))
        ring = sum(np.sin(2 * np.pi * rng.uniform(1800, 7000) * tt + rng.uniform(0, 6)) * np.exp(-tt * rng.uniform(60, 160))
                   for _ in range(2)) * 0.35
        snap = (burst + ring) * amp
        pan = rng.uniform(0.25, 0.75)
        L[i0:i0 + m] += snap * (1 - pan)
        R[i0:i0 + m] += snap * pan
    L, R = bp(L, 900, 12000, 2), bp(R, 900, 12000, 2)
    if boom:  # глухой удар толщи льда
        body = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 9)) * t) * np.exp(-t * 6) * 0.9
        body += bp(rng.standard_normal(n), 60, 400) * np.exp(-t * 14) * 0.6
        L += body; R += body
    # «пение» льда: дисперсионный свист 2.5 кГц → 250 Гц
    sweep_d = min(0.55, dur * 0.6)
    ts = t[t < sweep_d]
    f = 250 + 2250 * np.exp(-ts * 7)
    sw = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts * 5) * 0.22
    L[:len(sw)] += sw; R[:len(sw)] += sw * 0.9
    fade = np.minimum(1, (n - np.arange(n)) / (0.05 * SR))
    return np.stack([L * fade, R * fade], 1)



def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def crunch(seed):
    """Шаг по снегу: зернистый хруст 0.16 с."""
    rng = np.random.default_rng(seed)
    n = int(0.16 * SR)
    x = np.zeros(n)
    for t0 in np.sort(rng.uniform(0, 0.09, 22)):
        i = int(t0 * SR); m = min(int(0.008 * SR), n - i)
        x[i:i + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 900) * rng.uniform(.3, 1)
    x = bp(x, 900, 7000, 2) + bp(rng.standard_normal(n), 200, 900, 2) * env(n, .005, .03) * .5
    return np.stack([x, x * .9], 1)


def splash():
    """Всплеск: удар по воде, шум брызг и редкие капли."""
    rng = np.random.default_rng(4)
    n = int(1.4 * SR); t = np.arange(n) / SR
    body = bp(rng.standard_normal(n), 120, 2500, 2) * env(n, .01, .22)
    thud = np.sin(2 * np.pi * (70 + 80 * np.exp(-t * 12)) * t) * np.exp(-t * 7) * .8
    spray = bp(rng.standard_normal(n), 2500, 9000, 2) * env(n, .03, .35) * .5
    drops = np.zeros(n)
    for t0 in rng.uniform(.25, 1.2, 16):
        i = int(t0 * SR); m = min(int(.05 * SR), n - i); tt = np.arange(m) / SR
        drops[i:i + m] += np.sin(2 * np.pi * (rng.uniform(900, 2200) + 4000 * tt) * tt) * np.exp(-tt * 70) * rng.uniform(.1, .35)
    x = body + thud + spray + drops
    return np.stack([x, np.roll(x, 90)], 1)


def bubbles(dur=2.0):
    rng = np.random.default_rng(6)
    n = int(dur * SR); x = np.zeros(n)
    for t0 in np.sort(rng.uniform(0, dur - .1, 14)):
        i = int(t0 * SR); m = int(.07 * SR); tt = np.arange(m) / SR
        f0 = rng.uniform(300, 650)
        x[i:i + m] += np.sin(2 * np.pi * (f0 * tt + f0 * 6 * tt * tt)) * np.exp(-tt * 45) * rng.uniform(.3, 1)
    return np.stack([x, x], 1)


def buzzer():
    """Тревожный зуммер: два коротких сигнала."""
    n = int(.62 * SR); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * 220 * t)) * .5 + np.sign(np.sin(2 * np.pi * 330 * t)) * .3
    gate = ((t % .31) < .22).astype(float)
    x = bp(sq, 150, 4000, 2) * gate * np.minimum(1, (n - np.arange(n)) / (.02 * SR))
    return np.stack([x, x], 1)


def dtmf(digits="112"):
    keys = {"1": (697, 1209), "2": (697, 1336)}
    seg = []
    for d in digits:
        m = int(.13 * SR); tt = np.arange(m) / SR
        a, b = keys[d]
        seg += [(np.sin(2 * np.pi * a * tt) + np.sin(2 * np.pi * b * tt)) * np.minimum(1, np.minimum(tt, .13 - tt) / .005), np.zeros(int(.07 * SR))]
    x = np.concatenate(seg)
    return np.stack([x, x], 1)


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    rel = lambda p: str(p.relative_to(ROOT))
    snd = {k: rel(save(f"{k}.wav", v)) for k, v in {
        "crack_big": ice_crack(1.6, 34, 1), "crack_small": ice_crack(0.8, 12, 2, boom=False), "splash": splash(),
        "bubbles": bubbles(), "buzzer": buzzer(), "dtmf": dtmf(), **{f"step{i}": crunch(10 + i) for i in range(4)}}.items()}
    emblem = "data:image/png;base64," + base64.b64encode(EMBLEM.read_bytes()).decode()

    # фон красками на весь ролик
    bg = GEN / "story_bg.mp4"
    mov = render_motion({"template": "paint_bg", "duration": TOTAL,
                         "params": {"base": "#030c18", "colors": ["#0b3a5c", "#1f6f99", "#6fd0f5", "#0e5a86", "#c9eeff", "#14496e"],
                                    "dark": 0.5, "seed": 21, "strokes": 10, "drift": 0.7}},
                        1080, 1920, 30, ROOT / "work/thin_ice_bg/story")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mov), "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", str(bg)], check=True)

    T = TL
    S = lambda src, at, v: {"src": snd.get(src, src), "at": round(at, 3), "volume": v}
    sfx = [S("crack_big", 0.08, 1.0), S("impact", 0.1, 0.6), S("swoosh", T["title"] - .1, .5), S("pop", 0.3, .3),
           S("click", T["kick"], .4), S("swoosh", T["sub1"] - .1, .3),
           S("whoosh", T["card"] - .25, .35), *[S("pop", r + .3, .45) for r in T["rows"]], S("click", T["rows"][0] + .35, .5),
           S("pop", T["callout"], .45), S("swoosh", T["sub2"] - .1, .3)]
    # шаги: 1.7 цикла/с → шаг каждые 0.294 с
    t, i = T["walk0"] + .1, 0
    while t < T["walk1"]:
        sfx.append(S(f"step{i % 4}", t, .55)); t += 1 / 3.4; i += 1
    sfx += [S("crack_small", T["crackHair"], .7), S("crack_big", T["crackBig"], .9), S("splash", T["brk"], 1.0),
            S("impact", T["brk"], .6), S("buzzer", T["alarm"], .35), S("bubbles", T["brk"] + .6, .35), S("bubbles", T["s1"] + 1.2, .25)]
    for k in ("s1", "s2", "s3", "s4"):
        sfx += [S("whoosh", T[k] - .25, .3), S("pop", T[k] + .2, .45), S("swoosh", T[k] + .15, .25)]
    sfx += [S("swoosh", T["s3"] + .75, .35), S("swoosh", T["s3"] + 1.3, .3),
            *[S(f"step{j % 4}", T["s4"] + .3 + j * .29, .25) for j in range(6)],
            S("dtmf", T["call"] + .1, .35), S("pop", T["call"], .4), S("swoosh", T["call"] + .25, .3),
            S("impact", T["warn"], .7), S("buzzer", T["warn"] + .05, .4),
            *[S("pop", r + .1, .5) for r in T["wrows"]], S("pop", T["fin"], .4), S("ding", T["fin"] + .45, .45),
            S("swoosh", T["fin"] + .2, .3)]
    motion = [
        {"template": "ice_crack", "start": 0, "duration": 3.4,
         "params": {"delay": .1, "cx": .5, "cy": .45, "seed": 3, "rays": 8, "reach": .6, "flash": True, "shake": True}},
        {"template": "thin_ice_story", "start": 0, "duration": TOTAL, "params": {"tl": TL, "emblem": emblem}},
        {"template": "ice_crack", "start": T["crackHair"], "duration": T["s1"] - T["crackHair"],
         "params": {"delay": T["crackBig"] - T["crackHair"], "cx": HX, "cy": SURF, "seed": 11, "rays": 6, "reach": .22,
                    "flash": False, "shake": False, "frost": False}},
        {"template": "progress", "start": 0, "duration": TOTAL, "params": {"accent": ORANGE, "thickness": 0.005}},
    ]
    plan = {
        "output": {"path": "output/thin_ice.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None},
        "clips": [{"src": rel(bg), "in": 0, "out": TOTAL}],
        "motion": motion,
        "sfx": {"volume": 0.6, "extra": sorted(sfx, key=lambda e: e["at"])},
        "vignette": 0.3, "grain": 3, "loudness": -14,
    }
    out = ROOT / "projects/thin_ice/edit.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"{out} — {TOTAL:.1f}s, {len(sfx)} звуков")


if __name__ == "__main__":
    main()

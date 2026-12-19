"""МЧС: «Тонкий лёд» — Уральск, река Урал. Анимированный ролик ~20 с без голоса и музыки.

usage: python3 projects/thin_ice/build.py → звуки, фоны, projects/thin_ice/edit.json
затем: python3 -m vedit render projects/thin_ice/edit.json [--preview]
Звук — только эффекты: треск льда (синтез ниже), вспышки текста (swoosh/pop), удар, тихий ветер.
Шрифт — фирменный стиль прошлых роликов: шаблон kinetic, Montserrat 900, акцентные плашки.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "input/generated/thin_ice"
SR = 48000
TD = 0.25                  # переход
ORANGE, ICE = "#FF7A1A", "#7FD8FF"   # оранжевый МЧС — акцент, ледяной голубой — пятна

# (начало сцены, параметры kinetic, трещины [(момент от начала сцены, cx, cy, seed, большая?)])
SCENES = [
    (0.0, {"kicker": "Уральск · река Урал", "delay": 0.55, "lines": ["*Тонкий*", "лёд"],
           "word_times": [0.75, 1.0], "size": 0.17,
           "caption": "Первый лёд — *самый опасный*", "caption_time": 1.6},
     [(0.12, 0.5, 0.46, 3, True)]),
    (3.0, {"icon": "📏", "kicker": "Безопасный лёд", "lines": ["не тоньше", "*10\u00a0см*"],
           "word_times": [0.45, 0.6, 0.85], "size": 0.13,
           "caption": "Тоньше — *не выходи* на лёд", "caption_time": 1.4}, []),
    (6.2, {"icon": "⚠️", "kicker": "Опасно, если лёд", "chips": ["Тёмный", "Рыхлый", "Трещит"],
           "chip_times": [0.5, 1.05, 1.6]},
     [(1.6, 0.68, 0.7, 11, False)]),
    (9.6, {"icon": "🆘", "kicker": "Провалился?", "flow": ["Не паникуй", "Раскинь руки", "Ползи назад"],
           "chip_times": [0.45, 1.15, 1.85]}, []),
    (13.2, {"icon": "📞", "kicker": "Видишь беду?", "lines": ["Звони", "*112*"],
            "word_times": [0.45, 0.75], "size": 0.17,
            "caption": "Подай *шест или верёвку* — не подходи вплотную", "caption_time": 1.4}, []),
    (16.6, {"icon": "🎣", "kicker": "МЧС напоминает", "lines": ["Ни один улов", "не стоит *жизни*"],
            "word_times": [0.45, 0.6, 0.75, 1.05, 1.2, 1.35], "size": 0.092,
            "caption": "Уральск · *река Урал*", "caption_time": 1.9}, []),
]
TOTAL = 20.0
# тёмная вода подо льдом → ледяной голубой; финал теплее (оранжевый блик)
PALETTE = [("0x01060d", "0x06263f", "0x1a5f84", "radial"), ("0x020b16", "0x0a3456", "0x2a7fa8", "linear"),
           ("0x02070f", "0x0b2a45", "0x1f5a80", "radial"), ("0x030c18", "0x0a3a5c", "0x1f6f99", "linear"),
           ("0x02080f", "0x0c3150", "0x245f86", "radial"), ("0x01070e", "0x0a3352", "0x3a86ad", "radial")]
TRANS = ["flash", "smoothup", "smoothup", "smoothup", "fade"]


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


def wind(dur, seed=5):
    """Тихий холодный ветер над рекой: розовый шум, полоса гуляет медленно."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        w = np.cumsum(rng.standard_normal(n)); w -= np.convolve(w, np.ones(4800) / 4800, "same")
        w = bp(w, 180, 1400, 2)
        mod = 0.55 + 0.45 * np.sin(2 * np.pi * (0.11 + ch * 0.03) * t + ch) * np.sin(2 * np.pi * 0.047 * t + 1)
        out.append(w * mod)
    st = np.stack(out, 1)
    edge = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5))[:, None]
    return st * edge


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    crack_big = save("crack_big.wav", ice_crack(1.6, 34, 1))
    crack_small = save("crack_small.wav", ice_crack(0.8, 12, 2, boom=False))
    wind_p = save("wind.wav", wind(TOTAL))
    rel = lambda p: str(p.relative_to(ROOT))

    starts = [s for s, _, _ in SCENES]
    ends = starts[1:] + [TOTAL]
    clips, motion, sfx = [], [], [{"src": rel(wind_p), "at": 0.0, "volume": 0.22}]
    for i, ((c0, sc, cracks), c1) in enumerate(zip(SCENES, ends)):
        last = i == len(SCENES) - 1
        tdur = 0 if last else (0.14 if TRANS[i] == "flash" else TD)
        dur = c1 - c0 + tdur   # клип длиннее сцены на переход → склейка ровно в c1
        bg = GEN / f"bg_{i:02d}.mp4"
        a, b, c, typ = PALETTE[i]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        f"gradients=s=1080x1920:r=30:c0={a}:c1={b}:c2={c}:n=3:speed=0.012:type={typ}:seed={i * 7 + 3}",
                        "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(bg)], check=True)
        clip = {"src": rel(bg), "in": 0, "out": round(dur, 3), "zoom": {"from": 1.0, "to": 1.06}}
        if not last:
            t = TRANS[i]
            clip["transition"] = {"type": t, "duration": tdur}
        clips.append(clip)
        # трещины — под текстом
        for (ct, cx, cy, seed, big) in cracks:
            motion.append({"template": "ice_crack", "start": round(c0, 3), "duration": round(c1 - c0, 3),
                           "params": {"delay": ct, "cx": cx, "cy": cy, "seed": seed, "rays": 8 if big else 5,
                                      "reach": 0.6 if big else 0.3, "flash": big, "shake": True}})
            sfx.append({"src": rel(crack_big if big else crack_small), "at": round(c0 + ct - 0.02, 3),
                        "volume": 1.0 if big else 0.7})
            if big:
                sfx.append({"src": "impact", "at": round(c0 + ct, 3), "volume": 0.7})
        p = {"accent": ORANGE, "deco_colors": [ICE, "#1B6FB0", "#0E4C7A"], **sc}
        motion.append({"template": "kinetic", "start": round(c0, 3), "duration": round(c1 - c0, 3), "params": p})
        # звуки появления текста
        first = (sc.get("word_times") or sc.get("chip_times") or [0.4])[0]
        if sc.get("icon"):
            sfx.append({"src": "pop", "at": round(c0 + 0.05, 3), "volume": 0.35})
        if "lines" in sc:
            sfx.append({"src": "swoosh", "at": round(c0 + first - 0.12, 3), "volume": 0.45})
            accent_i = [w for line in sc["lines"] for w in line.split(" ")].index(
                next(w for line in sc["lines"] for w in line.split(" ") if w.startswith("*")))
            sfx.append({"src": "click", "at": round(c0 + sc["word_times"][accent_i] + 0.1, 3), "volume": 0.5})
        for ct in sc.get("chip_times", []):
            sfx.append({"src": "pop", "at": round(c0 + ct, 3), "volume": 0.45})
        if "caption_time" in sc:
            sfx.append({"src": "swoosh", "at": round(c0 + sc["caption_time"] - 0.1, 3), "volume": 0.25})
    sfx.append({"src": "ding", "at": round(SCENES[-1][0] + SCENES[-1][1]["caption_time"], 3), "volume": 0.4})
    motion.append({"template": "progress", "start": 0, "duration": TOTAL,
                   "params": {"accent": ORANGE, "thickness": 0.005}})
    plan = {
        "output": {"path": "output/thin_ice.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None},
        "clips": clips,
        "motion": motion,
        "sfx": {"transitions": "whoosh", "volume": 0.5, "extra": sorted(sfx, key=lambda e: e["at"])},
        "vignette": 0.3, "grain": 3, "loudness": -14,
    }
    out = ROOT / "projects/thin_ice/edit.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"{out} — {TOTAL:.1f}s, {len(clips)} сцен")


if __name__ == "__main__":
    main()

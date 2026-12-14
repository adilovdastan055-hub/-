"""Монтажные планы для серии мультроликов «Орал Таза Сервис» / «Таза Орал» (сценарии 2–5).

Клипы — Wan 3.0 (720p, 5 с, со звуком), лежат в input/oral_<имя>/cN.mp4.
Запуск: python3 projects/oral_series/build.py  → пишет projects/oral_<имя>/edit.json
Время титров считается по той же логике склейки, что и в vedit/render.py.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GREEN = "#1F9D48"
FADE = {"type": "fade", "duration": 0.35}


def timeline(clips):
    """Начала клипов и общая длина (cut = встык, иначе — наложение на длительность перехода)."""
    starts, cur = [0.0], 0.0
    durs = []
    for c in clips:
        d = (c.get("out", 5) - c.get("in", 0)) / c.get("speed", 1.0) + c.get("freeze_end", 0)
        durs.append(d)
    cur = durs[0]
    for i in range(1, len(clips)):
        tr = clips[i - 1].get("transition", FADE)
        if tr == "cut":
            starts.append(cur)
            cur += durs[i]
        else:
            td = min(tr["duration"], durs[i - 1] * 0.5, durs[i] * 0.5)
            starts.append(cur - td)
            cur += durs[i] - td
    return starts, cur


def logo(text, start, end, y, size=0.13):
    return {"text": text, "start": start, "end": end, "anim": "pop", "pos": [0.5, y], "size": size,
            "font": "Unbounded Black", "color": GREEN, "box": "#FFFFFF"}


def tagline(text, start, end, y, size=0.058):
    return {"text": text, "start": start, "end": end, "anim": "fade", "pos": [0.5, y], "size": size,
            "font": "Montserrat Bold", "color": "#FFFFFF", "box": GREEN}


def plan(name, clips, overlays_fn, music_vol=0.2, extra_sfx=()):
    d = f"input/oral_{name}"
    for c in clips:
        c["src"] = f"{d}/{c['src']}"
    starts, total = timeline(clips)
    ov, sfx = overlays_fn(starts, total)
    spec = {
        "output": {"path": f"output/oral_{name}.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None, "transition": FADE},
        "clips": clips,
        "overlays": ov,
        "motion": [],
        "music": {"src": f"{d}/music.wav", "volume": music_vol, "duck": False, "fade_in": 0.5, "fade_out": 1.5},
        "sfx": {"transitions": None, "volume": 0.4, "extra": sfx + list(extra_sfx)},
        "loudness": -14,
    }
    out = ROOT / f"projects/oral_{name}/edit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec, ensure_ascii=False, indent=2))
    print(f"{out.relative_to(ROOT)}: {total:.2f} с")


# 2. «Пока город спит» — Орал Таза Сервис, со слоганом
plan("night_city", [
    {"src": "c1.mp4", "in": 0, "out": 4.6, "transition": FADE},
    {"src": "c2.mp4", "in": 0, "out": 4.4, "transition": "cut"},
    {"src": "c3.mp4", "in": 0, "out": 4.4, "transition": "cut"},
    {"src": "c4.mp4", "in": 0, "out": 4.6, "transition": {"type": "fade", "duration": 0.5}},
    {"src": "c5.mp4", "in": 0, "out": 4.6, "transition": FADE},
    {"src": "c6.mp4", "in": 0, "out": 5.0, "freeze_end": 1.0, "transition": "cut"},
], lambda s, T: ([
    {"text": "05:30", "start": 0.6, "end": s[1] + 0.3, "anim": "fade", "pos": [0.5, 0.16], "size": 0.12,
     "font": "Unbounded Black", "color": "#FFFFFF"},
    logo("Орал Таза Сервис", s[5] + 2.6, T, 0.15, 0.10),
    tagline("Чистота — стиль жизни", s[5] + 3.1, T, 0.23, 0.065),
], [{"src": "ding", "at": s[5] + 2.6, "volume": 0.5}]))

# 3. «Бабушкин балкон» — Таза Орал, без слогана
plan("grandma_balcony", [
    {"src": "c1.mp4", "in": 0, "out": 4.8, "transition": "cut"},
    {"src": "c2.mp4", "in": 0, "out": 4.6, "transition": FADE},
    {"src": "c3.mp4", "in": 0, "out": 4.6, "transition": "cut"},
    {"src": "c4.mp4", "in": 0, "out": 4.6, "transition": "cut"},
    {"src": "c5.mp4", "in": 0, "out": 4.8, "transition": {"type": "fade", "duration": 0.5}},
    {"src": "c6.mp4", "in": 0, "out": 5.0, "freeze_end": 1.0, "transition": "cut"},
], lambda s, T: ([
    logo("Таза Орал", s[5] + 3.0, T, 0.16),
], [{"src": "ding", "at": s[5] + 3.0, "volume": 0.5}]), music_vol=0.18)

# 4. «Один пакет» — Орал Таза Сервис, без слогана; «перемотка» = развёрнутый клип 2
REW_FX = "eq=saturation=0.5:contrast=1.15,noise=alls=28:allf=t,rgbashift=rh=4:bh=-4"
plan("one_bag", [
    {"src": "c1.mp4", "in": 0, "out": 4.0, "transition": "cut"},
    {"src": "c2.mp4", "in": 0, "out": 4.6, "transition": "cut"},
    {"src": "c2.mp4", "in": 0.6, "out": 4.6, "reverse": True, "speed": 2.5, "filters": REW_FX,
     "transition": {"type": "flash", "duration": 0.2}},
    {"src": "c3.mp4", "in": 0, "out": 4.4, "transition": "cut"},
    {"src": "c4.mp4", "in": 0, "out": 4.4, "transition": FADE},
    {"src": "c5.mp4", "in": 0, "out": 5.0, "freeze_end": 1.0, "transition": "cut"},
], lambda s, T: ([
    {"text": "◄◄ REW", "start": s[2], "end": s[3], "anim": "fade", "pos": [0.25, 0.1], "size": 0.07,
     "font": "Montserrat Bold", "color": "#FFFFFF"},
    {"text": "ДУБЛЬ 2", "start": s[3] + 0.1, "end": s[3] + 1.4, "anim": "pop", "pos": [0.5, 0.12], "size": 0.08,
     "font": "Unbounded Black", "color": "#FFFFFF", "box": GREEN},
    logo("Орал Таза Сервис", s[5] + 2.8, T, 0.15, 0.10),
], [{"src": "riser", "at": s[2], "volume": 0.4}, {"src": "ding", "at": s[5] + 2.8, "volume": 0.5}]))

# 5. «Зелёная карта Орала» — Таза Орал, без слогана
plan("green_map", [
    {"src": "c1.mp4", "in": 0, "out": 4.4, "transition": FADE},
    {"src": "c2.mp4", "in": 0, "out": 4.6, "transition": {"type": "zoomin", "duration": 0.4}},
    {"src": "c3.mp4", "in": 0, "out": 4.2, "transition": "cut"},
    {"src": "c4.mp4", "in": 0, "out": 4.2, "transition": {"type": "zoomin", "duration": 0.4}},
    {"src": "c5.mp4", "in": 0, "out": 4.6, "transition": FADE},
    {"src": "c6.mp4", "in": 0, "out": 5.0, "freeze_end": 1.2, "transition": "cut"},
], lambda s, T: ([
    logo("Таза Орал", s[5] + 3.0, T, 0.40),
], [{"src": "ding", "at": s[5] + 3.0, "volume": 0.5}]), music_vol=0.24)

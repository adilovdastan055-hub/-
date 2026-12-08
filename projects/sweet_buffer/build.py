"""«Сладкое помогает похудеть» — метод дофаминового буфера. Белый фон, жёлтая линия через кадры, iPhone, инфографика.

usage: python3 projects/sweet_buffer/build.py  → фон, музыка, projects/sweet_buffer/edit.json
Визуальная версия без голоса: сцены стоят по расчётному темпу чтения (~2,7 слова/с).
Когда будет озвучка — заменить STARTS на начала фраз из Whisper (+OFF) и добавить "voiceover".
Сцены — tools/motion/sweet_buffer.html.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "input/generated/sweet_buffer"
OFF = 0.4
DEF = [3.6, 6.3, 2.4, 3.6, 8.2, 2.7, 7.4, 1.6, 4.6, 4.4, 6.4]   # сцены (последняя — с хвостом под CTA)
STARTS = [0.0]
for d in DEF[:-1]:
    STARTS.append(round((STARTS[-1] or OFF) + d, 2))
TOTAL = round(STARTS[-1] + DEF[-1], 2)

# (сцена, офсет внутри сцены, звук, громкость) — офсеты как в шаблоне (от прихода камеры)
FX = [(0, .05, "pop", .3), (0, .6, "impact", .35), (0, 1.9, "pop", .35),
      (1, 1.0, "pop", .3), (1, 2.0, "riser", .25), (1, 2.6, "impact", .45), (1, 2.85, "pop", .3),
      (2, .5, "riser", .3), (2, 1.7, "impact", .4),
      (3, .6, "click", .35), (3, 1.5, "pop", .3), (3, 2.2, "pop", .3),
      (4, .5, "ding", .35), (4, 2.9, "swoosh", .25), (4, 4.6, "pop", .3),
      (5, .9, "ding", .35),
      (6, .6, "riser", .2), (6, 4.6, "swoosh", .25), (6, 5.4, "impact", .45),
      (7, .3, "impact", .5),
      (8, 1.6, "pop", .3), (8, 2.6, "ding", .35),
      (9, 1.1, "click", .3), (9, 1.6, "click", .3), (9, 2.1, "click", .3), (9, 2.6, "click", .3), (9, 3.0, "pop", .3),
      *[(10, 1.2 + k * .16, "click", .3) for k in range(4)], (10, 1.95, "pop", .4), (10, 3.0, "ding", .45)]


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    bg = GEN / "bg_white.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s=1080x1920:r=30:d={TOTAL}",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(bg)], check=True)
    music = GEN / "music.wav"
    subprocess.run(["python3", "-m", "vedit", "music", "--bpm", "120", "--sections", "intro:2,main:10,break:2,main:10,outro:2",
                    "--style", "chill", "--seed", "7", "--out", str(music)], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    TR = 0.8
    durs = [(STARTS[i + 1] if i < len(DEF) - 1 else TOTAL) - STARTS[i] for i in range(len(DEF))]
    at = lambda i, o: STARTS[i] - (TR * .2 if i else 0) + o * min(1.25, max(.75, durs[i] / DEF[i]))
    extra = [{"src": "whoosh" if i % 2 else "swoosh", "at": round(STARTS[i] - .35, 2), "volume": .3} for i in range(1, len(DEF))]
    extra += [{"src": n, "at": round(at(i, o), 2), "volume": v} for i, o, n, v in FX]
    plan = {
        "output": {"path": "output/sweet_buffer_visual.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None, "transition": {"type": "cut"}},
        "clips": [{"src": str(bg.relative_to(ROOT)), "in": 0, "out": TOTAL, "no_captions": True}],
        "motion": [{"template": "tools/motion/sweet_buffer.html", "start": 0, "duration": TOTAL,
                    "params": {"starts": STARTS, "end": TOTAL}}],
        "music": {"src": str(music.relative_to(ROOT)), "volume": 0.45, "duck": False, "fade_in": 0.3, "fade_out": 2.5},
        "sfx": {"volume": 0.5, "extra": sorted(extra, key=lambda e: e["at"])},
        "loudness": -14,
    }
    out = ROOT / "projects/sweet_buffer/edit.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"{out} — {TOTAL}s, starts={STARTS}")


if __name__ == "__main__":
    main()

"""Торт «Орео» от Taral Dämi — ролик без озвучки, 42 с, 9:16.

usage: python3 projects/oreo_cake/build.py  → музыка, фон, projects/oreo_cake/edit.json
Всё изображение — векторная моушн-графика tools/motion/oreo_cake.html (торт, печенье, ингредиенты
нарисованы в SVG): деконструкция торта → крем → бисквит → сборка → декор → снова разбор/сборка → CTA.
Музыка 120 BPM (такт = 2 с): intro 0–4, main 4–32, break 32–36 (райзер), drop в 36.0 = сборка торта.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "input/generated/oreo_cake"
TOTAL = 42.0

SFX = [  # (звук, время, громкость) — по событиям анимации
    ("pop", 0.1, .5), ("swoosh", 0.95, .45), ("whoosh", 3.3, .5),
    ("pop", 4.15, .45), ("swoosh", 4.8, .35), ("pop", 5.5, .35), ("pop", 6.3, .35), ("pop", 7.3, .35),
    ("swoosh", 8.5, .35), ("ding", 9.9, .35), ("whoosh", 11.65, .45),
    ("pop", 12.4, .35), ("pop", 12.8, .35), ("pop", 13.2, .35), ("pop", 13.6, .35), ("swoosh", 14.7, .4),
    ("ding", 17.2, .35), ("whoosh", 19.45, .45),
    ("impact", 20.72, .45), ("impact", 21.42, .35), ("impact", 22.62, .45), ("impact", 23.32, .35), ("impact", 24.52, .55),
    ("click", 25.0, .4), ("click", 25.3, .4), ("click", 25.6, .4),
    ("pop", 28.4, .4), ("pop", 29.7, .4), ("swoosh", 30.9, .3), ("swoosh", 32.0, .35),
    ("whoosh", 34.9, .5), ("impact", 36.0, .8), ("ding", 36.05, .4),
    ("pop", 39.0, .35), ("click", 40.6, .55), ("ding", 40.75, .45),
]


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    bg = GEN / "bg.mp4"
    if not bg.exists():  # подложка: шаблон непрозрачный, рисует свой фон
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0605:s=1080x1920:r=30:d={TOTAL}",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(bg)], check=True)
    subprocess.run(["python3", "-m", "vedit", "music", "--bpm", "120", "--sections", "intro:2,main:14,break:2,main:2,outro:1",
                    "--style", "pop", "--seed", "21", "--out", str(GEN / "music.wav")], check=True, cwd=ROOT,
                   stdout=subprocess.DEVNULL)
    plan = {
        "output": {"path": "output/oreo_cake.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None, "transition": {"type": "cut"}},
        "clips": [{"src": str(bg.relative_to(ROOT)), "in": 0, "out": TOTAL, "mute": True, "no_captions": True}],
        "motion": [{"template": "tools/motion/oreo_cake.html", "start": 0, "duration": TOTAL, "params": {}}],
        "music": {"src": str((GEN / "music.wav").relative_to(ROOT)), "volume": 0.6, "duck": False,
                  "fade_in": 0.2, "fade_out": 2.0},
        "sfx": {"volume": 0.5, "extra": [{"src": s, "at": t, "volume": v} for s, t, v in SFX]},
        "grain": 3,
        "loudness": -14,
    }
    out = ROOT / "projects/oreo_cake/edit.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"{out} — {TOTAL}s")


if __name__ == "__main__":
    main()

"""Taral Dämi — промо дегустации: инфографика + разные макеты телефона (9:16, 24 с).

usage: python3 projects/taral_dami/build.py  → фон, музыка, projects/taral_dami/edit.json
Логотип — input/generated/taral_dami/logo.png (вырезан кругом из присланной картинки).
Вся графика — tools/motion/taral_dami.html. Сцены по 2 такта при 120 BPM: 0,4,8,12,16,20.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "input/generated/taral_dami"
TOTAL = 24.0
SCENES = [4, 8, 12, 16, 20]
FX = [("impact", .15, .45), ("pop", 1.0, .3), ("impact", 1.4, .5), ("pop", 2.0, .35),
      ("pop", 5.0, .3), ("pop", 5.3, .3), ("impact", 5.45, .4), ("pop", 5.6, .3), ("pop", 6.2, .4),
      ("impact", 8.45, .45), *[("click", 8.7 + i * 0.08, .15) for i in range(27)], ("ding", 10.9, .35),
      ("pop", 12.15, .3), *[("pop", 12.6 + i * .3, .25) for i in range(4)],
      *[("click", 13.7 + i * .095, .2) for i in range(10)], ("impact", 13.65, .35), ("click", 14.9, .5), ("ding", 15.08, .35),
      ("pop", 16.15, .3), ("ding", 16.65, .4), ("riser", 16.9, .3), ("impact", 17.45, .55), ("pop", 17.8, .35),
      ("pop", 20.15, .3), ("pop", 20.3, .3), ("pop", 20.45, .3), ("impact", 21.55, .55), ("ding", 22.05, .35)]


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    bg = GEN / "bg.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x1A120D:s=1080x1920:r=30:d={TOTAL}",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(bg)], check=True)
    music = GEN / "music.wav"
    if not music.exists():
        subprocess.run(["python3", "-m", "vedit", "music", "--bpm", "120", "--sections", "intro:2,main:4,break:2,main:4",
                        "--style", "pop", "--seed", "11", "--out", str(music)], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    plan = {
        "output": {"path": "output/taral_dami.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None, "transition": {"type": "cut"}},
        "clips": [{"src": str(bg.relative_to(ROOT)), "in": 0, "out": TOTAL, "no_captions": True}],
        "motion": [{"template": "tools/motion/taral_dami.html", "start": 0, "duration": TOTAL,
                    "params": {"logo": str((GEN / "logo.png").resolve())}}],
        "music": {"src": str(music.relative_to(ROOT)), "volume": 0.45, "duck": False, "fade_in": 0.1, "fade_out": 1.5},
        "sfx": {"volume": 0.5, "extra": [{"src": "whoosh" if i % 2 == 0 else "swoosh", "at": round(t - .15, 2), "volume": .35}
                                         for i, t in enumerate(SCENES)]
                + [{"src": s, "at": t, "volume": v} for s, t, v in FX]},
        "vignette": 0.2,
        "loudness": -14,
    }
    out = Path(__file__).with_name("edit.json")
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(out)


if __name__ == "__main__":
    main()

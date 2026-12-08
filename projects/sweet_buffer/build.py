"""«Сладкое помогает похудеть» — метод дофаминового буфера. Белый фон, жёлтая линия через кадры, iPhone, инфографика.

usage: python3 projects/sweet_buffer/build.py  → фон, projects/sweet_buffer/edit.json
Голос — Higgsfield text2speech_v2 (ElevenLabs), голос «Дастан», input/generated/sweet_buffer/voice.mp3 (57.1 с).
Начала сцен и WARP — по пословным таймкодам Whisper (work/voice/words.json). Фоновой музыки нет, только голос и звуки.
Сцены — tools/motion/sweet_buffer.html.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "input/generated/sweet_buffer"
OFF = 0.4           # голос стартует через 0.4 с
VOICE_END = 57.08
TAIL = 2.5          # хвост после последнего слова
# начала сцен по шкале голоса (первое слово фразы)
VSTARTS = [0.0, 4.80, 12.32, 14.80, 19.12, 28.32, 31.46, 40.62, 42.46, 47.62, 52.70]
STARTS = [0.0] + [round(t + OFF - .1, 2) for t in VSTARTS[1:]]
TOTAL = round(VOICE_END + OFF + TAIL, 2)
# привязка офсетов шаблона к словам: [офсет в шаблоне, офсет от начала сцены на таймлайне]
WARP = {
    0: [[0, .3], [.6, 1.35], [1.4, 2.0], [1.9, 3.2]],
    1: [[0, 0], [.45, .9], [.7, 2.2], [1.0, 2.6], [1.7, 3.4], [2.0, 4.3], [2.6, 4.6], [2.85, 5.0], [3.4, 5.6]],
    3: [[0, 0], [.4, 1.0], [.65, 1.3], [1.5, 2.7], [2.2, 3.3]],
    4: [[0, 0], [.4, .8], [.5, 2.0], [2.6, 3.1], [3.0, 3.3], [3.25, 3.45], [4.6, 6.2]],
    5: [[0, -.3], [.35, .4], [1.2, 1.7]],
    6: [[0, 0], [.35, .6], [.6, 2.5], [1.0, 3.4], [4.0, 5.0], [4.6, 5.7], [5.4, 6.3]],
    8: [[0, -.35], [1.6, 3.3], [2.6, 4.2]],
    9: [[0, 0], [.4, .7], [2.9, 3.6]],
    10: [[0, -.3], [.8, .3], [1.2, .45], [2.0, 1.1], [3.0, 2.9]],
}

# (сцена, офсет в шаблоне, звук, громкость)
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


def wmap(w, x):
    if x <= w[0][0]:
        return w[0][1] + (x - w[0][0])
    for (x0, y0), (x1, y1) in zip(w, w[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return w[-1][1] + (x - w[-1][0])


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    bg = GEN / "bg_white.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s=1080x1920:r=30:d={TOTAL}",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(bg)], check=True)
    TR = 0.8
    durs = [(STARTS[i + 1] if i < len(STARTS) - 1 else TOTAL) - STARTS[i] for i in range(len(STARTS))]
    DEF = [3.6, 6.3, 2.4, 3.6, 8.2, 2.7, 7.4, 1.6, 4.6, 4.4, 6.4]

    def at(i, o):
        if i in WARP:
            return STARTS[i] + wmap(WARP[i], o)
        return STARTS[i] - (TR * .2 if i else 0) + o * min(1.25, max(.75, durs[i] / DEF[i]))

    extra = [{"src": "whoosh" if i % 2 else "swoosh", "at": round(STARTS[i] - .35, 2), "volume": .3} for i in range(1, len(STARTS))]
    extra += [{"src": n, "at": round(at(i, o), 2), "volume": v} for i, o, n, v in FX]
    plan = {
        "output": {"path": "output/sweet_buffer.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": None, "transition": {"type": "cut"}},
        "clips": [{"src": str(bg.relative_to(ROOT)), "in": 0, "out": TOTAL, "no_captions": True}],
        "motion": [{"template": "tools/motion/sweet_buffer.html", "start": 0, "duration": TOTAL,
                    "params": {"starts": STARTS, "end": TOTAL, "warp": {str(k): v for k, v in WARP.items()}}}],
        "voiceover": {"src": str((GEN / "voice.mp3").relative_to(ROOT)), "start": OFF, "volume": 1.0},
        "sfx": {"volume": 0.45, "extra": sorted(extra, key=lambda e: e["at"])},
        "loudness": -14,
    }
    out = ROOT / "projects/sweet_buffer/edit.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"{out} — {TOTAL}s, starts={STARTS}")


if __name__ == "__main__":
    main()

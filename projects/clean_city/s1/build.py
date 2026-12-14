"""Ролик 1 «Куда девается мусор?»: собирает голосовую дорожку, субтитры и edit.json.

usage: python3 projects/clean_city/s1/build.py && python3 -m vedit render projects/clean_city/s1/edit.json
Ожидает: work/s1v/01..12.wav (реплики без тишины по краям, atempo 1.08 — см. prep_voice.sh), s1/clips/s1..s9.mp4, work/NN/words.json (vedit transcribe по репликам).
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S = Path(__file__).resolve().parent
REL = S.relative_to(ROOT)
GAP_IN, GAP_SHOT, LEAD, START = 0.18, 0.3, 0.12, 0.3
END_CARD = 2.6

LINES = [  # (реплика для субтитров, кадр)
    ("Почти попал! Ладно, дальше уже не моя забота.", 1),
    ("Не твоя? А чья тогда?", 2),
    ("Ну… мусор же как-то сам исчезает.", 3),
    ("Ничего не исчезает. Рано утром сюда приезжает мусоровоз *«Орал Таза Сервис»*. "
     "Он работает по графику: двор за двором, каждый день.", 4),
    ("А куда он всё это везёт?", 5),
    ("На *сортировку*. Там отделяют пластик, бумагу, стекло и металл, и это уходит на *переработку*.", 6),
    ("А остальное?", 7),
    ("На *полигон*. Чем больше мы всё смешиваем, тем больше туда попадает.", 7),
    ("А то, что я тут рассыпал?", 8),
    ("Такое — мусоровоз не заберёт. Это соберёт *человек*. Руками.", 8),
    ("Понял. Завязать и положить в бак.", 9),
    ("Вот так город и становится *чистым*.", 9),
]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]))


def main():
    # 1) раскладка реплик
    t, prev_shot, starts = START, None, []
    for i, (_, shot) in enumerate(LINES):
        if i:
            t += GAP_IN if shot == prev_shot else GAP_SHOT
        starts.append(t)
        t += dur(ROOT / f"work/s1v/{i + 1:02d}.wav")
        prev_shot = shot
    voice_end = t
    # 2) голосовая дорожка
    inp, fc = [], []
    for i, st in enumerate(starts):
        inp += ["-i", str(ROOT / f"work/s1v/{i + 1:02d}.wav")]
        ms = int(st * 1000)
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(starts))) +
              f"amix=inputs={len(starts)}:normalize=0:duration=longest[out]")
    voice = ROOT / "input/generated/clean_city_s1_voice.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[out]",
                    str(voice)], check=True)
    # 3) субтитры: слова сценария на таймкоды Whisper
    words = []
    for i, ((text, _), st) in enumerate(zip(LINES, starts)):
        ww = json.loads((ROOT / f"work/{i + 1:02d}/words.json").read_text())["words"]
        toks = text.replace("*", "").split()  # в субтитрах разметка акцента не поддерживается
        if len(ww) == len(toks):
            spans = [(w["s"], w["e"]) for w in ww]
        else:  # пропорционально длине слов в пределах речи
            a, b = ww[0]["s"], ww[-1]["e"]
            L = sum(len(x) for x in toks)
            spans, c = [], a
            for x in toks:
                d = (b - a) * len(x) / L
                spans.append((c, c + d))
                c += d
        words += [{"w": x, "s": round(st + s, 3), "e": round(st + e, 3)} for x, (s, e) in zip(toks, spans)]
    (S / "words_timeline.json").write_text(json.dumps({"words": words}, ensure_ascii=False, indent=1))
    # 4) нарезка: кадр начинается чуть раньше первой своей реплики
    shot_first = {}
    for (_, shot), st in zip(LINES, starts):
        shot_first.setdefault(shot, st)
    cuts = [0.0] + [shot_first[k] - LEAD for k in range(2, 10)]
    ends = cuts[1:] + [voice_end + 0.6]
    clips = []
    for k, (a, b) in enumerate(zip(cuts, ends), start=1):
        need = b - a
        src = S / f"clips/s{k}.mp4"
        have = dur(src) - 0.05
        c = {"src": str(REL / f"clips/s{k}.mp4"), "mute": True, "transition": "cut"}
        if need <= have:
            c.update({"in": 0.0, "out": round(need, 3)})
        else:  # чуть замедляем
            c.update({"in": 0.0, "out": round(have, 3), "speed": round(have / need, 4)})
        clips.append(c)
    clips[-1]["transition"] = {"type": "fade", "duration": 0.4}
    # концовка: логотип на белом (готовит make_logo_card в prep_voice.sh)
    clips.append({"src": "input/generated/clean_city_logo_card.mp4", "in": 0, "out": END_CARD + 0.4, "mute": True,
                  "zoom": "in", "grade": "none", "no_captions": True, "transition": "cut"})
    total = voice_end + 0.6 + END_CARD
    spec = {
        "output": {"path": "output/clean_city_01_kuda_devaetsya_musor.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": "warm"},
        "clips": clips,
        "voiceover": {"src": str(voice.relative_to(ROOT)), "start": 0, "volume": 1.0},
        "captions": {"source": str((S / "words_timeline.json").relative_to(ROOT)), "style": "tiktok",
                     "position": "lower"},
        "overlays": [
            {"text": "Куда девается *мусор?*", "start": 0.2, "end": 2.6, "anim": "drop", "pos": "top",
             "size": 0.075, "color": "#FFFFFF", "accent": "#FFB000"},
            {"text": "Мусор не исчезает.\n*Его увозят люди*", "start": round(voice_end + 0.9, 2),
             "end": round(total, 2), "anim": "pop", "pos": "lower", "size": 0.085, "color": "#0B3D91",
             "accent": "#F28C00", "outline": 0.0},
        ],
        "music": {"src": "input/generated/clean_city_music.wav", "volume": 0.18, "duck": True, "fade_out": 2.0},
        "sfx": {"extra": [{"src": "ding", "at": round(voice_end + 0.9, 2), "volume": 0.5}]},
        "vignette": 0.15,
        "loudness": -14,
    }
    (S / "edit.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2))
    print(f"voice_end={voice_end:.2f} total≈{total:.2f}")
    for k, c in enumerate(clips, 1):
        print(k, c.get("out", c.get("duration")), c.get("speed", ""))


if __name__ == "__main__":
    main()

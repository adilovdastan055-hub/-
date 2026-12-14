"""Ролик 1, версия 2: на каждую реплику — свой план с липсинком (Wan 2.7 по нашему голосу),
поверх объяснений мудреца — перебивки (мусоровоз, сортировка, полигон, рабочий).
Без субтитров, музыки и надписей — их автор добавит сам.

usage: bash projects/clean_city/s1/prep_voice.sh   # один раз
       python3 projects/clean_city/s1/build2.py && python3 -m vedit render projects/clean_city/s1/edit2.json
Ожидает: work/s1v/NN.wav, work/NN/words.json, s1/talk/tNN.mp4 (липсинк, звук с 0 совпадает с репликой),
s1/clips/sN.mp4 (перебивки Hailuo), input/generated/clean_city_logo_card.mp4.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S = Path(__file__).resolve().parent
REL = S.relative_to(ROOT)
GAP_IN, GAP_SHOT, LEAD = 0.18, 0.3, 0.08
INTRO = 1.4          # бросок мимо бака до первой реплики
TAIL = 0.7           # после последней реплики
END_CARD = 2.2
SPEAKER = "PMPMPMPMPMPM"  # P — простак, M — мудрец (для пауз между сменой говорящего)
# липсинк-клип начинается не с начала реплики (t01: «Почти попал!» звучит на общем плане броска)
TALK_OFFSET = {1: 1.2}

# перебивки: (реплика, слово-начало, слово-конец или None=до конца реплики, клип, с какой секунды клипа)
BROLL = [
    (4, "Рано", "Он", "clips/s4.mp4", 0.5),
    (4, "Двор", None, "clips/s5.mp4", 0.3),
    (6, "Там", None, "clips/s6.mp4", 0.5),
    (8, "Чем", "тем", "clips/s7.mp4", 0.5),
    (10, "Это", None, "clips/s8.mp4", 0.5),
    (11, "Завязать", None, "clips/s9.mp4", 0.8),
]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]))


def words(i):
    return json.loads((ROOT / f"work/{i:02d}/words.json").read_text())["words"]


def word_t(i, prefix):
    for w in words(i):
        if w["w"].strip(".,!?…—-«»").lower().startswith(prefix.lower()):
            return w["s"]
    raise SystemExit(f"нет слова {prefix!r} в реплике {i}")


def main():
    n = len(SPEAKER)
    starts, t = [], INTRO
    for i in range(1, n + 1):
        if i > 1:
            t += GAP_IN if SPEAKER[i - 1] == SPEAKER[i - 2] else GAP_SHOT
        starts.append(t)
        t += dur(ROOT / f"work/s1v/{i:02d}.wav")
    voice_end = t
    end = voice_end + TAIL

    # голосовая дорожка
    inp, fc = [], []
    for i, st in enumerate(starts):
        inp += ["-i", str(ROOT / f"work/s1v/{i + 1:02d}.wav")]
        ms = int(st * 1000)
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest[out]")
    voice = ROOT / "input/generated/clean_city_s1v2_voice.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[out]",
                    str(voice)], check=True)

    # события монтажа: (время на таймлайне, источник, сдвиг: t_src = t - offset)
    ev = [(0.0, "clips/s1.mp4", 0.0)]
    for i, st in enumerate(starts, 1):
        o = TALK_OFFSET.get(i, 0.0)
        ev.append((max(st + o - LEAD, 0), f"talk/t{i:02d}.mp4", st + o))  # липсинк: 0 клипа = начало аудио
    for line, w0, w1, clip, cin in BROLL:
        st = starts[line - 1]
        a = st + word_t(line, w0) - 0.05
        talk = f"talk/t{line:02d}.mp4"
        ev.append((a, clip, a - cin))
        if w1:  # вернуться на говорящего
            b = st + word_t(line, w1) - 0.05
            ev.append((b, talk, st + TALK_OFFSET.get(line, 0.0)))
    ev.sort(key=lambda e: e[0])
    # убрать возвраты, которые совпали/перекрылись со следующим событием
    cleaned = []
    for e in ev:
        if cleaned and e[0] - cleaned[-1][0] < 0.25:
            cleaned[-1] = e
        else:
            cleaned.append(e)
    clips = []
    for k, (a, src, off) in enumerate(cleaned):
        b = cleaned[k + 1][0] if k + 1 < len(cleaned) else end
        if b - a < 0.05:
            continue
        p = S / src
        t_in = max(a - off, 0.0)
        avail = dur(p) - 0.04
        t_out = t_in + (b - a)
        c = {"src": str(REL / src), "mute": True, "transition": "cut"}
        if t_out > avail:  # клип короче — дотягиваем замедлением (только перебивки/хвосты)
            c.update({"in": round(t_in, 3), "out": round(avail, 3), "speed": round((avail - t_in) / (b - a), 4)})
        else:
            c.update({"in": round(t_in, 3), "out": round(t_out, 3)})
        clips.append(c)
    clips[-1]["transition"] = {"type": "fade", "duration": 0.35}
    clips.append({"src": "input/generated/clean_city_logo_card.mp4", "in": 0, "out": END_CARD + 0.35,
                  "mute": True, "grade": "none", "transition": "cut"})
    spec = {
        "output": {"path": "output/clean_city_01_kuda_devaetsya_musor_v2.mp4", "size": "9:16", "fps": 30, "crf": 18},
        "defaults": {"fit": "cover", "grade": "none"},
        "clips": clips,
        "voiceover": {"src": str(voice.relative_to(ROOT)), "start": 0, "volume": 1.0},
        "loudness": -14,
    }
    (S / "edit2.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2))
    print(f"voice_end={voice_end:.2f} total≈{end + END_CARD:.2f}, планов: {len(clips)}")
    for c in clips:
        print(f"  {c['src'].split('/')[-1]:28s} {c['in']:6.2f}-{c['out']:6.2f} {c.get('speed', '')}")


if __name__ == "__main__":
    main()

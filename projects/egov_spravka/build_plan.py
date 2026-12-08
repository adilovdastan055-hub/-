"""Генерирует edit.json для ТВ-ролика «Справка о зарегистрированных лицах» (16:9).

Таймлайн считается здесь же: склейки внутри частей — cut, вход/выход титульных
карточек — короткий dip (наложение = длительность перехода).
Озвучка — голос «Дастан» (Higgsfield text2speech_v2, движок minimax), по фразе на шаг:
input/generated/voice_clean/NN.wav (текст — voice_script.json). Если фраза длиннее
куска видео, последний кадр замораживается (freeze_end). Из фраз собирается одна
дорожка work/egov_voice.wav, она идёт в план как voiceover.
"""
import json
import subprocess
import sys

V1 = "input/wa/v1_tv.mp4"   # компьютер, egov.kz (с голосом), личные данные размыты
V2 = "input/wa/v2_tv.mp4"   # телефон, eGov Mobile (без речи), личные данные размыты
ACC = "#2FD38A"
DIP = {"type": "dip", "duration": 0.5}

VDIR = "input/generated/voice_clean"
PRE, POST = 0.35, 0.6   # пауза перед фразой и после неё внутри клипа

clips, overlays, voice = [], [], []   # voice: (wav, старт на таймлайне)
t = 0.0  # начало следующего клипа на таймлайне


def vlen(n):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f"{VDIR}/{n:02d}.wav"]))


def add(clip, dur, step=None, kind=None, vo=None):
    """Добавить клип; step — подпись шага (kind: 'pc' снизу, 'phone' справа); vo — номер фразы."""
    global t
    start = t
    tr = clip.get("transition", "cut")
    ov = tr["duration"] if isinstance(tr, dict) else 0.0
    if vo is not None:
        need = PRE + vlen(vo) + POST + ov
        if need > dur:  # фраза не влезает — тянем клип
            if "title" in clip:
                clip["duration"] = round(need, 3)
            else:
                clip["freeze_end"] = round(clip.get("freeze_end", 0) + need - dur, 3)
            dur = need
        voice.append((f"{VDIR}/{vo:02d}.wav", start + PRE))
    clips.append(clip)
    end = start + dur
    if step:
        num, text = step
        if kind == "pc":
            label = (f"*ШАГ {num}*   " if num else "") + text
            overlays.append({"text": label, "start": start + 0.15, "end": end - ov, "anim": "slide_up",
                             "pos": [0.5, 0.918], "size": 0.026, "font": "Montserrat Bold",
                             "color": "#FFFFFF", "accent": ACC, "outline": 0, "fade_out": 150})
        else:
            if num:
                overlays.append({"text": f"ШАГ {num}", "start": start + 0.1, "end": end - ov, "anim": "pop",
                                 "pos": [0.66, 0.33], "size": 0.03, "font": "Unbounded Black",
                                 "color": "#0B1A2C", "box": ACC, "fade_out": 150})
            overlays.append({"text": text, "start": start + 0.25, "end": end - ov, "anim": "slide_up",
                             "pos": [0.66, 0.52], "size": 0.036, "font": "Montserrat Bold",
                             "color": "#FFFFFF", "accent": ACC, "outline": 0, "fade_out": 150})
    t = end - ov
    return start


def card(title, subtitle, dur, size=0.06, transition=DIP, vo=None):
    add({"title": title, "subtitle": subtitle, "duration": dur, "bg": "#0B1A2C", "anim": "zoom",
         "font": "Unbounded Black", "accent": ACC, "size": size, "subtitle_color": "#C9D6E3",
         "transition": transition}, dur, vo=vo)


def pc(a, b, step, vo=None, **kw):
    add({"src": V1, "in": a, "out": b, "fit": "cover", "grade": "none", "mute": True, **kw}, b - a, step, "pc", vo)


def phone(a, b, step, speed=1.0, vo=None, **kw):
    add({"src": V2, "in": a, "out": b, "fit": "cover", "grade": "none", "mute": True, "speed": speed,
         **kw}, (b - a) / speed + kw.get("freeze_end", 0), step, "phone", vo)


# ── Вступление
card("КТО *ПРОПИСАН* В КВАРТИРЕ?", "Справка о зарегистрированных лицах — пошагово, 2 способа", 5.0, size=0.062, vo=0)

# ── Способ 1: компьютер
card("СПОСОБ *1*", "Через компьютер — портал egov.kz (нужна ЭЦП)", 3.0, size=0.09, vo=1)
pc(0.0, 4.3, (None, "Понадобится *ЭЦП* — электронная цифровая подпись"), vo=2)
pc(5.0, 12.0, (1, "Откройте портал *egov.kz* и нажмите *«Войти»*"), vo=3)
pc(12.3, 23.7, (2, "Для входа нужна *ЭЦП*  (нет ЭЦП — смотрите Способ 2)"), vo=4)
pc(23.8, 34.5, (3, "Выберите файл сертификата, ключ *AUTH_RSA* и введите пароль"), vo=5)
pc(34.5, 42.8, (4, "После входа откройте *«Личный кабинет»*"), vo=6)
pc(44.0, 47.6, (5, "В меню слева выберите раздел *«Имущество»*"), vo=7)
pc(48.0, 56.1, (6, "«Недвижимость» → *«Показать список зарегистрированных лиц»*"), vo=8)
pc(56.1, 65.4, (7, "Откроется список всех, кто *прописан* в квартире"), vo=9)
pc(65.5, 69.9, (8, "Сделайте *скриншот* страницы или нажмите *«Скачать список»*"), vo=10)
pc(70.1, 81.2, (None, "Отдельную адресную справку сейчас *не выдают* — используйте этот способ"),
   transition=DIP, vo=11)

# ── Способ 2: телефон
card("СПОСОБ *2*", "Через телефон — приложение eGov Mobile", 3.0, size=0.09, vo=12)
phone(0.0, 4.6, (1, "Откройте приложение\n*eGov Mobile*, нажмите\n«Вход / Регистрация»\nи выберите *«Выпустить новые»*"), vo=13)
phone(4.6, 9.3, (2, "Нажмите *«Войти»*"), vo=14)
phone(9.3, 14.1, (3, "Введите *номер телефона*\nи код из SMS"), vo=15)
phone(14.1, 21.2, (4, "Пройдите *видео-проверку*:\nвключите фронтальную\nкамеру"), vo=16)
phone(21.2, 23.5, (5, "Разрешите доступ\nк данным — *«Разрешить»*"), vo=17)
phone(23.5, 35.3, (6, "Придумайте *пароль для ЭЦП*\nи нажмите «Продолжить».\nЗапомните его!"),
      speed=1.3, vo=18)
phone(35.3, 42.6, (7, "Придумайте *код быстрого\nдоступа* из 4 цифр\nи повторите его"), vo=19)
phone(42.6, 49.3, (8, "Откройте вкладку *«Профиль»*\n→ раздел *«Недвижимость»*"), vo=20)
phone(49.3, 56.6, (9, "Здесь видно, кто\n*зарегистрирован*\nпо вашему адресу"), freeze_end=1.5,
      transition=DIP, vo=21)

# ── Финал
card("*ГОТОВО!*", "Сохраните скриншот списка и предоставьте туда, где его требуют", 5.0, size=0.1,
     transition="cut", vo=22)

total = t
# одна дорожка голоса: каждая фраза со своей задержкой
VO = "work/egov_voice.wav"
args, fc = [], []
for j, (src, at) in enumerate(voice):
    args += ["-i", src]
    ms = int(at * 1000)
    fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{j}]")
fc.append("".join(f"[v{j}]" for j in range(len(voice))) + f"amix=inputs={len(voice)}:normalize=0,"
          f"apad=whole_dur={total:.3f}[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "[out]", VO],
               check=True)

plan = {
    "output": {"path": "output/egov_spravka_tv_dastan.mp4", "size": "16:9", "fps": 30, "crf": 18},
    "defaults": {"fit": "cover", "grade": "none", "transition": "cut"},
    "clips": clips,
    "overlays": overlays,
    "voiceover": {"src": VO, "start": 0, "volume": 1.0},
    "music": {"src": "input/generated/egov_music.wav", "volume": 0.22, "duck": True,
              "fade_in": 0.5, "fade_out": 3, "loop": True},
    "sfx": {"transitions": "swoosh", "volume": 0.3},
    "loudness": -14,
}
json.dump(plan, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(f"длина ≈ {total:.1f} c, клипов {len(clips)}, подписей {len(overlays)}")

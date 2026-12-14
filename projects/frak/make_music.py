"""Простая музыка для черновика «Фрака» (40 с): пианино + пэд + тиканье часов.

0–9 с   — весёлая тема (мажор, арпеджио)
9–27 с  — одиночество: редкие ноты в миноре, тиканье часов, на 17–23 с пэд «струнных»
27–31 с — подъём (райзер)
31–40 с — тема возвращается полностью, колокольчики, затухание
Запуск: python3 projects/frak/make_music.py input/generated/frak_music.wav
"""
import sys
import wave

import numpy as np

SR = 44100
DUR = 40.0
out = np.zeros(int(SR * (DUR + 5)), dtype=np.float64)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def piano(t0, note, length=1.2, vel=0.3):
    n = int(SR * length)
    t = np.arange(n) / SR
    f = midi(note)
    tone = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.18 * np.sin(6 * np.pi * f * t))
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 300))
    i = int(SR * t0)
    out[i:i + n] += vel * tone * env


def pad(t0, notes, length, vel=0.08):
    n = int(SR * length)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 1.5) * np.minimum(1, (length - t) / 1.5)
    s = np.zeros(n)
    for note in notes:
        for det in (-0.15, 0.15):
            s += np.sin(2 * np.pi * midi(note + det / 12) * t)
    i = int(SR * t0)
    out[i:i + n] += vel * s * env / len(notes)


def bell(t0, note, vel=0.12):
    n = int(SR * 2.0)
    t = np.arange(n) / SR
    f = midi(note)
    s = np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 4))
    i = int(SR * t0)
    out[i:i + n] += vel * s * np.exp(-t * 2.5)


def tick(t0, vel=0.05):
    n = int(SR * 0.03)
    rng = np.random.default_rng(int(t0 * 100))
    s = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 250)
    i = int(SR * t0)
    out[i:i + n] += vel * s


# 0–9: весёлая тема, C–G–Am–F, восьмые при 100 BPM
beat = 0.6
happy = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
t = 0.0
k = 0
while t < 9.0:
    bass, ch = happy[k % 4]
    piano(t, bass, 1.6, 0.25)
    for j in range(8):
        if t + j * beat / 2 < 9.0:
            piano(t + j * beat / 2, ch[j % 4], 0.8, 0.14)
    t += 2.4  # такт: 8 восьмых по 0.3 с
    k += 1

# 9–27: одиночество, Am–F–C–E, редкие ноты, тиканье
sad = [(45, [69, 72, 76]), (41, [69, 72, 77]), (48, [67, 72, 76]), (40, [68, 71, 76])]
t = 9.3
k = 0
while t < 26.5:
    bass, ch = sad[k % 4]
    piano(t, bass, 3.0, 0.2)
    piano(t + 0.9, ch[k % 3], 2.5, 0.12)
    piano(t + 2.1, ch[(k + 1) % 3], 2.5, 0.09)
    t += 3.0
    k += 1
for s in np.arange(9.2, 27.0, 1.0):
    tick(s)
pad(16.5, [57, 64, 69, 72], 7.5, 0.16)   # кульминация: «струнные»
pad(23.5, [52, 59, 64, 68], 3.5, 0.08)

# 27–31: райзер
n = int(SR * 3.6)
tt = np.arange(n) / SR
noise = np.random.default_rng(1).standard_normal(n)
out[int(SR * 27.2):int(SR * 27.2) + n] += 0.05 * noise * (tt / 3.6) ** 2
piano(27.1, 84, 1.0, 0.18)  # «звяк ключа»
piano(27.25, 88, 1.0, 0.14)

# 31–40: возвращение темы, колокольчики
t = 31.0
k = 0
while t < 38.5:
    bass, ch = happy[k % 4]
    piano(t, bass, 2.0, 0.28)
    pad(t, ch, 2.4, 0.07)
    for j in range(8):
        piano(t + j * 0.3, ch[j % 4] + 12 * (j // 4 % 2), 0.8, 0.13)
    bell(t, ch[-1] + 12)
    t += 2.4
    k += 1
piano(38.4, 48, 3.0, 0.25)
piano(38.4, 72, 3.0, 0.15)
bell(38.4, 84)

audio = out[:int(SR * DUR)]
fade = int(SR * 1.5)
audio[-fade:] *= np.linspace(1, 0, fade)
audio = np.tanh(audio * 1.4) * 0.6
audio /= np.max(np.abs(audio)) / 0.85
pcm = (audio * 32767).astype(np.int16)
stereo = np.column_stack([pcm, pcm]).ravel()
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "frak_music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(stereo.tobytes())
print("ok")

"""Экраны iPhone, титры и «клипы» для аниматика. Запуск: python3 make_ui.py [кадры_машины_dir]
Пишет PNG в ui/. Нужен Pillow."""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ui")
os.makedirs(OUT, exist_ok=True)
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
W, H = 590, 1278  # экран iPhone 14 Pro Max (≈19.5:9)
ORANGE = (255, 110, 20)
CYAN = (60, 230, 255)


def font(size, bold=True, mono=False):
    name = "DejaVuSansMono-Bold.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(FONT_DIR + name, size)


def screen(bg_top=(10, 12, 18), bg_bot=(25, 18, 30)):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(bg_top, bg_bot)))
    return im, d


def status_bar(d, t="06:59"):
    d.text((44, 26), t, font=font(30), fill="white")
    d.rounded_rectangle((W // 2 - 95, 18, W // 2 + 95, 72), 28, fill="black")  # Dynamic Island
    d.rounded_rectangle((W - 92, 32, W - 46, 54), 6, outline="white", width=3)
    d.rectangle((W - 88, 36, W - 58, 50), fill="white")


def ctext(d, y, txt, f, fill="white"):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=fill)


def save(im, name):
    im.save(os.path.join(OUT, name))


def car_outline(d, cx, cy, s, color, width=4):
    pts = [(-2.3, 0.35), (-2.35, 0.62), (-1.9, 0.9), (-0.9, 0.95), (-0.2, 1.33), (0.95, 1.33), (1.45, 1.17),
           (1.9, 1.0), (2.35, 0.9), (2.38, 0.38)]
    p = [(cx + x * s, cy - z * s) for x, z in pts]
    d.line(p + [p[0]], fill=color, width=width, joint="curve")
    for wx in (-1.4, 1.4):
        r = 0.38 * s
        d.ellipse((cx + wx * s - r, cy - 0.38 * s - r, cx + wx * s + r, cy - 0.38 * s + r), outline=color, width=width)


def heart(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r * 0.6, cx, cy + r * 0.4), fill=fill)
    d.ellipse((cx, cy - r * 0.6, cx + r, cy + r * 0.4), fill=fill)
    d.polygon([(cx - r * 0.97, cy + 0.0), (cx + r * 0.97, cy + 0.0), (cx, cy + r * 1.1)], fill=fill)


def main(frames_dir=None):
    # 1. уведомление на заблокированном экране
    im, d = screen((8, 10, 22), (40, 20, 40))
    status_bar(d)
    ctext(d, 150, "Суббота, 14 декабря", font(28, False), (220, 220, 230))
    ctext(d, 185, "06:59", font(150), "white")
    d.rounded_rectangle((30, 520, W - 30, 700), 34, fill=(40, 40, 52))
    d.rounded_rectangle((56, 548, 116, 608), 14, fill=ORANGE)
    d.text((72, 556), "▶", font=font(36), fill="white")
    d.text((136, 548), "КАЛЕНДАРЬ · сейчас", font=font(22, False), fill=(190, 190, 200))
    d.text((136, 582), "СЪЁМКА #1 · 07:00", font=font(34), fill="white")
    d.text((136, 630), "Набережная Урала", font=font(28, False), fill=(220, 220, 230))
    save(im, "ui_notify.png")

    # 2. кнопка ASSEMBLE
    im, d = screen((6, 6, 10), (24, 12, 6))
    status_bar(d, "07:02")
    ctext(d, 140, "ГАРАЖ", font(30, mono=True), (200, 200, 200))
    car_outline(d, W // 2, 560, 115, ORANGE, 5)
    for i in range(0, W, 40):
        d.line([(i, 380), (i, 640)], fill=(60, 30, 10), width=1)
    ctext(d, 680, "STATUS: READY", font(26, mono=True), ORANGE)
    d.rounded_rectangle((70, 900, W - 70, 1040), 70, fill=ORANGE)
    ctext(d, 940, "ASSEMBLE", font(58), "black")
    ctext(d, 1080, "удерживай, чтобы собрать", font(24, False), (160, 160, 160))
    save(im, "ui_assemble.png")

    # 3. маршрут на вторую съёмку
    im, d = screen((14, 16, 20), (14, 16, 20))
    for i in range(0, W, 70):
        d.line([(i, 0), (i + 200, H)], fill=(30, 34, 40), width=8)
    for j in range(0, H, 110):
        d.line([(0, j), (W, j - 120)], fill=(30, 34, 40), width=6)
    d.line([(90, 1050), (180, 880), (160, 700), (330, 560), (420, 300)], fill=ORANGE, width=14, joint="curve")
    d.ellipse((400, 280, 440, 320), fill="white", outline=ORANGE, width=6)
    d.rounded_rectangle((30, 90, W - 30, 230), 26, fill=(0, 0, 0))
    d.text((60, 110), "СЪЁМКА #2", font=font(40), fill=ORANGE)
    d.text((60, 165), "Промзона · ЭКШЕН · 12 мин", font=font(28, False), fill="white")
    save(im, "ui_route.png")

    # 4. камера: кинорежим
    im, d = screen((120, 60, 20), (25, 15, 12))
    for k in range(9):  # «огонь» в видоискателе
        x = 40 + k * 65
        d.ellipse((x - 70, 520 - k % 3 * 40, x + 70, 900), fill=(255, 140 + k * 8 % 60, 30))
    im = im.filter(ImageFilter.GaussianBlur(28))
    d = ImageDraw.Draw(im)
    d.polygon([(250, 980), (300, 640), (345, 640), (390, 980)], fill=(10, 8, 8))  # силуэт каскадёра
    d.ellipse((290, 570, 355, 640), fill=(10, 8, 8))
    d.rectangle((0, 0, W, 150), fill=(0, 0, 0))
    d.rectangle((0, H - 300, W, H), fill=(0, 0, 0))
    ctext(d, 70, "КИНО · 4K · 24", font(30), (255, 210, 60))
    d.rectangle((228, 540, 412, 760), outline=(255, 210, 60), width=5)
    ctext(d, H - 270, "ВИДЕО   КИНО   ФОТО", font(26), (220, 220, 220))
    d.ellipse((W // 2 - 62, H - 200, W // 2 + 62, H - 76), outline="white", width=8)
    d.ellipse((W // 2 - 46, H - 184, W // 2 + 46, H - 92), fill=(235, 40, 40))
    d.text((40, 170), "● 00:00:07", font=font(28, mono=True), fill=(235, 40, 40))
    save(im, "ui_cinematic.png")

    # 5. кадр есть
    im, d = screen((10, 10, 12), (10, 10, 12))
    d.ellipse((W // 2 - 110, 420, W // 2 + 110, 640), outline=ORANGE, width=14)
    d.line([(W // 2 - 55, 535), (W // 2 - 12, 580), (W // 2 + 60, 485)], fill=ORANGE, width=16)
    ctext(d, 700, "КАДР ЕСТЬ", font(64), "white")
    ctext(d, 790, "4K · 24 fps · 00:00:12", font(26, mono=True), (170, 170, 170))
    save(im, "ui_kadr.png")

    # 6. экспорт (полоса прогресса — отдельная плоскость в Blender)
    im, d = screen((4, 18, 26), (2, 6, 10))
    ctext(d, 380, "ИИ-МОНТАЖ", font(40, mono=True), CYAN)
    ctext(d, 450, "ЭКСПОРТ", font(72), "white")
    d.rounded_rectangle((60, 640, W - 60, 680), 20, outline=CYAN, width=4)
    ctext(d, 720, "1080×1920 · 24 fps · 0:45", font(24, mono=True), (150, 200, 210))
    save(im, "ui_export.png")

    # 7. готовый ролик + лайки
    im, d = screen((0, 0, 0), (0, 0, 0))
    if frames_dir and os.path.exists(os.path.join(frames_dir, "0186.png")):
        th = Image.open(os.path.join(frames_dir, "0186.png")).convert("RGB").resize((W, int(W * 16 / 9)))
        im.paste(th, (0, 0))
        d = ImageDraw.Draw(im)
    d.rectangle((0, H - 330, W, H), fill=(0, 0, 0))
    d.text((30, H - 310), "@твой_ник", font=font(32), fill="white")
    d.text((30, H - 262), "Один день мобилографа. Уральск", font=font(24, False), fill=(230, 230, 230))
    for i, (txt, y) in enumerate((("128K", 640), ("4 312", 780), ("9 870", 910))):
        heart(d, W - 60, y, 30, (255, 50, 80) if i == 0 else "white")
        tw = d.textlength(txt, font=font(22))
        d.text((W - 60 - tw / 2, y + 40), txt, font=font(22), fill="white")
    d.rounded_rectangle((24, 90, W - 24, 190), 24, fill=(30, 30, 36))
    d.text((48, 108), "♥ +12 480 за 10 минут", font=font(28), fill="white")
    d.text((48, 148), "Ролик в рекомендациях", font=font(22, False), fill=(190, 190, 200))
    save(im, "ui_likes.png")

    # 8. титры (прозрачные)
    t = Image.new("RGBA", (1080, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    txt = "УРАЛЬСК · 06:00"
    f = font(84, mono=True)
    d.text(((1080 - d.textlength(txt, font=f)) / 2, 100), txt, font=f, fill=(255, 255, 255, 255))
    t.save(os.path.join(OUT, "title_uralsk.png"))
    t = Image.new("RGBA", (1080, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    for i, (txt, sz, col) in enumerate((("МОБИЛОГРАФ.", 120, "white"), ("УРАЛЬСК.", 120, ORANGE), ("@твой_ник", 56, (200, 200, 200)))):
        f = font(sz)
        d.text(((1080 - d.textlength(txt, font=f)) / 2, 150 + i * 190), txt, font=f, fill=col)
    t.save(os.path.join(OUT, "title_final.png"))

    # 9. сердечко для «потока лайков»
    t = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    heart(ImageDraw.Draw(t), 64, 60, 50, (255, 50, 80, 255))
    t.save(os.path.join(OUT, "heart.png"))

    # 10. «клипы» для голографического монтажа
    picks = ["0030", "0064", "0100", "0110", "0150", "0186"]
    for i, p in enumerate(picks):
        src = os.path.join(frames_dir or "", p + ".png")
        if frames_dir and os.path.exists(src):
            c = Image.open(src).convert("RGB").resize((270, 480))
        else:
            c, cd = Image.new("RGB", (270, 480), (30 + i * 30, 40, 60)), None
        cd = ImageDraw.Draw(c)
        cd.rectangle((0, 0, 269, 479), outline=CYAN, width=6)
        cd.text((14, 440), f"CLIP_{i + 1:02d}", font=font(22, mono=True), fill=CYAN)
        c.save(os.path.join(OUT, f"clip_{i + 1:02d}.png"))
    print("ui ->", OUT)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

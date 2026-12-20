# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - high-CTR YouTube thumbnail (1920x1080 JPG).
Base image: manger scene. Output: storage/jesus_birth/output/jesus_birth_thumbnail.jpg
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S
import jesus_birth_render as R

W, H = 1920, 1080
src = os.path.join(S.IMG_DIR, "manger.png")
base = ImageOps.mirror(Image.open(src).convert("RGB"))  # mirror: Mary & baby to the right, text on the left
s = max(W / base.width, H / base.height)
base = base.resize((round(base.width * s), round(base.height * s)), Image.Resampling.LANCZOS)
l, t = (base.width - W) // 2, (base.height - H) // 2
base = base.crop((l, t, l + W, t + H))
base = ImageEnhance.Contrast(ImageEnhance.Color(base).enhance(1.15)).enhance(1.08).convert("RGBA")

ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
for x in range(0, 900, 6):  # left dark gradient for text
    a = int(215 * (1 - x / 900) ** 1.4)
    d.rectangle([x, 0, x + 6, H], fill=(6, 8, 24, a))
for y in range(0, 220, 4):
    d.rectangle([0, H - y - 4, W, H - y], fill=(6, 8, 24, int(150 * (1 - y / 220))))
img = Image.alpha_composite(base, ov)

# glow layer for title
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = ImageDraw.Draw(glow)
f_big = R.font(150)
f_mid = R.font(92)
f_badge = R.font(44)
lines = [("DAS WUNDER", (255, 255, 255)), ("VON", (255, 214, 102)), ("BETHLEHEM", (255, 214, 102))]
y = 230
pos = []
for txt, col in lines:
    f = f_mid if txt == "VON" else f_big
    pos.append((txt, col, f, 70, y))
    g.text((70, y), txt, font=f, fill=(255, 170, 40, 160), stroke_width=14, stroke_fill=(255, 170, 40, 160))
    y += 112 if txt == "VON" else 165
glow = glow.filter(ImageFilter.GaussianBlur(18))
img = Image.alpha_composite(img, glow)
d = ImageDraw.Draw(img)
for txt, col, f, x, y in pos:
    d.text((x + 6, y + 6), txt, font=f, fill=(0, 0, 0, 230))
    d.text((x, y), txt, font=f, fill=col, stroke_width=4, stroke_fill=(20, 10, 0))

# badges
label = "DIE GEBURT JESU"
bw = f_badge.getlength(label) + 60
d.rounded_rectangle([70, 90, 70 + bw, 160], radius=16, fill=(200, 30, 30), outline=(255, 255, 255), width=3)
d.text((100, 99), label, font=f_badge, fill=(255, 255, 255))
label2 = "3D BIBELGESCHICHTE"
f_small = R.font(40)
bw2 = f_small.getlength(label2) + 50
d.rounded_rectangle([70, 880, 70 + bw2, 945], radius=14, fill=(16, 20, 44, 230), outline=R.GOLD, width=3)
d.text((95, 888), label2, font=f_small, fill=R.GOLD_TXT)

os.makedirs(S.OUT_DIR, exist_ok=True)
out = os.path.join(S.OUT_DIR, "jesus_birth_thumbnail.jpg")
img.convert("RGB").save(out, quality=93)
print("Thumbnail:", out)

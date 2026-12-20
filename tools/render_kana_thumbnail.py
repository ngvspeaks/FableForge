# -*- coding: utf-8 -*-
"""
High-CTR 1080p German YouTube Thumbnail for "Die Hochzeit zu Kana"
Output: storage/kana/output/kana_thumbnail.jpg
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out_dir = "storage/kana/output"
img_dir = "storage/kana/images"
os.makedirs(out_dir, exist_ok=True)

w, h = 1920, 1080
base_img_path = os.path.join(img_dir, "scene_water_to_wine.jpg")

base = Image.open(base_img_path).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)

# Create dark vignette / cinematic gradient overlays for high text contrast
overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(overlay)

# Top gradient for badges
for y in range(220):
    a = int(160 * (1.0 - y / 220.0))
    d.line([(0, y), (w, y)], fill=(5, 8, 15, a))

# Bottom gradient for title and badges
for y in range(h - 400, h):
    prog = (y - (h - 400)) / 400.0
    a = int(225 * (prog ** 1.3))
    d.line([(0, y), (w, y)], fill=(6, 10, 18, a))

composite = Image.alpha_composite(base, overlay)
draw = ImageDraw.Draw(composite)

font_top_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
font_title_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 92)
font_title_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 54)
font_bottom_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)

# Top Left Badge (Bibelwunder in 3D)
draw.rounded_rectangle([70, 50, 480, 115], radius=16, fill=(220, 38, 38, 235), outline=(255, 255, 255), width=2)
draw.text((95, 62), "BIBELWUNDER IN 3D", font=font_top_badge, fill=(255, 255, 255))

# Top Right Bible Verse
draw.rounded_rectangle([w - 430, 50, w - 70, 115], radius=16, fill=(15, 23, 42, 235), outline=(245, 158, 11), width=2)
draw.text((w - 400, 62), "JOHANNES 2, 1–11", font=font_top_badge, fill=(253, 224, 71))

# Bottom Main Title
title_1 = "WASSER WIRD ZU WEIN!"
t1_box = font_title_main.getbbox(title_1)
t1_w = t1_box[2] - t1_box[0]
t1_x = (w - t1_w) // 2
t1_y = h - 290

# Thick shadow for maximum readability
for ox, oy in [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, 5), (5, 0), (0, -5), (-5, 0)]:
    draw.text((t1_x + ox, t1_y + oy), title_1, font=font_title_main, fill=(0, 0, 0, 240))
draw.text((t1_x, t1_y), title_1, font=font_title_main, fill=(255, 225, 60))

# Subtitle Hook: "Das erste Wunder Jesu"
title_2 = "» Das erste Wunder Jesu • Hochzeit zu Kana «"
t2_box = font_title_sub.getbbox(title_2)
t2_w = t2_box[2] - t2_box[0]
t2_x = (w - t2_w) // 2
t2_y = h - 185

for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, 3), (3, 0)]:
    draw.text((t2_x + ox, t2_y + oy), title_2, font=font_title_sub, fill=(0, 0, 0, 230))
draw.text((t2_x, t2_y), title_2, font=font_title_sub, fill=(240, 249, 255))

# Bottom Badge Pill
pill_txt = "600 LITER GÖTTLICHES WUNDER • FÜR DIE GANZE FAMILIE"
p_box = font_bottom_badge.getbbox(pill_txt)
p_w = p_box[2] - p_box[0]
p_x = (w - p_w) // 2
p_y = h - 90

draw.rounded_rectangle([p_x - 30, p_y - 6, p_x + p_w + 30, p_y + 44], radius=14, fill=(15, 23, 42, 240), outline=(56, 189, 248), width=2)
draw.ellipse([p_x - 18, p_y + 12, p_x - 6, p_y + 24], fill=(245, 158, 11))
draw.text((p_x, p_y), pill_txt, font=font_bottom_badge, fill=(56, 189, 248))

out_thumb = os.path.join(out_dir, "kana_thumbnail.jpg")
composite.convert("RGB").save(out_thumb, "JPEG", quality=95)
print(f"Kana YouTube Thumbnail Complete: {out_thumb} ({os.path.getsize(out_thumb)/1024:.1f} KB)")


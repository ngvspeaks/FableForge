# -*- coding: utf-8 -*-
"""
High-CTR German YouTube Thumbnail Generator (1920x1080)
Song: 'Lasst uns froh und munter sein' (Sankt Nikolaus)
Output: storage/nikolaus/output/nikolaus_thumbnail.jpg
"""

import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding='utf-8')

base_dir = r"storage\nikolaus"
out_dir = os.path.join(base_dir, "output")
img_dir = os.path.join(base_dir, "images")
os.makedirs(out_dir, exist_ok=True)

img_path = os.path.join(img_dir, "sankt_nikolaus_scene.jpg")
out_thumb = os.path.join(out_dir, "nikolaus_thumbnail.jpg")

if not os.path.exists(img_path):
    print("Error: Base image missing!")
    sys.exit(1)

# Load base image and resize to 1920x1080
base_bgr = cv2.imread(img_path)
thumb_bgr = cv2.resize(base_bgr, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)

# Enhance contrast and saturation for YouTube CTR
hsv = cv2.cvtColor(thumb_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.18, 0, 255) # +18% saturation
hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.08, 0, 255) # +8% brightness
thumb_bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

# Atmospheric golden glow on the boots & lantern
glow = np.zeros((1080, 1920, 3), dtype=np.float32)
cv2.circle(glow, (int(1920 * 0.52), int(1080 * 0.74)), 320, (30, 95, 175), -1)
cv2.circle(glow, (int(1920 * 0.82), int(1080 * 0.36)), 240, (25, 85, 160), -1)
glow = cv2.GaussianBlur(glow, (181, 181), 0)
thumb_bgr = cv2.add(thumb_bgr, glow.astype(np.uint8))

# Add big golden sparkles
np.random.seed(999)
for _ in range(60):
    sx = int(np.random.uniform(0.15, 0.90) * 1920)
    sy = int(np.random.uniform(0.15, 0.90) * 1080)
    size = int(np.random.choice([3, 4, 5, 6]))
    cv2.circle(thumb_bgr, (sx, sy), size, (50, 220, 255), -1)
    cv2.circle(thumb_bgr, (sx, sy), size + 2, (30, 150, 240), 1)

# Convert to PIL for typography
img_pil = Image.fromarray(cv2.cvtColor(thumb_bgr, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(img_pil)

# Fonts
font_hero = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 92)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_tag = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)

# Left-side dark gradient banner backplate to make text 100% legible against any snow
backplate = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
bp_draw = ImageDraw.Draw(backplate)

# Top Pill: Official Nikolaus Anthem
bp_draw.rounded_rectangle([60, 48, 640, 105], radius=28, fill=(220, 38, 38, 240), outline=(255, 215, 0), width=3)
bp_draw.text((85, 58), "🎅 DAS NIKOLAUSLIED • OFFIZIELL", font=font_badge, fill=(255, 255, 255))

# Top Right Pill: HD Quality & 2026
bp_draw.rounded_rectangle([1920 - 420, 48, 1920 - 60, 105], radius=28, fill=(15, 23, 42, 230), outline=(56, 189, 248), width=3)
bp_draw.text((1920 - 395, 58), "⭐ 4K UHD • MIT KARAOKE", font=font_badge, fill=(56, 189, 248))

# Big Semi-transparent card behind hero text
bp_draw.rounded_rectangle([50, 130, 1260, 450], radius=32, fill=(10, 15, 30, 200), outline=(255, 215, 0), width=4)
bp_draw.rounded_rectangle([56, 136, 1254, 444], radius=28, outline=(220, 38, 38), width=2)

# Drop shadows helper
def draw_text_with_shadow(draw_obj, pos, text, font, fill_color, shadow_color=(0, 0, 0), offset=4):
    x, y = pos
    draw_obj.text((x + offset, y + offset), text, font=font, fill=shadow_color)
    draw_obj.text((x - 1, y - 1), text, font=font, fill=shadow_color)
    draw_obj.text((x + 1, y - 1), text, font=font, fill=shadow_color)
    draw_obj.text((x - 1, y + 1), text, font=font, fill=shadow_color)
    draw_obj.text((x, y), text, font=font, fill=fill_color)

# Hero Line 1: LASST UNS FROH
draw_text_with_shadow(bp_draw, (90, 160), "LASST UNS FROH", font_hero, (255, 255, 255), (0, 0, 0), 6)

# Hero Line 2: & MUNTER SEIN! 🎅
draw_text_with_shadow(bp_draw, (90, 275), "& MUNTER SEIN! 🎅", font_hero, (255, 215, 0), (120, 20, 20), 6)

# Subtitle line inside hero card
bp_draw.text((95, 388), "🎵 Das schönste Kinderlied zum 6. Dezember • Zum Mitsingen!", font=font_sub, fill=(226, 232, 240))

# Bottom Bar Feature Badges
badges = [
    ("⭐ TEXT ZUM MITSINGEN", (245, 158, 11), (255, 255, 255)),
    ("🍎 STIEFEL RAUSSTELLEN!", (220, 38, 38), (255, 255, 255)),
    ("🎄 TRADITIONELLES KINDERLIED", (16, 185, 129), (255, 255, 255)),
    ("❄️ 100% GEMA-FREI", (59, 130, 246), (255, 255, 255))
]

bx = 60
by = 1080 - 110
for text, col, text_col in badges:
    tb = font_badge.getbbox(text)
    bw = (tb[2] - tb[0]) + 44
    bp_draw.rounded_rectangle([bx, by, bx + bw, by + 65], radius=22, fill=(15, 23, 42, 240), outline=col, width=3)
    bp_draw.text((bx + 22, by + 14), text, font=font_badge, fill=text_col)
    bx += bw + 24

# Composite backplate onto image
img_pil.paste(backplate, (0, 0), backplate)

# Save high quality JPEG
final_bgr = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
cv2.imwrite(out_thumb, final_bgr, [cv2.IMWRITE_JPEG_QUALITY, 96])

print(f"High-CTR Thumbnail Generated: {out_thumb} (Size: {os.path.getsize(out_thumb)/1024:.1f} KB)")

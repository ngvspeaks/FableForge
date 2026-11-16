# -*- coding: utf-8 -*-
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

img_path = "storage/st_martin/images/laternenumzug_scene.jpg"
out_thumb = "storage/st_martin/output/st_martin_thumbnail.jpg"

base = cv2.imread(img_path)
h, w = base.shape[:2]
target_w, target_h = 1920, 1080

scale = max(target_w / w, target_h / h)
sw, sh = int(w * scale), int(h * scale)
resized = cv2.resize(base, (sw, sh), interpolation=cv2.INTER_CUBIC)

cx, cy = sw // 2, sh // 2
x1 = cx - target_w // 2
y1 = cy - target_h // 2
crop = resized[y1:y1+target_h, x1:x1+target_w].copy()

# Add a subtle dark gradient vignette at the top & bottom for text readability
pil_img = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_img, 'RGBA')

# Top badge
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 46)
font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 74)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 52)

# Top badge pill
badge_text = "🏮 MARTINSTAG 2026 🏮"
b_bbox = font_badge.getbbox(badge_text)
bw = b_bbox[2] - b_bbox[0]
bx1 = (target_w - bw) // 2 - 30
by1 = 45
bx2 = bx1 + bw + 60
by2 = by1 + 65
draw.rounded_rectangle([bx1, by1, bx2, by2], radius=20, fill=(15, 20, 32, 230), outline=(255, 215, 60, 240), width=4)
draw.text(((target_w - bw) // 2, by1 + 6), badge_text, font=font_badge, fill=(255, 225, 90))

# Bottom banner
banner_y1 = 830
banner_y2 = 1030
draw.rectangle([0, banner_y1, target_w, target_h], fill=(10, 14, 24, 220))
draw.line([0, banner_y1, target_w, banner_y1], fill=(255, 210, 60), width=5)

t1 = "DIE SCHÖNSTEN LATERNENLIEDER"
t1_bbox = font_title.getbbox(t1)
t1_w = t1_bbox[2] - t1_bbox[0]
tx1 = (target_w - t1_w) // 2

t2 = "✨ ZUM MITSINGEN MIT TEXT ✨"
t2_bbox = font_sub.getbbox(t2)
t2_w = t2_bbox[2] - t2_bbox[0]
tx2 = (target_w - t2_w) // 2

# Draw shadows and text
draw.text((tx1+4, banner_y1 + 24), t1, font=font_title, fill=(0, 0, 0))
draw.text((tx1, banner_y1 + 20), t1, font=font_title, fill=(255, 235, 110))

draw.text((tx2+3, banner_y1 + 113), t2, font=font_sub, fill=(0, 0, 0))
draw.text((tx2, banner_y1 + 110), t2, font=font_sub, fill=(255, 255, 255))

pil_img.save(out_thumb, quality=95)
print(f"Thumbnail saved: {out_thumb} ({os.path.getsize(out_thumb)} bytes)")


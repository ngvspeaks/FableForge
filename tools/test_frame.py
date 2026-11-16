# -*- coding: utf-8 -*-
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')

img_path = "storage/st_martin/images/laternenumzug_scene.jpg"
base_img = cv2.imread(img_path)
orig_h, orig_w = base_img.shape[:2]

out_w, out_h = 1920, 1080
# Scale base to cover 1920x1080
scale = max(out_w / orig_w, out_h / orig_h) * 1.05
sw = int(orig_w * scale)
sh = int(orig_h * scale)
resized = cv2.resize(base_img, (sw, sh), interpolation=cv2.INTER_CUBIC)

# Crop center
cx, cy = sw // 2, sh // 2
x1 = cx - out_w // 2
y1 = cy - out_h // 2
frame = resized[y1:y1+out_h, x1:x1+out_w].copy()

# Add a test warm lantern glow at front child lantern
# relative coords on original: (529, 599) -> mapped to frame
lx = int(529 * scale) - x1
ly = int(599 * scale) - y1

# Create radial glow
glow = np.zeros_like(frame, dtype=np.float32)
y_grid, x_grid = np.ogrid[:out_h, :out_w]
dist_sq = (x_grid - lx)**2 + (y_grid - ly)**2
rad = 140
kernel = np.exp(-dist_sq / (2 * (rad**2))).astype(np.float32)
# Warm golden color (BGR: 40, 140, 255)
for c, val in enumerate([30, 130, 255]):
    glow[:, :, c] += kernel * (val * 0.45)

frame_float = frame.astype(np.float32) + glow
frame_bgr = np.clip(frame_float, 0, 255).astype(np.uint8)

# Convert to PIL for crisp German typography
pil_img = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_img, 'RGBA')

# Draw pill box
box_x1, box_y1 = 160, 870
box_x2, box_y2 = 1760, 1030
# Translucent rounded rectangle
overlay = Image.new('RGBA', pil_img.size, (0, 0, 0, 0))
ov_draw = ImageDraw.Draw(overlay)
ov_draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=24, fill=(15, 18, 28, 205), outline=(255, 200, 80, 180), width=3)
pil_img = Image.alpha_composite(pil_img.convert('RGBA'), overlay).convert('RGB')
draw = ImageDraw.Draw(pil_img)

font_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 46)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 34)

# Draw lyrics
line1 = "Ich geh' mit meiner Laterne, und meine Laterne mit mir."
line2 = "Da oben leuchten die Sterne, und unten leuchten wir!"

# Center text in pill
bbox1 = font_main.getbbox(line1)
t1_w = bbox1[2] - bbox1[0]
bbox2 = font_sub.getbbox(line2)
t2_w = bbox2[2] - bbox2[0]

tx1 = (out_w - t1_w) // 2
ty1 = box_y1 + 18
tx2 = (out_w - t2_w) // 2
ty2 = ty1 + 60

# Drop shadows
draw.text((tx1+3, ty1+3), line1, font=font_main, fill=(0, 0, 0))
draw.text((tx1, ty1), line1, font=font_main, fill=(255, 235, 100)) # Warm golden yellow

draw.text((tx2+2, ty2+2), line2, font=font_sub, fill=(0, 0, 0))
draw.text((tx2, ty2), line2, font=font_sub, fill=(255, 255, 255)) # Crisp white

# Save preview frame
out_preview = "storage/st_martin/images/test_frame_16x9.jpg"
pil_img.save(out_preview, quality=95)
print(f"Test frame saved: {out_preview}")


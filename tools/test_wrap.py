# -*- coding: utf-8 -*-
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out_w, out_h = 1080, 1920
img = Image.new("RGBA", (out_w, out_h), (12, 16, 26, 255))
d = ImageDraw.Draw(img)

sub_x1, sub_y1 = 60, 1460
sub_x2, sub_y2 = 1020, 1720
spk_color = (168, 85, 247) # Elena purple

# Box background
d.rounded_rectangle([sub_x1, sub_y1, sub_x2, sub_y2], radius=24, fill=(14, 18, 30, 240), outline=spk_color, width=3)

# Speaker Badge Pill
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
font_text = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)

pill_x1, pill_y1 = sub_x1 + 30, sub_y1 - 22
pill_x2, pill_y2 = sub_x1 + 420, sub_y1 + 22
d.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=12, fill=(20, 28, 44, 255), outline=spk_color, width=2)

# Small glowing dot
d.ellipse([pill_x1 + 18, pill_y1 + 14, pill_x1 + 32, pill_y1 + 28], fill=spk_color)
d.text((pill_x1 + 42, pill_y1 + 7), "ELENA  [Systems Architect]", font=font_badge, fill=spk_color)

# Test text from Turn 12 chunk
chunk_text = "GameMesh uses Spring AI ChatClient as an autonomous agent."
# Wrap text to max_w = 840
words = chunk_text.split()
lines = []
curr = []
for w in words:
    test_line = " ".join(curr + [w])
    bbox = font_text.getbbox(test_line)
    if (bbox[2] - bbox[0]) > 840:
        lines.append(" ".join(curr))
        curr = [w]
    else:
        curr.append(w)
if curr:
    lines.append(" ".join(curr))

# Render lines centered
line_height = 46
total_text_h = len(lines) * line_height
start_y = sub_y1 + (sub_y2 - sub_y1 - total_text_h) // 2 + 10

for i, l in enumerate(lines):
    b = font_text.getbbox(l)
    lw = b[2] - b[0]
    lx = (out_w - lw) // 2
    ly = start_y + i * line_height
    # Drop shadow
    d.text((lx + 2, ly + 2), l, font=font_text, fill=(0, 0, 0, 220))
    # Main text
    d.text((lx, ly), l, font=font_text, fill=(255, 240, 140) if i == 0 else (235, 245, 255))

os.makedirs("storage/gamemesh_podcast/debug", exist_ok=True)
img.save("storage/gamemesh_podcast/debug/test_subtitle_card.png")
print("Saved debug subtitle card: storage/gamemesh_podcast/debug/test_subtitle_card.png")
print(f"Lines rendered: {lines}")
print(f"Bbox widths: {[font_text.getbbox(l)[2] - font_text.getbbox(l)[0] for l in lines]}")


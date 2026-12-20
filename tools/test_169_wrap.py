# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

out_w, out_h = 1920, 1080
img = Image.new("RGBA", (out_w, out_h), (11, 15, 25, 255))
draw = ImageDraw.Draw(img)

sub_box_x1, sub_box_y1 = 180, 830
sub_box_x2, sub_box_y2 = 1740, 990
spk_color = (168, 85, 247)

draw.rounded_rectangle([sub_box_x1, sub_box_y1, sub_box_x2, sub_box_y2], radius=20, fill=(12, 17, 28, 235), outline=spk_color, width=2)

font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)

spk_label = "ELENA  [Systems Architect]"
pill_w = font_badge.getbbox(spk_label)[2] - font_badge.getbbox(spk_label)[0] + 50
pill_x1 = sub_box_x1 + 30
pill_y1 = sub_box_y1 - 18
pill_x2 = pill_x1 + pill_w
pill_y2 = sub_box_y1 + 18
draw.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=10, fill=(20, 28, 44, 255), outline=spk_color, width=1)
draw.ellipse([pill_x1 + 14, pill_y1 + 12, pill_x1 + 24, pill_y1 + 22], fill=spk_color)
draw.text((pill_x1 + 32, pill_y1 + 6), spk_label, font=font_badge, fill=spk_color)

test_chunk = "GameMesh uses Spring AI ChatClient as an autonomous agent with structured telemetry schemas."
words = test_chunk.split()
lines = []
curr = []
for w in words:
    cand = " ".join(curr + [w])
    bw = font_sub.getbbox(cand)[2] - font_sub.getbbox(cand)[0]
    if bw > 1400:
        lines.append(" ".join(curr))
        curr = [w]
    else:
        curr.append(w)
if curr:
    lines.append(" ".join(curr))

line_h = 48
tot_h = len(lines) * line_h
start_y = sub_box_y1 + (sub_box_y2 - sub_box_y1 - tot_h) // 2 + 10

for idx, line in enumerate(lines):
    b = font_sub.getbbox(line)
    lw = b[2] - b[0]
    lx = (out_w - lw) // 2
    ly = start_y + idx * line_h
    draw.text((lx + 2, ly + 2), line, font=font_sub, fill=(0, 0, 0, 220))
    col = (255, 238, 120) if idx == 0 else (235, 245, 255)
    draw.text((lx, ly), line, font=font_sub, fill=col)

os.makedirs("storage/gamemesh_podcast/debug", exist_ok=True)
img.save("storage/gamemesh_podcast/debug/test_169_sub.png")
print("16:9 test sub rendered successfully, lines:", lines)


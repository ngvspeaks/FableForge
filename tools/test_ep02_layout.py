# -*- coding: utf-8 -*-
"""
Tests and verifies the new layout for Episode 2 slides:
Dimensions:
- Left Host Card: x=35, y=160, w=340, h=520 (x_end = 375)
- Center Slide: x=400, y=110, w=1120, h=780 (x_end = 1520)
- Right Host Card: x=1545, y=160, w=340, h=520 (x_end = 1885)
- Visualizer & Timer: Bottom y=920..1050
"""

import os
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
slides_dir = os.path.join(base_dir, "slides")
host_img_dir = r"storage\aws_saa\episodes\ep01_betting_app\images"
test_dir = r"storage\aws_saa\episodes\ep02_50_mcqs\test_preview"
os.makedirs(test_dir, exist_ok=True)

mcq_file = r"storage\aws_saa\episodes\ep01_betting_app\ep01_50_mcqs_de.json"
with open(mcq_file, "r", encoding="utf-8") as f:
    mcqs = json.load(f)

# Fonts
font_cat = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
font_q = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 19)
font_opt = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
font_opt_bold = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
font_exp_h = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
font_exp = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
font_htitle = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)

sw, sh = 1120, 780

def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines = []
    curr = []
    for w in words:
        test = " ".join(curr + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines

def render_slide_pair(q):
    qid = q["id"]
    correct = q["correct"]
    pillar = q["pillar"]

    # 1. QUESTION SLIDE
    img_q = Image.new("RGBA", (sw, sh), (13, 18, 30, 255))
    draw_q = ImageDraw.Draw(img_q)
    draw_q.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=18, outline=(40, 56, 86), width=2)

    # Top category pill
    draw_q.rounded_rectangle([28, 20, 420, 52], radius=10, fill=(20, 30, 48), outline=(255, 153, 0), width=1)
    draw_q.text((42, 25), f"FRAGE {qid} / 50 • {pillar.upper()}", font=font_cat, fill=(255, 153, 0))

    # Scenario text
    q_lines = wrap_text(draw_q, q["question"], font_q, sw - 60)
    y_pos = 70
    for ln in q_lines[:4]:
        draw_q.text((32, y_pos), ln, font=font_q, fill=(255, 255, 255))
        y_pos += 26

    # 4 Options
    opt_y = max(y_pos + 15, 185)
    for opt_key in ["A", "B", "C", "D"]:
        opt_text = f"({opt_key}) {q['options'][opt_key]}"
        opt_lines = wrap_text(draw_q, opt_text, font_opt, sw - 90)
        box_h = len(opt_lines) * 23 + 16
        
        draw_q.rounded_rectangle([28, opt_y, sw - 28, opt_y + box_h], radius=8, fill=(18, 25, 42), outline=(35, 48, 76), width=1)
        for i, ol in enumerate(opt_lines):
            draw_q.text((44, opt_y + 8 + i * 23), ol, font=font_opt, fill=(200, 215, 235))
        opt_y += box_h + 8

    # Timer bar placeholder at bottom
    draw_q.rounded_rectangle([28, sh - 46, sw - 28, sh - 16], radius=8, fill=(20, 30, 48), outline=(56, 189, 248), width=1)
    draw_q.text((44, sh - 40), "⏱️ ÜBERLEGE KURZ: WELCHE ANTWORT ERFÜLLT ALLE ANFORDERUNGEN?", font=font_exp_h, fill=(56, 189, 248))

    # 2. ANSWER SLIDE
    img_a = Image.new("RGBA", (sw, sh), (13, 18, 30, 255))
    draw_a = ImageDraw.Draw(img_a)
    draw_a.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=18, outline=(16, 185, 129), width=2)

    # Top category pill
    draw_a.rounded_rectangle([28, 20, 420, 52], radius=10, fill=(20, 30, 48), outline=(16, 185, 129), width=1)
    draw_a.text((42, 25), f"FRAGE {qid} / 50 • LÖSUNG: ({correct})", font=font_cat, fill=(16, 185, 129))

    # Scenario (2 lines to keep space for explanation)
    y_pos = 70
    for ln in q_lines[:2]:
        draw_a.text((32, y_pos), ln, font=font_q, fill=(200, 215, 235))
        y_pos += 25

    # Options (Highlight the correct one!)
    opt_y = y_pos + 12
    for opt_key in ["A", "B", "C", "D"]:
        is_corr = (opt_key == correct)
        prefix = "✓ " if is_corr else "  "
        opt_text = f"{prefix}({opt_key}) {q['options'][opt_key]}"
        opt_lines = wrap_text(draw_a, opt_text, font_opt_bold if is_corr else font_opt, sw - 90)
        box_h = len(opt_lines) * 22 + 14

        bg_col = (16, 185, 129, 45) if is_corr else (16, 22, 36)
        border_col = (16, 185, 129) if is_corr else (30, 42, 66)
        text_col = (52, 211, 153) if is_corr else (130, 145, 170)
        bw = 2 if is_corr else 1

        draw_a.rounded_rectangle([28, opt_y, sw - 28, opt_y + box_h], radius=8, fill=bg_col, outline=border_col, width=bw)
        for i, ol in enumerate(opt_lines):
            draw_a.text((44, opt_y + 7 + i * 22), ol, font=font_opt_bold if is_corr else font_opt, fill=text_col)
        opt_y += box_h + 6

    # Explanation Box
    exp_h = sh - opt_y - 18
    if exp_h >= 110:
        draw_a.rounded_rectangle([28, opt_y + 6, sw - 28, sh - 16], radius=10, fill=(10, 14, 24), outline=(255, 153, 0), width=1)
        draw_a.text((42, opt_y + 14), "💡 DIE ARCHITEKTEN-ERKLÄRUNG:", font=font_exp_h, fill=(255, 153, 0))
        
        e_lines = wrap_text(draw_a, q["explanation"], font_exp, sw - 80)
        ey = opt_y + 36
        for el in e_lines[:3]:
            draw_a.text((42, ey), el, font=font_exp, fill=(230, 240, 255))
            ey += 19

        # Trap line
        t_lines = wrap_text(draw_a, f"⚠️ {q['trap']}", font_exp, sw - 80)
        if t_lines and ey < sh - 28:
            draw_a.text((42, ey + 4), t_lines[0], font=font_exp, fill=(244, 63, 94))

    return img_q, img_a

# Test-render Question 1
img_q1, img_a1 = render_slide_pair(mcqs[0])

# Assemble full 1920x1080 test frame
out_w, out_h = 1920, 1080
base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (12, 16, 26)

# Pre-render static header
pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw_base = ImageDraw.Draw(pil_base)

draw_base.rectangle([0, 0, out_w, 90], fill=(16, 22, 36))
draw_base.line([(0, 90), (out_w, 90)], fill=(34, 48, 74), width=2)
draw_base.rounded_rectangle([40, 24, 430, 66], radius=21, fill=(255, 153, 0, 40), outline=(255, 153, 0), width=2)
draw_base.text((58, 32), "⚡ AWS SAA-C03 • 50 EXAM DUMPS [DE]", font=font_badge, fill=(255, 153, 0))

header_title = "EPISODE 02: DIE 50 WICHTIGSTEN PRÜFUNGSFRAGEN"
ht_box = font_htitle.getbbox(header_title)
ht_w = ht_box[2] - ht_box[0]
draw_base.text(((out_w - ht_w)//2, 31), header_title, font=font_htitle, fill=(255, 255, 255))

draw_base.rounded_rectangle([out_w - 410, 24, out_w - 40, 66], radius=21, fill=(16, 185, 129, 40), outline=(16, 185, 129), width=2)
draw_base.text((out_w - 390, 32), "🏆 ARCHITEKTUR & PRÜFUNGSFALLEN", font=font_badge, fill=(16, 185, 129))

frame = cv2.cvtColor(np.array(pil_base), cv2.COLOR_RGB2BGR)

# Fast alpha overlay helper
def overlay_rgba(dst, src_rgba, x, y):
    h, w = src_rgba.shape[:2]
    dh, dw = dst.shape[:2]
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(dw, x + w), min(dh, y + h)
    sx1, sy1 = x1 - x, y1 - y
    sx2, sy2 = sx1 + (x2 - x1), sy1 + (y2 - y1)
    
    alpha = src_rgba[sy1:sy2, sx1:sx2, 3].astype(np.float32) / 255.0
    alpha = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
    bgr = src_rgba[sy1:sy2, sx1:sx2, :3].astype(np.float32)
    dst[y1:y2, x1:x2] = (bgr * alpha + dst[y1:y2, x1:x2].astype(np.float32) * (1.0 - alpha)).astype(np.uint8)

# Load host cards
host_c = cv2.imread(os.path.join(host_img_dir, "host_christoph_active.png"), cv2.IMREAD_UNCHANGED)
host_k = cv2.imread(os.path.join(host_img_dir, "host_katja_idle.png"), cv2.IMREAD_UNCHANGED)

# 1. Overlay Slide at center: x=400, y=110
slide_mat = cv2.cvtColor(np.array(img_q1), cv2.COLOR_RGBA2BGRA)
overlay_rgba(frame, slide_mat, 400, 110)

# 2. Overlay Left Card: x=35, y=160 (ends at 375, slide is at 400 -> 25px gap!)
overlay_rgba(frame, host_c, 35, 160)

# 3. Overlay Right Card: x=1545, y=160 (starts at 1545, slide ends at 1520 -> 25px gap!)
overlay_rgba(frame, host_k, 1545, 160)

test_out = os.path.join(test_dir, "preview_fixed_layout.jpg")
cv2.imwrite(test_out, frame)
print(f"Test frame saved successfully: {test_out}")

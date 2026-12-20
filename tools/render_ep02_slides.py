# -*- coding: utf-8 -*-
"""
Renders 100 Presentation Slides for Episode 2 (50 Real Exam Dumps):
Dimensions: 1120 x 780 px (Fits perfectly between the two host cards with 25px margin)
Output: storage/aws_saa/episodes/ep02_50_mcqs/slides/
"""

import os
import json
from PIL import Image, ImageDraw, ImageFont

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
slides_dir = os.path.join(base_dir, "slides")
os.makedirs(slides_dir, exist_ok=True)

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

for q in mcqs:
    qid = q["id"]
    correct = q["correct"]
    pillar = q["pillar"]

    # 1. QUESTION SLIDE (Neutral)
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
    opt_y = max(y_pos + 14, 185)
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

    img_q.save(os.path.join(slides_dir, f"q{qid:02d}_question.png"))

    # 2. ANSWER SLIDE (Correct option highlighted + Explanation box)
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

    img_a.save(os.path.join(slides_dir, f"q{qid:02d}_answer.png"))

print("All 100 slides re-rendered successfully with 1120x780 dimensions!")

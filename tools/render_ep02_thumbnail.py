# -*- coding: utf-8 -*-
"""
Renders 1080p High-CTR YouTube Thumbnail for AWS SAA-C03 Episode 2 (50 Real Exam Dumps):
Output: storage/aws_saa/episodes/ep02_50_mcqs/output/aws_saa_ep02_thumbnail.jpg
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
out_dir = os.path.join(base_dir, "output")
os.makedirs(out_dir, exist_ok=True)

w, h = 1920, 1080
thumb = np.zeros((h, w, 3), dtype=np.uint8)
thumb[:] = (10, 14, 22)

# Radiant gradients
yg, xg = np.ogrid[:h, :w]
d1 = np.sqrt((xg - 250)**2 + (yg - 180)**2)
glow1 = np.clip(1.0 - d1 / 750.0, 0, 1) ** 2
thumb[:, :, 0] = np.clip(thumb[:, :, 0] + glow1 * 20, 0, 255)
thumb[:, :, 1] = np.clip(thumb[:, :, 1] + glow1 * 70, 0, 255)
thumb[:, :, 2] = np.clip(thumb[:, :, 2] + glow1 * 130, 0, 255) # Orange

d2 = np.sqrt((xg - 1650)**2 + (yg - 820)**2)
glow2 = np.clip(1.0 - d2 / 850.0, 0, 1) ** 2
thumb[:, :, 0] = np.clip(thumb[:, :, 0] + glow2 * 130, 0, 255)
thumb[:, :, 1] = np.clip(thumb[:, :, 1] + glow2 * 75, 0, 255)
thumb[:, :, 2] = np.clip(thumb[:, :, 2] + glow2 * 15, 0, 255) # Cyan

pil_thumb = Image.fromarray(cv2.cvtColor(thumb, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_thumb)

# Load Fonts
font_hero = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 74)
font_big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 60)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
font_card_q = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
font_card_opt = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19)

# Outer Border
draw.rectangle([20, 20, w - 20, h - 20], outline=(16, 185, 129), width=6)

# Top Pill: AWS SAA-C03 DUMP
draw.rounded_rectangle([80, 80, 720, 155], radius=38, fill=(255, 153, 0), outline=(255, 255, 255), width=3)
draw.text((115, 94), "AWS SAA-C03 EXAM DUMP", font=font_badge, fill=(0, 0, 0))

# 100% DEUTSCH Pill
draw.rounded_rectangle([750, 80, 1120, 155], radius=38, fill=(16, 22, 36), outline=(56, 189, 248), width=3)
draw.text((785, 94), "🇩🇪 100% DEUTSCH", font=font_badge, fill=(56, 189, 248))

# Episode 02 Pill Right
draw.rounded_rectangle([1420, 80, 1840, 155], radius=38, fill=(16, 185, 129), outline=(255, 255, 255), width=3)
draw.text((1470, 94), "EPISODE 02 🎙️", font=font_badge, fill=(0, 0, 0))

# Big Hero Headline
draw.text((80, 205), "50 ECHTE PRÜFUNGSFRAGEN", font=font_hero, fill=(255, 255, 255))
draw.text((80, 295), "MIT ERKLÄRUNGEN & FALLEN", font=font_hero, fill=(16, 185, 129))

# Sub-headline
draw.text((85, 395), "⚡ DIE 5 SÄULEN DES AWS WELL-ARCHITECTED FRAMEWORKS", font=font_sub, fill=(56, 189, 248))

# Feature Box Left
draw.rounded_rectangle([80, 480, 940, 780], radius=22, fill=(16, 24, 40, 240), outline=(255, 153, 0), width=3)
draw.text((115, 510), "🎯 DAS ULTIMATIVE EXAM TRAINING", font=font_big, fill=(255, 255, 255))
draw.text((115, 600), "• SQS vs. Kinesis Data Streams (Multi-Consumer)", font=font_badge, fill=(210, 225, 245))
draw.text((115, 655), "• Aurora Multi-AZ vs. Read Replicas (DR vs Scaling)", font=font_badge, fill=(244, 63, 94))
draw.text((115, 710), "• DynamoDB ACID TransactWriteItems & DAX", font=font_badge, fill=(16, 185, 129))

# Bottom CTA Pill
draw.rounded_rectangle([80, 830, 940, 950], radius=28, fill=(255, 153, 0), outline=(255, 255, 255), width=2)
draw.text((130, 865), "🚀 100% BESTEHENS-STRATEGIE FÜR 2026", font=font_badge, fill=(0, 0, 0))

# Right Column: Realistic Exam Question Preview Card
card_x1, card_y1 = 1000, 310
card_x2, card_y2 = 1840, 890
draw.rounded_rectangle([card_x1, card_y1, card_x2, card_y2], radius=24, fill=(14, 20, 34), outline=(56, 189, 248), width=3)

# Inside Question Preview
draw.rounded_rectangle([card_x1 + 30, card_y1 + 25, card_x1 + 350, card_y1 + 65], radius=8, fill=(255, 153, 0, 40), outline=(255, 153, 0), width=1)
draw.text((card_x1 + 45, card_y1 + 32), "FRAGE 11 / 50 • DECOUPLING", font=font_card_q, fill=(255, 153, 0))

draw.text((card_x1 + 30, card_y1 + 85), "Wetten müssen strikt in der Reihenfolge ihres Eingangs verarbeitet", font=font_card_q, fill=(255, 255, 255))
draw.text((card_x1 + 30, card_y1 + 115), "werden und dürfen niemals doppelt verbucht werden.", font=font_card_q, fill=(255, 255, 255))

# Option A (Neutral)
draw.rounded_rectangle([card_x1 + 30, card_y1 + 165, card_x2 - 30, card_y1 + 225], radius=10, fill=(20, 28, 46), outline=(40, 56, 86), width=1)
draw.text((card_x1 + 50, card_y1 + 182), "(A) Amazon SQS Standard Queue", font=font_card_opt, fill=(160, 175, 200))

# Option B (CORRECT - Glowing Green!)
draw.rounded_rectangle([card_x1 + 30, card_y1 + 245, card_x2 - 30, card_y1 + 315], radius=10, fill=(16, 185, 129, 45), outline=(16, 185, 129), width=3)
draw.text((card_x1 + 50, card_y1 + 265), "✓ (B) Amazon SQS FIFO Queue (Strict Order & Exactly-Once)", font=font_card_q, fill=(52, 211, 153))

# Option C (Neutral)
draw.rounded_rectangle([card_x1 + 30, card_y1 + 335, card_x2 - 30, card_y1 + 395], radius=10, fill=(20, 28, 46), outline=(40, 56, 86), width=1)
draw.text((card_x1 + 50, card_y1 + 352), "(C) Amazon SNS Topic mit SMS Abonnenten", font=font_card_opt, fill=(160, 175, 200))

# Explanation Callout Box
draw.rounded_rectangle([card_x1 + 30, card_y1 + 420, card_x2 - 30, card_y2 - 30], radius=12, fill=(10, 15, 26), outline=(244, 63, 94), width=2)
draw.text((card_x1 + 50, card_y1 + 435), "⚠️ PRÜFUNGSFALLE AUFGEDECKT:", font=font_card_q, fill=(244, 63, 94))
draw.text((card_x1 + 50, card_y1 + 475), "Standard SQS bietet nur 'At-Least-Once' Zustellung. Bei Wetten & Zahlungen", font=font_card_opt, fill=(220, 230, 245))
draw.text((card_x1 + 50, card_y1 + 505), "drohen Doppelabbuchungen! Immer SQS FIFO wählen!", font=font_card_opt, fill=(52, 211, 153))

out_thumb = os.path.join(out_dir, "aws_saa_ep02_thumbnail.jpg")
pil_thumb.save(out_thumb, quality=95)
print(f"Episode 02 Thumbnail rendered: {out_thumb} (Size: {os.path.getsize(out_thumb)/1024:.1f} KB)")


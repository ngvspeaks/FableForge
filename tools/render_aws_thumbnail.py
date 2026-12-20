# -*- coding: utf-8 -*-
"""
Renders 1080p High-CTR YouTube Thumbnail for AWS SAA-C03 Episode 1:
Output: storage/aws_saa/episodes/ep01_betting_app/output/aws_saa_ep01_thumbnail.jpg
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base_dir = r"storage\aws_saa\episodes\ep01_betting_app"
out_dir = os.path.join(base_dir, "output")
img_dir = os.path.join(base_dir, "images")
os.makedirs(out_dir, exist_ok=True)

w, h = 1920, 1080
thumb = np.zeros((h, w, 3), dtype=np.uint8)
thumb[:] = (10, 15, 24) # Dark tech navy

# Radiant gradients
yg, xg = np.ogrid[:h, :w]
# Orange glow top-left
d1 = np.sqrt((xg - 300)**2 + (yg - 200)**2)
glow1 = np.clip(1.0 - d1 / 800.0, 0, 1) ** 2
thumb[:, :, 0] = np.clip(thumb[:, :, 0] + glow1 * 10, 0, 255)
thumb[:, :, 1] = np.clip(thumb[:, :, 1] + glow1 * 60, 0, 255)
thumb[:, :, 2] = np.clip(thumb[:, :, 2] + glow1 * 120, 0, 255)

# Cyan glow bottom-right
d2 = np.sqrt((xg - 1600)**2 + (yg - 800)**2)
glow2 = np.clip(1.0 - d2 / 900.0, 0, 1) ** 2
thumb[:, :, 0] = np.clip(thumb[:, :, 0] + glow2 * 120, 0, 255)
thumb[:, :, 1] = np.clip(thumb[:, :, 1] + glow2 * 80, 0, 255)
thumb[:, :, 2] = np.clip(thumb[:, :, 2] + glow2 * 20, 0, 255)

pil_thumb = Image.fromarray(cv2.cvtColor(thumb, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_thumb)

# Load Fonts
font_hero = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 78)
font_big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 64)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)

# Outer Border
draw.rectangle([20, 20, w - 20, h - 20], outline=(255, 153, 0), width=6)

# Top Pill: AWS SAA-C03 DUMP
draw.rounded_rectangle([80, 80, 720, 160], radius=40, fill=(255, 153, 0), outline=(255, 255, 255), width=3)
draw.text((115, 96), "AWS SAA-C03 MASTERCLASS", font=font_badge, fill=(0, 0, 0))

# German Flag / 100% DEUTSCH Pill
draw.rounded_rectangle([760, 80, 1140, 160], radius=40, fill=(16, 22, 36), outline=(56, 189, 248), width=3)
draw.text((795, 96), "🇩🇪 100% DEUTSCH", font=font_badge, fill=(56, 189, 248))

# Big Hero Headline
draw.text((80, 210), "ECHTZEIT-SPORTWETTEN", font=font_hero, fill=(255, 255, 255))
draw.text((80, 310), "HIGH-THROUGHPUT ARCHITEKTUR", font=font_hero, fill=(255, 153, 0))

# Sub-headline
draw.text((85, 420), "⚡ SQS FIFO • REDIS CACHING • DYNAMODB ACID", font=font_sub, fill=(56, 189, 248))

# Feature Box Left: 50 PRÜFUNGSFRAGEN
draw.rounded_rectangle([80, 500, 960, 780], radius=24, fill=(18, 26, 44, 240), outline=(255, 153, 0), width=3)
draw.text((120, 530), "🔥 50 ECHTE PRÜFUNGSFRAGEN", font=font_big, fill=(255, 255, 255))
draw.text((120, 620), "• Die 5 Säulen des Well-Architected Frameworks", font=font_badge, fill=(200, 215, 235))
draw.text((120, 675), "• Alle fiesen Prüfungsfallen (Traps) aufgedeckt", font=font_badge, fill=(244, 63, 94))
draw.text((120, 730), "• Authentisches deutsches IT-Fachvokabular", font=font_badge, fill=(16, 185, 129))

# Bottom Call to Action Pill
draw.rounded_rectangle([80, 840, 960, 960], radius=30, fill=(16, 185, 129), outline=(255, 255, 255), width=2)
draw.text((160, 875), "🚀 INKLUSIVE INTERAKTIVES QUIZ-TOOL", font=font_badge, fill=(0, 0, 0))

# Right Column: Visual Preview Card
slide_preview_path = os.path.join(img_dir, "slide_sqs_fifo.png")
if os.path.exists(slide_preview_path):
    slide_img = Image.open(slide_preview_path).convert("RGBA")
    # Resize to fit right side (approx 800 x 415)
    slide_resized = slide_img.resize((820, 426), Image.Resampling.LANCZOS)
    
    # Outer frame for preview
    draw.rounded_rectangle([1020, 340, 1860, 790], radius=24, fill=(14, 20, 34), outline=(56, 189, 248), width=4)
    pil_thumb.paste(slide_resized, (1030, 352), slide_resized)

# Right Top Badge: EPISODE 01
draw.rounded_rectangle([1420, 80, 1840, 160], radius=40, fill=(239, 68, 68), outline=(255, 255, 255), width=3)
draw.text((1470, 96), "EPISODE 01 🎙️", font=font_badge, fill=(255, 255, 255))

# Save
out_thumb = os.path.join(out_dir, "aws_saa_ep01_thumbnail.jpg")
pil_thumb.save(out_thumb, quality=95)
print(f"Thumbnail rendered successfully: {out_thumb} (Size: {os.path.getsize(out_thumb)/1024:.1f} KB)")


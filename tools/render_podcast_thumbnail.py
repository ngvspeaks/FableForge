# -*- coding: utf-8 -*-
"""
Generates high-CTR 1080p YouTube Thumbnail for GameMesh AI Podcast Episode 42.
Output: storage/gamemesh_podcast/output/gamemesh_podcast_thumbnail.jpg
"""

import os
from PIL import Image, ImageDraw, ImageFont

out_dir = "storage/gamemesh_podcast/output"
img_dir = "storage/gamemesh_podcast/images"
os.makedirs(out_dir, exist_ok=True)

w, h = 1920, 1080
thumb = Image.new("RGB", (w, h), (10, 14, 24))
draw = ImageDraw.Draw(thumb)

# Load fonts
font_show = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
font_title_big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 92)
font_title_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 44)
font_hook = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 28)
font_spk = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)

# Background subtle ambient glow
for r in range(400, 0, -20):
    alpha = int(25 * (1.0 - r / 400.0))
    draw.ellipse([w//2 - r, 420 - r//2, w//2 + r, 420 + r//2], fill=(245, 158, 11, alpha))

# Top Left Show Badge
draw.rounded_rectangle([70, 60, 480, 120], radius=16, fill=(239, 68, 68, 50), outline=(239, 68, 68), width=3)
draw.text((95, 72), "🔴 ZERO LATENCY • EP. 42", font=font_show, fill=(255, 255, 255))

# Top Right Duration & Format Badge
draw.rounded_rectangle([w - 430, 60, w - 70, 120], radius=16, fill=(59, 130, 246, 50), outline=(59, 130, 246), width=3)
draw.text((w - 400, 72), "🎙️ TECH DEEP DIVE", font=font_show, fill=(96, 165, 250))

# Center Big Title
title_1 = "GAMEMESH AI"
t1_box = font_title_big.getbbox(title_1)
t1_w = t1_box[2] - t1_box[0]
# Drop shadow
draw.text(((w - t1_w)//2 + 4, 214), title_1, font=font_title_big, fill=(0, 0, 0))
draw.text(((w - t1_w)//2, 210), title_1, font=font_title_big, fill=(255, 215, 60))

title_2 = "THE REAL-TIME TELEMETRY ARENA"
t2_box = font_title_sub.getbbox(title_2)
t2_w = t2_box[2] - t2_box[0]
draw.text(((w - t2_w)//2 + 2, 332), title_2, font=font_title_sub, fill=(0, 0, 0))
draw.text(((w - t2_w)//2, 330), title_2, font=font_title_sub, fill=(255, 255, 255))

# Hook Callout Box
hook_text = "⚡ What If Datadog Met Reddit for Competitive Gamers?"
hk_box = font_hook.getbbox(hook_text)
hk_w = hk_box[2] - hk_box[0]
draw.rounded_rectangle([(w - hk_w)//2 - 30, 410, (w + hk_w)//2 + 30, 480], radius=18, fill=(20, 28, 45), outline=(59, 130, 246), width=2)
draw.text(((w - hk_w)//2, 422), hook_text, font=font_hook, fill=(56, 189, 248))

# Tech Stack Badges
badges = [
    ("☕ Java 23", (234, 88, 12)),
    ("🐇 RabbitMQ", (249, 115, 22)),
    ("🌱 Spring Boot 3.4", (34, 197, 94)),
    ("🧠 Spring AI ChatClient", (168, 85, 247)),
    ("🛡️ DLQ Resilience", (14, 165, 233)),
]

bx_start = 140
for b_text, b_col in badges:
    bbox = font_badge.getbbox(b_text)
    bw = bbox[2] - bbox[0]
    draw.rounded_rectangle([bx_start, 530, bx_start + bw + 36, 586], radius=14, fill=(b_col[0], b_col[1], b_col[2], 40), outline=b_col, width=2)
    draw.text((bx_start + 18, 540), b_text, font=font_badge, fill=b_col)
    bx_start += bw + 56

# Bottom Host Badges
# Alex Left
alex_box = [160, 680, 580, 1000]
draw.rounded_rectangle(alex_box, radius=24, fill=(16, 22, 36), outline=(16, 185, 129), width=3)
draw.ellipse([370 - 70, 780 - 70, 370 + 70, 780 + 70], fill=(24, 32, 50), outline=(16, 185, 129), width=3)
draw.text((370 - 24, 780 - 36), "A", font=font_title_big, fill=(16, 185, 129))
draw.text((250, 880), "ALEX VANCE", font=font_spk, fill=(255, 255, 255))
draw.text((225, 920), "Product Strategist", font=font_badge, fill=(16, 185, 129))

# Center Architecture Feature Highlights
center_box = [620, 680, 1300, 1000]
draw.rounded_rectangle(center_box, radius=24, fill=(16, 22, 36), outline=(245, 158, 11), width=3)
draw.text((670, 720), "🔥 10,000 Events / Sec Ingestion", font=font_hook, fill=(255, 255, 255))
draw.text((670, 785), "🎯 Autonomous 1v3 Clutch Detection", font=font_hook, fill=(255, 215, 60))
draw.text((670, 850), "📢 Automated 42% Packet Loss Alerts", font=font_hook, fill=(56, 189, 248))
draw.text((670, 915), "🎥 1-Click DOM MediaRecorder Tour", font=font_hook, fill=(34, 197, 94))

# Elena Right
elena_box = [1340, 680, 1760, 1000]
draw.rounded_rectangle(elena_box, radius=24, fill=(16, 22, 36), outline=(168, 85, 247), width=3)
draw.ellipse([1550 - 70, 780 - 70, 1550 + 70, 780 + 70], fill=(24, 32, 50), outline=(168, 85, 247), width=3)
draw.text((1550 - 22, 780 - 36), "E", font=font_title_big, fill=(168, 85, 247))
draw.text((1415, 880), "ELENA ROSTOVA", font=font_spk, fill=(255, 255, 255))
draw.text((1405, 920), "Systems Architect", font=font_badge, fill=(168, 85, 247))

out_thumb = os.path.join(out_dir, "gamemesh_podcast_thumbnail.jpg")
thumb.save(out_thumb, "JPEG", quality=95)
print(f"Thumbnail rendered: {out_thumb} ({os.path.getsize(out_thumb)} bytes)")


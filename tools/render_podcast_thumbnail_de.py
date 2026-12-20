# -*- coding: utf-8 -*-
"""
Generates high-CTR 1080p German YouTube Thumbnail for GameMesh AI Podcast.
Highlights:
- GameMesh AI
- Deutsch lernen mit Tech / B2-C1 Tech Talk
- Java 23, RabbitMQ, Spring AI
Output: storage/gamemesh_podcast_de/output/gamemesh_podcast_thumbnail_de.jpg
"""

import os
from PIL import Image, ImageDraw, ImageFont

out_dir = "storage/gamemesh_podcast_de/output"
img_dir = "storage/gamemesh_podcast/images"
os.makedirs(out_dir, exist_ok=True)

w, h = 1920, 1080
thumb = Image.new("RGB", (w, h), (10, 14, 24))
draw = ImageDraw.Draw(thumb)

font_show = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
font_title_big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 90)
font_title_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 42)
font_hook = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_spk = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)

# Ambient amber/gold glow
for r in range(400, 0, -20):
    alpha = int(25 * (1.0 - r / 400.0))
    draw.ellipse([w//2 - r, 420 - r//2, w//2 + r, 420 + r//2], fill=(245, 158, 11, alpha))

# Top Left Badge (German Language & Tech Learning)
draw.rounded_rectangle([70, 60, 520, 120], radius=16, fill=(239, 68, 68, 50), outline=(239, 68, 68), width=3)
draw.text((92, 74), "🇩🇪 DEUTSCH LERNEN MIT TECH", font=font_show, fill=(255, 255, 255))

# Top Right Format Badge
draw.rounded_rectangle([w - 460, 60, w - 70, 120], radius=16, fill=(59, 130, 246, 50), outline=(59, 130, 246), width=3)
draw.text((w - 430, 74), "🎙️ B2/C1 TECH TALK", font=font_show, fill=(96, 165, 250))

# Center Big Title
title_1 = "GAMEMESH AI"
t1_box = font_title_big.getbbox(title_1)
t1_w = t1_box[2] - t1_box[0]
draw.text(((w - t1_w)//2 + 4, 214), title_1, font=font_title_big, fill=(0, 0, 0))
draw.text(((w - t1_w)//2, 210), title_1, font=font_title_big, fill=(255, 215, 60))

title_2 = "DIE TELEMETRIE-REVOLUTION IM GAMING"
t2_box = font_title_sub.getbbox(title_2)
t2_w = t2_box[2] - t2_box[0]
draw.text(((w - t2_w)//2 + 2, 332), title_2, font=font_title_sub, fill=(0, 0, 0))
draw.text(((w - t2_w)//2, 330), title_2, font=font_title_sub, fill=(255, 255, 255))

# Hook Callout Box
hook_text = "⚡ Was passiert, wenn Datadog auf Reddit trifft?"
hk_box = font_hook.getbbox(hook_text)
hk_w = hk_box[2] - hk_box[0]
draw.rounded_rectangle([(w - hk_w)//2 - 30, 410, (w + hk_w)//2 + 30, 480], radius=18, fill=(20, 28, 45), outline=(59, 130, 246), width=2)
draw.text(((w - hk_w)//2, 424), hook_text, font=font_hook, fill=(56, 189, 248))

# Tech Stack Pills
tech_items = [
    ("⚡ JAVA 23", (239, 68, 68)),
    ("🐰 RABBITMQ", (249, 115, 22)),
    ("🤖 SPRING AI", (16, 185, 129)),
    ("🛡️ DLQ RESILIENZ", (168, 85, 247))
]
total_w = sum(font_badge.getbbox(text)[2] - font_badge.getbbox(text)[0] + 50 for text, _ in tech_items) + (len(tech_items) - 1) * 20
start_x = (w - total_w) // 2

curr_x = start_x
for text, col in tech_items:
    tw = font_badge.getbbox(text)[2] - font_badge.getbbox(text)[0] + 50
    draw.rounded_rectangle([curr_x, 520, curr_x + tw, 575], radius=14, fill=(18, 25, 40), outline=col, width=2)
    draw.text((curr_x + 25, 532), text, font=font_badge, fill=col)
    curr_x += tw + 20

# Host Preview Cards at Bottom
alex_p = os.path.join(img_dir, "host_alex_active.png")
elena_p = os.path.join(img_dir, "host_elena_active.png")

if os.path.exists(alex_p) and os.path.exists(elena_p):
    im_a = Image.open(alex_p).convert("RGBA").resize((220, 310))
    im_e = Image.open(elena_p).convert("RGBA").resize((220, 310))
    thumb.paste(im_a, (160, 680), im_a)
    thumb.paste(im_e, (w - 380, 680), im_e)
    
    draw.rounded_rectangle([130, 1000, 410, 1045], radius=10, fill=(16, 21, 35), outline=(16, 185, 129), width=1)
    draw.text((145, 1010), "ALEX [Product Strategist]", font=font_spk, fill=(16, 185, 129))
    
    draw.rounded_rectangle([w - 410, 1000, w - 130, 1045], radius=10, fill=(16, 21, 35), outline=(168, 85, 247), width=1)
    draw.text((w - 395, 1010), "ELENA [Systems Architect]", font=font_spk, fill=(168, 85, 247))

# Center Learning Badge
sub_lbl = "UNTERTITEL & VOKABULAR FÜR ENTWICKLER"
sl_box = font_hook.getbbox(sub_lbl)
sl_w = sl_box[2] - sl_box[0]
draw.rounded_rectangle([(w - sl_w)//2 - 25, 830, (w + sl_w)//2 + 25, 895], radius=14, fill=(30, 41, 59, 230), outline=(245, 158, 11), width=2)
draw.text(((w - sl_w)//2, 845), sub_lbl, font=font_hook, fill=(255, 215, 60))

out_thumb = os.path.join(out_dir, "gamemesh_podcast_thumbnail_de.jpg")
thumb.save(out_thumb, "JPEG", quality=95)
print(f"German YouTube Thumbnail saved: {out_thumb} ({os.path.getsize(out_thumb)/(1024):.1f} KB)")


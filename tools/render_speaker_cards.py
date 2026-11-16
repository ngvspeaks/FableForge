# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

img_dir = "storage/gamemesh_podcast/images"
os.makedirs(img_dir, exist_ok=True)

font_name = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_role = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)

w, h = 340, 480

hosts = [
    {
        "id": "alex",
        "name": "Alex Vance",
        "role": "Product Strategist & Host",
        "color": (16, 185, 129), # Emerald green
        "avatar_icon": "🎙️",
        "bio": "Curious Tech Journalist\nEx-Esports Analyst"
    },
    {
        "id": "elena",
        "name": "Elena Rostova",
        "role": "Systems Architect & Co-Host",
        "color": (168, 85, 247), # Purple/violet
        "avatar_icon": "🎧",
        "bio": "Distributed Systems Lead\nCompetitive FPS Gamer"
    }
]

for host in hosts:
    for state in ["active", "idle"]:
        img = Image.new("RGBA", (w, h), (14, 18, 28, 255))
        draw = ImageDraw.Draw(img)

        border_col = host["color"] if state == "active" else (35, 45, 65)
        border_w = 4 if state == "active" else 2

        # Card base
        draw.rounded_rectangle([0, 0, w-1, h-1], radius=22, outline=border_col, width=border_w)

        # Status badge top-right
        if state == "active":
            status_text = "● ON AIR"
            sbox = font_badge.getbbox(status_text)
            sw = sbox[2] - sbox[0]
            draw.rounded_rectangle([w - sw - 36, 20, w - 20, 46], radius=10, fill=(host["color"][0], host["color"][1], host["color"][2], 50), outline=host["color"], width=1)
            draw.text((w - sw - 28, 24), status_text, font=font_badge, fill=host["color"])
        else:
            status_text = "○ LISTENING"
            sbox = font_badge.getbbox(status_text)
            sw = sbox[2] - sbox[0]
            draw.rounded_rectangle([w - sw - 36, 20, w - 20, 46], radius=10, fill=(25, 32, 48, 200), outline=(50, 65, 95), width=1)
            draw.text((w - sw - 28, 24), status_text, font=font_badge, fill=(130, 145, 175))

        # Avatar circle
        cx, cy, rad = w // 2, 160, 68
        if state == "active":
            # Outer glow ring
            draw.ellipse([cx - rad - 8, cy - rad - 8, cx + rad + 8, cy + rad + 8], outline=host["color"], width=3)
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(24, 32, 50, 255), outline=border_col, width=2)
        
        # Center avatar symbol / initial
        init_font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 52)
        initial = "A" if host["id"] == "alex" else "E"
        ibox = init_font.getbbox(initial)
        iw = ibox[2] - ibox[0]
        ih = ibox[3] - ibox[1]
        draw.text((cx - iw//2, cy - ih//2 - 6), initial, font=init_font, fill=host["color"] if state == "active" else (180, 195, 220))

        # Name
        nbox = font_name.getbbox(host["name"])
        nw = nbox[2] - nbox[0]
        draw.text(((w - nw)//2, 255), host["name"], font=font_name, fill=(255, 255, 255))

        # Role
        rbox = font_role.getbbox(host["role"])
        rw = rbox[2] - rbox[0]
        draw.text(((w - rw)//2, 292), host["role"], font=font_role, fill=host["color"])

        # Divider
        draw.line([(30, 332), (w - 30, 332)], fill=(35, 46, 68), width=1)

        # Bio details
        lines = host["bio"].split("\n")
        draw.text((36, 350), f"⚡ {lines[0]}", font=font_role, fill=(200, 212, 230))
        draw.text((36, 385), f"🎯 {lines[1]}", font=font_role, fill=(200, 212, 230))

        # Audio mic wave indicator at bottom
        if state == "active":
            draw.rounded_rectangle([30, h - 54, w - 30, h - 18], radius=8, fill=(host["color"][0], host["color"][1], host["color"][2], 40), outline=host["color"], width=1)
            active_lbl = "🎙️ SPEAKING NOW"
            al_box = font_badge.getbbox(active_lbl)
            al_w = al_box[2] - al_box[0]
            draw.text(((w - al_w)//2, h - 46), active_lbl, font=font_badge, fill=host["color"])
        else:
            draw.rounded_rectangle([30, h - 54, w - 30, h - 18], radius=8, fill=(20, 26, 38, 255), outline=(40, 52, 75), width=1)
            idle_lbl = "MUTED"
            il_box = font_badge.getbbox(idle_lbl)
            il_w = il_box[2] - il_box[0]
            draw.text(((w - il_w)//2, h - 46), idle_lbl, font=font_badge, fill=(110, 125, 150))

        out_fn = os.path.join(img_dir, f"host_{host['id']}_{state}.png")
        img.save(out_fn)
        print(f"Host card rendered: {out_fn}")

print("All speaker cards rendered!")


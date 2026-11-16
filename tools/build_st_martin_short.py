# -*- coding: utf-8 -*-
import os
import sys
import time
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

output_dir = "storage/st_martin/output"
os.makedirs(output_dir, exist_ok=True)

img_path = "storage/st_martin/images/laternenumzug_scene.jpg"
audio_path = "storage/st_martin/audio/st_martin_sung_master.mp3"
output_9x16 = os.path.join(output_dir, "st_martin_laternenumzug_short_9x16.mp4")

base_bgr = cv2.imread(img_path)
orig_h, orig_w = base_bgr.shape[:2]
fps = 30
duration = 58.0
total_frames = int(duration * fps)
out_w, out_h = 1080, 1920

print(f"Loaded image: {orig_w}x{orig_h}")
print(f"Pre-computing 9:16 vertical Short ({out_w}x{out_h}), {total_frames} frames...")

scale_v = out_h / orig_h
scaled_w = int(orig_w * scale_v)
scaled_h = out_h
scaled_base = cv2.resize(base_bgr, (scaled_w, scaled_h), interpolation=cv2.INTER_CUBIC)

lights_def = [
    (529 / orig_w, 599 / orig_h, 220, 40, 150, 255, 0.45, 1.8, 3.1),
    (268 / orig_w, 573 / orig_h, 200, 30, 140, 255, 0.40, 2.3, 1.4),
    (692 / orig_w, 589 / orig_h, 200, 45, 160, 255, 0.42, 1.5, 2.7),
    (1144 / orig_w, 446 / orig_h, 320, 30, 120, 255, 0.60, 3.2, 4.5),
    (982 / orig_w, 244 / orig_h, 160, 25, 100, 230, 0.35, 1.1, 2.2),
]

pre_lights = []
for lx_rel, ly_rel, r_base, gb, gg, gr, base_a, f1, f2 in lights_def:
    rad = r_base
    yg, xg = np.ogrid[-rad:rad+1, -rad:rad+1]
    d_sq = xg**2 + yg**2
    k = np.exp(-d_sq / (2.0 * (rad * 0.45)**2)).astype(np.float32)
    col_k = np.zeros((2*rad+1, 2*rad+1, 3), dtype=np.float32)
    col_k[:, :, 0] = k * gb
    col_k[:, :, 1] = k * gg
    col_k[:, :, 2] = k * gr
    pre_lights.append({
        'lx_rel': lx_rel, 'ly_rel': ly_rel, 'rad': rad,
        'kernel': col_k, 'base_a': base_a, 'f1': f1, 'f2': f2
    })

np.random.seed(2024)
sparks = []
for _ in range(65):
    sparks.append({
        'x': float(np.random.uniform(0.70, 0.92) * scaled_w),
        'y': float(np.random.uniform(0.45, 0.65) * scaled_h),
        'vx': float(np.random.uniform(-1.2, -0.4)),
        'vy': float(np.random.uniform(-2.5, -4.5)),
        'size': int(np.random.choice([3, 4, 5], p=[0.5, 0.3, 0.2])),
        'life': float(np.random.uniform(0.3, 1.0)),
        'decay': float(np.random.uniform(0.010, 0.025)),
        'color': (int(np.random.randint(20, 50)), int(np.random.randint(140, 200)), int(np.random.randint(230, 255)))
    })

subtitles_def = [
    (0.0, 10.6, "🏮 Sankt Martin Laternenumzug 🏮", "Die schönsten Laternenlieder", "zum Mitsingen ✨"),
    (10.7, 16.5, "Ich geh' mit meiner Laterne", "Ich geh' mit meiner Laterne,", "und meine Laterne mit mir. 🏮"),
    (16.5, 24.5, "Ich geh' mit meiner Laterne", "Da oben leuchten die Sterne,", "und unten leuchten wir! 🌟"),
    (24.5, 32.5, "✨ Refrain ✨", "Ein Lichtermeer zu Martins Ehr'!", "Rabimmel, rabammel, rabum! ✨"),
    (32.5, 41.5, "Strophe 2", "Der Hahn kräht, die Katze miaut!", "Rabimmel, rabammel, rabum! 🐱"),
    (41.5, 48.2, "Strophe 3", "Mein Licht ist schön, seht ihr es?", "Rabimmel, rabammel, rabum! ⭐"),
    (48.2, 54.5, "✨ Großes Finale ✨", "Mein Licht ist aus, ich geh' nach Haus!", "Rabimmel, rabammel, rabum! 🏮"),
    (54.5, 58.0, "🏮 Frohes Martinstag! 🏮", "Schönen Martinstag allerseits!", "Teilt das Martinsbrot ❤️"),
]

font_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 44)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 36)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 38)

cached_subs = []
box_x1, box_y1 = 60, 1460
box_x2, box_y2 = 1020, 1680

for start_s, end_s, header, line1, line2 in subtitles_def:
    img = Image.new('RGBA', (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=30, fill=(10, 14, 24, 225), outline=(255, 210, 80, 210), width=4)
    
    bbox1 = font_main.getbbox(line1)
    t1_w = bbox1[2] - bbox1[0]
    bbox2 = font_sub.getbbox(line2)
    t2_w = bbox2[2] - bbox2[0]

    tx1 = (out_w - t1_w) // 2
    ty1 = box_y1 + 42
    tx2 = (out_w - t2_w) // 2
    ty2 = ty1 + 62

    draw.text((tx1+3, ty1+3), line1, font=font_main, fill=(0, 0, 0, 255))
    draw.text((tx1, ty1), line1, font=font_main, fill=(255, 235, 100, 255))
    draw.text((tx2+2, ty2+2), line2, font=font_sub, fill=(0, 0, 0, 255))
    draw.text((tx2, ty2), line2, font=font_sub, fill=(255, 255, 255, 255))

    if header:
        h_bbox = font_badge.getbbox(header)
        hw = h_bbox[2] - h_bbox[0]
        hx = (out_w - hw) // 2
        hy = box_y1 - 22
        draw.text((hx+2, hy+2), header, font=font_badge, fill=(0, 0, 0, 255))
        draw.text((hx, hy), header, font=font_badge, fill=(255, 215, 60, 255))

    top_title = "🏮 MARTINSTAG 2026 🏮"
    tt_bbox = font_badge.getbbox(top_title)
    tt_w = tt_bbox[2] - tt_bbox[0]
    draw.text(((out_w - tt_w)//2 + 2, 142), top_title, font=font_badge, fill=(0, 0, 0, 255))
    draw.text(((out_w - tt_w)//2, 140), top_title, font=font_badge, fill=(255, 220, 80, 255))

    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        'start_s': start_s, 'end_s': end_s,
        'bgr': rgba[:, :, :3], 'alpha': rgba[:, :, 3].astype(np.float32) / 255.0
    })

print("9:16 Short cache built successfully!")

cmd = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", audio_path,
    "-c:v", "libx264",
    "-preset", "faster",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    output_9x16
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
start_time = time.time()

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames

    if progress < 0.15:
        p = progress / 0.15
        target_center_x = (0.75 - 0.35 * p) * scaled_w
    elif progress < 0.65:
        p = (progress - 0.15) / 0.50
        target_center_x = (0.40 + 0.05 * np.sin(p * np.pi)) * scaled_w
    elif progress < 0.85:
        p = (progress - 0.65) / 0.20
        target_center_x = (0.45 + 0.15 * p) * scaled_w
    else:
        p = (progress - 0.85) / 0.15
        target_center_x = (0.60 - 0.20 * p) * scaled_w

    x1 = int(target_center_x - out_w // 2)
    x1 = max(0, min(scaled_w - out_w, x1))
    
    frame = scaled_base[:, x1:x1+out_w].astype(np.float32)

    for l in pre_lights:
        lx_img = int(l['lx_rel'] * scaled_w) - x1
        ly_img = int(l['ly_rel'] * scaled_h)
        rad = l['rad']
        
        fx1 = max(0, lx_img - rad)
        fx2 = min(out_w, lx_img + rad + 1)
        fy1 = max(0, ly_img - rad)
        fy2 = min(out_h, ly_img + rad + 1)
        
        if fx1 < fx2 and fy1 < fy2:
            kx1 = fx1 - (lx_img - rad)
            kx2 = kx1 + (fx2 - fx1)
            ky1 = fy1 - (ly_img - rad)
            ky2 = ky1 + (fy2 - fy1)
            
            flicker = 1.0 + 0.22 * np.sin(2 * np.pi * l['f1'] * t_sec) + 0.14 * np.cos(2 * np.pi * l['f2'] * t_sec + 1.2)
            amp = max(0.08, l['base_a'] * flicker)
            frame[fy1:fy2, fx1:fx2] += l['kernel'][ky1:ky2, kx1:kx2] * amp

    frame_u8 = np.clip(frame, 0, 255).astype(np.uint8)

    for s in sparks:
        s['x'] += s['vx'] + np.sin(t_sec * 3.0 + s['y']) * 0.5
        s['y'] += s['vy']
        s['life'] -= s['decay']
        if s['life'] <= 0 or s['y'] < 0:
            s['x'] = float(np.random.uniform(0.70, 0.92) * scaled_w)
            s['y'] = float(np.random.uniform(0.45, 0.65) * scaled_h)
            s['life'] = float(np.random.uniform(0.7, 1.0))

        sx = int(s['x']) - x1
        sy = int(s['y'])
        if 0 <= sx < out_w and 0 <= sy < out_h:
            b_val = int(s['color'][0] * s['life'])
            g_val = int(s['color'][1] * s['life'])
            r_val = int(s['color'][2] * s['life'])
            cv2.circle(frame_u8, (sx, sy), int(s['size']), (b_val, g_val, r_val), -1)

    for sub in cached_subs:
        if sub['start_s'] <= t_sec < sub['end_s']:
            fade = 1.0
            if t_sec - sub['start_s'] < 0.25:
                fade = (t_sec - sub['start_s']) / 0.25
            elif sub['end_s'] - t_sec < 0.25:
                fade = (sub['end_s'] - t_sec) / 0.25
            
            a_top = (sub['alpha'][120:220, :] * fade)[:, :, None]
            frame_u8[120:220, :] = (frame_u8[120:220, :] * (1.0 - a_top) + sub['bgr'][120:220, :] * a_top).astype(np.uint8)

            a_sub = (sub['alpha'][1420:1720, :] * fade)[:, :, None]
            frame_u8[1420:1720, :] = (frame_u8[1420:1720, :] * (1.0 - a_sub) + sub['bgr'][1420:1720, :] * a_sub).astype(np.uint8)
            break

    proc.stdin.write(frame_u8.tobytes())

    if (frame_idx + 1) % 300 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_time
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Short Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"Synced 9:16 Short complete: {output_9x16} ({os.path.getsize(output_9x16)/(1024*1024):.2f} MB)")

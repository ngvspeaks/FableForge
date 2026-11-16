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
output_16x9 = os.path.join(output_dir, "st_martin_laternenumzug_16x9.mp4")

base_bgr = cv2.imread(img_path)
orig_h, orig_w = base_bgr.shape[:2]
fps = 30
duration = 58.0
total_frames = int(duration * fps)
out_w, out_h = 1920, 1080

print(f"Loaded image: {orig_w}x{orig_h}")
print(f"Rendering {total_frames} frames ({duration}s at {fps} fps) to 1920x1080...")

lights_def = [
    (529 / orig_w, 599 / orig_h, 160, 40, 150, 255, 0.45, 1.8, 3.1),
    (268 / orig_w, 573 / orig_h, 150, 30, 140, 255, 0.40, 2.3, 1.4),
    (692 / orig_w, 589 / orig_h, 150, 45, 160, 255, 0.42, 1.5, 2.7),
    (1144 / orig_w, 446 / orig_h, 240, 30, 120, 255, 0.60, 3.2, 4.5),
    (982 / orig_w, 244 / orig_h, 120, 25, 100, 230, 0.35, 1.1, 2.2),
    (439 / orig_w, 383 / orig_h, 90,  30, 120, 220, 0.30, 2.0, 3.5),
    (483 / orig_w, 370 / orig_h, 90,  30, 120, 220, 0.30, 1.7, 2.9),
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

np.random.seed(1111)
sparks = []
for _ in range(75):
    sparks.append({
        'x': float(np.random.uniform(0.75, 0.90) * orig_w),
        'y': float(np.random.uniform(0.50, 0.65) * orig_h),
        'vx': float(np.random.uniform(-0.8, -0.2)),
        'vy': float(np.random.uniform(-1.5, -3.2)),
        'size': int(np.random.choice([2, 3, 4], p=[0.6, 0.3, 0.1])),
        'life': float(np.random.uniform(0.2, 1.0)),
        'decay': float(np.random.uniform(0.008, 0.022)),
        'color': (int(np.random.randint(20, 50)), int(np.random.randint(140, 200)), int(np.random.randint(230, 255)))
    })

stars = []
for _ in range(45):
    stars.append({
        'x': float(np.random.uniform(0.05, 0.95) * orig_w),
        'y': float(np.random.uniform(0.02, 0.28) * orig_h),
        'size': int(np.random.choice([1, 2], p=[0.7, 0.3])),
        'phase': float(np.random.uniform(0, 2 * np.pi)),
        'speed': float(np.random.uniform(1.2, 3.0))
    })

# Precisely Synced Subtitles (aligned with children choir vocals)
subtitles_def = [
    (0.0, 10.6, "🏮 Sankt Martin Laternenumzug 🏮", "Die schönsten Laternenlieder zum Mitsingen ✨", "Zündet eure bunten Laternen an!"),
    (10.7, 16.5, "Ich geh' mit meiner Laterne", "Ich geh' mit meiner Laterne,", "und meine Laterne mit mir. 🏮"),
    (16.5, 24.5, "Ich geh' mit meiner Laterne", "Da oben leuchten die Sterne,", "und unten leuchten wir! 🌟"),
    (24.5, 32.5, "✨ Refrain ✨", "Ein Lichtermeer zu Martins Ehr'!", "Rabimmel, rabammel, rabum! ✨"),
    (32.5, 41.5, "Strophe 2", "Der Hahn, der kräht, die Katz' miaut,", "Rabimmel, rabammel, rabum! 🐱"),
    (41.5, 48.2, "Strophe 3", "Mein Licht ist schön, könnt ihr es sehn?", "Rabimmel, rabammel, rabum! ⭐"),
    (48.2, 54.5, "✨ Großes Finale ✨", "Mein Licht ist aus, ich geh' nach Haus!", "Rabimmel, rabammel, rabum! 🏮"),
    (54.5, 58.0, "🏮 Frohes Sankt-Martins-Fest! 🏮", "Schönen Martinstag allerseits!", "Teilt das Martinsbrot & seid füreinander da! ❤️"),
]

font_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 46)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 36)
font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 50)

cached_subs = []
box_x1, box_y1 = 160, 870
box_x2, box_y2 = 1760, 1030

for start_s, end_s, header, line1, line2 in subtitles_def:
    img = Image.new('RGBA', (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=24, fill=(12, 16, 26, 215), outline=(255, 205, 80, 200), width=3)
    
    if line2:
        bbox1 = font_main.getbbox(line1)
        t1_w = bbox1[2] - bbox1[0]
        bbox2 = font_sub.getbbox(line2)
        t2_w = bbox2[2] - bbox2[0]
        tx1 = (out_w - t1_w) // 2
        ty1 = box_y1 + 18
        tx2 = (out_w - t2_w) // 2
        ty2 = ty1 + 58

        draw.text((tx1+3, ty1+3), line1, font=font_main, fill=(0, 0, 0, 255))
        draw.text((tx1, ty1), line1, font=font_main, fill=(255, 235, 110, 255))
        draw.text((tx2+2, ty2+2), line2, font=font_sub, fill=(0, 0, 0, 255))
        draw.text((tx2, ty2), line2, font=font_sub, fill=(245, 245, 250, 255))

        if header:
            h_bbox = font_sub.getbbox(header)
            hw = h_bbox[2] - h_bbox[0]
            hx = (out_w - hw) // 2
            hy = box_y1 - 18
            draw.text((hx+2, hy+2), header, font=font_sub, fill=(0, 0, 0, 255))
            draw.text((hx, hy), header, font=font_sub, fill=(255, 215, 60, 255))
    else:
        bbox1 = font_title.getbbox(line1)
        t1_w = bbox1[2] - bbox1[0]
        tx1 = (out_w - t1_w) // 2
        ty1 = box_y1 + (box_y2 - box_y1 - (bbox1[3] - bbox1[1])) // 2 - 5
        draw.text((tx1+3, ty1+3), line1, font=font_title, fill=(0, 0, 0, 255))
        draw.text((tx1, ty1), line1, font=font_title, fill=(255, 230, 90, 255))

    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        'start_s': start_s, 'end_s': end_s,
        'bgr': rgba[:, :, :3], 'alpha': rgba[:, :, 3].astype(np.float32) / 255.0
    })

print("Synced subtitle cache ready. Encoding 16:9 full video...")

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
    output_16x9
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
start_time = time.time()

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames

    zoom = 1.00 + 0.06 * (progress ** 0.8)
    pan_x = (1.0 - progress) * 0.03
    sw = int(orig_w * zoom * (out_w / orig_w) * 1.04)
    sh = int(orig_h * zoom * (out_h / orig_h) * 1.04)
    
    cur_base = cv2.resize(base_bgr, (sw, sh), interpolation=cv2.INTER_LINEAR)
    cx = int(sw * (0.50 + pan_x))
    cy = int(sh * 0.50)
    x1 = max(0, min(sw - out_w, cx - out_w // 2))
    y1 = max(0, min(sh - out_h, cy - out_h // 2))
    frame = cur_base[y1:y1+out_h, x1:x1+out_w].astype(np.float32)

    for l in pre_lights:
        lx_img = int(l['lx_rel'] * sw) - x1
        ly_img = int(l['ly_rel'] * sh) - y1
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
        s['x'] += s['vx'] + np.sin(t_sec * 3.0 + s['y']) * 0.4
        s['y'] += s['vy']
        s['life'] -= s['decay']
        if s['life'] <= 0 or s['y'] < 0:
            s['x'] = float(np.random.uniform(0.75, 0.90) * orig_w)
            s['y'] = float(np.random.uniform(0.50, 0.65) * orig_h)
            s['life'] = float(np.random.uniform(0.7, 1.0))

        sx_frame = int(s['x'] * (sw / orig_w)) - x1
        sy_frame = int(s['y'] * (sh / orig_h)) - y1
        if 0 <= sx_frame < out_w and 0 <= sy_frame < out_h:
            b_val = int(s['color'][0] * s['life'])
            g_val = int(s['color'][1] * s['life'])
            r_val = int(s['color'][2] * s['life'])
            cv2.circle(frame_u8, (sx_frame, sy_frame), int(s['size']), (b_val, g_val, r_val), -1)

    for star in stars:
        brightness = 0.5 + 0.5 * np.sin(star['speed'] * t_sec + star['phase'])
        if brightness > 0.4:
            st_x = int(star['x'] * (sw / orig_w)) - x1
            st_y = int(star['y'] * (sh / orig_h)) - y1
            if 0 <= st_x < out_w and 0 <= st_y < out_h:
                val = int(220 * brightness)
                cv2.circle(frame_u8, (st_x, st_y), int(star['size']), (val, val, 255), -1)

    for sub in cached_subs:
        if sub['start_s'] <= t_sec < sub['end_s']:
            fade = 1.0
            if t_sec - sub['start_s'] < 0.25:
                fade = (t_sec - sub['start_s']) / 0.25
            elif sub['end_s'] - t_sec < 0.25:
                fade = (sub['end_s'] - t_sec) / 0.25
            
            sy1, sy2 = 850, 1040
            alpha = (sub['alpha'][sy1:sy2, :] * fade)[:, :, None]
            frame_u8[sy1:sy2, :] = (frame_u8[sy1:sy2, :] * (1.0 - alpha) + sub['bgr'][sy1:sy2, :] * alpha).astype(np.uint8)
            break

    proc.stdin.write(frame_u8.tobytes())

    if (frame_idx + 1) % 300 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_time
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"Synced 16:9 Video complete: {output_16x9} ({os.path.getsize(output_16x9)/(1024*1024):.2f} MB)")

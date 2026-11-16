# -*- coding: utf-8 -*-
"""
FableForge - Der Spielzeugmacher (The Toymaker)
Cinematic 16:9 Landscape Widescreen (1920x1080, Full HD) Movie Builder
"""

import os
import sys
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.join(BASE_DIR, "storage", "spielzeugmacher")
IMAGES_DIR = os.path.join(PROJECT_DIR, "images")
AUDIO_DIR = os.path.join(PROJECT_DIR, "audio")
CLIPS_DIR = os.path.join(PROJECT_DIR, "video_clips")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")

for d in [OUTPUT_DIR, CLIPS_DIR]:
    os.makedirs(d, exist_ok=True)

EURO_FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
EURO_FONT_PATH = r"C:\Windows\Fonts\segoeui.ttf"
if not os.path.exists(EURO_FONT_BOLD):
    EURO_FONT_BOLD = EURO_FONT_PATH

SCENES = [
    {
        "id": 1,
        "image": os.path.join(IMAGES_DIR, "scene_1.jpg"),
        "mixed_audio": os.path.join(AUDIO_DIR, "scene_1_mixed.aac"),
        "subs": [
            ("Er schnitzte jahrelang Figuren von Jesus für Kinder...", 0.0, 4.8),
            ("...obwohl er nie an Gott glaubte.", 4.8, 7.2),
            ("Bis eine Frage alles veränderte.", 7.2, 10.2)
        ]
    },
    {
        "id": 2,
        "image": os.path.join(IMAGES_DIR, "scene_2.jpg"),
        "mixed_audio": os.path.join(AUDIO_DIR, "scene_2_mixed.aac"),
        "subs": [
            ("Er war der beliebteste Spielzeugmacher im ganzen Tal.", 0.0, 4.2),
            ("Jedes Kind liebte seine Holzarbeiten.", 4.2, 7.5),
            ("Doch an Gott glauben? Er schüttelte nur den Kopf.", 7.5, 12.0),
            ("Es ging ihm nur um das Lächeln der Kinder.", 12.0, 16.5)
        ]
    },
    {
        "id": 3,
        "image": os.path.join(IMAGES_DIR, "scene_3.jpg"),
        "mixed_audio": os.path.join(AUDIO_DIR, "scene_3_mixed.aac"),
        "subs": [
            ("Im Dezember kam ein Fernsehteam in die Werkstatt.", 0.0, 3.2),
            ("'Sie machen so viele Figuren von Jesus...'", 3.2, 6.8),
            ("'...haben Sie jemals an IHN gedacht?'", 6.8, 10.5),
            ("Der alte Mann antwortete ehrlich: 'Nein. Niemals.'", 10.5, 14.8)
        ]
    },
    {
        "id": 4,
        "image": os.path.join(IMAGES_DIR, "scene_4.jpg"),
        "mixed_audio": os.path.join(AUDIO_DIR, "scene_4_mixed.aac"),
        "subs": [
            ("In dieser Nacht fand er keinen Schlaf...", 0.0, 3.2),
            ("Doch im Traum kam ein sanftes Licht zu ihm:", 3.2, 6.8),
            ("'Fürchte dich nicht. Du machst Kinder glücklich...'", 6.8, 10.8),
            ("'Genau in dieser Liebe zu ihnen... da bin Ich.'", 10.8, 15.2)
        ]
    }
]

def get_audio_duration(file_path):
    cmd = [FFMPEG_EXE, "-i", file_path, "-hide_banner"]
    p = subprocess.run(cmd, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="ignore")
    import re
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", p.stderr)
    if match:
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0

def render_16x9_frame(raw_img, progress, cur_sub, out_w=1920, out_h=1080):
    """
    Renders 16:9 cinematic widescreen landscape frame:
    - Smooth Ken Burns zoom and slow pan across the 1376x768 / 16:9 source
    - Elegant lower-third subtitle bar with drop shadow
    """
    h, w = raw_img.shape[:2]

    # Dynamic Ken Burns zoom (1.0 to 1.10) with subtle panning
    scale = 1.0 + 0.10 * progress
    crop_w = int(w / scale)
    crop_h = int(h / scale)
    cx = int(w * (0.5 + 0.04 * (progress - 0.5)))
    cy = int(h * (0.5 + 0.03 * (progress - 0.5)))
    x1 = max(0, min(w - crop_w, cx - crop_w // 2))
    y1 = max(0, min(h - crop_h, cy - crop_h // 2))

    cropped = raw_img[y1:y1 + crop_h, x1:x1 + crop_w]
    frame = cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

    if not cur_sub:
        return frame

    pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")

    try:
        font_sub = ImageFont.truetype(EURO_FONT_BOLD, 46)
    except:
        font_sub = ImageFont.load_default()

    s_box = font_sub.getbbox(cur_sub)
    sw, sh = s_box[2] - s_box[0], s_box[3] - s_box[1]
    card_w = min(out_w - 120, sw + 64)
    card_h = sh + 28
    cx_sub = (out_w - card_w) // 2
    cy_sub = out_h - 130

    # Cinematic semi-transparent dark rounded bar with subtle amber border
    draw.rounded_rectangle(
        [cx_sub, cy_sub, cx_sub + card_w, cy_sub + card_h],
        radius=14,
        fill=(10, 14, 22, 220),
        outline=(245, 158, 11, 200),
        width=2
    )

    lx = (out_w - sw) // 2
    ly = cy_sub + 12
    draw.text((lx + 2, ly + 2), cur_sub, font=font_sub, fill=(0, 0, 0, 255))
    draw.text((lx, ly), cur_sub, font=font_sub, fill=(255, 255, 255, 255))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

def build_16x9_scene(scene):
    s_id = scene["id"]
    duration = get_audio_duration(scene["mixed_audio"])
    print(f"[*] Rendering 16:9 Scene {s_id} (Duration: {duration:.2f}s)...")

    raw_img = cv2.imread(scene["image"])
    if raw_img is None:
        raise FileNotFoundError(f"Missing image: {scene['image']}")

    raw_video = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_raw.mp4")
    fps = 30
    total_frames = int(duration * fps)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(raw_video, fourcc, float(fps), (1920, 1080))

    for f in range(total_frames):
        prog = f / float(total_frames)
        t_sec = f / float(fps)

        active_sub = ""
        for txt, start_t, end_t in scene["subs"]:
            if start_t <= t_sec <= end_t:
                active_sub = txt
                break

        frame = render_16x9_frame(raw_img, prog, active_sub, out_w=1920, out_h=1080)
        out.write(frame)
    out.release()

    final_scene_mp4 = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_final.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-i", raw_video,
        "-i", scene["mixed_audio"],
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-shortest",
        final_scene_mp4
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print(f"[+] 16:9 Scene {s_id} ready: {final_scene_mp4}")
    return final_scene_mp4

def assemble_16x9_master(scene_files):
    concat_list = os.path.join(CLIPS_DIR, "concat_16x9.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in scene_files:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_16x9 = os.path.join(OUTPUT_DIR, "der_spielzeugmacher_de_16x9.mp4")
    print(f"\n[*] Concatenating scenes into 16:9 Cinema Master: {master_16x9}...")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list,
        "-c", "copy",
        master_16x9
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    size_mb = os.path.getsize(master_16x9) / (1024 * 1024)
    duration = get_audio_duration(master_16x9)
    print(f"\n🎉 16:9 CINEMA MASTER READY: {master_16x9}")
    print(f"📊 Resolution: 1920x1080 (16:9) | Duration: {duration:.2f}s | Size: {size_mb:.2f} MB")
    return master_16x9

def main():
    print("=" * 65)
    print("🎬 RENDERING 16:9 FULL HD CINEMATIC WIDESCREEN VERSION")
    print("=" * 65)
    scenes_16x9 = []
    for s in SCENES:
        clip = build_16x9_scene(s)
        scenes_16x9.append(clip)
    assemble_16x9_master(scenes_16x9)
    print("=" * 65)
    print("✅ 16:9 CINEMATIC VERSION COMPLETE!")
    print("=" * 65)

if __name__ == "__main__":
    main()


# -*- coding: utf-8 -*-
"""
FableForge - Tech Behind The Pipeline Showcase
Builds high-impact Tech / AI Developer videos:
- 📱 9:16 YouTube Short (1080x1920, 30fps)
- 🖥️ 16:9 Widescreen Cinema (1920x1080, 30fps)
- Fast-paced tech neural voiceover (en-US-ChristopherNeural)
- Electronic synth-wave backing track + digital whoosh SFX
- Search-optimized YouTube metadata
"""

import os
import sys
import subprocess
import asyncio
import wave
import cv2
import numpy as np
import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.join(BASE_DIR, "storage", "tech_showcase")
IMAGES_DIR = os.path.join(PROJECT_DIR, "images")
AUDIO_DIR = os.path.join(PROJECT_DIR, "audio")
CLIPS_DIR = os.path.join(PROJECT_DIR, "video_clips")
SHORTS_DIR = os.path.join(PROJECT_DIR, "shorts")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
METADATA_DIR = os.path.join(PROJECT_DIR, "metadata")

for d in [IMAGES_DIR, AUDIO_DIR, CLIPS_DIR, SHORTS_DIR, OUTPUT_DIR, METADATA_DIR]:
    os.makedirs(d, exist_ok=True)

EURO_FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
EURO_FONT_PATH = r"C:\Windows\Fonts\segoeui.ttf"
if not os.path.exists(EURO_FONT_BOLD):
    EURO_FONT_BOLD = EURO_FONT_PATH

SCENES = [
    {
        "id": 1,
        "badge": "🚀 100% LOCAL AI PIPELINE",
        "image": os.path.join(IMAGES_DIR, "split_comparison.jpg"),
        "narration": "Everyone thinks you need expensive cloud subscriptions to make 3D cinematic animations. But I built an autonomous animation pipeline running 100% locally on a budget laptop RTX 4050 GPU.",
        "subs": [
            ("Everyone thinks you need expensive cloud tools...", 0.0, 3.5),
            ("...to create cinematic 3D animations.", 3.5, 6.2),
            ("Here is my 100% local RTX 4050 pipeline!", 6.2, 9.8)
        ],
        "rate": "+6%", "pitch": "+0Hz"
    },
    {
        "id": 2,
        "badge": "⚡ 6GB VRAM OPTIMIZATION",
        "image": os.path.join(IMAGES_DIR, "architecture_overview.jpg"),
        "narration": "Here's the architecture. Using quantized FP8 models and ComfyUI's local API, the pipeline generates physical motion like spinning wheels and dynamic camera drift inside just 6GB of VRAM.",
        "subs": [
            ("Quantized FP8 models running on 6GB VRAM.", 0.0, 3.2),
            ("Generating real physical motion and camera drift...", 3.2, 7.0),
            ("...with zero paid cloud API fees!", 7.0, 10.5)
        ],
        "rate": "+5%", "pitch": "+0Hz"
    },
    {
        "id": 3,
        "badge": "💻 PYTHON ORCHESTRATION",
        "image": os.path.join(IMAGES_DIR, "code_pipeline.jpg"),
        "narration": "A Python orchestrator handles the whole flow: injecting image latents, synthesizing neural voiceovers, procedural Foley sound effects, and rendering both 9:16 Shorts and 16:9 cinema masters automatically.",
        "subs": [
            ("Python handles the entire pipeline end-to-end:", 0.0, 3.0),
            ("Neural voiceovers, Foley sound effects...", 3.0, 6.5),
            ("...and automatic dual-format video rendering!", 6.5, 10.5)
        ],
        "rate": "+6%", "pitch": "+0Hz"
    },
    {
        "id": 4,
        "badge": "🎁 FREE & OPEN SOURCE",
        "image": os.path.join(BASE_DIR, "storage", "spielzeugmacher", "images", "scene_4.jpg"),
        "narration": "The result? Unlimited 3D animations, zero monthly subscriptions, and complete creative freedom. Comment 'PIPELINE' below and I'll share the full code and workflow!",
        "subs": [
            ("Unlimited 3D animations, zero monthly fees.", 0.0, 3.2),
            ("Complete creative control on local hardware.", 3.2, 6.8),
            ("Comment 'PIPELINE' for the code & workflow!", 6.8, 10.5)
        ],
        "rate": "+5%", "pitch": "+0Hz"
    }
]

def generate_tech_backing_track(duration_sec, sr=44100):
    """Synthesize an energetic, modern electronic synth beat with digital whooshes."""
    num_samples = int(duration_sec * sr)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    audio = np.zeros(num_samples, dtype=np.float32)

    bpm = 128.0
    beat_sec = 60.0 / bpm
    total_beats = int(duration_sec / beat_sec)

    # 1. Pulsing Synth Bass (E minor: E, G, A, C)
    bass_freqs = [82.41, 98.00, 110.00, 130.81]
    for b in range(total_beats):
        t_b = b * beat_sec
        idx = int(t_b * sr)
        b_len = int(beat_sec * 0.8 * sr)
        if idx + b_len < num_samples:
            tb = np.linspace(0, beat_sec * 0.8, b_len)
            f_bass = bass_freqs[(b // 4) % len(bass_freqs)]
            env = np.exp(-tb * 6.0)
            bass_wave = 0.20 * np.sin(2 * np.pi * f_bass * tb) + 0.10 * np.sin(4 * np.pi * f_bass * tb)
            audio[idx:idx+b_len] += (bass_wave * env).astype(np.float32)

    # 2. Crisp 16th-note Hi-Hats & Kick on 1 and 3
    for b in range(total_beats):
        t_b = b * beat_sec
        idx = int(t_b * sr)

        # Kick drum on every beat
        k_len = int(0.12 * sr)
        if idx + k_len < num_samples:
            tk = np.linspace(0, 0.12, k_len)
            f_kick = 150 * np.exp(-tk * 35) + 40
            kick = 0.28 * np.sin(2 * np.pi * f_kick * tk) * np.exp(-tk * 20)
            audio[idx:idx+k_len] += kick.astype(np.float32)

        # Hi-hat on off-beats
        for sub in [0.25, 0.5, 0.75]:
            idx_sub = int((t_b + sub * beat_sec) * sr)
            h_len = int(0.04 * sr)
            if idx_sub + h_len < num_samples:
                noise = (np.random.rand(h_len) - 0.5) * 0.06
                th = np.linspace(0, 0.04, h_len)
                audio[idx_sub:idx_sub+h_len] += (noise * np.exp(-th * 80)).astype(np.float32)

    # 3. Futuristic Whooshes at scene transitions (~10s, ~21s, ~32s)
    for trans in [9.5, 20.0, 31.0]:
        idx_w = int(trans * sr)
        w_len = int(1.2 * sr)
        if idx_w + w_len < num_samples:
            tw = np.linspace(0, 1.2, w_len)
            whoosh = (np.random.rand(w_len) - 0.5) * 0.14 * np.sin(np.pi * tw / 1.2)
            audio[idx_w:idx_w+w_len] += whoosh.astype(np.float32)

    audio = np.nan_to_num(audio)
    audio = np.clip(audio, -0.85, 0.85)
    return (audio * 32767).astype(np.int16)

def get_audio_duration(file_path):
    cmd = [FFMPEG_EXE, "-i", file_path, "-hide_banner"]
    p = subprocess.run(cmd, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="ignore")
    import re
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", p.stderr)
    if match:
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0

async def synthesize_voiceover(scene):
    out_file = os.path.join(AUDIO_DIR, f"scene_{scene['id']}_voice.mp3")
    comm = edge_tts.Communicate(
        scene["narration"],
        voice="en-US-ChristopherNeural",
        rate=scene["rate"],
        pitch=scene["pitch"]
    )
    await comm.save(out_file)
    print(f" [+] Voiceover synthesized: {out_file}")
    return out_file

def render_vertical_frame(raw_img, base_bg, progress, badge_text, cur_sub, out_w=1080, out_h=1920):
    h, w = raw_img.shape[:2]
    bg_dark = base_bg.copy()

    scale = 1.0 + 0.10 * progress
    crop_w, crop_h = int(w / scale), int(h / scale)
    cx = int(w * (0.5 + 0.04 * (progress - 0.5)))
    cy = int(h * (0.5 + 0.03 * (progress - 0.5)))
    x1 = max(0, min(w - crop_w, cx - crop_w // 2))
    y1 = max(0, min(h - crop_h, cy - crop_h // 2))
    cropped = raw_img[y1:y1 + crop_h, x1:x1 + crop_w]

    fg_w = out_w - 60
    fg_h = int(fg_w * (9 / 16))
    fg_resized = cv2.resize(cropped, (fg_w, fg_h), interpolation=cv2.INTER_LINEAR)

    center_y = (out_h - fg_h) // 2 - 80
    center_x = (out_w - fg_w) // 2

    cv2.rectangle(bg_dark, (center_x - 4, center_y - 4), (center_x + fg_w + 4, center_y + fg_h + 4), (59, 130, 246), 4)
    bg_dark[center_y:center_y + fg_h, center_x:center_x + fg_w] = fg_resized

    pil_img = Image.fromarray(cv2.cvtColor(bg_dark, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")

    try:
        font_badge = ImageFont.truetype(EURO_FONT_BOLD, 46)
        font_sub = ImageFont.truetype(EURO_FONT_BOLD, 48)
        font_cta = ImageFont.truetype(EURO_FONT_PATH, 34)
    except:
        font_badge = font_sub = font_cta = ImageFont.load_default()

    # Top Pill Badge
    b_box = font_badge.getbbox(badge_text)
    bw, bh = b_box[2] - b_box[0], b_box[3] - b_box[1]
    pill_w = bw + 70
    pill_h = bh + 32
    bx = (out_w - pill_w) // 2
    by = center_y - pill_h - 60
    draw.rounded_rectangle([bx, by, bx + pill_w, by + pill_h], radius=24, fill=(15, 23, 42, 240), outline=(59, 130, 246, 240), width=3)
    draw.text(((out_w - bw) // 2, by + 16), badge_text, font=font_badge, fill=(96, 165, 250))

    # Center Subtitle Card
    if cur_sub:
        lines = []
        if len(cur_sub) > 40:
            mid = cur_sub.rfind(" ", 0, 40)
            if mid == -1: mid = 40
            lines = [cur_sub[:mid].strip(), cur_sub[mid:].strip()]
        else:
            lines = [cur_sub]

        line_bboxes = [font_sub.getbbox(l) for l in lines]
        line_widths = [b[2] - b[0] for b in line_bboxes]
        line_heights = [b[3] - b[1] for b in line_bboxes]
        max_lw = max(line_widths)
        total_lh = sum(line_heights) + (len(lines) - 1) * 14

        card_w = min(out_w - 80, max_lw + 70)
        card_h = total_lh + 44
        cx_sub = (out_w - card_w) // 2
        cy_sub = center_y + fg_h + 60

        draw.rounded_rectangle([cx_sub, cy_sub, cx_sub + card_w, cy_sub + card_h], radius=20, fill=(10, 14, 22, 240), outline=(59, 130, 246, 220), width=3)

        curr_y = cy_sub + 22
        for i, l in enumerate(lines):
            lw = line_widths[i]
            lx = (out_w - lw) // 2
            draw.text((lx + 2, curr_y + 2), l, font=font_sub, fill=(0, 0, 0, 255))
            draw.text((lx, curr_y), l, font=font_sub, fill=(255, 255, 255, 255))
            curr_y += line_heights[i] + 14

    # Bottom CTA
    cta_text = "💬 Comment 'PIPELINE' for Full Source Code!"
    c_box = font_cta.getbbox(cta_text)
    cw = c_box[2] - c_box[0]
    draw.text(((out_w - cw) // 2, out_h - 130), cta_text, font=font_cta, fill=(251, 191, 36, 240))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

def render_16x9_frame(raw_img, progress, cur_sub, out_w=1920, out_h=1080):
    h, w = raw_img.shape[:2]
    scale = 1.0 + 0.08 * progress
    crop_w = int(w / scale)
    crop_h = int(h / scale)
    cx = int(w * (0.5 + 0.03 * (progress - 0.5)))
    cy = int(h * (0.5 + 0.02 * (progress - 0.5)))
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

    draw.rounded_rectangle(
        [cx_sub, cy_sub, cx_sub + card_w, cy_sub + card_h],
        radius=14,
        fill=(10, 15, 26, 220),
        outline=(59, 130, 246, 200),
        width=2
    )

    lx = (out_w - sw) // 2
    ly = cy_sub + 12
    draw.text((lx + 2, ly + 2), cur_sub, font=font_sub, fill=(0, 0, 0, 255))
    draw.text((lx, ly), cur_sub, font=font_sub, fill=(255, 255, 255, 255))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

async def build_tech_showcase():
    print("=" * 65)
    print("🎬 BUILDING TECH SHOWCASE: 100% LOCAL RTX 4050 PIPELINE")
    print("=" * 65)

    short_scenes = []
    widescreen_scenes = []

    for sc in SCENES:
        s_id = sc["id"]
        raw_img = cv2.imread(sc["image"])
        if raw_img is None:
            raise FileNotFoundError(f"Missing image: {sc['image']}")

        # 1. Voiceover
        voice_file = await synthesize_voiceover(sc)
        duration = get_audio_duration(voice_file) + 0.5
        print(f"  ▶ Scene {s_id}: Duration {duration:.2f}s")

        # 2. Tech Backing Beat
        beat_pcm = generate_tech_backing_track(duration)
        beat_wav = os.path.join(AUDIO_DIR, f"scene_{s_id}_beat.wav")
        with wave.open(beat_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(beat_pcm.tobytes())

        # 3. Audio Mix
        mixed_audio = os.path.join(AUDIO_DIR, f"scene_{s_id}_mixed.aac")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", voice_file,
            "-i", beat_wav,
            "-filter_complex",
            "[0:a]volume=1.30[v];"
            "[1:a]volume=0.35[b];"
            "[v][b]amix=inputs=2:duration=longest[outa]",
            "-map", "[outa]",
            "-c:a", "aac",
            "-b:a", "192k",
            mixed_audio
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        # 4. Render 9:16 Short
        fps = 30
        total_frames = int(duration * fps)

        bg_resized = cv2.resize(raw_img, (1080, 1920))
        bg_blurred = cv2.GaussianBlur(bg_resized, (75, 75), 0)
        base_bg = (bg_blurred * 0.35).astype(np.uint8)

        raw_short = os.path.join(CLIPS_DIR, f"scene_{s_id}_short_raw.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out_s = cv2.VideoWriter(raw_short, fourcc, float(fps), (1080, 1920))
        for f in range(total_frames):
            prog = f / float(total_frames)
            t_sec = f / float(fps)
            active_sub = ""
            for txt, start_t, end_t in sc["subs"]:
                if start_t <= t_sec <= end_t:
                    active_sub = txt
                    break
            frame = render_vertical_frame(raw_img, base_bg, prog, sc["badge"], active_sub, out_w=1080, out_h=1920)
            out_s.write(frame)
        out_s.release()

        final_short_scene = os.path.join(CLIPS_DIR, f"scene_{s_id}_short_final.mp4")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", raw_short,
            "-i", mixed_audio,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-shortest",
            final_short_scene
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        short_scenes.append(final_short_scene)

        # 5. Render 16:9 Widescreen
        raw_16x9 = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_raw.mp4")
        out_w = cv2.VideoWriter(raw_16x9, fourcc, float(fps), (1920, 1080))
        for f in range(total_frames):
            prog = f / float(total_frames)
            t_sec = f / float(fps)
            active_sub = ""
            for txt, start_t, end_t in sc["subs"]:
                if start_t <= t_sec <= end_t:
                    active_sub = txt
                    break
            frame_16 = render_16x9_frame(raw_img, prog, active_sub, out_w=1920, out_h=1080)
            out_w.write(frame_16)
        out_w.release()

        final_16x9_scene = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_final.mp4")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", raw_16x9,
            "-i", mixed_audio,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-shortest",
            final_16x9_scene
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        widescreen_scenes.append(final_16x9_scene)

    # 6. Concat Master 9:16 Short
    concat_short = os.path.join(CLIPS_DIR, "concat_short.txt")
    with open(concat_short, "w", encoding="utf-8") as f:
        for p in short_scenes:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_short = os.path.join(SHORTS_DIR, "local_ai_pipeline_short_9x16.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_short,
        "-c", "copy",
        master_short
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # 7. Concat Master 16:9 Movie
    concat_16x9 = os.path.join(CLIPS_DIR, "concat_16x9.txt")
    with open(concat_16x9, "w", encoding="utf-8") as f:
        for p in widescreen_scenes:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_16x9 = os.path.join(OUTPUT_DIR, "local_ai_pipeline_cinema_16x9.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_16x9,
        "-c", "copy",
        master_16x9
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # 8. Posting Manifest
    manifest_path = os.path.join(METADATA_DIR, "YOUTUBE_POSTING_GUIDE_TECH.md")
    content = f"""# 🚀 YouTube Posting Guide: Local 3D Animation Pipeline (RTX 4050)

---

## 📱 1. YouTube Shorts (9:16 Vertical)
* **File:** `{master_short}`
* **Title:**
```text
I Built a 3D Pixar Animation Studio on a Laptop RTX 4050 ($0 Cloud Fees) 🚀 #AI #Python #ComfyUI #Tech
```
* **Description:**
```text
How to build an autonomous 3D animation pipeline running 100% locally on a budget laptop RTX 4050 GPU (6GB VRAM).

Zero cloud subscriptions, zero API fees. Powered by Python, quantized FP8 Stable Video Diffusion, and ComfyUI.

Comment 'PIPELINE' below and I'll send you the open-source code and workflow! 💻🔥

#AIAnimation #TextToVideo #ComfyUI #Python #MachineLearning #StableDiffusion #TechShorts #RTX4050 #GPU
```
* **Tags:**
```text
local ai animation, comfyui text to video, rtx 4050 ai, stable video diffusion tutorial, python ai pipeline, 3d animation ai local, free ai video generator, local comfyui workflow, ai developer
```

---

## 🖥️ 2. Widescreen Cinema Video (16:9 Landscape)
* **File:** `{master_16x9}`
* **Title:**
```text
Building a 100% Local 3D Animation Studio on an RTX 4050 Laptop (Zero Cloud Fees)
```
* **Description:**
```text
In this video, I break down the complete architecture of my autonomous 3D cinematic animation studio running locally on an NVIDIA GeForce RTX 4050 GPU (6GB VRAM).

Topics Covered:
- 0:00 Static Keyframes vs. GPU Temporal Motion
- 0:10 6GB VRAM Optimization with Quantized FP8 Models
- 0:21 Python Pipeline & Headless ComfyUI Orchestration
- 0:32 Automated Neural Voiceover, Foley Sound Design & Dual-Aspect Export

Drop a comment with 'PIPELINE' if you want the open-source GitHub repo!

#AI #MachineLearning #Python #ComfyUI #StableDiffusion #NVIDIA #RTX4050 #Animation
```
* **Tags:**
```text
local ai animation, comfyui tutorial, stable video diffusion, rtx 4050 machine learning, python video generation, text to video local, ai animation studio, open source ai
```
"""
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(content)

    short_mb = os.path.getsize(master_short) / (1024 * 1024)
    short_dur = get_audio_duration(master_short)
    movie_mb = os.path.getsize(master_16x9) / (1024 * 1024)
    movie_dur = get_audio_duration(master_16x9)

    print("\n" + "=" * 65)
    print("🎉 TECH SHOWCASE PRODUCTION COMPLETE!")
    print(f"📱 9:16 Short: {master_short} ({short_dur:.2f}s | {short_mb:.2f} MB)")
    print(f"🖥️ 16:9 Movie: {master_16x9} ({movie_dur:.2f}s | {movie_mb:.2f} MB)")
    print(f"📋 Metadata Manifest: {manifest_path}")
    print("=" * 65)

    return master_short, master_16x9

if __name__ == "__main__":
    asyncio.run(build_tech_showcase())


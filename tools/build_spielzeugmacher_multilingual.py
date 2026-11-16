# -*- coding: utf-8 -*-
"""
FableForge - The Toymaker (Der Spielzeugmacher) Multi-Language Engine
Generates both 9:16 YouTube Shorts and 16:9 Widescreen Cinema Movies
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
PROJECT_DIR = os.path.join(BASE_DIR, "storage", "spielzeugmacher")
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

LANG_CONFIG = {
    "en": {
        "name": "English",
        "voice": "en-US-ChristopherNeural",
        "font": EURO_FONT_BOLD,
        "cta": "❤️ Share this message • Follow for more stories",
        "title_post_shorts": "He Never Believed in God – Until HE Appeared in a Dream! 🥺✨ #Shorts #Faith #Jesus #Miracle",
        "title_post_16x9": "He Never Believed in God – Until HE Appeared in a Dream! 🥺✨ (The Toymaker) #Jesus #Faith",
        "desc_post": "He spent years carving figures of Jesus for children—even though he never believed in God. Until a reporter asked him a question that changed everything... 🥺✨\n\n'Do not be afraid. You make children happy, and you give everything for it. Right there, in that love for them... there I am.' ❤️\n\n🎬 Produced by FableForge Studio\n🎙️ English Voice: Christopher Neural\n🎵 Emotional Cinematic Piano & Strings Score + Foley SFX\n\nSubscribe for more uplifting Christian animated stories! 🙏\n\n#Shorts #Jesus #Faith #Miracles #ChristianAnimation #Hope #Love #BibleStories #Christmas",
        "tags": "the toymaker, christian stories, faith in god, jesus christ, dream miracle, uplifting stories, touching animated story, 3d bible animation, christian shorts, heartwarming story",
        "scenes": [
            {
                "id": 1,
                "badge": "✨ THE TRUE STORY ✨",
                "narration": "He spent years carving figures of Jesus for children—even though he never believed in God. Until a reporter asked him a question that changed everything.",
                "subs": [
                    ("He spent years carving figures of Jesus for children...", 0.0, 4.2),
                    ("...even though he never believed in God.", 4.2, 6.8),
                    ("Until one question changed everything.", 6.8, 9.8)
                ],
                "rate": "+2%", "pitch": "+0Hz"
            },
            {
                "id": 2,
                "badge": "🎄 THE SMILE OF A CHILD",
                "narration": "He was the most beloved toy maker in the entire valley. Every child loved his woodwork. But when asked if he prayed or believed in God, he only shook his head. He cared only for the children's smiles, nothing else.",
                "subs": [
                    ("He was the most beloved toymaker in the valley.", 0.0, 3.8),
                    ("Every child loved his woodwork.", 3.8, 6.5),
                    ("Pray or believe? He only shook his head.", 6.5, 10.8),
                    ("He cared only for the children's smiles.", 10.8, 14.8)
                ],
                "rate": "+2%", "pitch": "+0Hz"
            },
            {
                "id": 3,
                "badge": "🎙️ THE TURNING POINT",
                "narration": "In December, a television crew came. The reporter asked directly: 'You make so many figures of Jesus... have you ever thought of HIM?' The old man answered honestly: 'No. Never.'",
                "subs": [
                    ("In December, a TV crew came to his workshop.", 0.0, 3.0),
                    ("'You make so many figures of Jesus...'", 3.0, 6.2),
                    ("'...have you ever thought of HIM?'", 6.2, 9.5),
                    ("The old man answered honestly: 'No. Never.'", 9.5, 13.8)
                ],
                "rate": "+2%", "pitch": "-1Hz"
            },
            {
                "id": 4,
                "badge": "✨ THE DREAM ENCOUNTER ✨",
                "narration": "That night, he found no sleep. But in a dream, a gentle light came to him and said: 'Do not be afraid. You make children happy, and you give everything for it. Right there, in that love for them... there I am.'",
                "subs": [
                    ("That night, he found no sleep...", 0.0, 2.8),
                    ("In a dream, a gentle light appeared:", 2.8, 5.8),
                    ("'Do not be afraid. You make children happy...'", 5.8, 9.8),
                    ("'Right there, in that love for them... there I am.'", 9.8, 14.5)
                ],
                "rate": "+0%", "pitch": "+0Hz"
            }
        ]
    }
}

def generate_scene_sfx(scene_id, duration_sec, sr=44100):
    num_samples = int(duration_sec * sr)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    audio = np.zeros(num_samples, dtype=np.float32)

    if scene_id == 1:
        for scrape_t in [0.8, 3.2, 5.5, 7.8]:
            idx = int(scrape_t * sr)
            scrape_len = int(0.4 * sr)
            if idx + scrape_len < num_samples:
                noise = (np.random.rand(scrape_len) - 0.5) * 0.15
                t_sc = np.linspace(0, 1, scrape_len)
                env = np.sin(np.pi * t_sc)
                audio[idx:idx+scrape_len] += (noise * env).astype(np.float32)
        crackle = (np.random.rand(num_samples) - 0.5) * 0.03
        audio += crackle.astype(np.float32)

    elif scene_id == 2:
        for bell_t in [0.5, 2.8, 5.2, 8.0, 11.5, 14.0]:
            idx = int(bell_t * sr)
            bell_len = int(1.2 * sr)
            if idx + bell_len < num_samples:
                tb = np.linspace(0, 1.2, bell_len)
                bell_wave = 0.06 * np.sin(2 * np.pi * 1760.0 * tb) * np.exp(-tb * 3.5)
                audio[idx:idx+bell_len] += bell_wave.astype(np.float32)

    elif scene_id == 3:
        tick_interval = 0.8
        for b in range(int(duration_sec / tick_interval)):
            idx = int(b * tick_interval * sr)
            tick_len = int(0.04 * sr)
            if idx + tick_len < num_samples:
                tt = np.linspace(0, 0.04, tick_len)
                tick = 0.05 * np.sin(2 * np.pi * 1200 * tt) * np.exp(-tt * 100)
                audio[idx:idx+tick_len] += tick.astype(np.float32)

    elif scene_id == 4:
        shimmer_start = int(2.8 * sr)
        if shimmer_start < num_samples:
            ts = np.linspace(0, duration_sec - 2.8, num_samples - shimmer_start)
            c_wave = (
                0.09 * np.sin(2 * np.pi * 528.0 * ts) +
                0.06 * np.sin(2 * np.pi * 792.0 * ts) +
                0.04 * np.sin(2 * np.pi * 1056.0 * ts)
            ) * (1.0 - np.exp(-ts * 0.8))
            audio[shimmer_start:] += c_wave.astype(np.float32)

    audio = np.nan_to_num(audio)
    audio = np.clip(audio, -0.9, 0.9)
    return (audio * 32767).astype(np.int16)

def generate_emotional_score(duration_sec, scene_id, sr=44100):
    num_samples = int(duration_sec * sr)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    audio = np.zeros(num_samples, dtype=np.float32)

    freq_maps = {
        1: [293.66, 220.00, 246.94, 196.00],
        2: [196.00, 293.66, 164.81, 261.63],
        3: [246.94, 185.00, 196.00, 220.00],
        4: [293.66, 392.00, 440.00, 587.33]
    }
    base_freqs = freq_maps.get(scene_id, freq_maps[1])
    bar_sec = 3.5

    for i, base_f in enumerate(base_freqs):
        t_start = i * bar_sec
        idx = int(t_start * sr)
        bar_len = int(bar_sec * sr)
        if idx < num_samples:
            cur_len = min(bar_len, num_samples - idx)
            tb = np.linspace(0, cur_len / sr, cur_len)
            env = np.maximum(0.0, np.sin(np.pi * tb / max(1e-5, (cur_len / sr)))) ** 0.5
            chord_wave = (
                0.12 * np.sin(2 * np.pi * base_f * tb) +
                0.08 * np.sin(2 * np.pi * (base_f * 1.5) * tb) +
                0.05 * np.sin(2 * np.pi * (base_f * 2.0) * tb)
            ) * env
            audio[idx:idx+cur_len] += chord_wave.astype(np.float32)

    audio += (0.05 * np.sin(2 * np.pi * 73.42 * t)).astype(np.float32)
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

async def synthesize_voiceover(scene, lang="en"):
    cfg = LANG_CONFIG[lang]
    out_file = os.path.join(AUDIO_DIR, f"scene_{scene['id']}_voice_{lang}.mp3")
    comm = edge_tts.Communicate(
        scene["narration"],
        voice=cfg["voice"],
        rate=scene["rate"],
        pitch=scene["pitch"]
    )
    await comm.save(out_file)
    print(f" [+] Voiceover ({lang}): {out_file}")
    return out_file

def render_vertical_frame(raw_img, base_bg, progress, badge_text, cur_sub, cta_text, out_w=1080, out_h=1920):
    h, w = raw_img.shape[:2]
    bg_dark = base_bg.copy()

    scale = 1.0 + 0.12 * progress
    crop_w, crop_h = int(w / scale), int(h / scale)
    cx = int(w * (0.5 + 0.05 * (progress - 0.5)))
    cy = int(h * (0.5 + 0.04 * (progress - 0.5)))
    x1 = max(0, min(w - crop_w, cx - crop_w // 2))
    y1 = max(0, min(h - crop_h, cy - crop_h // 2))
    cropped = raw_img[y1:y1 + crop_h, x1:x1 + crop_w]

    fg_w = out_w - 60
    fg_h = int(fg_w * (9 / 16))
    fg_resized = cv2.resize(cropped, (fg_w, fg_h), interpolation=cv2.INTER_LINEAR)

    center_y = (out_h - fg_h) // 2 - 80
    center_x = (out_w - fg_w) // 2

    cv2.rectangle(bg_dark, (center_x - 4, center_y - 4), (center_x + fg_w + 4, center_y + fg_h + 4), (245, 158, 11), 4)
    bg_dark[center_y:center_y + fg_h, center_x:center_x + fg_w] = fg_resized

    pil_img = Image.fromarray(cv2.cvtColor(bg_dark, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")

    try:
        font_badge = ImageFont.truetype(EURO_FONT_BOLD, 46)
        font_sub = ImageFont.truetype(EURO_FONT_BOLD, 48)
        font_cta = ImageFont.truetype(EURO_FONT_PATH, 34)
    except:
        font_badge = font_sub = font_cta = ImageFont.load_default()

    # Badge Pill
    b_box = font_badge.getbbox(badge_text)
    bw, bh = b_box[2] - b_box[0], b_box[3] - b_box[1]
    pill_w = bw + 70
    pill_h = bh + 32
    bx = (out_w - pill_w) // 2
    by = center_y - pill_h - 60
    draw.rounded_rectangle([bx, by, bx + pill_w, by + pill_h], radius=24, fill=(15, 18, 28, 240), outline=(245, 158, 11, 240), width=3)
    draw.text(((out_w - bw) // 2, by + 16), badge_text, font=font_badge, fill=(255, 215, 0))

    # Subtitle Card
    if cur_sub:
        lines = []
        if len(cur_sub) > 42:
            mid = cur_sub.rfind(" ", 0, 42)
            if mid == -1:
                mid = 42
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

        draw.rounded_rectangle([cx_sub, cy_sub, cx_sub + card_w, cy_sub + card_h], radius=20, fill=(10, 14, 22, 240), outline=(245, 158, 11, 220), width=3)

        curr_y = cy_sub + 22
        for i, l in enumerate(lines):
            lw = line_widths[i]
            lx = (out_w - lw) // 2
            draw.text((lx + 2, curr_y + 2), l, font=font_sub, fill=(0, 0, 0, 255))
            draw.text((lx, curr_y), l, font=font_sub, fill=(255, 255, 255, 255))
            curr_y += line_heights[i] + 14

    # Bottom CTA
    c_box = font_cta.getbbox(cta_text)
    cw = c_box[2] - c_box[0]
    draw.text(((out_w - cw) // 2, out_h - 130), cta_text, font=font_cta, fill=(251, 191, 36, 230))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

def render_16x9_frame(raw_img, progress, cur_sub, out_w=1920, out_h=1080):
    h, w = raw_img.shape[:2]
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

async def build_language_package(lang="en"):
    cfg = LANG_CONFIG[lang]
    print("\n" + "=" * 65)
    print(f"🎬 BUILDING THE TOYMAKER — {cfg['name'].upper()} MASTER SUITE")
    print("=" * 65)

    short_scenes = []
    widescreen_scenes = []

    for sc in cfg["scenes"]:
        s_id = sc["id"]
        img_path = os.path.join(IMAGES_DIR, f"scene_{s_id}.jpg")
        raw_img = cv2.imread(img_path)
        if raw_img is None:
            raise FileNotFoundError(f"Missing keyframe: {img_path}")

        # 1. Synthesize Voice
        voice_file = await synthesize_voiceover(sc, lang=lang)
        duration = get_audio_duration(voice_file) + 0.6
        print(f"  ▶ Scene {s_id}: Duration {duration:.2f}s")

        # 2. SFX & Score
        sfx_pcm = generate_scene_sfx(s_id, duration)
        sfx_wav = os.path.join(AUDIO_DIR, f"scene_{s_id}_sfx_{lang}.wav")
        with wave.open(sfx_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(sfx_pcm.tobytes())

        score_pcm = generate_emotional_score(duration, s_id)
        score_wav = os.path.join(AUDIO_DIR, f"scene_{s_id}_score_{lang}.wav")
        with wave.open(score_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(score_pcm.tobytes())

        # 3. Audio Mix
        mixed_audio = os.path.join(AUDIO_DIR, f"scene_{s_id}_mixed_{lang}.aac")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", voice_file,
            "-i", sfx_wav,
            "-i", score_wav,
            "-filter_complex",
            "[0:a]volume=1.25[v];"
            "[1:a]volume=0.35[s];"
            "[2:a]volume=0.45[m];"
            "[v][s][m]amix=inputs=3:duration=longest[outa]",
            "-map", "[outa]",
            "-c:a", "aac",
            "-b:a", "192k",
            mixed_audio
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        # 4. Render 9:16 Vertical Video
        fps = 30
        total_frames = int(duration * fps)

        bg_resized = cv2.resize(raw_img, (1080, 1920))
        bg_blurred = cv2.GaussianBlur(bg_resized, (75, 75), 0)
        base_bg = (bg_blurred * 0.35).astype(np.uint8)

        raw_short = os.path.join(CLIPS_DIR, f"scene_{s_id}_short_{lang}_raw.mp4")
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
            frame = render_vertical_frame(raw_img, base_bg, prog, sc["badge"], active_sub, cfg["cta"], out_w=1080, out_h=1920)
            out_s.write(frame)
        out_s.release()

        final_short_scene = os.path.join(CLIPS_DIR, f"scene_{s_id}_short_{lang}_final.mp4")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", raw_short,
            "-i", mixed_audio,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-shortest",
            final_short_scene
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        short_scenes.append(final_short_scene)

        # 5. Render 16:9 Landscape Video
        raw_16x9 = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_{lang}_raw.mp4")
        out_widescreen = cv2.VideoWriter(raw_16x9, fourcc, float(fps), (1920, 1080))
        for f in range(total_frames):
            prog = f / float(total_frames)
            t_sec = f / float(fps)
            active_sub = ""
            for txt, start_t, end_t in sc["subs"]:
                if start_t <= t_sec <= end_t:
                    active_sub = txt
                    break
            frame_16 = render_16x9_frame(raw_img, prog, active_sub, out_w=1920, out_h=1080)
            out_widescreen.write(frame_16)
        out_widescreen.release()

        final_16x9_scene = os.path.join(CLIPS_DIR, f"scene_{s_id}_16x9_{lang}_final.mp4")
        subprocess.run([
            FFMPEG_EXE, "-y",
            "-i", raw_16x9,
            "-i", mixed_audio,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-shortest",
            final_16x9_scene
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        widescreen_scenes.append(final_16x9_scene)

    # 6. Concatenate 9:16 Short
    concat_short = os.path.join(CLIPS_DIR, f"concat_short_{lang}.txt")
    with open(concat_short, "w", encoding="utf-8") as f:
        for p in short_scenes:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_short = os.path.join(SHORTS_DIR, f"the_toymaker_short_{lang}_9x16.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_short,
        "-c", "copy",
        master_short
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # 7. Concatenate 16:9 Widescreen Movie
    concat_16x9 = os.path.join(CLIPS_DIR, f"concat_16x9_{lang}.txt")
    with open(concat_16x9, "w", encoding="utf-8") as f:
        for p in widescreen_scenes:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_16x9 = os.path.join(OUTPUT_DIR, f"the_toymaker_{lang}_16x9.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_16x9,
        "-c", "copy",
        master_16x9
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # 8. Posting Manifest
    manifest_path = os.path.join(METADATA_DIR, f"YOUTUBE_POSTING_GUIDE_{lang.upper()}.md")
    content = f"""# 🎬 YouTube Posting Guide: The Toymaker ({cfg['name']})

---

## 📱 1. YouTube Shorts (9:16)
* **File:** `{master_short}`
* **Title:**
```text
{cfg['title_post_shorts']}
```
* **Description:**
```text
{cfg['desc_post']}
```
* **Tags:**
```text
{cfg['tags']}
```

---

## 🖥️ 2. Widescreen Cinema Video (16:9)
* **File:** `{master_16x9}`
* **Title:**
```text
{cfg['title_post_16x9']}
```
* **Description:**
```text
{cfg['desc_post']}
```
* **Tags:**
```text
{cfg['tags']}
```
"""
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(content)

    short_mb = os.path.getsize(master_short) / (1024 * 1024)
    short_dur = get_audio_duration(master_short)
    movie_mb = os.path.getsize(master_16x9) / (1024 * 1024)
    movie_dur = get_audio_duration(master_16x9)

    print("\n" + "=" * 65)
    print(f"🎉 {cfg['name'].upper()} MASTER SUITE READY!")
    print(f"📱 9:16 Short: {master_short} ({short_dur:.2f}s | {short_mb:.2f} MB)")
    print(f"🖥️ 16:9 Movie: {master_16x9} ({movie_dur:.2f}s | {movie_mb:.2f} MB)")
    print(f"📋 Metadata Manifest: {manifest_path}")
    print("=" * 65)

    return master_short, master_16x9

if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    asyncio.run(build_language_package(lang))

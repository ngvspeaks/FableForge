# -*- coding: utf-8 -*-
"""
FableForge - Der Spielzeugmacher (The Toymaker)
Viral YouTube Shorts / Reels Generator (German Master)
Produces high-impact 9:16 vertical video (1080x1920, 30fps) with:
- Ambient blurred background + gold-bordered center frame with Ken Burns zoom & panning
- Heartfelt German voiceover (de-DE-ConradNeural)
- Emotional orchestral acoustic soundtrack + Foley sound effects
- Dynamic high-visibility badges and highlighted subtitle cards
- Generates YouTube Studio Posting Guide with title, description, and hashtags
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
SHORTS_DIR = os.path.join(PROJECT_DIR, "shorts")
METADATA_DIR = os.path.join(PROJECT_DIR, "metadata")

for d in [IMAGES_DIR, AUDIO_DIR, SHORTS_DIR, METADATA_DIR]:
    os.makedirs(d, exist_ok=True)

EURO_FONT_PATH = r"C:\Windows\Fonts\segoeui.ttf"
EURO_FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(EURO_FONT_BOLD):
    EURO_FONT_BOLD = EURO_FONT_PATH

SCENES_CONFIG = [
    {
        "id": 1,
        "image": os.path.join(IMAGES_DIR, "scene_1.jpg"),
        "badge": "✨ DIE WAHRE GESCHICHTE ✨",
        "narration": "Er schnitzte jahrelang Figuren von Jesus für Kinder – obwohl er nie an Gott glaubte. Bis ein Reporter ihm eine Frage stellte, die alles veränderte.",
        "subs": [
            ("Er schnitzte jahrelang Figuren von Jesus für Kinder...", 0.0, 4.8),
            ("...obwohl er nie an Gott glaubte.", 4.8, 7.2),
            ("Bis eine Frage alles veränderte.", 7.2, 10.2)
        ],
        "rate": "+2%",
        "pitch": "+0Hz"
    },
    {
        "id": 2,
        "image": os.path.join(IMAGES_DIR, "scene_2.jpg"),
        "badge": "🎄 DAS LÄCHELN DER KINDER",
        "narration": "Er war der beliebteste Spielzeugmacher im ganzen Tal. Jedes Kind liebte seine Holzarbeiten. Doch wenn man ihn fragte, ob er bete oder an Gott glaube, schüttelte er nur den Kopf. Es ging ihm um das Lächeln der Kinder, um nichts anderes.",
        "subs": [
            ("Er war der beliebteste Spielzeugmacher im ganzen Tal.", 0.0, 4.2),
            ("Jedes Kind liebte seine Holzarbeiten.", 4.2, 7.5),
            ("Doch an Gott glauben? Er schüttelte nur den Kopf.", 7.5, 12.0),
            ("Es ging ihm nur um das Lächeln der Kinder.", 12.0, 16.5)
        ],
        "rate": "+3%",
        "pitch": "+0Hz"
    },
    {
        "id": 3,
        "image": os.path.join(IMAGES_DIR, "scene_3.jpg"),
        "badge": "🎙️ DIE EINE FRAGE",
        "narration": "Im Dezember kam ein Fernsehteam. Der Reporter fragte direkt: 'Sie machen so viele Figuren von Jesus... haben Sie jemals an IHN gedacht?' Der alte Mann antwortete ehrlich: 'Nein. Niemals.'",
        "subs": [
            ("Im Dezember kam ein Fernsehteam.", 0.0, 3.2),
            ("'Sie machen so viele Figuren von Jesus...'", 3.2, 6.8),
            ("'...haben Sie jemals an IHN gedacht?'", 6.8, 10.5),
            ("Der alte Mann antwortete ehrlich: 'Nein. Niemals.'", 10.5, 14.8)
        ],
        "rate": "+2%",
        "pitch": "-1Hz"
    },
    {
        "id": 4,
        "image": os.path.join(IMAGES_DIR, "scene_4.jpg"),
        "badge": "✨ DAS WUNDER IM TRAUM ✨",
        "narration": "In dieser Nacht fand er keinen Schlaf. Doch im Traum kam ein sanftes Licht zu ihm und sagte: 'Fürchte dich nicht. Du machst Kinder glücklich, und du gibst alles dafür. Genau in dieser Liebe zu ihnen... da bin Ich.'",
        "subs": [
            ("In dieser Nacht fand er keinen Schlaf...", 0.0, 3.2),
            ("Doch im Traum kam ein sanftes Licht:", 3.2, 6.8),
            ("'Fürchte dich nicht. Du machst Kinder glücklich...'", 6.8, 10.8),
            ("'Genau in dieser Liebe zu ihnen... da bin Ich.'", 10.8, 15.2)
        ],
        "rate": "+0%",
        "pitch": "+0Hz"
    }
]

def generate_scene_sfx(scene_id, duration_sec, sr=44100):
    """Generate thematic Foley sound effects tailored to each scene."""
    num_samples = int(duration_sec * sr)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    audio = np.zeros(num_samples, dtype=np.float32)

    if scene_id == 1:
        # Woodcarving chisel scrapes + gentle fireplace crackle
        # Carving scrape bursts every 2 seconds
        for scrape_t in [0.8, 3.2, 5.5, 7.8]:
            idx = int(scrape_t * sr)
            scrape_len = int(0.4 * sr)
            if idx + scrape_len < num_samples:
                noise = (np.random.rand(scrape_len) - 0.5) * 0.15
                t_sc = np.linspace(0, 1, scrape_len)
                env = np.sin(np.pi * t_sc)
                audio[idx:idx+scrape_len] += (noise * env).astype(np.float32)
        # Fireplace subtle pink crackle
        crackle = (np.random.rand(num_samples) - 0.5) * 0.03
        audio += crackle.astype(np.float32)

    elif scene_id == 2:
        # Cheerful distant Christmas market chimes & soft bells
        for bell_t in [0.5, 2.8, 5.2, 8.0, 11.5, 14.0]:
            idx = int(bell_t * sr)
            bell_len = int(1.2 * sr)
            if idx + bell_len < num_samples:
                tb = np.linspace(0, 1.2, bell_len)
                bell_wave = 0.06 * np.sin(2 * np.pi * 1760.0 * tb) * np.exp(-tb * 3.5)
                audio[idx:idx+bell_len] += bell_wave.astype(np.float32)

    elif scene_id == 3:
        # Quiet workshop room tone + soft ticking clock in background
        tick_interval = 0.8
        for b in range(int(duration_sec / tick_interval)):
            idx = int(b * tick_interval * sr)
            tick_len = int(0.04 * sr)
            if idx + tick_len < num_samples:
                tt = np.linspace(0, 0.04, tick_len)
                tick = 0.05 * np.sin(2 * np.pi * 1200 * tt) * np.exp(-tt * 100)
                audio[idx:idx+tick_len] += tick.astype(np.float32)

    elif scene_id == 4:
        # Deep night warmth transitioning into a glowing celestial chime & angelic shimmer
        shimmer_start = int(3.0 * sr)
        if shimmer_start < num_samples:
            ts = np.linspace(0, duration_sec - 3.0, num_samples - shimmer_start)
            # Golden celestial harmonies (528Hz Solfeggio frequency + fifths)
            c_wave = (
                0.09 * np.sin(2 * np.pi * 528.0 * ts) +
                0.06 * np.sin(2 * np.pi * 792.0 * ts) +
                0.04 * np.sin(2 * np.pi * 1056.0 * ts)
            ) * (1.0 - np.exp(-ts * 0.8))
            audio[shimmer_start:] += c_wave.astype(np.float32)

    audio = np.clip(audio, -0.9, 0.9)
    return (audio * 32767).astype(np.int16)

def generate_emotional_score(duration_sec, scene_id, sr=44100):
    """Generate a warm, emotional acoustic piano/strings cinematic backing track."""
    num_samples = int(duration_sec * sr)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)
    audio = np.zeros(num_samples, dtype=np.float32)

    # Chord progressions depending on scene mood
    # Scene 1: Warm reflective (D - A - Bm - G)
    # Scene 2: Cheerful storytelling (G - D - Em - C)
    # Scene 3: Poignant dramatic (Bm - F#m - G - A)
    # Scene 4: Transcendent, heavenly peace (D - G - A - D in rich warm octaves)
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
            
            # Warm acoustic piano tone (fundamental + gentle harmonics)
            chord_wave = (
                0.12 * np.sin(2 * np.pi * base_f * tb) +
                0.08 * np.sin(2 * np.pi * (base_f * 1.5) * tb) +
                0.05 * np.sin(2 * np.pi * (base_f * 2.0) * tb)
            ) * env
            audio[idx:idx+cur_len] += chord_wave.astype(np.float32)

    # Warm cello sub-bass pad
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

async def synthesize_voiceover(scene):
    out_file = os.path.join(AUDIO_DIR, f"scene_{scene['id']}_voice_de.mp3")
    comm = edge_tts.Communicate(
        scene["narration"],
        voice="de-DE-ConradNeural",
        rate=scene["rate"],
        pitch=scene["pitch"]
    )
    await comm.save(out_file)
    print(f" [+] Voiceover synthesized: {out_file}")
    return out_file

def render_vertical_frame(raw_img, base_bg, progress, badge_text, cur_sub, out_w=1080, out_h=1920):
    """
    Renders high-retention 9:16 vertical short layout:
    - Cinematic blurred background with gentle warmth
    - 16:9 gold-bordered center frame with Ken Burns zoom & panning
    - Elegant top badge pill
    - High-contrast highlighted subtitle box
    - Bottom subtle CTA
    """
    h, w = raw_img.shape[:2]

    # 1. Background: Fast copy of precomputed ambient filler
    bg_dark = base_bg.copy()

    # 2. Center 16:9 Frame with dynamic Ken Burns zoom & pan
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

    # Elegant gold border around center frame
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

    # Top Pill Badge
    b_box = font_badge.getbbox(badge_text)
    bw, bh = b_box[2] - b_box[0], b_box[3] - b_box[1]
    pill_w = bw + 70
    pill_h = bh + 32
    bx = (out_w - pill_w) // 2
    by = center_y - pill_h - 60
    draw.rounded_rectangle([bx, by, bx + pill_w, by + pill_h], radius=24, fill=(15, 18, 28, 240), outline=(245, 158, 11, 240), width=3)
    draw.text(((out_w - bw) // 2, by + 16), badge_text, font=font_badge, fill=(255, 215, 0))

    # Center Subtitle Card (Multi-line support if long)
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
            # Drop shadow
            draw.text((lx + 2, curr_y + 2), l, font=font_sub, fill=(0, 0, 0, 255))
            # Text fill
            draw.text((lx, curr_y), l, font=font_sub, fill=(255, 255, 255, 255))
            curr_y += line_heights[i] + 14

    # Bottom Call to Action
    cta_text = "❤️ Teilt diese Botschaft • Folgt für mehr Geschichten"
    c_box = font_cta.getbbox(cta_text)
    cw = c_box[2] - c_box[0]
    draw.text(((out_w - cw) // 2, out_h - 130), cta_text, font=font_cta, fill=(251, 191, 36, 230))

    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

def render_scene_video(scene, voice_file):
    s_id = scene["id"]
    duration = get_audio_duration(voice_file) + 0.6
    print(f"\n[*] Rendering Scene {s_id} (Duration: {duration:.2f}s)...")

    # 1. Generate SFX & Musical Score
    sfx_pcm = generate_scene_sfx(s_id, duration)
    sfx_wav = os.path.join(AUDIO_DIR, f"scene_{s_id}_sfx.wav")
    with wave.open(sfx_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(sfx_pcm.tobytes())

    score_pcm = generate_emotional_score(duration, s_id)
    score_wav = os.path.join(AUDIO_DIR, f"scene_{s_id}_score.wav")
    with wave.open(score_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(score_pcm.tobytes())

    # 2. Mix Voiceover + SFX + Score
    mixed_audio = os.path.join(AUDIO_DIR, f"scene_{s_id}_mixed.aac")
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

    # 3. Render Video Frames
    raw_video = os.path.join(PROJECT_DIR, "video_clips", f"scene_{s_id}_raw.mp4")
    fps = 30
    total_frames = int(duration * fps)
    raw_img = cv2.imread(scene["image"])
    if raw_img is None:
        raise FileNotFoundError(f"Scene image missing: {scene['image']}")

    # Precompute blurred ambient background once per scene for 20x speed
    bg_resized = cv2.resize(raw_img, (1080, 1920))
    bg_blurred = cv2.GaussianBlur(bg_resized, (75, 75), 0)
    base_bg = (bg_blurred * 0.35).astype(np.uint8)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(raw_video, fourcc, float(fps), (1080, 1920))

    for f in range(total_frames):
        prog = f / float(total_frames)
        t_sec = f / float(fps)
        
        # Determine active subtitle
        active_sub = ""
        for txt, start_t, end_t in scene["subs"]:
            if start_t <= t_sec <= end_t:
                active_sub = txt
                break

        frame = render_vertical_frame(raw_img, base_bg, prog, scene["badge"], active_sub, out_w=1080, out_h=1920)
        out.write(frame)
    out.release()

    # 4. Mux Scene Video & Audio
    final_scene_mp4 = os.path.join(PROJECT_DIR, "video_clips", f"scene_{s_id}_final.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-i", raw_video,
        "-i", mixed_audio,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-shortest",
        final_scene_mp4
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print(f"[+] Scene {s_id} rendered: {final_scene_mp4}")
    return final_scene_mp4

def assemble_master_short(scene_files):
    """Concatenate scenes into master YouTube Short."""
    concat_list = os.path.join(PROJECT_DIR, "video_clips", "concat_list.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in scene_files:
            f.write(f"file '{os.path.abspath(p)}'\n")

    master_short = os.path.join(SHORTS_DIR, "der_spielzeugmacher_short_de_9x16.mp4")
    print(f"\n[*] Concatenating scenes into Master Short: {master_short}...")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list,
        "-c", "copy",
        master_short
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    size_mb = os.path.getsize(master_short) / (1024 * 1024)
    duration = get_audio_duration(master_short)
    print(f"\n🎉 MASTER GERMAN SHORT READY: {master_short}")
    print(f"📊 Duration: {duration:.2f}s | File Size: {size_mb:.2f} MB")
    return master_short

def generate_youtube_posting_manifest():
    """Generates complete, SEO-optimized YouTube copy-paste metadata."""
    manifest_file = os.path.join(METADATA_DIR, "YOUTUBE_POSTING_GUIDE_DE.md")
    content = """# 🎬 YouTube Shorts Posting Guide: "Der Spielzeugmacher" (German)

Everything you need to copy-paste directly into YouTube Studio today!

---

### 🎯 Video Asset
* **File Path:** `storage/spielzeugmacher/shorts/der_spielzeugmacher_short_de_9x16.mp4`
* **Resolution:** 1080 × 1920 (Vertical 9:16 Full HD)
* **Audio:** German Conrad Neural Voice + Cinematic Emotional Score & SFX
* **Style:** 3D Pixar Cinematic Animation

---

### 📌 1. YouTube Shorts Title (Kopieren & Einfügen)
```text
Er glaubte nie an Gott – bis ER ihm im Traum erschien! 🥺✨ #Shorts #Glaube #Wunder #Jesus
```

---

### 📝 2. Description / Videobeschreibung (Kopieren & Einfügen)
```text
Er schnitzte jahrelang Figuren von Jesus für Kinder – obwohl er selbst nie an Gott glaubte. Bis ein Reporter ihm eine Frage stellte, die alles veränderte... 🥺✨

„Fürchte dich nicht. Du machst Kinder glücklich, und du gibst alles dafür. Genau in dieser Liebe zu ihnen... da bin Ich.“ ❤️

Lass ein Like da und abonniere für mehr herzerwärmende Geschichten des Glaubens! 🙏

#Shorts #Glaube #Jesus #Hoffnung #BibelGeschichten #Wunder #Weihnachten #Liebe #ChristlicheAnimation #Kinderfreude
```

---

### 🏷️ 3. Tags (Direkt in das „Tags“-Feld einfügen)
```text
der spielzeugmacher, christliche geschichten, glaube an gott, jesus christus, wunder im traum, christliche kurzgeschichten, berührende geschichte, christliche animation deutsch, weihnachtsgeschichte, liebe und hoffnung, jesus begegnung, glaube hoffnung liebe
```

---

### ⚙️ 4. Empfohlene Einstellungen in YouTube Studio:
* **Zielgruppe:** Für alle geeignet (nicht speziell als „Nur für Kinder“ markieren, damit die Kommentare aktiv bleiben und der virale Shorts-Algorithmus greift).
* **Kategorie:** Film & Animation / Menschen & Blogs
* **Sprache des Videos:** Deutsch
"""
    with open(manifest_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[+] Posting manifest saved: {manifest_file}")

async def main():
    print("=" * 65)
    print("🎬 STARTING DER SPIELZEUGMACHER SHORT PRODUCTION (GERMAN)")
    print("=" * 65)

    scene_files = []
    for scene in SCENES_CONFIG:
        voice_file = await synthesize_voiceover(scene)
        scene_mp4 = render_scene_video(scene, voice_file)
        scene_files.append(scene_mp4)

    master_short = assemble_master_short(scene_files)
    generate_youtube_posting_manifest()
    print("=" * 65)
    print("✅ PRODUCTION COMPLETED SUCCESSFULLY!")
    print("=" * 65)

if __name__ == "__main__":
    asyncio.run(main())

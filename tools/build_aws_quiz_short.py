# -*- coding: utf-8 -*-
"""
AWS SAA-C03 Quiz Short Builder  (9:16, 1080x1920, 30fps)
Produces one punchy vertical Short per quiz question:
  - Hook screen (2s) → Question (8s) → 5s countdown → Answer reveal (8s) → CTA (5s)
  Total: ~28 seconds per Short

Usage:
    python tools/build_aws_quiz_short.py --quiz 1
    python tools/build_aws_quiz_short.py --quiz 2
    python tools/build_aws_quiz_short.py --quiz 3
    python tools/build_aws_quiz_short.py --all

Output: storage/aws_saa/shorts/aws_quiz_short_N.mp4
"""

import os, sys, argparse, asyncio, subprocess, math, textwrap
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

try:
    import edge_tts
except ImportError:
    print("edge-tts not installed. Run: pip install edge-tts")
    sys.exit(1)

sys.stdout.reconfigure(encoding="utf-8")
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR   = "storage/aws_saa/shorts"
AUDIO_DIR = "storage/aws_saa/shorts/audio"
os.makedirs(OUT_DIR,   exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# ── Fonts ──────────────────────────────────────────────────────────────────────
FONT_BOLD  = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG   = "C:/Windows/Fonts/arial.ttf"
FONT_SEG   = "C:/Windows/Fonts/segoeuib.ttf"

def load_font(path, size):
    try:    return ImageFont.truetype(path, size)
    except: return ImageFont.load_default()

# ── Brand colors ───────────────────────────────────────────────────────────────
BG_DARK       = (15,  20,  40)       # deep navy
ORANGE        = (255, 153,  0)       # AWS orange
WHITE         = (255, 255, 255)
YELLOW        = (255, 220,   0)
GREEN_CORRECT = ( 50, 200,  80)
RED_WRONG     = (220,  50,  50)
BLUE_CARD     = ( 25,  40,  80)
GREY_TEXT     = (180, 180, 200)

W, H = 1080, 1920
FPS  = 30

# ── Quiz content (3 questions from ep02 SAA-C03 MCQs) ─────────────────────────
QUIZ_DATA = [
    {
        "id": 1,
        "hook": "90% fail this AWS question! 🔥",
        "question": "A company stores customer data in Amazon S3. They need to ensure objects are encrypted at rest using keys that THEY manage. Which solution meets this requirement?",
        "options": {
            "A": "SSE-S3 (Server-Side Encryption with S3-managed keys)",
            "B": "SSE-KMS (AWS KMS with customer managed key)",
            "C": "SSE-C (Server-Side Encryption with Customer-Provided Keys)",
            "D": "Client-Side Encryption with a local key",
        },
        "correct": "C",
        "explanation": "SSE-C lets YOU provide and manage the encryption key. S3 encrypts with it but never stores it. KMS is AWS-managed. SSE-S3 is fully AWS-managed.",
        "topic": "S3 Encryption",
        "cta_line1": "50 real exam questions in my",
        "cta_line2": "AWS SAA-C03 video! 👆",
    },
    {
        "id": 2,
        "hook": "AWS Exam Trap! Can you spot it? 🎯",
        "question": "An application runs on EC2 instances in a private subnet. It needs to download software updates from the internet WITHOUT exposing the instances to inbound internet traffic. What should you use?",
        "options": {
            "A": "Internet Gateway attached to the private subnet",
            "B": "NAT Gateway in the PUBLIC subnet",
            "C": "VPC Peering with a public VPC",
            "D": "Egress-Only Internet Gateway",
        },
        "correct": "B",
        "explanation": "NAT Gateway in the PUBLIC subnet allows outbound internet for private EC2s. Egress-Only IGW is for IPv6. Internet Gateways don't go in private subnets.",
        "topic": "VPC & NAT Gateway",
        "cta_line1": "Master all VPC concepts in my",
        "cta_line2": "full AWS SAA-C03 video! 👆",
    },
    {
        "id": 3,
        "hook": "Most cloud engineers get THIS wrong! 😱",
        "question": "A startup needs a managed relational database that scales storage automatically and provides high availability across multiple AZs with minimal administrative overhead. Which AWS service fits best?",
        "options": {
            "A": "Amazon RDS with Multi-AZ deployment",
            "B": "Amazon Aurora with Multi-AZ",
            "C": "Amazon DynamoDB Global Tables",
            "D": "Amazon Redshift with RA3 nodes",
        },
        "correct": "B",
        "explanation": "Aurora auto-scales storage from 10GB to 128TB, is 5x faster than MySQL, and built-in Multi-AZ. RDS needs manual storage scaling. DynamoDB is NoSQL. Redshift is for analytics.",
        "topic": "RDS vs Aurora",
        "cta_line1": "50 real exam questions in my",
        "cta_line2": "AWS SAA-C03 video! 👆",
    },
]

# ── TTS voices ────────────────────────────────────────────────────────────────
VOICE_HOST = "de-DE-ConradNeural"   # German male host reads question
VOICE_ANSW = "de-DE-KatjaNeural"    # German female reads answer

# ── Text rendering helpers ─────────────────────────────────────────────────────
def pil_to_cv(img):
    return cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)

def wrap_text(text, font, max_w, draw):
    """Word-wrap text to fit max_w pixels."""
    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_w and line:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))
    return lines

def draw_text_centered(draw, text, font, y, color, img_w, max_w=None, shadow=True):
    """Draw centered text with optional shadow."""
    if max_w:
        lines = wrap_text(text, font, max_w, draw)
    else:
        lines = [text]
    line_h = draw.textbbox((0, 0), "Ag", font=font)[3] + 6
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = (img_w - tw) // 2
        cur_y = y + i * line_h
        if shadow:
            draw.text((x+2, cur_y+2), line, font=font, fill=(0,0,0,180))
        draw.text((x, cur_y), line, font=font, fill=color)
    return len(lines) * line_h

def draw_rounded_rect(draw, xy, radius=20, fill=None, outline=None, width=2):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)

# ── Frame builders ────────────────────────────────────────────────────────────

def make_base_frame():
    img = Image.new("RGBA", (W, H), (*BG_DARK, 255))
    draw = ImageDraw.Draw(img)
    # subtle gradient overlay
    for y in range(H):
        alpha = int(30 * (y / H))
        draw.line([(0, y), (W, y)], fill=(30, 60, 120, alpha))
    # AWS-style top bar
    draw.rectangle([(0, 0), (W, 8)], fill=(*ORANGE, 255))
    return img, draw

def make_hook_frame(quiz, progress=1.0):
    """Screen 1: big hook text + topic badge"""
    img, draw = make_base_frame()
    # Topic badge
    badge_font = load_font(FONT_BOLD, 32)
    topic_text = f"#{quiz['topic'].replace(' ', '').replace('&', 'and')}"
    draw_rounded_rect(draw, [W//2-200, 120, W//2+200, 175], radius=24, fill=(*ORANGE, 220))
    draw_text_centered(draw, topic_text, badge_font, 130, WHITE, W, shadow=False)

    # AWS certification logo text
    logo_font = load_font(FONT_BOLD, 38)
    draw_text_centered(draw, "AWS SAA-C03 🏆", logo_font, 210, (*ORANGE, 255), W)

    # Hook headline
    hook_font = load_font(FONT_BOLD, 76)
    hook_y = H // 2 - 200
    lines = wrap_text(quiz["hook"], hook_font, W - 100, draw)
    lh = 90
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=hook_font)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        y = hook_y + i * lh
        draw.text((x+3, y+3), line, font=hook_font, fill=(0, 0, 0, 160))
        draw.text((x, y), line, font=hook_font, fill=(*YELLOW, 255))

    # Animated countdown circle (flash effect)
    if progress < 1.0:
        pulse = int(255 * abs(math.sin(progress * math.pi * 3)))
        draw.ellipse([(W//2-80, H-350), (W//2+80, H-190)], outline=(*ORANGE, pulse), width=5)
        num_font = load_font(FONT_BOLD, 80)
        draw_text_centered(draw, "?", num_font, H-330, (*WHITE, pulse), W, shadow=False)

    return pil_to_cv(img)

def make_question_frame(quiz, progress=0.0):
    """Screen 2: Question text + answer options"""
    img, draw = make_base_frame()

    # Topic label at top
    t_font = load_font(FONT_BOLD, 34)
    draw_text_centered(draw, f"🎯 {quiz['topic']}", t_font, 30, (*ORANGE, 255), W)

    # Question box
    q_font = load_font(FONT_BOLD, 42)
    q_text = quiz["question"]
    q_lines = wrap_text(q_text, q_font, W - 80, draw)
    q_line_h = 52
    q_total_h = len(q_lines) * q_line_h + 40
    q_top = 100

    draw_rounded_rect(draw, [30, q_top, W-30, q_top + q_total_h + 20], radius=18,
                      fill=(*BLUE_CARD, 240), outline=(*ORANGE, 200), width=2)
    for i, line in enumerate(q_lines):
        bbox = draw.textbbox((0, 0), line, font=q_font)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        draw.text((x, q_top + 20 + i * q_line_h), line, font=q_font, fill=(*WHITE, 255))

    # Answer options
    opt_font = load_font(FONT_BOLD, 38)
    opt_small = load_font(FONT_REG, 34)
    opt_start_y = q_top + q_total_h + 50
    opt_gap = 10
    opt_w = W - 60

    for key, val in quiz["options"].items():
        opt_lines = wrap_text(val, opt_small, opt_w - 90, draw)
        opt_h = max(70, len(opt_lines) * 42 + 20)
        # fade-in effect per option
        opt_alpha = min(255, int(255 * (progress * 4 - list(quiz["options"].keys()).index(key))))
        opt_alpha = max(0, opt_alpha)

        draw_rounded_rect(draw, [30, opt_start_y, 30 + opt_w, opt_start_y + opt_h],
                          radius=14, fill=(*BLUE_CARD, opt_alpha), outline=(*GREY_TEXT, opt_alpha), width=1)
        # Key letter
        draw.text((52, opt_start_y + opt_h//2 - 20), key, font=opt_font, fill=(*ORANGE, 255))
        draw.line([(95, opt_start_y+10), (95, opt_start_y+opt_h-10)], fill=(*ORANGE, 100), width=2)
        # Option text
        for li, ol in enumerate(opt_lines):
            draw.text((110, opt_start_y + 12 + li * 42), ol, font=opt_small, fill=(*WHITE, 255))

        opt_start_y += opt_h + opt_gap

    # Progress bar at bottom
    bar_w = int((W - 60) * progress)
    draw.rectangle([(30, H-60), (30+bar_w, H-40)], fill=(*ORANGE, 200))
    draw.rectangle([(30, H-60), (W-30, H-40)], outline=(*ORANGE, 100), width=1)
    p_font = load_font(FONT_REG, 28)
    draw_text_centered(draw, "⏳ Think carefully...", p_font, H-100, (*GREY_TEXT, 255), W, shadow=False)

    return pil_to_cv(img)

def make_countdown_frame(quiz, count):
    """Screen 3: countdown circle"""
    img, draw = make_base_frame()
    t_font = load_font(FONT_BOLD, 42)
    draw_text_centered(draw, f"🎯 {quiz['topic']}", t_font, 60, (*ORANGE, 255), W)
    draw_text_centered(draw, "Time's up! Answer:", t_font, 130, (*WHITE, 255), W)

    # Big countdown number
    num_font = load_font(FONT_BOLD, 260)
    cx, cy = W//2, H//2
    r = 220
    # Ring
    angle = int(360 * (count / 5))
    for thickness in range(20, 0, -1):
        draw.arc([(cx-r+thickness, cy-r+thickness),
                  (cx+r-thickness, cy+r-thickness)],
                 start=-90, end=-90 + angle,
                 fill=(*ORANGE, int(255 * thickness/20)), width=1)
    # Center circle
    draw.ellipse([(cx-r, cy-r), (cx+r, cy+r)], outline=(*ORANGE, 60), width=8)
    bbox = draw.textbbox((0, 0), str(count), font=num_font)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    draw.text(((W-tw)//2, cy-th//2-20), str(count), font=num_font, fill=(*YELLOW, 255))

    q_mini_font = load_font(FONT_REG, 32)
    draw_text_centered(draw, f"Question #{quiz['id']} of 50", q_mini_font, H-120, (*GREY_TEXT, 255), W, shadow=False)
    return pil_to_cv(img)

def make_answer_frame(quiz, progress=0.0):
    """Screen 4: Correct answer + explanation"""
    img, draw = make_base_frame()

    # Header
    hdr_font = load_font(FONT_BOLD, 52)
    draw_text_centered(draw, "✅ Correct Answer!", hdr_font, 40, (*GREEN_CORRECT, 255), W)

    # Correct option highlighted
    opt_font_big = load_font(FONT_BOLD, 60)
    correct_key = quiz["correct"]
    correct_text = quiz["options"][correct_key]
    draw_rounded_rect(draw, [30, 130, W-30, 230], radius=18, fill=(*GREEN_CORRECT, 60), outline=(*GREEN_CORRECT, 200), width=3)
    draw_text_centered(draw, f"{correct_key}  —  {correct_key}", opt_font_big, 148, (*GREEN_CORRECT, 255), W, shadow=False)

    # Answer text
    ans_font = load_font(FONT_BOLD, 44)
    ans_lines = wrap_text(correct_text, ans_font, W - 80, draw)
    ans_y = 250
    for line in ans_lines:
        draw_text_centered(draw, line, ans_font, ans_y, (*WHITE, 255), W)
        ans_y += 54

    # Explanation box
    exp_y = ans_y + 30
    exp_font = load_font(FONT_REG, 36)
    exp_lines = wrap_text(quiz["explanation"], exp_font, W - 100, draw)
    exp_total = len(exp_lines) * 46 + 40
    draw_rounded_rect(draw, [30, exp_y, W-30, exp_y + exp_total], radius=16,
                      fill=(*BLUE_CARD, 220), outline=(*ORANGE, 150), width=2)
    exp_title_font = load_font(FONT_BOLD, 32)
    draw.text((52, exp_y + 10), "💡 Explanation:", font=exp_title_font, fill=(*ORANGE, 255))
    for i, line in enumerate(exp_lines):
        draw.text((50, exp_y + 48 + i * 46), line, font=exp_font, fill=(*GREY_TEXT, 255))

    # Option comparison (wrong options greyed out)
    comp_y = exp_y + exp_total + 30
    opt_sm = load_font(FONT_REG, 32)
    for key, val in quiz["options"].items():
        col = GREEN_CORRECT if key == correct_key else RED_WRONG
        indicator = "✅" if key == correct_key else "❌"
        line_text = f"{indicator} {key}: {val[:55]}{'...' if len(val)>55 else ''}"
        draw.text((40, comp_y), line_text, font=opt_sm, fill=(*col, 255))
        comp_y += 44

    return pil_to_cv(img)

def make_cta_frame(quiz, progress=0.0):
    """Screen 5: CTA — subscribe + link to full video"""
    img, draw = make_base_frame()

    # Big arrow pointing up (YouTube places link above)
    arr_font = load_font(FONT_BOLD, 160)
    draw_text_centered(draw, "👆", arr_font, 80, (*WHITE, 255), W, shadow=False)

    main_font = load_font(FONT_BOLD, 62)
    draw_text_centered(draw, quiz["cta_line1"], main_font, 320, (*WHITE, 255), W)
    draw_text_centered(draw, quiz["cta_line2"], main_font, 395, (*ORANGE, 255), W)

    # Subscribe box
    sub_y = 530
    draw_rounded_rect(draw, [80, sub_y, W-80, sub_y+100], radius=24,
                      fill=(*ORANGE, 230), outline=None)
    sub_font = load_font(FONT_BOLD, 52)
    draw_text_centered(draw, "🔔 SUBSCRIBE", sub_font, sub_y+22, (*WHITE, 255), W, shadow=False)

    # Stats teaser
    stat_font = load_font(FONT_BOLD, 44)
    draw_text_centered(draw, "50 Real SAA-C03 Exam Questions", stat_font, 680, (*GREY_TEXT, 255), W)
    draw_text_centered(draw, "explained in German 🇩🇪", stat_font, 730, (*GREY_TEXT, 255), W)

    # Hashtags
    tag_font = load_font(FONT_REG, 34)
    draw_text_centered(draw, "#AWSCertification #SAAC03 #CloudComputing", tag_font, H-180, (*ORANGE, 180), W)
    draw_text_centered(draw, "#AWS #CloudEngineer #AWSExam", tag_font, H-135, (*ORANGE, 150), W)

    return pil_to_cv(img)

# ── TTS audio generation ───────────────────────────────────────────────────────

async def generate_tts(text, voice, out_path):
    comm = edge_tts.Communicate(text, voice, rate="+10%", volume="+10%")
    await comm.save(out_path)
    print(f"  TTS saved: {out_path}")

def gen_audio_for_quiz(quiz):
    """Generate hook + question + answer narration audio files."""
    q_id = quiz["id"]
    audio_out = {}

    # Hook narration (German)
    hook_text_de = f"Kannst du diese AWS Frage beantworten? Thema: {quiz['topic']}."
    hook_path = os.path.join(AUDIO_DIR, f"quiz{q_id}_hook.mp3")
    asyncio.run(generate_tts(hook_text_de, VOICE_HOST, hook_path))
    audio_out["hook"] = hook_path

    # Question narration
    q_path = os.path.join(AUDIO_DIR, f"quiz{q_id}_question.mp3")
    q_text_de = quiz["question"] + " — Option A: " + quiz["options"]["A"] + \
                " — Option B: " + quiz["options"]["B"] + \
                " — Option C: " + quiz["options"]["C"] + \
                " — Option D: " + quiz["options"]["D"]
    asyncio.run(generate_tts(q_text_de, VOICE_HOST, q_path))
    audio_out["question"] = q_path

    # Answer narration
    a_path = os.path.join(AUDIO_DIR, f"quiz{q_id}_answer.mp3")
    a_text_de = (f"Die richtige Antwort ist {quiz['correct']}. {quiz['explanation']}")
    asyncio.run(generate_tts(a_text_de, VOICE_ANSW, a_path))
    audio_out["answer"] = a_path

    # CTA narration
    cta_path = os.path.join(AUDIO_DIR, f"quiz{q_id}_cta.mp3")
    cta_text_de = "Schau dir mein komplettes AWS Video an — 50 echte Prüfungsfragen mit Erklärungen! Jetzt abonnieren nicht vergessen!"
    asyncio.run(generate_tts(cta_text_de, VOICE_HOST, cta_path))
    audio_out["cta"] = cta_path

    return audio_out

def get_audio_duration(path):
    """Return duration in seconds of an audio file."""
    result = subprocess.run(
        [ffmpeg, "-i", path],
        stderr=subprocess.PIPE, stdout=subprocess.PIPE
    )
    output = result.stderr.decode("utf-8", errors="replace")
    for line in output.split("\n"):
        if "Duration:" in line:
            dur_str = line.strip().split("Duration:")[1].split(",")[0].strip()
            h, m, s = dur_str.split(":")
            return float(h)*3600 + float(m)*60 + float(s)
    return 5.0

def concat_audio_files(paths, out_path):
    """Concatenate audio MP3 files using ffmpeg concat filter."""
    inputs = []
    for p in paths:
        inputs += ["-i", p]
    n = len(paths)
    filter_complex = "".join([f"[{i}:a]" for i in range(n)]) + f"concat=n={n}:v=0:a=1[outa]"
    cmd = [ffmpeg, "-y"] + inputs + [
        "-filter_complex", filter_complex,
        "-map", "[outa]",
        "-ar", "44100", "-ac", "2",
        out_path
    ]
    subprocess.run(cmd, check=True)

def add_silence(duration_s, out_path):
    """Generate a silence MP3 of given duration."""
    cmd = [ffmpeg, "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo",
           "-t", str(duration_s), "-q:a", "9", "-acodec", "libmp3lame", out_path]
    subprocess.run(cmd, check=True)

# ── Video render ───────────────────────────────────────────────────────────────

def build_quiz_short(quiz):
    q_id = quiz["id"]
    print(f"\n=== Building AWS Quiz Short #{q_id}: {quiz['topic']} ===")

    # 1. Generate TTS audio
    print("Generating TTS audio...")
    audio = gen_audio_for_quiz(quiz)

    # Measure durations
    dur_hook = max(get_audio_duration(audio["hook"]), 2.0)
    dur_q    = max(get_audio_duration(audio["question"]), 8.0)
    dur_ans  = max(get_audio_duration(audio["answer"]), 7.0)
    dur_cta  = max(get_audio_duration(audio["cta"]), 4.0)

    # Pad with silence
    sil_hook = os.path.join(AUDIO_DIR, f"quiz{q_id}_sil_hook.mp3")
    sil_cd   = os.path.join(AUDIO_DIR, f"quiz{q_id}_sil_cd.mp3")
    add_silence(0.5, sil_hook)
    add_silence(5.0, sil_cd)   # 5-second countdown silence

    # Concat: hook | 0.5s | question | countdown 5s | answer | cta
    all_audio = [audio["hook"], sil_hook, audio["question"], sil_cd, audio["answer"], audio["cta"]]
    master_audio = os.path.join(AUDIO_DIR, f"quiz{q_id}_master.mp3")
    print("Concatenating audio...")
    concat_audio_files(all_audio, master_audio)

    # Segment timing
    t_hook_start  = 0.0
    t_hook_end    = dur_hook + 0.5
    t_q_start     = t_hook_end
    t_q_end       = t_q_start + dur_q
    t_cd_start    = t_q_end
    t_cd_end      = t_cd_start + 5.0
    t_ans_start   = t_cd_end
    t_ans_end     = t_ans_start + dur_ans
    t_cta_start   = t_ans_end
    t_cta_end     = t_cta_start + dur_cta

    total_dur = t_cta_end
    total_frames = int(total_dur * FPS) + 1

    print(f"Timeline: hook={t_hook_end:.1f}s | question until {t_q_end:.1f}s | "
          f"countdown until {t_cd_end:.1f}s | answer until {t_ans_end:.1f}s | "
          f"cta until {t_cta_end:.1f}s | total={total_dur:.1f}s")

    # 2. Render video frames to temp raw video
    raw_video = os.path.join(AUDIO_DIR, f"quiz{q_id}_raw.avi")
    out_mp4   = os.path.join(OUT_DIR, f"aws_quiz_short_{q_id}.mp4")

    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    writer = cv2.VideoWriter(raw_video, fourcc, FPS, (W, H))

    print(f"Rendering {total_frames} frames...")
    for fi in range(total_frames):
        t = fi / FPS

        if t < t_hook_end:
            p = (t - t_hook_start) / max(t_hook_end - t_hook_start, 0.01)
            frame = make_hook_frame(quiz, progress=p)

        elif t < t_q_end:
            p = (t - t_q_start) / max(t_q_end - t_q_start, 0.01)
            frame = make_question_frame(quiz, progress=p)

        elif t < t_cd_end:
            count = max(1, 5 - int(t - t_cd_start))
            frame = make_countdown_frame(quiz, count)

        elif t < t_ans_end:
            p = (t - t_ans_start) / max(t_ans_end - t_ans_start, 0.01)
            frame = make_answer_frame(quiz, progress=p)

        else:
            p = (t - t_cta_start) / max(t_cta_end - t_cta_start, 0.01)
            frame = make_cta_frame(quiz, progress=min(p, 1.0))

        writer.write(frame)
        if fi % 90 == 0:
            print(f"  Frame {fi}/{total_frames} @ t={t:.1f}s")

    writer.release()
    print("Frame render complete.")

    # 3. Mux video + audio with ffmpeg
    print(f"Muxing to {out_mp4}...")
    mux_cmd = [
        ffmpeg, "-y",
        "-i", raw_video,
        "-i", master_audio,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4
    ]
    subprocess.run(mux_cmd, check=True)

    # Clean up raw AVI
    os.remove(raw_video)
    print(f"✅ Done: {out_mp4}")
    return out_mp4

# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AWS Quiz Short Builder")
    parser.add_argument("--quiz", type=int, choices=[1, 2, 3], help="Build a specific quiz short (1, 2, or 3)")
    parser.add_argument("--all", action="store_true", help="Build all 3 quiz shorts")
    args = parser.parse_args()

    if args.all:
        for q in QUIZ_DATA:
            build_quiz_short(q)
        print("\n✅ All 3 AWS Quiz Shorts built!")
    elif args.quiz:
        q = next((x for x in QUIZ_DATA if x["id"] == args.quiz), None)
        if q:
            out = build_quiz_short(q)
            print(f"\n✅ Short saved: {out}")
        else:
            print("Quiz not found.")
    else:
        parser.print_help()
        print("\nExample: python tools/build_aws_quiz_short.py --quiz 1")

# -*- coding: utf-8 -*-
"""
Pre-renders high-tech center stage slides and host cards for the GameMesh AI Podcast Video.
Output resolution: 1920x1080 (16:9) and 1080x1920 (9:16).
"""

import os
from PIL import Image, ImageDraw, ImageFont

img_dir = "storage/gamemesh_podcast/images"
os.makedirs(img_dir, exist_ok=True)

font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_body = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
font_code = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 20)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)

card_w, card_h = 760, 480

slides_data = [
    {
        "id": "slide_intro",
        "tag": "THE PROBLEM • DATA ISOLATION",
        "tag_col": (239, 68, 68),
        "title": "Machine Telemetry vs. Community",
        "points": [
            ("❌ Siloed Telemetry:", "Crash dumps & packet metrics rot inside Datadog/Sentry."),
            ("❌ Community Toxicity:", "Players argue on Reddit/Twitter with zero objective proof."),
            ("❌ Delayed Reactions:", "Game-breaking server hitches ruin matches before dev alerts trigger."),
            ("💡 The Gap:", "Telemetry lives on machines; players live on social platforms.")
        ],
        "highlight": "GAMEMESH AI SMASHES THESE SILOS TOGETHER"
    },
    {
        "id": "slide_overview",
        "tag": "CORE INNOVATION • EVENT-DRIVEN",
        "tag_col": (16, 185, 129),
        "title": "Real-Time Telemetry Social Network",
        "points": [
            ("⚡ Live Arena:", "Bridges Twitch highlights, Reddit debates & telemetry into one."),
            ("🎮 Instant Ingestion:", "Listens to live match events via low-latency topic queues."),
            ("🤖 Autonomous Curation:", "AI transforms raw numbers into viral esports digests."),
            ("🌍 Social Engagement:", "Gamers discuss meta, debate plays, and like/dislike in real-time.")
        ],
        "highlight": "FROM COLD METRICS TO VIRAL COMMUNITY DISCOVERY"
    },
    {
        "id": "slide_clutch",
        "tag": "AUTONOMOUS DETECTION • ESPORTS",
        "tag_col": (245, 158, 11),
        "title": "1v3 Clutch & Anomaly Pipeline",
        "points": [
            ("🎯 Telemetry Anomaly:", "Rapid multi-kill velocity + low health trigger instant flag."),
            ("🎬 Automatic Context:", "Clips precision window without manual scrubbing of 2hr VODs."),
            ("📝 Cinematic Headlines:", "AI writes story-driven captions tailored for community feeds."),
            ("⚡ Millisecond Delivery:", "Highlights hit the feed while the round victory bell still rings.")
        ],
        "highlight": "ZERO SCRUBBING • INSTANT AUTOMATED HIGHLIGHT DIGESTS"
    },
    {
        "id": "slide_alerts",
        "tag": "HEALTH TELEMETRY • RAPID ALERTS",
        "tag_col": (59, 130, 246),
        "title": "Automated Server Hitch Alerts",
        "points": [
            ("📡 Anomaly Threshold:", "Lobby-wide packet loss burst (>40%) detected across nodes."),
            ("📢 Community Validation:", "'Lobby 402 experienced 42% packet loss burst at 14:02 UTC'."),
            ("🛡️ Eliminates Toxicity:", "Ends 'get better internet' disputes with transparent proof."),
            ("🛠️ Automated RCA:", "Generates studio incident tickets before support queue floods.")
        ],
        "highlight": "TRANSPARENT COMMUNITY STATUS • PROACTIVE DEV INCIDENTS"
    },
    {
        "id": "slide_arch",
        "tag": "BACKEND STACK • HIGH-THROUGHPUT",
        "tag_col": (168, 85, 247),
        "title": "Java 23 + Spring Boot + RabbitMQ",
        "points": [
            ("☕ Java 23 & Spring Boot 3.4:", "Modern virtual threads & non-blocking reactive core."),
            ("🐇 RabbitMQ Topic Exchanges:", "Routing thousands of telemetry events/sec concurrently."),
            ("🚀 Zero UI Bottleneck:", "Asynchronous background decoupling preserves frame rate."),
            ("🧩 Scalable Worker Pools:", "Distributes heavy AI curation across dedicated nodes.")
        ],
        "highlight": "THOUSANDS OF EVENTS / SEC • NON-BLOCKING PIPELINE"
    },
    {
        "id": "slide_ai",
        "tag": "AGENTIC ARCHITECTURE • SPRING AI",
        "tag_col": (236, 72, 153),
        "title": "Spring AI ChatClient Autonomous Agent",
        "points": [
            ("🧠 Intelligent Ingestion:", "Consumes structured telemetry schemas & combat logs."),
            ("⛓️ Prompt Chaining:", "Calculates severity scores, sentiment ratings & headlines."),
            ("⚙️ Engineering Output:", "Recommends exact engine fixes for PhysX or network bugs."),
            ("🛡️ No Raw Flooding:", "Pre-filters telemetry so LLM tokens are spent with high ROI.")
        ],
        "highlight": "STRUCTURED TELEMETRY INGESTION • PRODUCTION PROMPT CHAINS"
    },
    {
        "id": "slide_resilience",
        "tag": "FAULT TOLERANCE • ZERO-DOWNTIME",
        "tag_col": (14, 165, 233),
        "title": "Dead-Letter Queues & Fallbacks",
        "points": [
            ("🔄 Exponential Backoff:", "Intelligent retry schedules prevent cascading failures."),
            ("🛑 DLQ Isolation:", "Poison pills quarantined instantly without stopping consumers."),
            ("⚡ Local Heuristic Fallback:", "When cloud LLM returns 503, deterministic engine takes over."),
            ("🔒 Zero-Downtime Feeds:", "Players never see broken cards or infinite spinning loaders.")
        ],
        "highlight": "BULLETPROOF PRODUCTION STABILITY • ISOLATED POISON PILLS"
    },
    {
        "id": "slide_demo",
        "tag": "INTERACTIVE DEMO • DOM ENGINE",
        "tag_col": (34, 197, 94),
        "title": "1-Click Walkthrough MediaRecorder",
        "points": [
            ("🎥 Native MediaRecorder:", "Direct in-browser DOM screen recording without OBS."),
            ("🖱️ Virtual Cursor Tour:", "Automated interactive pointer guides feature inspection."),
            ("💾 1-Click Export:", "Downloads crystal-clear full-resolution .webm video instantly."),
            ("🌟 Developer Friction Zero:", "Share feature walkthroughs directly on LinkedIn & X.")
        ],
        "highlight": "NATIVE IN-BROWSER RECORDING • VIRTUAL CURSOR TOUR"
    },
    {
        "id": "slide_conclusion",
        "tag": "GAMEMESH AI • THE FUTURE",
        "tag_col": (255, 215, 0),
        "title": "Democratizing Game Telemetry",
        "points": [
            ("🌐 Unified Arena:", "Real-time esports telemetry meets community discussion."),
            ("🚀 Production Engineering:", "Java 23, RabbitMQ, Spring AI & DLQ resilience."),
            ("🎮 Next-Gen Gaming Culture:", "Fast bug fixes, transparent alerts & instant highlights."),
            ("🔗 Get Involved:", "Links to architecture breakdown & repo in show notes.")
        ],
        "highlight": "KEEP YOUR PING LOW AND YOUR FRAMES HIGH!"
    }
]

for s in slides_data:
    img = Image.new("RGBA", (card_w, card_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(img)

    # Outer border and inner subtle glow
    draw.rounded_rectangle([0, 0, card_w-1, card_h-1], radius=20, outline=(38, 50, 75, 255), width=2)
    draw.rounded_rectangle([6, 6, card_w-7, card_h-7], radius=16, outline=(255, 255, 255, 12), width=1)

    # Category Badge
    tag_text = s["tag"]
    tbox = font_badge.getbbox(tag_text)
    tw = tbox[2] - tbox[0]
    th = tbox[3] - tbox[1]
    draw.rounded_rectangle([30, 26, 30 + tw + 22, 26 + th + 14], radius=8, fill=(s["tag_col"][0], s["tag_col"][1], s["tag_col"][2], 40), outline=s["tag_col"], width=1)
    draw.text((41, 31), tag_text, font=font_badge, fill=s["tag_col"])

    # Title
    draw.text((32, 78), s["title"], font=font_title, fill=(255, 255, 255, 255))

    # Divider line
    draw.line([(32, 130), (card_w - 32, 130)], fill=(45, 60, 90, 255), width=1)

    # Points
    y_pt = 145
    for lead, desc in s["points"]:
        draw.text((34, y_pt), lead, font=font_sub, fill=(245, 158, 11, 255))
        lbox = font_sub.getbbox(lead)
        lx = 38 + (lbox[2] - lbox[0])
        draw.text((lx, y_pt + 3), desc, font=font_body, fill=(210, 220, 235, 255))
        y_pt += 58

    # Bottom highlight ribbon
    draw.rounded_rectangle([30, card_h - 64, card_w - 30, card_h - 18], radius=10, fill=(24, 34, 52, 255), outline=s["tag_col"], width=1)
    hl_box = font_badge.getbbox(s["highlight"])
    hl_w = hl_box[2] - hl_box[0]
    draw.text(((card_w - hl_w)//2, card_h - 54), s["highlight"], font=font_badge, fill=(255, 255, 255, 255))

    out_p = os.path.join(img_dir, f"{s['id']}.png")
    img.save(out_p)
    print(f"Slide rendered: {out_p}")

print("All center stage slides rendered successfully!")


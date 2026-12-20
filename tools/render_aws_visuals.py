# -*- coding: utf-8 -*-
"""
Renders AWS SAA-C03 Masterclass Speaker Cards & Center Slides
Speakers:
- Christoph: Senior AWS Solutions Architect (AWS Orange theme)
- Katja: Cloud & DevOps Engineer (Cyber Cyan theme)
Slides: 10 High-res dark mode presentation cards (1040 x 580 px)
"""

import os
from PIL import Image, ImageDraw, ImageFont

img_dir = "storage/aws_saa/episodes/ep01_betting_app/images"
os.makedirs(img_dir, exist_ok=True)

font_name = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
font_role = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
font_bio = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)

card_w, card_h = 340, 520

hosts = [
    {
        "id": "christoph",
        "name": "Christoph Bauer",
        "role": "Senior AWS Solutions Architect",
        "color": (255, 153, 0), # AWS Orange
        "initial": "C",
        "bio": "12x AWS Certified • Community Builder\nFinTech & High-Throughput Architect"
    },
    {
        "id": "katja",
        "name": "Katja Lindner",
        "role": "Cloud & DevOps Engineer",
        "color": (56, 189, 248), # Cyber Cyan
        "initial": "K",
        "bio": "SAA-C03 Aspirantin • Distributed Systems\nHigh-Availability & Resilience"
    }
]

# 1. RENDER SPEAKER CARDS
for host in hosts:
    for state in ["active", "idle"]:
        img = Image.new("RGBA", (card_w, card_h), (14, 20, 32, 255))
        draw = ImageDraw.Draw(img)

        border_col = host["color"] if state == "active" else (35, 48, 72)
        border_w = 3 if state == "active" else 2

        # Card base
        draw.rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=20, outline=border_col, width=border_w)

        # Status badge top-right
        if state == "active":
            status_text = "● ON AIR"
            sbox = font_badge.getbbox(status_text)
            sw = sbox[2] - sbox[0]
            draw.rounded_rectangle([card_w - sw - 36, 18, card_w - 18, 44], radius=10, fill=(host["color"][0], host["color"][1], host["color"][2], 50), outline=host["color"], width=1)
            draw.text((card_w - sw - 27, 22), status_text, font=font_badge, fill=host["color"])
        else:
            status_text = "○ ZUHÖREND"
            sbox = font_badge.getbbox(status_text)
            sw = sbox[2] - sbox[0]
            draw.rounded_rectangle([card_w - sw - 36, 18, card_w - 18, 44], radius=10, fill=(25, 34, 52, 200), outline=(50, 68, 98), width=1)
            draw.text((card_w - sw - 27, 22), status_text, font=font_badge, fill=(130, 148, 178))

        # Avatar circle
        cx, cy, rad = card_w // 2, 160, 68
        if state == "active":
            draw.ellipse([cx - rad - 8, cy - rad - 8, cx + rad + 8, cy + rad + 8], outline=host["color"], width=3)
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(22, 30, 48, 255), outline=border_col, width=2)

        # Initial Letter
        init_font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 54)
        ibox = init_font.getbbox(host["initial"])
        iw = ibox[2] - ibox[0]
        ih = ibox[3] - ibox[1]
        draw.text((cx - iw // 2, cy - ih // 2 - 8), host["initial"], font=init_font, fill=host["color"] if state == "active" else (180, 198, 225))

        # Name
        nbox = font_name.getbbox(host["name"])
        nw = nbox[2] - nbox[0]
        draw.text(((card_w - nw) // 2, 255), host["name"], font=font_name, fill=(255, 255, 255))

        # Role
        rbox = font_role.getbbox(host["role"])
        rw = rbox[2] - rbox[0]
        draw.text(((card_w - rw) // 2, 290), host["role"], font=font_role, fill=host["color"])

        # Divider
        draw.line([(28, 330), (card_w - 28, 330)], fill=(38, 52, 78), width=1)

        # Bio details
        lines = host["bio"].split("\n")
        draw.text((32, 348), f"⚡ {lines[0]}", font=font_bio, fill=(205, 218, 238))
        draw.text((32, 382), f"🎯 {lines[1]}", font=font_bio, fill=(205, 218, 238))

        # Mic wave indicator at bottom
        if state == "active":
            draw.rounded_rectangle([28, card_h - 52, card_w - 28, card_h - 18], radius=8, fill=(host["color"][0], host["color"][1], host["color"][2], 40), outline=host["color"], width=1)
            active_lbl = "🎙️ SPRICHT GERADE"
            al_box = font_badge.getbbox(active_lbl)
            al_w = al_box[2] - al_box[0]
            draw.text(((card_w - al_w) // 2, card_h - 44), active_lbl, font=font_badge, fill=host["color"])
        else:
            draw.rounded_rectangle([28, card_h - 52, card_w - 28, card_h - 18], radius=8, fill=(20, 28, 42, 255), outline=(42, 56, 82), width=1)
            idle_lbl = "STUMM"
            il_box = font_badge.getbbox(idle_lbl)
            il_w = il_box[2] - il_box[0]
            draw.text(((card_w - il_w) // 2, card_h - 44), idle_lbl, font=font_badge, fill=(110, 128, 155))

        fname = f"host_{host['id']}_{state}.png"
        img.save(os.path.join(img_dir, fname))
        print(f"Saved: {fname}")

# 2. RENDER CENTER SLIDES (1040 x 540 px)
slide_w, slide_h = 1040, 540
font_s_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_s_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18)
font_s_body = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
font_s_bold = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 17)

slides_data = [
    {
        "id": "slide_intro",
        "category": "AWS SAA-C03 ARCHITEKTUR MASTERCLASS",
        "title": "Echtzeit-Sportwetten Plattform (BetStream24)",
        "subtitle": "Die Herausforderung: 2 Millionen gleichzeitige Nutzer & Sub-Sekunden Quoten",
        "bullets": [
            ("⚡ 89. Spielminute:", "100.000 Wetten pro Sekunde während eines Elfmeters."),
            ("🎯 Sub-Millisekunden Latenz:", "Live-Quoten müssen ohne Verzögerung an alle Clients gepusht werden."),
            ("🛡️ Zero-Loss Garantie:", "Wettplatzierung und Kontostand dürfen niemals Datenverlust erleiden."),
            ("💡 SAA-C03 Kern-Fokus:", "Entkopplung, Zustandslosigkeit, In-Memory Caching & Multi-AZ Resilienz.")
        ],
        "accent": (255, 153, 0)
    },
    {
        "id": "slide_ingress",
        "category": "SCHICHT 1 • INGRESS & EDGE LAYER",
        "title": "Route 53, CloudFront & WebSocket Push",
        "subtitle": "Globale Lastverteilung und bi-direktionale Kommunikation",
        "bullets": [
            ("🌐 Amazon Route 53:", "Latency-based Routing leitet DACH-Nutzer zur schnellsten AWS-Region."),
            ("🛡️ CloudFront + AWS WAF:", "Edge Caching für statische Assets + Rate Limiting gegen Bots & Scraper."),
            ("⚡ API Gateway WebSocket:", "Persistente Socket-Verbindungen pushen Quoten-Updates in Echtzeit."),
            ("⚠️ Prüfungsfalle:", "REST APIs erfordern teures Polling; für Live Push immer WebSockets wählen!")
        ],
        "accent": (0, 164, 228)
    },
    {
        "id": "slide_sqs_fifo",
        "category": "SCHICHT 2 • DECOUPLING & BUFFERING",
        "title": "Amazon SQS FIFO: Schreibspitzen sicher abfedern",
        "subtitle": "Warum eine direkte Datenbankverbindung kollabieren würde",
        "bullets": [
            ("💥 Das Problem:", "100.000 DB-Connections würden jede relationale SQL-Datenbank sofort lahmlegen."),
            ("📥 Asynchrone Pufferung:", "API Gateway schreibt Wetten direkt in SQS FIFO (AWS Service Integration)."),
            ("🔒 Strikte Reihenfolge:", "MessageGroupId sichert In-Order-Verarbeitung pro User und Spiel."),
            ("🚫 Keine Doppel-Wetten:", "MessageDeduplicationId verhindert versehentliche Mehrfachbuchungen.")
        ],
        "accent": (255, 102, 0)
    },
    {
        "id": "slide_databases",
        "category": "SCHICHT 3 • IN-MEMORY & DATA TIER",
        "title": "Das Dual-Storage Pattern: DynamoDB & Aurora",
        "subtitle": "Ultra-Low Latency Caching kombiniert mit ACID-Garantie",
        "bullets": [
            ("⚡ ElastiCache Redis:", "Live-Quoten und Spielstände im Speicher (<1 Millisekunde Latenz)."),
            ("💳 DynamoDB TransactWriteItems:", "Atomare Guthaben-Abbuchung und Wettscheinerstellung (<10ms)."),
            ("📊 Aurora PostgreSQL Multi-AZ:", "Finanzberichte, Rechnungslegung und lückenlose Audit-Trails."),
            ("💡 Exam Rule:", "Multi-AZ = Disaster Recovery. Read Replicas = Skalierung von Lese-SELECTs!")
        ],
        "accent": (16, 185, 129)
    },
    {
        "id": "slide_analytics",
        "category": "SCHICHT 4 • DATA LAKE & ARCHIVIERUNG",
        "title": "Kinesis Firehose, S3 Data Lake & Athena",
        "subtitle": "Serverlose Archivierung und Ad-hoc Big-Data-Abfragen",
        "bullets": [
            ("🌊 Kinesis Data Firehose:", "Streamt abgerechnete Wetten vollautomatisch in Amazon S3."),
            ("📦 Format-Optimierung:", "Automatische Konvertierung in komprimiertes Apache Parquet."),
            ("🧊 S3 Glacier Vault Lock:", "Unveränderbare WORM-Richtlinien (Compliance für Glücksspiel-Gesetze)."),
            ("🔍 Amazon Athena:", "Serverlose SQL-Abfragen direkt auf S3 ohne Datenbank-Server.")
        ],
        "accent": (168, 85, 247)
    },
    {
        "id": "slide_exam_overview",
        "category": "SAA-C03 PRÜFUNGSSPEZIAL • 50 ECHTE DUMPS",
        "title": "Die 5 Säulen des Well-Architected Frameworks",
        "subtitle": "Strukturierte Aufteilung der 50 handverlesenen Exam-Szenarien",
        "bullets": [
            ("1️⃣ Säule 1 (Q1-Q10):", "Compute & High Availability (ALB vs NLB, Step Scaling, Golden AMIs)"),
            ("2️⃣ Säule 2 (Q11-Q20):", "Decoupling & Event-Driven (SQS FIFO, DLQ, SNS Fan-Out, Kinesis)"),
            ("3️⃣ Säule 3 (Q21-Q30):", "Databases & Caching (DynamoDB DAX, Aurora Serverless, Redis vs Memcached)"),
            ("4️⃣ Säule 4 & 5 (Q31-Q50):", "API Gateway, WebSockets, Route 53, KMS Envelope Encryption & Vault Lock")
        ],
        "accent": (255, 153, 0)
    },
    {
        "id": "slide_exam_trap1",
        "category": "PRÜFUNGSFALLE 1 • SQS vs KINESIS",
        "title": "Wann SQS FIFO und wann Kinesis Data Streams?",
        "subtitle": "Eine der häufigsten Verwechslungen in der SAA-C03 Prüfung",
        "bullets": [
            ("📌 SQS FIFO:", "1 Konsument zieht und löscht die Nachricht. Ideal für Zahlungen & Wetten."),
            ("📌 Kinesis Streams:", "Mehrere unabhängige Konsumenten lesen denselben Datenstrom parallel."),
            ("🔄 Datenaufbewahrung:", "Kinesis speichert Daten bis zu 365 Tage (Replay möglich!)."),
            ("⚠️ Signalwort im Exam:", "'Multiple applications process the same real-time stream' ➔ Kinesis!")
        ],
        "accent": (239, 68, 68)
    },
    {
        "id": "slide_exam_trap2",
        "category": "PRÜFUNGSFALLE 2 • MULTI-AZ vs READ REPLICA",
        "title": "Verfügbarkeit vs. Lese-Skalierung",
        "subtitle": "Klassische Fehlantworten bei relationalen RDS & Aurora Datenbanken",
        "bullets": [
            ("🛡️ Multi-AZ Deployment:", "Dient AUSSCHLIESSLICH High Availability (DR). Synchrone Replikation."),
            ("📈 Read Replicas:", "Dienen der Skalierung von Leseabfragen (SELECTs). Asynchrone Replikation."),
            ("❌ Typischer Fehler:", "'Multi-AZ aktivieren, um Reporting-Queries zu beschleunigen' = FALSCH!"),
            ("✅ Richtige Lösung:", "'Bis zu 15 Read Replicas hinzufügen und Reader-Endpoint nutzen' = RICHTIG!")
        ],
        "accent": (56, 189, 248)
    },
    {
        "id": "slide_conclusion",
        "category": "EPISODE 01 ZUSAMMENFASSUNG",
        "title": "Erfolgsformel: Entkoppelt, Zustandslos & Skalierbar",
        "subtitle": "Nutze das interaktive Dashboard zum Üben aller 50 Fragen",
        "bullets": [
            ("🏆 Regel 1:", "Schreibspitzen immer mit SQS FIFO oder Kinesis entkoppeln."),
            ("🏆 Regel 2:", "Compute-Schichten zustandslos halten (Sessions in Redis / DynamoDB)."),
            ("🏆 Regel 3:", "Den richtigen Speicher wählen: Redis (<1ms), DynamoDB (<10ms), Aurora (SQL)."),
            ("🚀 Jetzt üben:", "Öffne das interaktive HTML-Dashboard und teste alle 50 MCQs!")
        ],
        "accent": (16, 185, 129)
    }
]

for s in slides_data:
    img = Image.new("RGBA", (slide_w, slide_h), (13, 19, 32, 255))
    draw = ImageDraw.Draw(img)

    # Outer border with accent color
    draw.rounded_rectangle([0, 0, slide_w - 1, slide_h - 1], radius=18, outline=s["accent"], width=2)

    # Top category pill
    draw.rounded_rectangle([32, 24, slide_w - 32, 54], radius=8, fill=(20, 28, 46, 255), outline=(40, 56, 86), width=1)
    draw.text((46, 28), s["category"], font=font_s_sub, fill=s["accent"])

    # Slide Title
    draw.text((36, 74), s["title"], font=font_s_title, fill=(255, 255, 255))
    draw.text((36, 114), s["subtitle"], font=font_s_sub, fill=(148, 163, 184))

    # Divider
    draw.line([(32, 148), (slide_w - 32, 148)], fill=(34, 48, 74), width=1)

    # 4 Bullets
    y_pos = 170
    for header, desc in s["bullets"]:
        # Card background for bullet
        draw.rounded_rectangle([32, y_pos, slide_w - 32, y_pos + 74], radius=10, fill=(18, 25, 42, 255), outline=(32, 44, 70), width=1)
        draw.text((48, y_pos + 12), header, font=font_s_bold, fill=s["accent"])
        draw.text((48, y_pos + 38), desc, font=font_s_body, fill=(226, 232, 240))
        y_pos += 86

    fname = f"{s['id']}.png"
    img.save(os.path.join(img_dir, fname))
    print(f"Saved slide: {fname}")

print("All visuals generated successfully!")


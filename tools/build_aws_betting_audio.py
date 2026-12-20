# -*- coding: utf-8 -*-
"""
Generates German vocals and timeline JSON for AWS SAA-C03 Episode 1:
Hosts:
- Christoph: de-DE-ChristophNeural (Senior AWS Solutions Architect)
- Katja: de-DE-TanjaNeural (Cloud Engineer & SAA-C03 Candidate)
Output: storage/aws_saa/episodes/ep01_betting_app/audio/podcast_master_de.mp3 & podcast_timeline_de.json
"""

import os
import sys
import json
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\aws_saa\episodes\ep01_betting_app"
audio_dir = os.path.join(base_dir, "audio")
stems_dir = os.path.join(audio_dir, "stems")
os.makedirs(stems_dir, exist_ok=True)

DIALOGUE_TURNS = [
    {
        "turn": 1,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_intro",
        "text": "Herzlich willkommen zum ersten Deep-Dive unserer AWS Solutions Architect Associate Masterclass! Heute schauen wir uns nicht einfach trockene Theorie an, sondern eine der anspruchsvollsten Architekturen überhaupt: Eine globale Echtzeit-Sportwetten-Plattform – BetStream24. Katja, stell dir vor: 89. Minute im Champions-League-Finale. 2 Millionen gleichzeitige Nutzer, plötzlich gibt es Elfmeter! Was passiert in diesem Moment mit unserer Cloud-Infrastruktur?"
    },
    {
        "turn": 2,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_intro",
        "text": "Im Grunde bricht die Hölle los! Hunderttausende Nutzer tippen innerhalb von fünf Sekunden auf Tor oder Kein Tor. Das bedeutet: Gigantische Schreibspitzen, extreme Anforderungen an Sub-Millisekunden-Latenz für die Live-Quoten und vor allem: Kein einziger Cent und keine einzige Wette darf verloren gehen. Wenn das Backend jetzt Schluckauf hat, verliert der Buchmacher Millionen."
    },
    {
        "turn": 3,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_ingress",
        "text": "Ganz genau. Schauen wir uns Schicht 1 an: Ingress und Edge. An vorderster Front steht Amazon Route 53 mit Latency-based Routing. Nutzer aus Frankfurt werden mit minimaler Latenz zu eu-central-1 geroutet. Dahinter sitzt CloudFront mit AWS WAF, um Bot-Scraper und DDoS-Angriffe an der Edge abzufangen. Und das Wichtigste für Live-Quoten: Statt ständigem Polling verbinden sich die Clients über Amazon API Gateway WebSocket APIs. Ändert sich die Quote, pushen wir sie in Millisekunden an alle aktiven Handys!"
    },
    {
        "turn": 4,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_sqs_fifo",
        "text": "Kommen wir zu Schicht 2: Das Platzieren der Wette. Hier scheitern viele in der SAA-C03 Prüfung: Wenn hunderttausend Anfragen gleichzeitig auf eine relationale Datenbank treffen, kollabiert der Connection Pool sofort. Wie fangen wir diesen Tsunami architektonisch sauber ab?"
    },
    {
        "turn": 5,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_sqs_fifo",
        "text": "Die Antwort lautet: Asynchrone Entkopplung mit Amazon SQS FIFO! Über die direkte Service-Integration schreibt das API Gateway die Wetten ohne Compute-Overhead direkt in die Queue. SQS FIFO garantiert über die MessageGroupId die strikte Reihenfolge pro Match und verhindert durch die MessageDeduplicationId versehentliche Doppelwetten. Nachgelagerte ECS Fargate Worker ziehen die Batches dann kontrolliert ab."
    },
    {
        "turn": 6,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_databases",
        "text": "Absolut genial. Und bei den Datenbanken setzen wir auf das Dual-Storage Pattern: Amazon ElastiCache for Redis Cluster liefert Live-Quoten mit Sub-Millisekunden-Latenz. Für die Wettscheine und Benutzer-Guthaben nutzen wir Amazon DynamoDB mit TransactWriteItems für atomare ACID-Garantie in unter 10 Millisekunden."
    },
    {
        "turn": 7,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_databases",
        "text": "Richtig! Und für die Buchhaltung und behördliche Audits läuft Amazon Aurora PostgreSQL Multi-AZ mit synchroner Replikation und Read Replicas zur Skalierung von Leseabfragen. Nach Spielende leitet Kinesis Data Firehose alle Daten in Apache Parquet konvertiert in einen S3 Data Lake, gesichert mit Glacier Vault Lock für die gesetzliche Sieben-Jahres-Aufbewahrungspflicht."
    },
    {
        "turn": 8,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_exam_overview",
        "text": "Exakt diese Prinzipien bilden das Fundament unserer 50 echten Prüfungsfragen aus aktuellen SAA-C03 Dumps. Wir haben sie in die fünf zentralen Säulen aufgeteilt: Compute und Hochverfügbarkeit, Decoupling mit SQS, Datenbanken und Caching, API Gateway und Serverless, sowie Networking, Sicherheit und Disaster Recovery."
    },
    {
        "turn": 9,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_exam_trap1",
        "text": "Achtet in der Prüfung besonders auf Prüfungsfalle Nummer 1: SQS versus Kinesis! Fragt die Aufgabe nach Punkt-zu-Punkt-Verarbeitung, wo ein Worker die Nachricht löscht, wie bei Wetten oder Zahlungen, ist immer SQS die Antwort. Müssen jedoch mehrere unabhängige Anwendungen denselben Echtzeit-Datenstrom parallel lesen oder historische Daten erneut abspielen, lautet die Antwort immer Kinesis Data Streams!"
    },
    {
        "turn": 10,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_exam_trap2",
        "text": "Und Prüfungsfalle Nummer 2: Multi-AZ versus Read Replicas! Multi-AZ dient ausschließlich der Ausfallsicherheit und Disaster Recovery über synchrone Replikation. Wer in der Prüfung Multi-AZ ankreuzt, um Lese-Performance für Berichte zu verbessern, liegt falsch! Dafür braucht man immer Read Replicas."
    },
    {
        "turn": 11,
        "speaker": "christoph",
        "voice": "de-DE-ChristophNeural",
        "rate": "+7%",
        "slide": "slide_conclusion",
        "text": "Exakt so ist es! Das vollständige interaktive Dashboard mit allen 50 Prüfungsfragen, detaillierten deutschen Erklärungen und dem interaktiven Architektur-Schema steht für euch bereit. Testet euch selbst, meistert das deutsche Fachvokabular für eure Vorstellungsgespräche und holt euch die SAA-C03 Zertifizierung!"
    },
    {
        "turn": 12,
        "speaker": "katja",
        "voice": "de-DE-TanjaNeural",
        "rate": "+7%",
        "slide": "slide_conclusion",
        "text": "Viel Erfolg beim Üben, abonniert den Kanal für Episode 2, und wir sehen uns in der Cloud!"
    }
]

async def generate_stem(t):
    stem_file = os.path.join(stems_dir, f"turn_{t['turn']:02d}_{t['speaker']}.mp3")
    print(f"Generating turn {t['turn']} ({t['speaker']})...")
    comm = edge_tts.Communicate(t["text"], t["voice"], rate=t["rate"])
    await comm.save(stem_file)
    return stem_file

def get_duration(fpath):
    cmd = [
        ffmpeg, "-i", fpath,
        "-f", "null", "-"
    ]
    p = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    for line in p.stderr.split("\n"):
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            dur = float(parts[0])*3600 + float(parts[1])*60 + float(parts[2])
            return dur
    return 0.0

async def main():
    print("--- 1. Generating Vocal Stems ---")
    stems = []
    for t in DIALOGUE_TURNS:
        f = await generate_stem(t)
        dur = get_duration(f)
        t["file"] = f
        t["duration"] = dur
        stems.append(t)
        print(f"  Turn {t['turn']} duration: {dur:.2f}s")

    print("\n--- 2. Stitching Audio Timeline ---")
    timeline_turns = []
    current_time = 0.5 # 0.5s lead in

    concat_inputs = []
    filter_complex = ""

    for idx, t in enumerate(stems):
        start_t = current_time
        end_t = start_t + t["duration"]
        
        timeline_turns.append({
            "turn": t["turn"],
            "speaker": t["speaker"],
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(t["duration"], 3),
            "slide": t["slide"],
            "text": t["text"]
        })
        
        concat_inputs.extend(["-i", t["file"]])
        current_time = end_t + 0.45 # 450ms natural pause between turns

    total_duration = current_time + 0.8 # tail out

    timeline_data = {
        "title": "AWS SAA-C03 Masterclass: High-Throughput Wettplattform",
        "total_duration": round(total_duration, 3),
        "turns": timeline_turns
    }

    timeline_json = os.path.join(audio_dir, "podcast_timeline_de.json")
    with open(timeline_json, "w", encoding="utf-8") as f:
        json.dump(timeline_data, f, indent=2, ensure_ascii=False)
    print(f"Saved timeline to: {timeline_json}")

    print("\n--- 3. Merging into Master Audio ---")
    # Build filter concat
    num_files = len(stems)
    concat_filter = "".join([f"[{i}:a]" for i in range(num_files)]) + f"concat=n={num_files}:v=0:a=1[aout]"
    
    master_audio = os.path.join(audio_dir, "podcast_master_de.mp3")
    cmd_merge = [
        ffmpeg, "-y"
    ] + concat_inputs + [
        "-filter_complex", concat_filter,
        "-map", "[aout]",
        "-b:a", "192k",
        master_audio
    ]
    subprocess.run(cmd_merge, check=True)
    print(f"Master audio generated: {master_audio} ({total_duration:.2f}s)")

if __name__ == "__main__":
    asyncio.run(main())


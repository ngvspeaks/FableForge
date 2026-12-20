# -*- coding: utf-8 -*-
"""
Asynchronous Voice Generator for AWS SAA-C03 Episode 2 (50 Real Exam Dumps):
Hosts:
- Christoph: de-DE-ChristophNeural (Senior Solutions Architect) - Odd Questions
- Katja: de-DE-TanjaNeural (Cloud & DevOps Engineer) - Even Questions
Output: storage/aws_saa/episodes/ep02_50_mcqs/audio/stems/ & ep02_timeline.json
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

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
audio_dir = os.path.join(base_dir, "audio")
stems_dir = os.path.join(audio_dir, "stems")
os.makedirs(stems_dir, exist_ok=True)

mcq_file = r"storage\aws_saa\episodes\ep01_betting_app\ep01_50_mcqs_de.json"
with open(mcq_file, "r", encoding="utf-8") as f:
    mcqs = json.load(f)

async def generate_stem(sem, text, voice, out_path, rate="+10%"):
    async with sem:
        comm = edge_tts.Communicate(text, voice, rate=rate)
        await comm.save(out_path)

def get_duration(fpath):
    cmd = [ffmpeg, "-i", fpath, "-f", "null", "-"]
    p = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    for line in p.stderr.split("\n"):
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return float(parts[0])*3600 + float(parts[1])*60 + float(parts[2])
    return 0.0

async def main():
    sem = asyncio.Semaphore(5)
    print(f"Generating voice stems for all {len(mcqs)} exam questions...")
    tasks = []
    
    # 1. Intro Turn
    intro_path = os.path.join(stems_dir, "stem_00_intro.mp3")
    intro_text = "Willkommen zu Episode 2 unserer AWS SAA-C03 Masterclass! Jetzt testen wir euer Wissen mit 50 handverlesenen Prüfungsfragen aus aktuellen Dumps. Katja und ich gehen jede Frage durch, decken die Fallen auf und erklären die perfekte Architekten-Lösung. Los geht's mit Frage 1!"
    tasks.append(("intro", generate_stem(sem, intro_text, "de-DE-ChristophNeural", intro_path), intro_path, intro_text, "christoph"))

    # 2. 50 Questions (Question speech + Answer speech)
    for q in mcqs:
        qid = q["id"]
        # Alternate hosts
        speaker = "christoph" if qid % 2 != 0 else "katja"
        voice = "de-DE-ChristophNeural" if speaker == "christoph" else "de-DE-TanjaNeural"

        # Question prompt speech: "Frage X: [Core scenario & question]"
        q_speech_text = f"Frage {qid}: {q['question']}"
        q_stem_path = os.path.join(stems_dir, f"stem_q{qid:02d}_question.mp3")
        tasks.append((f"q{qid}_q", generate_stem(sem, q_speech_text, voice, q_stem_path), q_stem_path, q_speech_text, speaker))

        # Answer speech: "Die richtige Antwort ist {correct}! [explanation & trap]"
        a_speech_text = f"Die richtige Antwort ist {q['correct']}. {q['explanation']} Achtung bei der Prüfungsfalle: {q['trap']}"
        a_stem_path = os.path.join(stems_dir, f"stem_q{qid:02d}_answer.mp3")
        tasks.append((f"q{qid}_a", generate_stem(sem, a_speech_text, voice, a_stem_path), a_stem_path, a_speech_text, speaker))

    # Run all speech generation concurrently
    print(f"Dispatching {len(tasks)} async voice synthesis requests...")
    await asyncio.gather(*[t[1] for t in tasks])
    print("Voice generation complete! Measuring durations and stitching timeline...")

    # Calculate timeline
    timeline_turns = []
    current_time = 0.5

    # Intro turn
    dur_intro = get_duration(intro_path)
    timeline_turns.append({
        "type": "intro",
        "turn_id": "intro",
        "speaker": "christoph",
        "start": round(current_time, 3),
        "end": round(current_time + dur_intro, 3),
        "duration": round(dur_intro, 3),
        "text": intro_text,
        "stem_file": intro_path
    })
    current_time += dur_intro + 0.8

    # Process each question
    for q in mcqs:
        qid = q["id"]
        speaker = "christoph" if qid % 2 != 0 else "katja"
        
        q_stem = os.path.join(stems_dir, f"stem_q{qid:02d}_question.mp3")
        a_stem = os.path.join(stems_dir, f"stem_q{qid:02d}_answer.mp3")
        
        dur_q = get_duration(q_stem)
        dur_a = get_duration(a_stem)

        # 1. Question reading phase
        q_start = current_time
        q_end = q_start + dur_q
        
        # 2. Thinking / Timer countdown pause (3.5 seconds)
        think_start = q_end
        think_end = think_start + 3.5

        # 3. Answer & Explanation phase
        a_start = think_end
        a_end = a_start + dur_a

        timeline_turns.append({
            "type": "mcq",
            "qid": qid,
            "speaker": speaker,
            "pillar": q["pillar"],
            "q_start": round(q_start, 3),
            "think_start": round(think_start, 3),
            "a_start": round(a_start, 3),
            "end": round(a_end, 3),
            "total_q_duration": round(a_end - q_start, 3),
            "correct": q["correct"],
            "q_stem": q_stem,
            "a_stem": a_stem
        })

        current_time = a_end + 0.6 # 600ms gap to next question

    total_duration = current_time + 1.0

    timeline_data = {
        "title": "AWS SAA-C03 Masterclass: Episode 02 - 50 Real Exam Dumps",
        "total_duration": round(total_duration, 3),
        "total_questions": len(mcqs),
        "turns": timeline_turns
    }

    timeline_json = os.path.join(audio_dir, "ep02_timeline.json")
    with open(timeline_json, "w", encoding="utf-8") as f:
        json.dump(timeline_data, f, indent=2, ensure_ascii=False)

    print(f"Timeline saved: {timeline_json}")
    print(f"Total video duration will be: {total_duration/60:.2f} minutes ({total_duration:.1f}s)")

if __name__ == "__main__":
    asyncio.run(main())

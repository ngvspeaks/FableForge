# -*- coding: utf-8 -*-
import os
import sys
import asyncio
import edge_tts
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

audio_dir = r"storage/european_travel/audio"
os.makedirs(audio_dir, exist_ok=True)

dialogues = [
    {
        "char": "sofia",
        "voice": "en-GB-LibbyNeural",
        "rate": "+4%",
        "pitch": "+2Hz",
        "text": "Guys, look! The Matterhorn is real! We actually made it to Switzerland!",
        "file": os.path.join(audio_dir, "sofia_line1.mp3")
    },
    {
        "char": "leo",
        "voice": "en-GB-RyanNeural",
        "rate": "-2%",
        "pitch": "-1Hz",
        "text": "Careful, hot chocolate coming through! Extra marshmallows for the best travel team in the world.",
        "file": os.path.join(audio_dir, "leo_line1.mp3")
    },
    {
        "char": "mia",
        "voice": "en-GB-MaisieNeural",
        "rate": "+2%",
        "pitch": "+3Hz",
        "text": "Mmm, it smells like cinnamon and pine! Drink up, our train to Germany leaves at sunset!",
        "file": os.path.join(audio_dir, "mia_line1.mp3")
    }
]

async def generate_dialogue():
    print("Generating character voice acting tracks...")
    for d in dialogues:
        tts = edge_tts.Communicate(d["text"], d["voice"], rate=d["rate"], pitch=d["pitch"])
        await tts.save(d["file"])
        
        # Get duration
        res = subprocess.run([ffmpeg, "-i", d["file"]], stderr=subprocess.PIPE, text=True)
        dur = 0.0
        for line in res.stderr.splitlines():
            if "Duration" in line:
                parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
                dur = float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
                break
        print(f"  🗣️ {d['char'].upper()} ({d['voice']}): \"{d['text']}\" ➔ {dur:.2f}s")

asyncio.run(generate_dialogue())
print("Dialogue Generation Complete!")


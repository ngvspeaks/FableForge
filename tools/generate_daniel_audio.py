# -*- coding: utf-8 -*-
"""
Daniel in der Löwengrube - Deutsche Erzählung (Daniel 6)
Engineered for Maximum Retention, Emotion, and Likes/Subscribers!
Voice: de-DE-ChristophNeural
"""

import os
import sys
import asyncio
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

out_dir = "storage/daniel/audio"
os.makedirs(out_dir, exist_ok=True)

# 16:9 Full Cinematic Story
DANIEL_STORY = [
    {
        "scene": 1,
        "title": "Die heimtückische Falle",
        "text": "Im antiken Weltreich herrschte König Darius. Daniel war sein treuester und klügster Berater. Doch neidische Statthalter schmiedeten eine bösartige Falle: Dreißig Tage lang durfte niemand zu einem Gott beten – außer zum König allein, bei Strafe der Löwengrube!"
    },
    {
        "scene": 2,
        "title": "Unerschütterlicher Glaube",
        "text": "Daniel erfuhr von dem grausamen Gesetz. Doch er versteckte sich nicht. Wie gewohnt ging er dreimal am Tag an sein offenes Fenster, blickte nach Jerusalem, kniete nieder und dankte seinem Gott."
    },
    {
        "scene": 3,
        "title": "Der Sturz in die Grube",
        "text": "Die Verräter ertappten ihn auf frischer Tat. Schweren Herzens musste der König sein eigenes Gesetz vollstrecken. Soldaten stießen Daniel in die tiefe, dunkle Grube voller ausgehungerter Löwen. Ein schwerer Stein versiegelte den Ausgang."
    },
    {
        "scene": 4,
        "title": "Der himmlische Engel",
        "text": "In der Dunkelheit schlichen die riesigen Bestien herbei, ihre Augen blitzten hungrig. Doch plötzlich erstrahlte ein überirdisches Licht! Gott sandte seinen Engel, der den Löwen das Maul verschloss. Sanft wie Kätzchen legten sich die wilden Tiere zu Daniels Füßen nieder."
    },
    {
        "scene": 5,
        "title": "Der Ruf am Morgengrauen",
        "text": "Nach einer schlaflosen Nacht eilte der König im ersten Morgengrauen zur Grube. Mit bebender Stimme rief er: 'Daniel, hat dein Gott dich retten können?' Da tönte es klar aus der Tiefe: 'Gott hat seinen Engel gesandt. Mir ist kein Leid geschehen!'"
    },
    {
        "scene": 6,
        "title": "Der Triumph & Kanal-Aufruf",
        "text": "Voller Jubel zog man Daniel herauf – kein einziger Kratzer war an ihm zu finden! Der König befahl im ganzen Reich, Daniels Gott zu ehren. Denn wer auf Gott vertraut, für den wird selbst die tiefste Dunkelheit zum Ort des Wunders. Schenke uns ein Like und abonniere für mehr lebendige 3D-Bibelgeschichten!"
    }
]

# 9:16 Dedicated Viral Short Script (Paced for 70%+ Retention, +12% Speech Speed)
SHORT_SCRIPT = "Sie warfen ihn lebendig in eine Grube voller hungriger Löwen! Die gewaltigen Raubkatzen umkreisten Daniel in der Dunkelheit. Doch statt in Panik zu geraten, faltete er die Hände und vertraute seinem Gott. Mitten in der Nacht erschien ein strahlender Engel – und verschloss den Bestien das Maul! Die wilden Löwen legten sich sanft wie Kätzchen an seine Füße. Am Morgen fand der König Daniel völlig unverletzt! Wahre Treue besiegt jede Angst. Schenk uns ein Like und abonniere für mehr 3D-Bibelwunder!"

async def main():
    print("Synthesizing German narration for 'Daniel in der Löwengrube'...")
    # Long-form scenes
    for idx, item in enumerate(DANIEL_STORY, 1):
        fn = os.path.join(out_dir, f"scene_{idx}_{item['scene']}.mp3")
        print(f"  Scene {idx} [{item['title']}]: {item['text'][:45]}...")
        comm = edge_tts.Communicate(item["text"], "de-DE-ChristophNeural", rate="-1%")
        await comm.save(fn)
        await asyncio.sleep(0.3)
        
    # High-retention Short vocal (+12% rate for dynamic pacing)
    short_fn = os.path.join(out_dir, "daniel_short_vocal.mp3")
    print(f"  Short Vocal (+12% speed): {SHORT_SCRIPT[:50]}...")
    comm_short = edge_tts.Communicate(SHORT_SCRIPT, "de-DE-ChristophNeural", rate="+12%")
    await comm_short.save(short_fn)
    
    print("All Daniel narration audio files generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())


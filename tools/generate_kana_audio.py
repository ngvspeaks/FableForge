# -*- coding: utf-8 -*-
"""
Die Hochzeit zu Kana - Deutsche Erzählung (Johannes 2, 1-11)
Catchy, engaging narration engineered for maximum retention, emotion and subscriptions!
Voice: de-DE-ChristophNeural (warm, cinematic, expressive)
"""

import os
import sys
import asyncio
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

out_dir = "storage/kana/audio"
os.makedirs(out_dir, exist_ok=True)

KANA_STORY = [
    {
        "scene": 1,
        "title": "Das Fest und die drohende Schande",
        "text": "Stell dir vor: Die prächtigste Hochzeit des Landes – Musik, Tanz und fröhliche Gäste. Doch plötzlich bricht im Hinterzimmer die pure Panik aus: Der Wein ist leer! In jener Zeit eine unheilbare Schande, die dem jungen Brautpaar das Fest für immer ruinieren würde."
    },
    {
        "scene": 2,
        "title": "Marias Vertrauen",
        "text": "Mitten in der Ratlosigkeit wendet sich Maria an ihren Sohn Jesus. Sie weiß, was sonst niemand ahnt. Zu den nervösen Dienern flüstert sie die Worte vollkommenen Vertrauens: 'Was er euch sagt, das tut!'"
    },
    {
        "scene": 3,
        "title": "Der scheinbar unmögliche Befehl",
        "text": "Jesus blickt auf sechs gewaltige Krüge aus Stein – für rituelle Waschungen gedacht. 'Füllt diese Krüge mit Wasser bis an den Rand!' Sechshundert Liter kaltes Brunnenwasser schleppen die Diener herbei. Wie soll gewöhnliches Wasser eine Hochzeitsfeier retten?"
    },
    {
        "scene": 4,
        "title": "Das erste Wunder",
        "text": "Jesus hebt die Hand und spricht: 'Schöpft nun und bringt es dem Festleiter!' Als der Diener die Kanne neigt, geschieht das Unfassbare: Kein Wasser fließt, sondern tiefdunkler, herrlich duftender Wein – purer rubinroter Glanz, der wie flüssiges Licht funkelt! Das allererste Wunder Jesu!"
    },
    {
        "scene": 5,
        "title": "Das Erstaunen des Festleiters",
        "text": "Der Speisemeister nimmt einen Schluck und reißt ungläubig die Augen auf. Er eilt zum Bräutigam und ruft voller Begeisterung: 'Jeder reicht zuerst den besten Wein und später den geringeren. Doch du hast den allerbesten Wein bis jetzt aufgehoben!'"
    },
    {
        "scene": 6,
        "title": "Freude im Überfluss & Kanal-Aufruf",
        "text": "Aus einer drohenden Katastrophe wurde das fröhlichste Fest aller Zeiten. Wo Jesus ist, verwandelt er Mangel in Überfluss und Traurigkeit in überströmende Freude! Hat dich dieses Wunder berührt? Dann lass ein Like da und abonniere diesen Kanal für mehr lebendige Bibelgeschichten in 3D!"
    }
]

async def main():
    print("Synthesizing German narration for 'Die Hochzeit zu Kana'...")
    for idx, item in enumerate(KANA_STORY, 1):
        fn = os.path.join(out_dir, f"scene_{idx}_{item['scene']}.mp3")
        print(f"  Scene {idx} [{item['title']}]: {item['text'][:45]}...")
        comm = edge_tts.Communicate(item["text"], "de-DE-ChristophNeural", rate="-2%")
        await comm.save(fn)
        await asyncio.sleep(0.3)
    print("All Kana narration scenes generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())


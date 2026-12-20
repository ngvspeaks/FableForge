# -*- coding: utf-8 -*-
"""
Der barmherzige Samariter - Deutsche Erzählung (Lukas 10, 25-37)
Cinematic Narration Engine with de-DE-ChristophNeural
"""

import os
import sys
import asyncio
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

out_dir = "storage/samariter/audio"
os.makedirs(out_dir, exist_ok=True)

SAMARITER_STORY = [
    {
        "scene": 1,
        "title": "Der gefährliche Weg",
        "text": "Es war einmal ein Mann, der von Jerusalem hinabzog nach Jericho. Der Weg führte durch eine raue, felsige Wüste, bekannt für seine steilen Schluchten und lauernden Gefahren."
    },
    {
        "scene": 2,
        "title": "Der Überfall",
        "text": "Plötzlich sprangen Räuber aus dem Hinterhalt! Sie überfielen den wehrlosen Wanderer, raubten ihm alles, schlugen ihn nieder und ließen ihn halbtot am staubigen Wegesrand liegen."
    },
    {
        "scene": 3,
        "title": "Priester und Levit gehen vorüber",
        "text": "Zufällig kam ein Priester denselben Weg herab. Er sah den schwer verletzten Mann – doch anstatt zu helfen, wechselte er auf die andere Straßenseite und ging schnell vorüber. Bald darauf kam auch ein Levit, ein Gelehrter des Tempels. Er trat heran, blickte auf den Mann – und eilte ebenfalls weiter."
    },
    {
        "scene": 4,
        "title": "Barmherzigkeit kennt keine Grenzen",
        "text": "Da ritt ein Samariter des Weges. In jener Zeit galten Samariter und Juden als Feinde. Doch als der Samariter den Verwundeten sah, zögerte er keine Sekunde. Tiefes Mitgefühl erfüllte sein Herz. Er eilte zu ihm, kniete nieder, linderte seine Schmerzen mit reinem Öl und Wein und verband behutsam seine Wunden."
    },
    {
        "scene": 5,
        "title": "Die Herberge und die Nächstenliebe",
        "text": "Er hob den geschwächten Mann vorsichtig auf sein eigenes Reittier und brachte ihn zu einer sicheren Herberge, wo er die ganze Nacht an seinem Bett wachte. Am nächsten Morgen gab er dem Wirt zwei Silbermünzen und sprach: 'Pflege ihn gut. Und was du mehr aufwendest, will ich dir bezahlen, wenn ich zurückkomme.'"
    },
    {
        "scene": 6,
        "title": "Die zeitlose Lehre",
        "text": "Jesus fragte: 'Wer von diesen dreien war nun dem der Nächste, der unter die Räuber gefallen war?' Der Gelehrte antwortete: 'Der, der Barmherzigkeit an ihm geübt hat.' Da sprach Jesus zu ihm: 'So gehe auch du hin – und handle ebenso.'"
    }
]

async def main():
    print("Synthesizing German narration for 'Der barmherzige Samariter'...")
    for idx, item in enumerate(SAMARITER_STORY, 1):
        fn = os.path.join(out_dir, f"scene_{idx}_{item['scene']}.mp3")
        print(f"  Scene {idx} [{item['title']}]: {item['text'][:40]}...")
        comm = edge_tts.Communicate(item["text"], "de-DE-ChristophNeural", rate="-3%")
        await comm.save(fn)
        await asyncio.sleep(0.3)
    print("All narration parts generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())


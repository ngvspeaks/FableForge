# -*- coding: utf-8 -*-
"""
Generates 4-part German children's choir vocals for 'Lasst uns froh und munter sein':
Stems:
1. Verse 1: "Lasst uns froh und munter sein und uns ganz von Herzen freun!"
2. Refrain 1: "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!"
3. Verse 2: "Dann stell' ich den Teller auf, Nik'laus legt gewiss was drauf."
4. Refrain 2: "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!"
5. Verse 3: "Wenn ich schlaf', dann träume ich: Jetzt bringt Nik'laus was für mich!"
6. Refrain 3: "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!"
7. Verse 4: "Wenn ich aufsteh', eilig lauf' ich zum Teller hin darauf."
8. Refrain 4: "Lustig, lustig, traleralera! Nun war Nik'lausabend da, nun war Nik'lausabend da!"
9. Outro: "Frohen Nikolaustag! Schaut mal in eure Stiefel!"
Output: storage/nikolaus/audio/vocal_stems/
"""

import os
import sys
import asyncio
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

out_dir = r"storage\nikolaus\audio\vocal_stems"
os.makedirs(out_dir, exist_ok=True)

cues = [
    ("intro_cheer", "Hui, schaut mal nach draußen! Es schneit! Bald kommt Sankt Nikolaus!", "+6%"),
    ("verse_1", "Lasst uns froh und munter sein und uns ganz von Herzen freun!", "+5%"),
    ("refrain_1", "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!", "+6%"),
    ("verse_2", "Dann stell' ich den Teller auf, Nik'laus legt gewiss was drauf!", "+5%"),
    ("refrain_2", "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!", "+6%"),
    ("verse_3", "Wenn ich schlaf', dann träume ich: Jetzt bringt Nik'laus was für mich!", "+4%"),
    ("refrain_3", "Lustig, lustig, traleralera! Bald ist Nik'lausabend da, bald ist Nik'lausabend da!", "+6%"),
    ("verse_4", "Wenn ich aufsteh', eilig lauf' ich zum Teller hin darauf!", "+6%"),
    ("refrain_4", "Lustig, lustig, traleralera! Nun war Nik'lausabend da, nun war Nik'lausabend da!", "+7%"),
    ("outro_cheer", "Frohen Nikolaustag allerseits! Schaut schnell in eure geputzten Stiefel!", "+3%")
]

voices = [
    ("florian", "de-DE-FlorianMultilingualNeural", "+8Hz"),
    ("seraphina", "de-DE-SeraphinaMultilingualNeural", "+12Hz"),
    ("amala", "de-DE-AmalaNeural", "+14Hz"),
    ("katja", "de-DE-KatjaNeural", "+4Hz")
]

async def main():
    print(f"Generating choir stems for 'Lasst uns froh und munter sein'...")
    sem = asyncio.Semaphore(5)
    
    async def render_one(cid, txt, spd, vname, vid, pitch):
        fn = os.path.join(out_dir, f"{cid}_{vname}.mp3")
        async with sem:
            comm = edge_tts.Communicate(txt, vid, rate=spd, pitch=pitch)
            await comm.save(fn)
            print(f"  Saved: {cid}_{vname}.mp3")

    tasks = []
    for cid, txt, spd in cues:
        for vname, vid, pitch in voices:
            tasks.append(render_one(cid, txt, spd, vname, vid, pitch))

    await asyncio.gather(*tasks)
    print("All vocal stems synthesized successfully!")

if __name__ == "__main__":
    asyncio.run(main())

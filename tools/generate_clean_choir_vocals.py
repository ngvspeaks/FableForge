# -*- coding: utf-8 -*-
import asyncio
import os
import edge_tts

out_dir = "storage/st_martin/audio/clean_vocals"
os.makedirs(out_dir, exist_ok=True)

# Define vocal cues: (filename_base, text, rate, pitch_offset)
cues = [
    ("intro_call", "Kommt alle mit zum Laternenumzug! Zündet eure Laternen an!", "+5%"),
    ("strophe_1", "Ich geh' mit meiner Laterne, und meine Laterne mit mir!", "+4%"),
    ("line_2", "Da oben leuchten die Sterne, und unten leuchten wir!", "+3%"),
    ("refrain_1", "Ein Lichtermeer zu Martins Ehr'! Rabimmel, rabammel, rabum! Rabum, bumm, bumm!", "+6%"),
    ("strophe_2", "Der Hahn, der kräht, die Katz' miaut, Rabimmel, rabammel, rabum!", "+5%"),
    ("strophe_3", "Laterne, Laterne, Sonne, Mond und Sterne! Brenne auf mein Licht, aber nur meine liebe Laterne nicht!", "+4%"),
    ("finale", "Mein Licht ist schön, könnt ihr es sehn? Mein Licht ist aus, ich geh' nach Haus! Rabimmel, rabammel, rabum!", "+5%"),
    ("outro", "Frohes Sankt-Martins-Fest allerseits! Teilt das Martinsbrot und seid füreinander da!", "+2%"),
]

# 4 distinct singers to create a multi-layered German children's choir
voices = [
    ("florian", "de-DE-FlorianMultilingualNeural", "+8Hz"),
    ("seraphina", "de-DE-SeraphinaMultilingualNeural", "+12Hz"),
    ("amala", "de-DE-AmalaNeural", "+15Hz"),
    ("katja", "de-DE-KatjaNeural", "+4Hz"),
]

async def generate_all():
    print("Generating 100% original claim-free children's choir vocal stems...")
    for cue_id, text, rate in cues:
        for v_name, voice_id, pitch in voices:
            fn = os.path.join(out_dir, f"{cue_id}_{v_name}.mp3")
            if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
                print(f"  Rendering {cue_id}_{v_name}...")
                comm = edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch)
                await comm.save(fn)
    print("All choral vocal stems generated successfully!")

if __name__ == "__main__":
    asyncio.run(generate_all())


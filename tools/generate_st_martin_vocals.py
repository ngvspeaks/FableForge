# -*- coding: utf-8 -*-
import asyncio
import edge_tts
import os

out_dir = 'storage/st_martin/audio'
os.makedirs(out_dir, exist_ok=True)

lines = [
    ("katja_intro", "de-DE-KatjaNeural", "+5%", "+2Hz", "Hallo liebe Kinder! Heute ist Sankt Martinstag! Nehmt eure bunten Laternen und lasst uns gemeinsam singen!"),
    ("katja_v1", "de-DE-KatjaNeural", "+2%", "+2Hz", "Ich geh' mit meiner Laterne, und meine Laterne mit mir! Da oben leuchten die Sterne, und unten leuchten wir!"),
    ("kids_refrain1", "de-DE-FlorianMultilingualNeural", "+4%", "+4Hz", "Ein Lichtermeer zu Martins Ehr! Rabimmel, rabammel, rabum!"),
    ("katja_v2", "de-DE-KatjaNeural", "+2%", "+2Hz", "Ich geh' mit meiner Laterne, und meine Laterne mit mir! Der Hahn, der kräht, die Katz' miaut!"),
    ("kids_refrain2", "de-DE-SeraphinaMultilingualNeural", "+4%", "+4Hz", "Rabimmel, rabammel, rabum!"),
    ("katja_v3", "de-DE-KatjaNeural", "+2%", "+2Hz", "Laterne, Laterne, Sonne, Mond und Sterne! Brenne auf, mein Licht, brenne auf, mein Licht, aber nur meine liebe Laterne nicht!"),
    ("katja_v4", "de-DE-KatjaNeural", "-2%", "+0Hz", "Sankt Martin, Sankt Martin, Sankt Martin ritt durch Schnee und Wind, sein Ross, das trug ihn fort geschwind. Sankt Martin ritt mit leichtem Mut, sein Mantel deckt ihn warm und gut!"),
    ("kids_outro", "de-DE-FlorianMultilingualNeural", "+2%", "+3Hz", "Mein Licht ist aus, ich geh' nach Haus! Rabimmel, rabammel, rabum! Schönen Martinstag!"),
]

async def main():
    for name, voice, rate, pitch, text in lines:
        fn = os.path.join(out_dir, f"{name}.mp3")
        print(f"Generating {name} ({voice})...")
        c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await c.save(fn)
    print("All vocal lines generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())

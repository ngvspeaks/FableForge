# -*- coding: utf-8 -*-
import asyncio
import os
import edge_tts

os.makedirs("storage/gamemesh_podcast_de/audio/stems", exist_ok=True)

async def test():
    c1 = edge_tts.Communicate("Willkommen bei Zero Latency!", "de-DE-ChristophNeural")
    await c1.save("storage/gamemesh_podcast_de/audio/stems/test_alex.mp3")
    c2 = edge_tts.Communicate("Hallo Alex, super heute hier zu sein!", "de-DE-TanjaNeural")
    await c2.save("storage/gamemesh_podcast_de/audio/stems/test_elena.mp3")
    print("Test stems generated ok")

asyncio.run(test())


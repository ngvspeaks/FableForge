# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - German narration (edge-tts, de-DE-ChristophNeural).
Saves per-scene mp3 + word timings (json) so subtitles sync to the actual speech.
Run from repo root:  python tools/generate_jesus_birth_audio.py
"""
import os
import sys
import json
import asyncio
import edge_tts

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S

sys.stdout.reconfigure(encoding="utf-8")
os.makedirs(S.AUDIO_DIR, exist_ok=True)


async def synth(text, rate, mp3_path):
    comm = edge_tts.Communicate(text, S.VOICE, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"w": chunk["text"],
                              "start": chunk["offset"] / 1e7,
                              "end": (chunk["offset"] + chunk["duration"]) / 1e7})
    with open(mp3_path.replace(".mp3", "_words.json"), "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
    return words


async def main():
    print("Synthesizing 'Die Geburt Jesu' narration...")
    for i, sc in enumerate(S.SCENES, 1):
        p = os.path.join(S.AUDIO_DIR, f"scene_{i}.mp3")
        w = await synth(sc["text"], S.RATE_LONG, p)
        print(f"  Scene {i} [{sc['title']}]: {len(w)} words")
        await asyncio.sleep(0.3)
    for i, ln in enumerate(S.SHORT_LINES, 1):
        p = os.path.join(S.AUDIO_DIR, f"short_{i}.mp3")
        w = await synth(ln["text"], S.RATE_SHORT, p)
        print(f"  Short line {i}: {len(w)} words")
        await asyncio.sleep(0.3)
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())

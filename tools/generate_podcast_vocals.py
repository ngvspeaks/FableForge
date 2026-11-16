# -*- coding: utf-8 -*-
import asyncio
import os
import sys
import edge_tts

out_dir = "storage/gamemesh_podcast/audio/stems"
os.makedirs(out_dir, exist_ok=True)

# Hosts:
# Alex: en-US-BrianMultilingualNeural (warm, charismatic, thoughtful)
# Elena: en-US-AvaMultilingualNeural (energetic, articulate, technical)
VOICE_ALEX = "en-US-BrianMultilingualNeural"
VOICE_ELENA = "en-US-AvaMultilingualNeural"

dialogue = [
    (1, "alex", "Welcome back to Zero Latency! Elena, let me ask you a question that every single competitive gamer or developer has screamed into the void: Have you ever lost a match-winning clutch in Valorant or Counter-Strike because of a micro-stutter, hopped on Reddit to complain, and everyone just told you, 'Skill issue, get better internet'?"),
    (2, "elena", "Oh, absolutely! Multiple times. And the most infuriating part is you know the server dropped packets, or the physics engine hiccuped. But that data is locked away inside some private Datadog or Sentry dashboard that only backend DevOps engineers at the game studio will ever see three weeks later."),
    (3, "alex", "Exactly! The machine telemetry and the player community live in two completely disconnected universes. On one side, cold metrics rotting in Grafana. On the other side, toxic Reddit threads with zero context. But today, we are breaking down a brand-new platform that is smashing those silos together: GameMesh AI."),
    (4, "elena", "GameMesh AI. Their one-liner honestly hooked me the second I saw it: 'The world's first AI-curated, event-driven gaming social network.' Think of it as bridging Twitch, Reddit, and Datadog into a single live, real-time arena."),
    (5, "alex", "Break down what actually happens when you play while connected to GameMesh. What does the gamer experience?"),
    (6, "elena", "Okay, picture this: You're in a high-stakes 1v3 situation. As the play happens, GameMesh's telemetry hooks are streaming live match events into an asynchronous message pipeline. If you land an insane flick or pull off an impossible clutch, an autonomous AI agent instantly detects the anomaly in the telemetry, clips the context, writes an engaging story-driven highlight, and pushes it right into your community feed within milliseconds."),
    (7, "alex", "Wait, so you don't have to manually scrub through two hours of VOD footage to find that 10-second clip?"),
    (8, "elena", "Zero scrubbing! But here's the game changer, Alex: It doesn't just do highlights. It watches for the bad stuff too. If an entire lobby experiences a 300 millisecond server lag spike, or a PhysX collision glitch occurs, GameMesh doesn't wait for thousands of angry tweets. It surfaces an automated community alert explaining: 'Lobby 402 experienced a 42 percent packet loss burst at 14:02 UTC.' Gamers get instant validation, and the studio engineers get an automated incident report before anyone even files a support ticket!"),
    (9, "alex", "That completely eliminates the toxic finger-pointing! Now, you know our listeners—they want to know what's under the hood. How is GameMesh processing thousands of raw game events every second without melting down or dropping frames?"),
    (10, "elena", "This is where the architecture gets seriously impressive. The backend backbone is built on Java 23 and Spring Boot 3.4, utilizing non-blocking asynchronous RabbitMQ topic exchanges. Game servers publish lightweight telemetry payloads, and topic queues route them concurrently to dedicated worker pools. We're talking thousands of events per second with virtually zero UI overhead."),
    (11, "alex", "And where does the AI fit into this pipeline? Because usually, sending real-time streaming data directly to a large language model causes insane latency or massive rate-limit crashes."),
    (12, "elena", "Right! They didn't just bolt an LLM onto an API endpoint. GameMesh uses Spring AI ChatClient as an autonomous agent. The agent ingests structured telemetry schemas—things like packet loss ratios, collision error codes, or chat transcripts—and applies intelligent prompt chaining. It assigns a severity score, determines sentiment, crafts a cinematic headline, and even outputs engineering recommendations."),
    (13, "alex", "And what happens when a third-party cloud LLM experiences downtime or returns a 503? Does the whole feed crash?"),
    (14, "elena", "Nope. They engineered bulletproof resilience. They have an exponential backoff retry mechanism paired with Dead-Letter Queues. Poison pills get isolated automatically so they can't poison the consumer loop. And if the cloud LLM goes dark, the consumer instantly falls back to local deterministic heuristics. The player never sees a broken feed or a spinning wheel."),
    (15, "alex", "That is textbook production-grade engineering. And there's one more feature that blew me away when I tested it—the in-browser demo recording."),
    (16, "elena", "Oh, the 1-Click Interactive Walkthrough! Most web apps make you open OBS or QuickTime to record demos. GameMesh built a native MediaRecorder engine with an automated virtual cursor tour right inside the DOM. You click one button, the interface runs a guided feature showcase, and it downloads a crisp, full-resolution webm walkthrough video instantly."),
    (17, "alex", "It's rare to see a project that solves a real social problem for gamers while simultaneously demonstrating elite distributed systems architecture with Java 23, RabbitMQ, and Spring AI."),
    (18, "elena", "GameMesh AI is proof that game data shouldn't be hidden in developer silos. When you democratize telemetry, you don't just fix bugs faster—you create an entirely new category of gaming culture."),
    (19, "alex", "Couldn't have said it better. To our listeners: whether you're an esports competitor, a backend engineer, or a game studio lead, check out GameMesh AI. The links to the architecture breakdown and repo are in the show notes below. Until next time on Zero Latency, keep your ping low and your frames high!"),
    (20, "elena", "See you in the arena!"),
]

async def render_dialogue():
    print(f"Rendering {len(dialogue)} dialogue turns for Alex & Elena...")
    for turn_idx, speaker, text in dialogue:
        fn = os.path.join(out_dir, f"turn_{turn_idx:02d}_{speaker}.mp3")
        voice = VOICE_ALEX if speaker == "alex" else VOICE_ELENA
        rate = "+3%" if speaker == "alex" else "+4%"
        pitch = "+0Hz" if speaker == "alex" else "+2Hz"
        if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
            print(f"  Turn {turn_idx:02d} [{speaker.upper()}]: {text[:50]}...")
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(fn)
    print("All dialogue stems generated successfully!")

if __name__ == "__main__":
    asyncio.run(render_dialogue())


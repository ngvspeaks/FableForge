# -*- coding: utf-8 -*-
"""
GameMesh AI German Podcast Vocal Generator
Hosts:
- Alex Vance: de-DE-ChristophNeural (Male, Product Strategist)
- Elena Rostova: de-DE-TanjaNeural (Female, Systems Architect)
Output: storage/gamemesh_podcast_de/audio/stems/turn_XX_speaker.mp3
"""

import os
import sys
import asyncio
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

stems_dir = "storage/gamemesh_podcast_de/audio/stems"
os.makedirs(stems_dir, exist_ok=True)

DE_SCRIPT = [
    {
        "turn": 1,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_intro",
        "text": "Willkommen zurück bei Zero Latency! Elena, mal eine Frage, die wohl jeder Gamer oder Entwickler schon mal laut in den Raum geschrien hat: Hast du jemals einen entscheidenden 1v3-Clutch in Valorant oder Counter-Strike wegen eines kurzen Rucklers verloren, wolltest dich auf Reddit beschweren, und alle antworteten nur: 'Skill Issue, besorg dir besseres Internet'?"
    },
    {
        "turn": 2,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_intro",
        "text": "Oh, absolut! Mehrmals. Und das Frustrierendste daran ist: Man weiß genau, dass der Server Pakete verloren hat oder die Physik-Engine kurz hing. Aber diese Daten liegen eingesperrt in internen Datadog- oder Sentry-Dashboards, die Entwickler erst drei Wochen später sehen."
    },
    {
        "turn": 3,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_intro",
        "text": "Ganz genau! Maschinentelemetrie und die Gaming-Community leben in zwei völlig getrennten Welten. Auf der einen Seite tote Metriken in Grafana, auf der anderen Seite toxische Reddit-Threads ohne jeden Kontext. Aber heute stellen wir eine neue Plattform vor, die genau das ändert: GameMesh AI."
    },
    {
        "turn": 4,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_overview",
        "text": "GameMesh AI. Der Slogan hat mich sofort begeistert: 'Das weltweit erste KI-kuratierte, ereignisgesteuerte soziale Netzwerk für Gaming.' Stellt euch vor: Twitch, Reddit und Datadog vereint in einer einzigen Echtzeit-Arena."
    },
    {
        "turn": 5,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_overview",
        "text": "Erklär uns mal genau, was passiert, wenn man mit GameMesh verbunden ist. Was erlebt der Spieler?"
    },
    {
        "turn": 6,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_clutch",
        "text": "Stell dir vor: Du bist in einer brenzligen 1v3-Situation. Währenddessen streamen GameMesh-Hooks Live-Events in eine asynchrone Pipeline. Wenn du einen unglaublichen Clutch holst, erkennt ein autonomer KI-Agent die Anomalie in den Telemetriedaten, schneidet den Kontext aus, generiert einen Story-Highlight und postet ihn innerhalb von Millisekunden in den Community-Feed."
    },
    {
        "turn": 7,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_clutch",
        "text": "Warte mal – man muss also nicht mehr zwei Stunden VOD-Aufnahmen manuell durchsuchen, um den Zehn-Sekunden-Clip zu finden?"
    },
    {
        "turn": 8,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_alerts",
        "text": "Überhaupt kein Suchen mehr! Aber das Geniale ist: Es funktioniert nicht nur für Highlights, sondern auch für Probleme. Wenn eine ganze Lobby einen 300-Millisekunden-Lag hat, wartet GameMesh nicht auf wütende Tweets. Das System postet sofort eine automatische Community-Meldung: 'Lobby 402 hatte 42 Prozent Paketverlust.' Die Spieler bekommen sofort Gewissheit – und die Entwickler erhalten automatisch einen Incident-Report!"
    },
    {
        "turn": 9,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_arch",
        "text": "Das beendet endlich die toxischen Schuldzuweisungen! Aber unsere Hörer wollen natürlich wissen, was unter der Haube steckt: Wie verarbeitet GameMesh tausende Events pro Sekunde, ohne dass die Benutzeroberfläche einfriert?"
    },
    {
        "turn": 10,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_arch",
        "text": "Hier wird die Architektur richtig spannend. Das Backend basiert auf modernstem Java 23 und Spring Boot 3.4, gekoppelt mit asynchronen RabbitMQ Topic Exchanges. Die Gameserver senden schlanke Telemetrie-Payloads, und Topic-Queues verteilen sie parallel an dedizierte Worker-Pools. Wir sprechen hier von tausenden Events pro Sekunde bei minimalem Overhead."
    },
    {
        "turn": 11,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_ai",
        "text": "Und wie passt die KI in diese Pipeline? Normalerweise führt das Senden von Echtzeit-Streaming-Daten an ein großes Sprachmodell doch zu enormen Latenzen oder Rate-Limit-Fehlern."
    },
    {
        "turn": 12,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_ai",
        "text": "Ganz genau! Man hat hier nicht einfach eine LLM-API drangeklebt. GameMesh nutzt Spring AI ChatClient als autonomen Agenten. Der Agent liest strukturierte Schemas – wie Paketverlustraten, Physik-Fehlercodes oder Chatprotokolle – und wendet intelligentes Prompt Chaining an. Er berechnet einen Schweregrad, analysiert die Stimmung, formuliert packende Headlines und liefert direkt technische Handlungsempfehlungen."
    },
    {
        "turn": 13,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_resilience",
        "text": "Und was passiert, wenn die Cloud-KI mal ausfällt oder einen 503-Fehler wirft? Bricht dann der gesamte Feed zusammen?"
    },
    {
        "turn": 14,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_resilience",
        "text": "Keineswegs. Die Entwickler haben eine extrem robuste Ausfallsicherheit eingebaut: Exponentielles Backoff mit Dead-Letter Queues isoliert fehlerhafte Nachrichten sofort. Und falls die Cloud-KI komplett offline ist, greift blitzschnell eine lokale, regelbasierte Heuristik. Für den Nutzer gibt es niemals Ladekreise oder fehlerhafte Feeds."
    },
    {
        "turn": 15,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_demo",
        "text": "Das ist echte Enterprise-Architektur. Und ein weiteres Feature hat mich beim Testen absolut umgehauen: die interaktive Demo-Aufnahme direkt im Browser."
    },
    {
        "turn": 16,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_demo",
        "text": "Oh, der 1-Klick-Walkthrough! Normalerweise muss man OBS oder QuickTime öffnen, um eine Demo aufzuzeichnen. GameMesh hat eine native MediaRecorder-Engine mit virtuellem Mauszeiger direkt im DOM integriert. Ein Klick, und die Web-App führt eine automatische Tour durch alle Features vor und exportiert sofort ein gestochen scharfes WebM-Video!"
    },
    {
        "turn": 17,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_conclusion",
        "text": "Es ist wirklich selten, ein Projekt zu sehen, das ein echtes Problem der Gaming-Community löst und gleichzeitig mit Java 23, RabbitMQ und Spring AI modernste verteilte Systeme demonstriert."
    },
    {
        "turn": 18,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_conclusion",
        "text": "GameMesh AI beweist: Telemetriedaten gehören nicht in geheime Silos. Wenn wir Daten demokratisieren, beheben wir nicht nur Bugs schneller – wir schaffen eine völlig neue Gaming-Kultur."
    },
    {
        "turn": 19,
        "speaker": "alex",
        "voice": "de-DE-ChristophNeural",
        "slide": "slide_conclusion",
        "text": "Dem ist nichts hinzuzufügen. An alle unsere Hörer – egal ob ihr Software-Entwickler, Esportler oder Studio-Leads seid: Schaut euch GameMesh AI an! Den Link zum GitHub-Repository findet ihr in der Beschreibung. Bis zum nächsten Mal bei Zero Latency: Haltet euren Ping niedrig und eure Framerate hoch!"
    },
    {
        "turn": 20,
        "speaker": "elena",
        "voice": "de-DE-TanjaNeural",
        "slide": "slide_conclusion",
        "text": "Wir sehen uns in der Arena!"
    }
]

async def generate_turn(item):
    t_idx = item["turn"]
    spk = item["speaker"]
    voice = item["voice"]
    text = item["text"]
    fn = os.path.join(stems_dir, f"turn_{t_idx:02d}_{spk}.mp3")
    
    if os.path.exists(fn) and os.path.getsize(fn) > 1000:
        print(f"  Turn {t_idx} [{spk.upper()}]: Already exists ({os.path.getsize(fn)} bytes)")
        return
        
    print(f"  Turn {t_idx} [{spk.upper()}]: {text[:45]}...")
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(fn)
    await asyncio.sleep(0.3)

async def main():
    print(f"Rendering 20 German dialogue turns for Alex (Christoph) & Elena (Tanja)...")
    for item in DE_SCRIPT:
        await generate_turn(item)
    print("All German dialogue stems generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())


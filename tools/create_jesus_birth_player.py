# -*- coding: utf-8 -*-
"""
Builds jesus_birth_player.html (repo root) + storage/jesus_birth/output/youtube_upload.md.
Reuses the Daniel player's stylesheet; chapter timestamps come from the real timeline.
"""
import os
import re
import sys
import json
import html

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S

sys.stdout.reconfigure(encoding="utf-8")
tl = json.load(open(os.path.join(S.AUDIO_DIR, "timeline.json"), encoding="utf-8"))
stl = json.load(open(os.path.join(S.AUDIO_DIR, "short_timeline.json"), encoding="utf-8"))


def mmss(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


chapters = "\n".join(f"{mmss(0 if i == 0 else sc['vis_start'])} - {sc['title']}" for i, sc in enumerate(tl["scenes"]))

TITLE = "Die Geburt Jesu – Die wahre Weihnachtsgeschichte | Bibelgeschichten für Kinder & Familie in 3D"
SHORT_TITLE = "Für ihn gab es KEINEN Platz! 😢⭐ Die Geburt Jesu #shorts #weihnachten"
DESC = f"""Die wahre Weihnachtsgeschichte – die Geburt Jesu (Lukas 2 & Matthäus 2) als berührende 3D-Animationsgeschichte für Kinder, Familien und alle, die das Wunder von Weihnachten neu erleben wollen!

Der Engel Gabriel besucht Maria in Nazareth. Josef und Maria machen sich auf den beschwerlichen Weg nach Bethlehem – doch in der überfüllten Stadt gibt es keinen Platz für sie. In einem einfachen Stall, zwischen Ochs und Esel, wird in der Heiligen Nacht der Retter der Welt geboren.

Engel verkünden den Hirten auf dem Feld die große Freude, und ein heller Stern führt die Weisen aus dem Morgenland zur Krippe. Gottes größtes Geschenk kam nicht in einen Palast – sondern als kleines Kind in eine Krippe.

⏱️ KAPITEL:
{chapters}

📖 BIBELSTELLEN:
Lukas 1,26-38 • Lukas 2,1-20 • Matthäus 2,1-11

🎵 Musik: „Stille Nacht, heilige Nacht“ (Franz Xaver Gruber, 1818) – eigene Instrumentalfassung

✨ Perfekt für:
Heiligabend mit der Familie, Kindergottesdienst, Krippenspiel-Vorbereitung, Religionsunterricht, Adventszeit und Gutenachtgeschichten!

❤️ Frohe Weihnachten! Wenn dich die Geschichte berührt hat, schenke uns ein Like, teile das Video mit deiner Familie und abonniere den Kanal für mehr Bibelgeschichten in 3D!

#Weihnachten #GeburtJesu #Weihnachtsgeschichte #Bibelgeschichten #Kinderbibel #Lukas2 #Krippe #Bethlehem #StilleNacht #Bibel3D #FroheWeihnachten"""
SHORT_DESC = """Für Jesus gab es in Bethlehem keinen Platz – und doch kam in dieser Nacht das größte Geschenk der Welt! ⭐ Die Geburt Jesu in 3D. Frohe Weihnachten! 🎄

📖 Lukas 2 • Matthäus 2
#shorts #weihnachten #geburtjesu #bibel #weihnachtsgeschichte #krippe #bethlehem"""
TAGS = ("geburt jesu, weihnachtsgeschichte, weihnachtsgeschichte für kinder, die geburt jesu für kinder, lukas 2, "
        "jesus geburt, krippe bethlehem, heilige nacht, stille nacht, bibelgeschichten für kinder, kinderbibel deutsch, "
        "weihnachten bibel, krippenspiel, christliche animation, bibel 3d, frohe weihnachten")

src = open("daniel_player.html", encoding="utf-8").read()
head = src[:src.index("<body>")]
head = re.sub(r"<title>.*?</title>", "<title>Die Geburt Jesu – Bibelgeschichten in 3D (Lukas 2)</title>", head, flags=re.S)
script = src[src.index("<script>"):]
e = html.escape
files = [("output/jesus_birth_16x9.mp4", "🎬 16:9 Full HD Video (1080p)"),
         ("output/jesus_birth_short_9x16.mp4", f"📱 9:16 Short ({stl['total_duration']:.0f}s)"),
         ("output/jesus_birth_thumbnail.jpg", "🖼️ YouTube Thumbnail"),
         ("audio/master_audio.mp3", "🎵 16:9 Soundtrack (MP3)"),
         ("audio/short_master.mp3", "🎵 Short Soundtrack (MP3)")]
files += [(f"images/{k}.png", f"🎨 Szene: {k}") for k in S.IMAGES]
links = "\n".join(f'                <a class="file-link" href="storage/jesus_birth/{p}" target="_blank">{e(l)}</a>' for p, l in files)


def box(i, label, text):
    return (f'            <div style="margin-top: 18px;">\n                <b>{label}</b>\n'
            f'                <div class="copy-box" id="{i}">{e(text)}<button class="copy-btn" onclick="copyText(\'{i}\')">Kopieren</button></div>\n            </div>')


body = f"""<body>

    <header>
        <div class="badge"><span class="dot"></span><span>BIBELWUNDER IN 3D • LUKAS 2</span></div>
        <h1>Die Geburt <span>Jesu</span></h1>
        <p class="subtitle">Die wahre Weihnachtsgeschichte: vom Engel Gabriel über die Heilige Nacht im Stall von Bethlehem bis zum Stern der Weisen – in warmer 3D-Animationsoptik.</p>
    </header>

    <div class="tabs">
        <button class="tab-btn active" onclick="switchTab('landscape')">📺 16:9 Vollbild (YouTube)</button>
        <button class="tab-btn" onclick="switchTab('vertical')">📱 9:16 Short</button>
    </div>

    <div class="content-container">
        <div id="landscape-view" class="player-wrapper">
            <video controls autoplay id="video-16x9" poster="storage/jesus_birth/output/jesus_birth_thumbnail.jpg">
                <source src="storage/jesus_birth/output/jesus_birth_16x9.mp4" type="video/mp4">
            </video>
        </div>
        <div id="vertical-view" class="player-wrapper" style="display: none;">
            <video controls loop class="vertical" id="video-9x16">
                <source src="storage/jesus_birth/output/jesus_birth_short_9x16.mp4" type="video/mp4">
            </video>
        </div>

        <div class="card">
            <h2>📁 Generierte Dateien</h2>
            <div class="file-links">
{links}
            </div>
        </div>

        <div class="card">
            <h2>🚀 YouTube Studio Copy & Paste Paket</h2>
{box("yt-title", "Titel (16:9):", TITLE)}
{box("yt-desc", "Beschreibung (mit Kapiteln):", DESC)}
{box("yt-tags", "Tags:", TAGS)}
{box("yt-stitle", "Short-Titel:", SHORT_TITLE)}
{box("yt-sdesc", "Short-Beschreibung:", SHORT_DESC)}
        </div>
    </div>

    """
with open("jesus_birth_player.html", "w", encoding="utf-8") as f:
    f.write(head + body + script)

md = f"""# Die Geburt Jesu – YouTube Upload Pack (Deutsch)

## Files
* Full video (16:9): `storage/jesus_birth/output/jesus_birth_16x9.mp4`
* Short (9:16): `storage/jesus_birth/output/jesus_birth_short_9x16.mp4`
* Thumbnail: `storage/jesus_birth/output/jesus_birth_thumbnail.jpg`

## Title (16:9) – {len(TITLE)} chars
```text
{TITLE}
```

## Short title
```text
{SHORT_TITLE}
```

## Description (16:9)
```text
{DESC}
```

## Short description
```text
{SHORT_DESC}
```

## Tags
```text
{TAGS}
```

## Upload tips
* Publish the full video by ~Dec 15 so it ranks before Christmas searches peak (Dec 20–26).
* Post the Short 1–2 days after the full video and link it as the "related video".
* Audience: "Not made for kids" unless the channel is already set to Made for Kids (affects comments & recommendations).
"""
with open(os.path.join(S.OUT_DIR, "youtube_upload.md"), "w", encoding="utf-8") as f:
    f.write(md)
print("Wrote jesus_birth_player.html and output/youtube_upload.md")
print(chapters)

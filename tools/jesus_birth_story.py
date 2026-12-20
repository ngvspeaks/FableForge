# -*- coding: utf-8 -*-
"""
Die Geburt Jesu (Lukas 1-2, Matthäus 2) - single source of truth.
Every jesus_birth script (audio, mastering, images, 16:9, 9:16, thumbnail) reads from here,
so scene timing is always derived from the real narration length.
"""

PROJECT = "jesus_birth"
BASE = f"storage/{PROJECT}"
AUDIO_DIR = f"{BASE}/audio"
IMG_DIR = f"{BASE}/images"
OUT_DIR = f"{BASE}/output"

VOICE = "de-DE-ChristophNeural"
RATE_LONG = "-4%"
RATE_SHORT = "+8%"

TOP_LEFT = "BIBELWUNDER IN 3D"
TOP_CENTER = "DIE GEBURT JESU  •  LUKAS 2"
TOP_RIGHT = "FROHE WEIHNACHTEN"
SUB_TAG = "LUKAS 2"

# ---------------------------------------------------------------------------
# Shared visual style for SDXL (kept identical across scenes for consistency)
# ---------------------------------------------------------------------------
STYLE = ("3d animated feature film still, pixar disney style, cute stylized characters, "
         "soft cinematic lighting, highly detailed, volumetric light, depth of field, masterpiece, 8k render")
NIGHT = "at night, dark deep blue night sky full of stars, moonlight, nighttime"
MARY = "young mary with kind face wearing a light blue mantle over a white dress"
JOSEPH = "joseph, a gentle bearded man in a simple brown robe"
NEGATIVE = ("photo, photorealistic, ugly, deformed, disfigured, extra fingers, extra limbs, bad hands, "
            "bad anatomy, blurry, lowres, text, watermark, signature, logo, scary, horror, "
            "snow, modern clothing, cropped head, church, bell tower, steeple, cathedral, cross, christmas tree")
NIGHT_NEG = ", daylight, sun, sunset, sunrise, daytime, bright sky"

# image key -> (prompt, extra negative). Subject first, style last (SDXL weights early tokens more).
IMAGES = {
    "bethlehem_night": ("wide view of a small ancient middle eastern village of flat-roofed stone houses on a hill " + NIGHT + ", "
                        "one huge brilliant star of bethlehem shining above the village with long light rays, "
                        "tiny warm glowing windows, olive trees, peaceful holy christmas night, " + STYLE, NIGHT_NEG),
    "gabriel_mary":    ("a single young woman, " + MARY + ", kneeling on the floor of a simple stone house in nazareth, "
                        "looking up in awe with hands folded, a blinding brilliant heavenly golden light shines down on her from above, "
                        "glowing white feathers floating in the light beams, divine presence, " + STYLE,
                        ", wings, angel wings, second person, man, boy, halo on woman"),
    "journey":         ("side view, " + MARY + " riding sitting on the back of a small grey donkey, she is pregnant and smiling; "
                        "beside her walks " + JOSEPH + " holding the donkey rope and a wooden staff, bareheaded, "
                        "dusty path through rocky hills of judea at golden sunset, long shadows, epic landscape, " + STYLE,
                        ", hat, cowboy hat, empty donkey, rider missing, back view"),
    "no_room":         ("view from behind of two weary travelers with a small donkey, a man with a staff and a woman in a light blue mantle, "
                        "standing in a narrow ancient stone street of bethlehem " + NIGHT + ", in front of them a crowded inn "
                        "with a heavy wooden door half closed and warm light spilling out, a hanging oil lantern, busy shadows inside, "
                        "lonely sad mood, " + STYLE, NIGHT_NEG + ", child, little girl, faces, front view"),
    "manger":          ("nativity scene, newborn baby jesus wrapped in white cloth lying in a wooden manger filled with hay, "
                        + MARY + " and " + JOSEPH + " kneeling lovingly beside him, ox and donkey, cozy wooden stable at night, "
                        "warm golden candle light, soft holy glow around the baby, " + STYLE, ""),
    "shepherds_angel": ("view from behind of three small shepherds with staffs and their flock of sheep on a grassy hill " + NIGHT + ", "
                        "they look up at the sky where a gigantic brilliant golden heavenly light bursts through the clouds with long rays, "
                        "a luminous glowing figure of light in the center of the radiance, sparkles raining down, awe, " + STYLE,
                        NIGHT_NEG + ", moon, wings on shepherds, faces, front view"),
    "shepherds_kneel": ("in the center a wooden manger with hay and the glowing newborn baby jesus wrapped in white cloth, "
                        "on the left two bearded old shepherds in rough brown robes kneel and pray with their staffs and a little lamb, "
                        "on the right " + MARY + " sits smiling, inside a wooden stable at night, warm lantern light, "
                        "peaceful holy atmosphere, " + STYLE, ", empty manger, no baby, two women, duplicate mary"),
    "magi_star":       ("three wise men in rich colorful royal robes and turbans riding camels across desert dunes " + NIGHT + ", "
                        "following one huge brilliant star with long light rays, carrying golden treasure chests, majestic, " + STYLE, NIGHT_NEG + ", planet, moon, saturn, jupiter"),
}

# vertical (9:16) versions used by the Short (generated at 768x1344)
SHORT_IMAGES = ["no_room", "manger", "shepherds_angel", "magi_star", "bethlehem_night"]

# ---------------------------------------------------------------------------
# Long-form scenes. effect: stars | godrays | dust | lanterns | candle | heaven | sparkle
# pan: (zoom_start, zoom_end, pan_x, pan_y)
# ---------------------------------------------------------------------------
SCENES = [
    {"title": "Die heilige Nacht", "image": "bethlehem_night", "effect": "stars", "kb": (1.12, 1.0, 0.0, 0.02),
     "text": "In der dunkelsten Nacht wurde ein Licht geboren. Ein Licht, das die ganze Welt verändern sollte. "
             "Dies ist die Geschichte der allerersten Weihnacht."},
    {"title": "Der Engel Gabriel", "image": "gabriel_mary", "effect": "godrays_left", "kb": (1.0, 1.09, 0.02, -0.01),
     "text": "In der kleinen Stadt Nazareth lebte eine junge Frau namens Maria. Eines Tages erfüllte ein strahlendes Licht ihr Zimmer. "
             "Der Engel Gabriel stand vor ihr und sprach: Fürchte dich nicht, Maria! Du wirst einen Sohn bekommen, "
             "und du sollst ihm den Namen Jesus geben. Maria neigte ihr Haupt und sagte: Mir geschehe, wie du gesagt hast."},
    {"title": "Der weite Weg", "image": "journey", "effect": "dust", "kb": (1.04, 1.1, -0.03, 0.0),
     "text": "Einige Monate später befahl Kaiser Augustus, dass sich alle Menschen in ihrer Heimatstadt eintragen lassen mussten. "
             "So machte sich Josef mit Maria, die ein Kind erwartete, auf den langen, beschwerlichen Weg nach Bethlehem. "
             "Tag für Tag zogen sie über staubige Pfade und steinige Hügel."},
    {"title": "Kein Platz in der Herberge", "image": "no_room", "effect": "lanterns", "kb": (1.0, 1.1, 0.0, 0.0),
     "text": "Als sie endlich in Bethlehem ankamen, war es bereits Nacht. Die Stadt war überfüllt. "
             "Josef klopfte an eine Tür nach der anderen. Doch überall hieß es: Kein Platz! Wir haben keinen Platz mehr für euch."},
    {"title": "Christus ist geboren", "image": "manger", "effect": "candle", "kb": (1.0, 1.12, 0.0, 0.02),
     "text": "Schließlich fanden sie Unterschlupf in einem einfachen Stall, zwischen Ochs und Esel. "
             "Und dort, in dieser stillen, heiligen Nacht, brachte Maria ihren Sohn zur Welt. "
             "Sie wickelte ihn in Windeln und legte ihn in eine Krippe. Der Retter der Welt war geboren."},
    {"title": "Die Botschaft der Engel", "image": "shepherds_angel", "effect": "heaven", "kb": (1.08, 1.0, 0.0, -0.02),
     "text": "Auf den Feldern vor Bethlehem hüteten Hirten in dieser Nacht ihre Schafe. "
             "Plötzlich umstrahlte sie ein gewaltiges Licht, und ein Engel des Herrn trat zu ihnen. "
             "Fürchtet euch nicht! Ich verkündige euch große Freude: Euch ist heute der Heiland geboren! "
             "Und auf einmal sang die ganze himmlische Heerschar: Ehre sei Gott in der Höhe, und Frieden auf Erden!"},
    {"title": "Anbetung an der Krippe", "image": "shepherds_kneel", "effect": "candle", "kb": (1.0, 1.08, -0.02, 0.0),
     "text": "Die Hirten eilten nach Bethlehem und fanden das Kind, genau wie der Engel gesagt hatte. "
             "Voller Staunen knieten sie vor der Krippe nieder. "
             "Maria aber behielt all diese Worte und bewegte sie in ihrem Herzen."},
    {"title": "Der Stern der Weisen", "image": "magi_star", "effect": "stars", "kb": (1.0, 1.09, 0.03, 0.0),
     "text": "Weit im Osten sahen Sterndeuter einen hellen, neuen Stern am Himmel. "
             "Sie folgten ihm über Wüsten und Berge, bis er über dem Ort stehen blieb, wo das Kind war. "
             "Voller Freude brachten sie ihm ihre Schätze: Gold, Weihrauch und Myrrhe."},
    {"title": "Das Wunder von Weihnachten", "image": "bethlehem_night", "effect": "sparkle", "kb": (1.0, 1.14, 0.0, -0.02),
     "text": "Gott schenkte der Welt sein größtes Geschenk. Nicht in einem Palast, sondern in einer kleinen Krippe. "
             "Das ist das Wunder von Weihnachten. Frohe Weihnachten! "
             "Wenn dir diese Geschichte gefallen hat, schenke uns ein Like und abonniere für mehr Bibelgeschichten in 3D!"},
]

# ---------------------------------------------------------------------------
# 9:16 Short: sentences are voiced separately so cuts land exactly on the words.
# ---------------------------------------------------------------------------
SHORT_HOOK_TOP = "KEIN PLATZ FÜR IHN?!"
SHORT_HOOK_SUB = "Die Geburt Jesu"
SHORT_LINES = [
    {"image": "no_room", "effect": "lanterns",
     "text": "Für ihn gab es nirgendwo Platz! Josef klopfte an jede Tür in Bethlehem, doch alle Herbergen waren voll."},
    {"image": "manger", "effect": "candle",
     "text": "In einem einfachen Stall, zwischen Ochs und Esel, brachte Maria ihr Kind zur Welt."},
    {"image": "shepherds_angel", "effect": "heaven",
     "text": "Doch in dieser Nacht erstrahlte der Himmel! Engel riefen den Hirten zu: Euch ist heute der Retter geboren!"},
    {"image": "magi_star", "effect": "stars",
     "text": "Und ein heller Stern führte die Weisen aus dem Morgenland zur Krippe."},
    {"image": "bethlehem_night", "effect": "sparkle",
     "text": "Das größte Geschenk kam als kleines Kind. Frohe Weihnachten! Abonniere für mehr Bibelwunder in 3D!"},
]

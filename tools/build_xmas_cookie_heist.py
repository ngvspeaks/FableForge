# -*- coding: utf-8 -*-
"""
"The Cookie Heist" - 22 s Christmas cartoon Short (1080x1920, 30 fps, no dialogue).

A ginger cat guards Santa's cookies and dozes off. An elf-hat mouse steals one,
the chase loops around the Christmas tree, the cat gets wrapped in the lights,
the mouse crowns him with the tree star and plugs him in.

Everything (characters, room, music, sound effects) is generated in code:
  python tools/build_xmas_cookie_heist.py            -> full render
  python tools/build_xmas_cookie_heist.py --preview  -> contact sheet only
Output: storage/xmas_cookie_heist/output/xmas_cookie_heist_short_9x16.mp4
"""

import os
import sys
import math
import wave
import subprocess
from multiprocessing import Pool

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartoon_rig import (SS, INK, Pen, track, seg, clamp, arc, smooth, render_tile, paste,
                         draw_cat, draw_mouse, draw_cookie, draw_star, BULB_COLORS)

W, H, FPS, DUR = 1080, 1920, 30, 22.0
NF = int(DUR * FPS)
G = 1620                 # floor line for characters
TT = 1198                # table top surface
CAT_S, MOUSE_S = 1.14, 1.38
CAT_HOME = 860
STRIP = (700, 1598, 830, 1632)
SOCKET = (742, 1606)
# chase circle around the tree
CX, RX, CY, RY = 290, 265, 1560, 60
OUT = "storage/xmas_cookie_heist"
FONT_IMPACT = "C:/Windows/Fonts/impact.ttf"
FONT_COMIC = "C:/Windows/Fonts/comicbd.ttf"

# =============================================================== timeline ==

def circ(theta):
    s = math.sin(theta)
    return (CX + RX * math.cos(theta), CY - RY * s, s > 0.0, 1 - 0.12 * max(0.0, s),
            -1 if s > 0 else 1)


def cat_state(t):
    """-> x, y, depth_back(bool), pose dict"""
    p = dict(t=t, scale=CAT_S, face=-1)
    x, y, back = CAT_HOME, G, False
    breath = math.sin(2 * math.pi * t / 1.8)
    if t < 7.8:                                    # asleep on guard duty
        p.update(eye_b="closed", eye_f="closed", mouth="o" if breath > 0.2 else "smile",
                 sy=1 + 0.03 * breath, tilt=12 + 6 * breath, arm_f=4, arm_b=-6, tail=t * 1.5)
    elif t < 8.1:                                  # one eye opens
        p.update(eye_b="closed", eye_f="half", mouth="flat", tilt=track(t, [(7.8, 12), (8.1, 0)]),
                 arm_f=4, arm_b=-6, look=(0.9, 0.1))
    elif t < 8.3:
        p.update(eye_b="open", eye_f="open", mouth="flat", look=(1.0, 0.2), arm_f=4, arm_b=-6)
    elif t < 8.7:                                  # double take: eyes pop
        u = seg(t, 8.3, 8.45)
        p.update(es=track(t, [(8.3, 1.0), (8.45, 2.0, "back")]), mouth="scream",
                 sy=1 + 0.15 * u, bob=30 * math.sin(math.pi * seg(t, 8.3, 8.7)),
                 arm_f=track(t, [(8.3, 4), (8.42, 150)]), arm_b=track(t, [(8.3, -6), (8.42, -150)]),
                 look=(1.0, 0.0))
    elif t < 9.2:                                  # wind-up: legs spin in place
        u = seg(t, 8.7, 8.85)
        p.update(sx=1 + 0.16 * u, sy=1 - 0.2 * u, lean=26 * u, stride=55, phase=t * 42, lift=50,
                 eye_b="angry", eye_f="angry", mouth="grin", arm_f=70, arm_b=-70, elbow_f=-20,
                 look=(1.0, 0.0), tail=t * 12)
    elif t < 9.45:                                 # ZIP
        u = seg(t, 9.2, 9.45, )
        x = CAT_HOME + (CX + RX - CAT_HOME) * u
        y = G + (CY - G) * u
        p.update(sx=1.35, sy=0.85, lean=28, stride=60, phase=t * 40, eye_b="angry", eye_f="angry",
                 mouth="grin", arm_f=85, arm_b=-40)
    elif t < 13.0:                                 # chase loops around the tree
        th = 6 * math.pi * (t - 9.45) / 3.55
        x, y, back, sc, face = circ(th)
        p.update(face=face, scale=CAT_S * sc, stride=55, phase=t * 30, lean=22, eye_b="angry",
                 eye_f="angry", mouth="grin", arm_f=85, arm_b=-35, elbow_f=0, tail=t * 14,
                 wrap=track(t, [(9.6, 0.0), (13.0, 0.8, "lin")]), look=(1.0, 0.0))
    elif t < 14.2:                                 # spins out, wrapped up
        u = seg(t, 13.0, 14.2)
        x = (CX + RX) + (430 - (CX + RX)) * math.sin(u * math.pi / 2)
        y = CY + (G - CY) * u
        p.update(face=1, spin=-1080 * (1 - (1 - u) ** 2), wrap=0.8 + 0.2 * u, arm_f=4, arm_b=-4,
                 elbow_f=0, elbow_b=0, eye_b="dizzy" if u > 0.4 else "angry",
                 eye_f="dizzy" if u > 0.4 else "angry", mouth="wavy" if u > 0.4 else "o")
    elif t < 16.45:                                # stands there, tied up
        x = 430
        dz = t < 15.0
        p.update(face=1, wrap=1.0, arm_f=4, arm_b=-4, elbow_f=0, elbow_b=0,
                 tilt=8 * math.sin(t * 5) * (1 if dz else 0.2),
                 eye_b="dizzy" if dz else "flat", eye_f="dizzy" if dz else "flat",
                 mouth="wavy" if dz else "flat", star=t >= 15.2, look=(0.3, -0.6) if t >= 15.2 else (0.3, 0))
    elif t < 17.0:                                 # ZAP!
        x = 430 + 7 * math.sin(t * 97)
        p.update(face=1, wrap=1.0, lit=True, star=True, frizz=1.0, es=1.7, mouth="scream",
                 eye_b="open", eye_f="open", arm_f=4, arm_b=-4, elbow_f=0, elbow_b=0,
                 sy=1 + 0.04 * math.sin(t * 80), look=(0.0, 0.0))
    else:                                          # glowing, deeply unimpressed
        x = 430
        blink = 20.15 < t < 20.3
        p.update(face=1, wrap=1.0, lit=True, star=True, frizz=max(0.0, 1 - (t - 17.0) / 0.35),
                 eye_b="closed" if blink else "flat", eye_f="closed" if blink else "flat",
                 mouth="frown", arm_f=4, arm_b=-4, elbow_f=0, elbow_b=0, look=(0.6, 0.1),
                 sy=1 - 0.04 * math.sin(math.pi * seg(t, 19.3, 19.9)), brow=-0.4 if t > 19.3 else 0)
    return x, y, back, p


def mouse_state(t, cat_anchor_head=None):
    p = dict(t=t, scale=MOUSE_S, face=1, tail=t * 4)
    x, y, back = -200, G, False
    if t < 2.6:
        pass
    elif t < 5.0:                                  # tiptoe past the sleeping cat
        u = (t - 2.6) / 2.4
        x = -60 + 580 * u
        ph = 2 * math.pi * (t - 2.6) / 0.9
        p.update(stride=34, lift=70, phase=ph, bob=abs(math.sin(ph)) * 22, lean=-6, arm_f=95,
                 elbow_f=70, arm_b=70, elbow_b=70, eye_b="half", eye_f="half", look=(1.0, -0.2),
                 mouth="grin")
    elif t < 5.35:                                 # crouch
        x = 520
        u = seg(t, 5.0, 5.2)
        p.update(sx=1 + 0.15 * u, sy=1 - 0.2 * u, arm_f=20, arm_b=-20, look=(0.6, -0.8), mouth="grin")
    elif t < 5.8:                                  # hop onto the table
        x, y = arc(t, 5.35, 5.8, (520, G), (575, TT), 170)
        p.update(sy=1.2, sx=0.88, arm_f=160, arm_b=-160, elbow_f=0, elbow_b=0, mouth="grin")
    elif t < 6.3:                                  # land + grab cookie
        x, y = 575, TT
        sq = 1 - 0.18 * math.sin(math.pi * seg(t, 5.8, 5.95))
        got = t >= 6.2
        p.update(sy=sq, sx=2 - sq, arm_f=80 if not got else 70, elbow_f=20 if not got else 60,
                 arm_b=40 if got else -10, elbow_b=60, hold="cookie" if got else None,
                 eye_b="open", eye_f="open", look=(0.4, 0.8) if not got else (0.6, 0.0),
                 mouth="o" if got else "grin", es=1.15 if got else 1.0)
    elif t < 8.3:                                  # munch munch
        x, y = 575, TT
        bites = 0 if t < 6.5 else 1 if t < 7.2 else 2
        chew = abs(math.sin((t - 6.5) * 17)) if t >= 6.5 else 0
        p.update(hold="cookie", bites=bites, arm_f=70, elbow_f=60, arm_b=40, elbow_b=60,
                 eye_b="happy", eye_f="happy", mouth="chew" if t >= 6.5 else "open", chew=chew,
                 sy=1 - 0.03 * chew)
    elif t < 8.9:                                  # caught!
        x, y = 575, TT
        p.update(hold="cookie", bites=2, arm_f=70, elbow_f=60, arm_b=40, elbow_b=60, es=1.6,
                 mouth="o", look=(1.0, -0.3), sweat=t > 8.45,
                 face=1 if t < 8.6 else -1, sy=1 - 0.15 * seg(t, 8.6, 8.8))
    elif t < 9.25:                                 # hop down
        x, y = arc(t, 8.9, 9.25, (575, TT), (CX + RX, CY), 90)
        p.update(face=-1, hold="cookie", bites=2, arm_f=70, elbow_f=60, arm_b=40, elbow_b=60,
                 es=1.4, mouth="o", sy=1.15, sx=0.9)
    elif t < 12.0:                                 # 2 laps round the tree
        th = 4 * math.pi * (t - 9.25) / 2.75
        x, y, back, sc, face = circ(th)
        p.update(face=face, scale=MOUSE_S * sc, stride=55, lift=60, phase=t * 34, lean=18,
                 hold="cookie", bites=2, arm_f=70, elbow_f=60, arm_b=40, elbow_b=60,
                 mouth="grin", tail=t * 20, look=(1.0, 0.0))
    elif t < 12.4:                                 # exit right
        u = seg(t, 12.0, 12.4)
        x = (CX + RX) + 170 * u
        y = CY + (G - CY) * u
        p.update(stride=55 * (1 - u), phase=t * 34, lean=18 * (1 - u) - 8 * u, hold="cookie", bites=2,
                 arm_f=70, elbow_f=60, arm_b=40, elbow_b=60, mouth="grin")
    elif t < 14.3:                                 # watches the cat spin, finishes cookie, laughs
        x = 740
        bites = 2 if t < 12.55 else 3 if t < 12.95 else 4
        if t < 13.3:
            chew = abs(math.sin((t - 12.5) * 17))
            p.update(face=-1, hold="cookie", bites=bites, arm_f=70, elbow_f=60, arm_b=40, elbow_b=60,
                     mouth="chew", chew=chew, eye_b="happy", eye_f="happy")
        else:
            shake = math.sin(t * 38)
            p.update(face=-1, arm_f=20, elbow_f=95, arm_b=20, elbow_b=95, mouth="grin",
                     eye_b="happy", eye_f="happy", lean=-10 + 4 * shake, sy=1 + 0.04 * shake,
                     bob=6 * abs(shake))
    elif t < 14.6:                                 # ta-da: the tree star
        x = 740
        p.update(face=-1, hold="star", arm_f=168, arm_b=-168, elbow_f=0, elbow_b=0, mouth="grin",
                 sy=1 + 0.08 * math.sin(math.pi * seg(t, 14.3, 14.6)))
    elif t < 15.1:                                 # hop onto the cat's head
        hx, hy = cat_anchor_head
        x, y = arc(t, 14.6, 15.1, (740, G), (hx, hy), 260)
        p.update(face=-1, hold="star", arm_f=168, arm_b=-168, elbow_f=0, elbow_b=0, mouth="grin",
                 sy=1.15, sx=0.9)
    elif t < 15.3:                                 # crowns him
        x, y = cat_anchor_head
        placed = t >= 15.2
        p.update(face=-1, hold=None if placed else "star", arm_f=110 if not placed else 40,
                 arm_b=-110 if not placed else -40, mouth="grin", eye_b="happy" if placed else "open",
                 eye_f="happy" if placed else "open")
    elif t < 15.75:                                # hop down next to the plug
        x, y = arc(t, 15.3, 15.75, cat_anchor_head, (560, G), 120)
        p.update(face=1, arm_f=150, arm_b=-150, sy=1.12, sx=0.92, mouth="grin")
    elif t < 15.9:                                 # pick up plug
        x = 560
        p.update(face=1, lean=28 * math.sin(math.pi * seg(t, 15.75, 15.9)), arm_f=60, hold="plug",
                 mouth="grin")
    elif t < 16.35:                                # scurry to the power strip
        u = seg(t, 15.9, 16.35)
        x = 560 + (SOCKET[0] - 60 - 560) * u
        p.update(face=1, stride=50, phase=t * 36, lean=15, hold="plug", arm_f=80, mouth="grin")
    elif t < 16.45:                                # plug in
        x = SOCKET[0] - 60
        p.update(face=1, lean=20, hold="plug", arm_f=90, mouth="grin", eye_b="angry", eye_f="angry")
    elif t < 17.0:                                 # startled hop back from the zap
        x, y = arc(t, 16.45, 16.8, (SOCKET[0] - 60, G), (SOCKET[0] - 20, G), 60)
        p.update(face=-1, es=1.5, mouth="o", arm_f=150, arm_b=-150)
        if t >= 16.8:
            x, y = SOCKET[0] - 20, G
    elif t < 18.2:                                 # giggles
        x = SOCKET[0] - 20
        shake = math.sin(t * 38)
        p.update(face=-1, arm_f=20, elbow_f=95, arm_b=20, elbow_b=95, mouth="grin", eye_b="happy",
                 eye_f="happy", lean=-10 + 4 * shake, sy=1 + 0.04 * shake, bob=5 * abs(shake))
    else:                                          # waves at the viewer, winks
        x = SOCKET[0] - 20
        wave_a = 150 + 22 * math.sin(t * 9)
        wink = 20.4 < t < 20.85
        p.update(face=1, arm_f=wave_a, elbow_f=-25, arm_b=-15, mouth="grin",
                 eye_f="happy" if wink else "open", eye_b="open", look=(0.4, 0.1))
    return x, y, back, p


def plate_cookies(t):
    return 3 if t < 6.2 else 2


# =========================================================== static layers ==

def _layer(size=(W, H)):
    img = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
    return img, Pen(img, (0, 0))


def make_background():
    img, pen = _layer()
    d = pen.d
    # wall gradient + wallpaper stripes
    wall = np.zeros((H * SS, W * SS, 4), np.uint8)
    yy = np.linspace(0, 1, H * SS)[:, None]
    top, bot = np.array([70, 24, 34]), np.array([128, 44, 46])
    col = top + (bot - top) * np.clip(yy / 0.75, 0, 1)
    wall[..., :3] = col[:, None, :].astype(np.uint8).repeat(W * SS, 1)
    xs = (np.arange(W * SS) // (60 * SS)) % 2 == 0
    wall[:, xs, :3] = np.clip(wall[:, xs, :3].astype(int) + 9, 0, 255).astype(np.uint8)
    wall[..., 3] = 255
    img.paste(Image.fromarray(wall))
    pen = Pen(img, (0, 0))
    # little gold diamonds on wallpaper
    for gx in range(30, W, 120):
        for gy in range(60, 1440, 140):
            pen.poly([(gx, gy - 8), (gx + 6, gy), (gx, gy + 8), (gx - 6, gy)], (190, 120, 60, 255), outline=None)
    # floor
    pen.poly([(0, 1450), (W, 1450), (W, H), (0, H)], (112, 64, 36, 255), outline=None)
    for i, fy in enumerate([1478, 1515, 1560, 1615, 1680, 1760, 1850]):
        pen.stroke([(0, fy), (W, fy)], 3, (82, 46, 26, 255))
    for i in range(12):
        fx = (i * 173) % W
        pen.stroke([(fx, 1450 + (i % 7) * 40), (fx + 6, 1490 + (i % 7) * 40)], 3, (82, 46, 26, 255))
    # rug
    pen.ellipse(520, 1700, 540, 150, (30, 96, 66, 255), outline=(20, 60, 40, 255), width=6, n=90)
    pen.ellipse(520, 1700, 490, 122, (30, 96, 66, 0) if False else (36, 112, 76, 255), outline=(210, 170, 70, 255), width=5, n=90)
    # baseboard
    pen.poly([(0, 1436), (W, 1436), (W, 1458), (0, 1458)], (60, 30, 22, 255), outline=None)
    # window (sky part; frame is an overlay so snow sits behind the mullions)
    pen.poly([(602, 322), (958, 322), (958, 798), (602, 798)], (22, 34, 78, 255), outline=None)
    sky = np.linspace(0, 1, 476)
    for i, v in enumerate(sky[::4]):
        c = (int(18 + 30 * v), int(28 + 40 * v), int(70 + 50 * v), 255)
        pen.poly([(602, 322 + i * 4), (958, 322 + i * 4), (958, 326 + i * 4), (602, 326 + i * 4)], c, outline=None)
    pen.ellipse(880, 410, 46, 46, (250, 244, 205, 255), outline=None)
    pen.ellipse(866, 396, 10, 8, (225, 218, 180, 255), outline=None)
    for sx, sy in [(650, 360), (720, 420), (690, 520), (820, 350), (930, 520)]:
        pen.ellipse(sx, sy, 2.5, 2.5, (255, 255, 230, 255), outline=None)
    pen.ellipse(700, 820, 180, 60, (235, 242, 255, 255), outline=None)
    pen.ellipse(900, 830, 150, 55, (225, 235, 252, 255), outline=None)
    # fireplace
    pen.poly([(745, 1020), (1050, 1020), (1050, 1450), (745, 1450)], (150, 62, 48, 255), width=5)
    for r, by in enumerate(range(1030, 1450, 28)):
        pen.stroke([(745, by), (1050, by)], 2, (110, 42, 34, 255))
        off = 0 if r % 2 == 0 else 30
        for bx in range(745 + off, 1050, 60):
            pen.stroke([(bx, by), (bx, by + 28)], 2, (110, 42, 34, 255))
    pen.poly([(802, 1450), (802, 1200), (830, 1165), (968, 1165), (996, 1200), (996, 1450)], (28, 14, 12, 255), width=5)
    pen.poly([(715, 990), (1080, 990), (1080, 1024), (715, 1024)], (88, 48, 28, 255), width=5)
    # garland on mantle
    gl = smooth([(720, 1000), (790, 1040), (860, 1004), (930, 1042), (1000, 1004), (1075, 1040)], 8)
    pen.stroke(gl, 22, (24, 96, 50, 255))
    for i in range(0, len(gl), 4):
        pen.ellipse(gl[i][0], gl[i][1] + 4, 6, 6, (220, 40, 40, 255), outline=None)
    # stockings
    for sx in (790, 905, 1010):
        pen.poly([(sx - 22, 1030), (sx + 22, 1030), (sx + 22, 1105), (sx + 42, 1118), (sx + 40, 1148),
                  (sx - 10, 1145), (sx - 22, 1120)], (205, 34, 40, 255), width=4)
        pen.poly([(sx - 26, 1022), (sx + 26, 1022), (sx + 26, 1046), (sx - 26, 1046)], (250, 250, 250, 255), width=4)
    # floor power strip lives in front layer; table in its own layer
    return img.reduce(SS)


def make_window_overlay():
    img, pen = _layer()
    wood = (236, 226, 208, 255)
    pen.poly([(580, 300), (980, 300), (980, 322), (580, 322)], wood, width=4)
    pen.poly([(580, 798), (980, 798), (980, 826), (580, 826)], wood, width=4)
    pen.poly([(580, 300), (602, 300), (602, 826), (580, 826)], wood, width=4)
    pen.poly([(958, 300), (980, 300), (980, 826), (958, 826)], wood, width=4)
    pen.poly([(774, 322), (786, 322), (786, 798), (774, 798)], wood, width=3)
    pen.poly([(602, 556), (958, 556), (958, 566), (602, 566)], wood, width=3)
    # curtains
    for (x0, x1, sgn) in ((540, 625, 1), (935, 1020, -1)):
        pts = [(x0, 270), (x1, 270)]
        pts += [(x1 - sgn * 0 if sgn > 0 else x1, 270)]
        pen.poly([(x0, 270), (x1, 270), (x1 - 20 * sgn if sgn > 0 else x1, 600),
                  (x1 + 10 * sgn if sgn > 0 else x1 - 30, 880), (x0, 880)] if sgn > 0 else
                 [(x0, 270), (x1, 270), (x1, 880), (x0 + 30, 880), (x0 + 20, 600)],
                 (24, 92, 56, 255), width=4)
    pen.poly([(530, 252), (1030, 252), (1030, 280), (530, 280)], (90, 52, 30, 255), width=4)
    # wreath above window
    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False):
        pen.ellipse(780 + 58 * math.cos(a), 170 + 58 * math.sin(a), 24, 20, (30, 120, 60, 255), width=3)
    for a in np.linspace(0, 2 * math.pi, 7, endpoint=False):
        pen.ellipse(780 + 58 * math.cos(a + 0.3), 170 + 58 * math.sin(a + 0.3), 7, 7, (220, 40, 40, 255), width=2)
    pen.poly([(760, 220), (800, 220), (812, 250), (780, 236), (748, 250)], (215, 35, 45, 255), width=3)
    return img.reduce(SS)


TREE_BOX = (0, 470, 560, 1600)   # x0, y0, x1, y1
TREE_X = 278


def _tree_bulbs():
    rng = np.random.RandomState(7)
    tiers = [(580, 800, 115), (700, 1000, 175), (860, 1210, 228), (1020, 1450, 270)]
    pts = []
    for (ty, by, hw) in tiers:
        for _ in range(9):
            v = rng.uniform(0.35, 0.95)
            y = ty + (by - ty) * v
            half = hw * v * 0.85
            pts.append((TREE_X + rng.uniform(-half, half), y))
    return pts


TREE_BULBS = _tree_bulbs()


def make_tree(phase):
    x0, y0, x1, y1 = TREE_BOX
    img = Image.new("RGBA", ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0))
    pen = Pen(img, (-x0, -y0))
    # pot + trunk
    pen.poly([(250, 1430), (306, 1430), (306, 1505), (250, 1505)], (100, 60, 34, 255), width=4)
    pen.poly([(196, 1495), (360, 1495), (344, 1580), (212, 1580)], (196, 40, 42, 255), width=5)
    pen.poly([(200, 1512), (356, 1512), (353, 1528), (203, 1528)], (226, 182, 70, 255), outline=None)
    tiers = [(1020, 1450, 270), (860, 1210, 228), (700, 1000, 175), (560, 800, 115)]
    for (ty, by, hw) in tiers:
        n = 9
        bottom = []
        for i in range(n + 1):
            bx = TREE_X - hw + 2 * hw * i / n
            bottom.append((bx, by + (12 if i % 2 else 0)))
        pts = [(TREE_X, ty)] + [bottom[-1]] + bottom[::-1][1:]
        pen.poly(pts, (28, 104, 58, 255), width=5)
        pen.poly([(TREE_X, ty + 20), (TREE_X - hw * 0.55, by - 10), (TREE_X - hw * 0.25, by - 14)],
                 (40, 130, 72, 255), outline=None)
    # gold garlands
    for (ty, by, hw) in tiers:
        yA = ty + (by - ty) * 0.55
        g = smooth([(TREE_X - hw * 0.5, yA - 30), (TREE_X, yA + 25), (TREE_X + hw * 0.55, yA - 10)], 10)
        pen.stroke(g, 6, (232, 190, 70, 255))
    # baubles
    rng = np.random.RandomState(3)
    cols = [(210, 36, 46, 255), (230, 190, 60, 255), (60, 110, 220, 255), (235, 235, 245, 255)]
    for i, (ty, by, hw) in enumerate(tiers):
        for k in range(4):
            v = rng.uniform(0.5, 0.95)
            y = ty + (by - ty) * v
            xx = TREE_X + rng.uniform(-hw * v * 0.75, hw * v * 0.75)
            pen.ellipse(xx, y, 15, 15, cols[(i + k) % 4], width=3.5)
            pen.ellipse(xx - 5, y - 5, 4, 4, (255, 255, 255, 255), outline=None)
    # light bulbs (blink phase)
    glow = []
    for i, (bx, by) in enumerate(TREE_BULBS):
        col = BULB_COLORS[i % 5]
        on = (i + phase) % 3 != 0
        c = col + (255,) if on else tuple(int(v * 0.5) for v in col) + (255,)
        pen.ellipse(bx, by, 7, 10, c, width=3)
        if on:
            glow.append((bx, by, 24, col))
    # star
    draw_star(pen, TREE_X, 548, 50, rot=0, lit=True)
    glow.append((TREE_X, 548, 90, (255, 220, 90)))
    # presents
    def gift(xa, ya, xb, yb, col, rib):
        pen.poly([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], col, width=5)
        mx = (xa + xb) / 2
        pen.poly([(mx - 7, ya), (mx + 7, ya), (mx + 7, yb), (mx - 7, yb)], rib, outline=None)
        pen.ellipse(mx - 16, ya - 8, 16, 9, rib, width=3)
        pen.ellipse(mx + 16, ya - 8, 16, 9, rib, width=3)
    gift(60, 1490, 190, 1582, (200, 34, 44, 255), (240, 200, 70, 255))
    gift(372, 1468, 486, 1582, (50, 96, 200, 255), (245, 245, 245, 255))
    gift(170, 1530, 250, 1588, (40, 150, 80, 255), (230, 40, 50, 255))
    gift(310, 1536, 392, 1590, (240, 190, 60, 255), (200, 34, 44, 255))
    return img.reduce(SS), glow


def make_table():
    img, pen = _layer()
    pen.poly([(585, 1214), (615, 1214), (622, 1440), (578, 1440)], (110, 62, 36, 255), width=5)
    pen.ellipse(600, 1452, 80, 16, (96, 54, 30, 255), width=5)
    pen.ellipse(600, 1212, 140, 26, (96, 54, 30, 255), width=5)
    pen.ellipse(600, 1200, 140, 26, (134, 78, 44, 255), width=5)
    # milk glass
    pen.poly([(650, 1110), (688, 1110), (684, 1192), (654, 1192)], (230, 240, 250, 255), width=4)
    pen.poly([(654, 1130), (684, 1130), (682, 1188), (656, 1188)], (255, 255, 255, 255), outline=None)
    # note card "FOR SANTA"
    pen.poly([(482, 1146), (548, 1140), (552, 1196), (486, 1200)], (252, 246, 228, 255), width=4)
    return img.reduce(SS)


_PLATE_CACHE = {}


def plate_tile(n):
    if n not in _PLATE_CACHE:
        img = Image.new("RGBA", (220 * SS, 110 * SS), (0, 0, 0, 0))
        pen = Pen(img, (-470, -1110))
        pen.ellipse(580, 1196, 78, 17, (250, 250, 250, 255), width=4)
        spots = [(548, 1182), (610, 1184), (578, 1160)][:n]
        for (cx, cy) in spots:
            pen.push(); pen.translate(cx, cy); pen.scale(1, 0.55)
            draw_cookie(pen, 0, 0, 34, 0)
            pen.pop()
        _PLATE_CACHE[n] = img.reduce(SS)
    return _PLATE_CACHE[n]


def make_strip(plugged):
    img = Image.new("RGBA", (180 * SS, 70 * SS), (0, 0, 0, 0))
    pen = Pen(img, (-680, -1580))
    x0, y0, x1, y1 = STRIP
    pen.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (232, 232, 228, 255), width=4)
    for sx in (742, 772, 800):
        pen.ellipse(sx, 1615, 7, 7, (60, 60, 60, 255), outline=None)
    pen.poly([(812, 1604), (824, 1604), (824, 1626), (812, 1626)],
             (255, 50, 40, 255) if plugged else (140, 30, 30, 255), width=2.5)
    if plugged:
        pen.poly([(730, 1592), (756, 1592), (756, 1614), (730, 1614)], (245, 245, 240, 255), width=3)
    return img.reduce(SS)


def make_fire(k):
    img = Image.new("RGBA", (200 * SS, 200 * SS), (0, 0, 0, 0))
    pen = Pen(img, (-800, -1260))
    rng = np.random.RandomState(100 + k)
    pen.capsule((830, 1440), (970, 1428), 13, (90, 50, 28, 255))
    pen.capsule((840, 1428), (960, 1440), 12, (110, 62, 34, 255))
    for layer, (col, sc) in enumerate([((240, 90, 30, 255), 1.0), ((255, 170, 40, 255), 0.7),
                                       ((255, 236, 140, 255), 0.4)]):
        pts = [(840, 1430)]
        n = 7
        for i in range(n):
            fx = 840 + 120 * (i + 0.5) / n
            h = (110 + rng.uniform(-30, 40)) * sc
            pts.append((fx - 6, 1430 - h * 0.45))
            pts.append((fx + rng.uniform(-6, 6), 1430 - h))
        pts.append((960, 1430))
        pts = [(900 + (x - 900) * (0.6 + 0.4 * sc), y) for (x, y) in pts]
        pen.poly(pts, col, outline=None)
    return img.reduce(SS)


def make_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.55) / (H * 0.6)) ** 2)
    return np.clip(1.08 - 0.42 * d ** 2, 0.55, 1.0).astype(np.float32)[..., None]


def text_img(text, size, fill, stroke=8, stroke_fill=(20, 12, 10), font=FONT_IMPACT, spacing=4):
    f = ImageFont.truetype(font, size)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = dummy.multiline_textbbox((0, 0), text, font=f, stroke_width=stroke, align="center", spacing=spacing)
    img = Image.new("RGBA", (int(bb[2] - bb[0]) + 20, int(bb[3] - bb[1]) + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).multiline_text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill, stroke_width=stroke,
                                       stroke_fill=stroke_fill, align="center", spacing=spacing)
    return img


# ============================================================ per frame ==

S = {}


def init_worker():
    S["bg"] = make_background()
    S["win"] = make_window_overlay()
    S["tree"] = [make_tree(k) for k in range(3)]
    S["table"] = make_table()
    S["strip"] = [make_strip(False), make_strip(True)]
    S["fire"] = [make_fire(k) for k in range(8)]
    S["vig"] = make_vignette()
    rng = np.random.RandomState(11)
    S["snow"] = [(rng.uniform(604, 956), rng.uniform(0, 476), rng.uniform(25, 60), rng.uniform(0, 6.28),
                  rng.uniform(1.5, 3.5)) for _ in range(70)]
    S["hook"] = text_img("WHO'S EATING\nSANTA'S COOKIES?", 118, (255, 255, 255), stroke=9)
    S["merry"] = text_img("MERRY\nCHRISTMAS!", 176, (236, 44, 52), stroke=11, stroke_fill=(255, 255, 255))
    S["merry2"] = text_img("(the cat did NOT approve)", 58, (255, 236, 150), stroke=6, font=FONT_COMIC)
    S["bang"] = text_img("!", 210, (240, 40, 40), stroke=10)
    S["crunch"] = text_img("CRUNCH!", 84, (255, 210, 60), stroke=8, font=FONT_COMIC).rotate(10, expand=True, resample=Image.BICUBIC)
    S["zap"] = text_img("BZZZT!", 120, (255, 236, 60), stroke=10, font=FONT_COMIC).rotate(-8, expand=True, resample=Image.BICUBIC)
    S["click"] = text_img("click", 52, (255, 255, 255), stroke=6, font=FONT_COMIC)
    S["z"] = [text_img("Z", s, (235, 240, 255), stroke=5, font=FONT_COMIC) for s in (40, 56, 72)]


def paste_center(frame, img, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    im = img
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1.0:
        a = np.array(im)
        a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        im = Image.fromarray(a, "RGBA")
    paste(frame, im, int(cx - im.width / 2), int(cy - im.height / 2))


def cable_points(a, b):
    ax, ay = a; bx, by = b
    dist = math.hypot(bx - ax, by - ay)
    mx, my = (ax + bx) / 2, max(ay, by) + 40 + 0.12 * dist
    my = min(my, G + 12)
    pts = []
    for u in np.linspace(0, 1, 30):
        x = (1 - u) ** 2 * ax + 2 * (1 - u) * u * mx + u * u * bx
        y = (1 - u) ** 2 * ay + 2 * (1 - u) * u * my + u * u * by
        pts.append((x, y))
    return pts


def draw_cable(frame, a, b, t, bulbs=True):
    d = ImageDraw.Draw(frame)
    pts = cable_points(a, b)
    d.line(pts, fill=(20, 50, 24, 255), width=9, joint="curve")
    d.line(pts, fill=(40, 110, 50, 255), width=5, joint="curve")
    if bulbs:
        for i in range(3, len(pts) - 2, 5):
            col = BULB_COLORS[i % 5]
            x, y = pts[i]
            d.ellipse([x - 6, y - 2, x + 6, y + 14], fill=col + (255,), outline=(30, 20, 20, 255), width=2)


def particles(frame, t, cat_xy, mouse_xy, mouse_face):
    d = ImageDraw.Draw(frame)
    # crumbs from bites
    for tb in (6.5, 7.2, 12.55, 12.95):
        if tb <= t < tb + 0.9:
            rng = np.random.RandomState(int(tb * 100))
            dt = t - tb
            mx = mouse_xy[0] + 70 * mouse_face
            my = mouse_xy[1] - 150
            for _ in range(12):
                vx, vy = rng.uniform(-260, 260), rng.uniform(-420, -120)
                x = mx + vx * dt
                y = my + vy * dt + 900 * dt * dt
                r = rng.uniform(3, 7)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 140, 78, 255), outline=(70, 40, 20, 255))
    # dust puffs: cat wind-up + zip, mouse landings
    def puff(x, y, age, size):
        r = size * (0.4 + age * 1.6)
        if age < 1:
            g = int(225 - 40 * age)
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(g, g - 8, g - 16, 255), outline=(90, 80, 70, 255), width=3)
    for k in range(8):
        t0 = 8.75 + k * 0.06
        if t0 <= t < t0 + 0.5:
            puff(CAT_HOME + 70 + k * 18, G - 10 - (k % 3) * 12, (t - t0) / 0.5, 26)
    for k in range(6):
        t0 = 9.2 + k * 0.05
        if t0 <= t < t0 + 0.6:
            puff(CAT_HOME - 30 - k * 50, G - 20 - (k % 2) * 20, (t - t0) / 0.6, 34)
    # speed lines during chase
    if 9.25 < t < 12.0 or 9.45 < t < 13.0:
        pass
    # tree star sparkles when mouse pulls the star (14.3)
    if 14.3 <= t < 15.0:
        u = (t - 14.3) / 0.7
        sx, sy = mouse_xy[0], mouse_xy[1] - 360
        for k in range(6):
            a = k * 1.047 + u * 3
            r = 40 + 70 * u
            x, y = sx + r * math.cos(a), sy + r * math.sin(a)
            s = 14 * (1 - u)
            d.polygon([(x, y - s), (x + s * 0.3, y - s * 0.3), (x + s, y), (x + s * 0.3, y + s * 0.3),
                       (x, y + s), (x - s * 0.3, y + s * 0.3), (x - s, y), (x - s * 0.3, y - s * 0.3)],
                      fill=(255, 240, 150, 255))
    # dizzy stars orbiting the cat's head
    if 13.6 <= t < 15.0:
        hx, hy = cat_xy[0] + 30, cat_xy[1] - 560
        for k in range(4):
            a = t * 6 + k * math.pi / 2
            x, y = hx + 110 * math.cos(a), hy + 26 * math.sin(a)
            s = 16
            d.polygon([(x, y - s), (x + s * 0.35, y - s * 0.3), (x + s, y - s * 0.2), (x + s * 0.5, y + s * 0.25),
                       (x + s * 0.6, y + s), (x, y + s * 0.55), (x - s * 0.6, y + s), (x - s * 0.5, y + s * 0.25),
                       (x - s, y - s * 0.2), (x - s * 0.35, y - s * 0.3)], fill=(255, 220, 60, 255), outline=(60, 40, 10, 255))
    # zap bolts
    if 16.45 <= t < 17.0:
        rng = np.random.RandomState(int(t * 60))
        for _ in range(7):
            a = rng.uniform(0, 2 * math.pi)
            r0 = 220
            x, y = cat_xy[0] + 20 + r0 * math.cos(a), cat_xy[1] - 300 + r0 * 1.2 * math.sin(a)
            pts = [(x, y)]
            for _ in range(4):
                x += rng.uniform(-30, 30) + 25 * math.cos(a)
                y += rng.uniform(-30, 30) + 25 * math.sin(a)
                pts.append((x, y))
            d.line(pts, fill=(40, 30, 10, 255), width=11)
            d.line(pts, fill=(255, 240, 80, 255), width=6)


def camera(t):
    """-> zoom, cx, cy, shake"""
    z = track(t, [(0, 1.32), (2.5, 1.32), (3.3, 1.18), (12.8, 1.18), (13.4, 1.2), (16.3, 1.2),
                  (16.5, 1.28, "out"), (18.6, 1.28), (19.4, 1.16)])
    cx = track(t, [(0, 760), (2.5, 760), (3.3, 520), (12.8, 520), (13.4, 540), (16.3, 540), (16.5, 560)])
    cy = track(t, [(0, 1330), (2.5, 1330), (3.3, 1230), (12.8, 1230), (13.4, 1200), (16.3, 1200),
                   (16.5, 1260), (18.6, 1260), (19.4, 1140)])
    shake = 0.0
    for (t0, dur, amp) in ((9.2, 0.25, 6), (14.15, 0.2, 8), (16.45, 0.55, 14)):
        if t0 <= t < t0 + dur:
            shake = amp * (1 - (t - t0) / dur)
    return z, cx, cy, shake


def render_frame(i):
    t = i / FPS
    frame = S["bg"].copy()
    d = ImageDraw.Draw(frame)
    # snow outside
    for (sx, sy, sp, ph, r) in S["snow"]:
        y = 322 + (sy + sp * t) % 476
        x = sx + 8 * math.sin(t * 1.3 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 248, 255, 255))
    frame.alpha_composite(S["win"])
    paste(frame, S["fire"][int(t * 10) % 8], 800, 1260)

    glows = [(900, 1380, 140, (255, 140, 40)), (900, 1330, 80, (255, 190, 80))]

    # characters
    cx_, cy_, cback, cpose = cat_state(t)
    ctile, cglow, canch = render_tile(draw_cat, cpose, (800, 900), (400, 820))
    cox, coy = int(cx_ - 400), int(cy_ - 820)
    cat_anchor = {k: (v[0] + cox, v[1] + coy) for k, v in canch.items()}
    glows += [(x + cox, y + coy, r, c) for (x, y, r, c) in cglow]
    head = cat_anchor.get("head_top", (cx_, cy_ - 560))
    mx_, my_, mback, mpose = mouse_state(t, (head[0], head[1] + 8))
    mtile, mglow, manch = render_tile(draw_mouse, mpose, (380, 520), (190, 480))
    mox, moy = int(mx_ - 190), int(my_ - 480)
    mouse_anchor = {k: (v[0] + mox, v[1] + moy) for k, v in manch.items()}

    def cat_cable():
        if 9.6 <= t < 14.2:
            draw_cable(frame, (330, 1240), cat_anchor["wire"], t)
        elif t >= 14.2:
            if t < 15.82:
                plug = (548, G + 6)
            elif t < 16.4:
                plug = mouse_anchor.get("hand", (560, G))
            else:
                plug = (SOCKET[0] - 10, SOCKET[1] - 4)
            draw_cable(frame, cat_anchor["wire"], plug, t)
            if t < 15.82:
                d2 = ImageDraw.Draw(frame)
                d2.rectangle([plug[0] - 2, plug[1] - 12, plug[0] + 22, plug[1] + 6], fill=(240, 240, 235, 255),
                             outline=(30, 20, 20, 255), width=3)

    if cback:
        cat_cable()
        paste(frame, ctile, cox, coy)
    if mback:
        paste(frame, mtile, mox, moy)

    tree_phase = int(t * 4) % 3
    ttile, tglow = S["tree"][tree_phase]
    paste(frame, ttile, TREE_BOX[0], TREE_BOX[1])
    glows += tglow
    frame.alpha_composite(S["table"])
    paste(frame, plate_tile(plate_cookies(t)), 470, 1110)
    paste(frame, S["strip"][1 if t >= 16.4 else 0], 680, 1580)

    if not cback:
        cat_cable()
    fronts = []
    if not cback:
        fronts.append((cy_, ctile, cox, coy))
    if not mback:
        fronts.append((my_ + (1000 if 14.6 <= t < 15.75 else 0), mtile, mox, moy))
    for _, tile, ox, oy in sorted(fronts, key=lambda f: f[0]):
        paste(frame, tile, ox, oy)

    particles(frame, t, (cx_, cy_), (mx_, my_), mpose.get("face", 1))

    # in-world text
    if 0.3 <= t < 7.8:
        for k in range(10):
            t0 = 0.3 + k * 0.75
            if t0 <= t < t0 + 1.6:
                u = (t - t0) / 1.6
                zi = S["z"][k % 3]
                paste_center(frame, zi, CAT_HOME - 40 + 60 * u + 15 * math.sin(u * 6), G - 640 - 170 * u,
                             scale=0.6 + 0.6 * u, alpha=min(1.0, 3 * (1 - u)))
    if 8.3 <= t < 9.0:
        u = seg(t, 8.3, 8.45)
        paste_center(frame, S["bang"], CAT_HOME - 20, G - 760, scale=track(t, [(8.3, 0.2), (8.45, 1.0, "back")]))
    for tb in (6.5, 7.2):
        if tb <= t < tb + 0.45:
            paste_center(frame, S["crunch"], 640 if tb == 6.5 else 520, 1000,
                         scale=track(t, [(tb, 0.4), (tb + 0.12, 1.0, "back")]))
    if 16.4 <= t < 16.8:
        paste_center(frame, S["click"], SOCKET[0] + 50, 1530, scale=track(t, [(16.4, 0.5), (16.5, 1.0, "back")]))
    if 16.45 <= t < 17.25:
        paste_center(frame, S["zap"], 520, 820, scale=track(t, [(16.45, 0.3), (16.6, 1.0, "back")]),
                     rot=3 * math.sin(t * 50))

    # glow (additive light) in world space
    arr = np.asarray(frame.convert("RGB"), dtype=np.float32)
    gl = np.zeros((H // 4, W // 4, 3), np.float32)
    flick = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7)
    for (x, y, r, c) in glows:
        k = flick if c == (255, 140, 40) else 1.0
        cv2.circle(gl, (int(x / 4), int(y / 4)), max(1, int(r / 4)), tuple(float(v) * 0.35 * k for v in c), -1,
                   lineType=cv2.LINE_AA)
    gl = cv2.GaussianBlur(gl, (0, 0), 5)
    gl = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
    arr = arr + gl * 0.9

    # camera
    z, ccx, ccy, shake = camera(t)
    hw, hh = W / (2 * z), H / (2 * z)
    ccx = clamp(ccx, hw, W - hw); ccy = clamp(ccy, hh, H - hh)
    sx = shake * math.sin(t * 91); sy = shake * math.cos(t * 77)
    M = np.array([[z, 0, W / 2 - z * ccx + sx], [0, z, H / 2 - z * ccy + sy]], np.float32)
    if z != 1.0 or shake:
        arr = cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    arr = arr * S["vig"]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # screen-space titles
    if 0.15 <= t < 2.9:
        sc = track(t, [(0.15, 0.3), (0.4, 1.0, "back")])
        a = 1.0 if t < 2.6 else 1 - (t - 2.6) / 0.3
        paste_center(out, S["hook"], W / 2, 300, scale=sc * (1 + 0.02 * math.sin(t * 8)), alpha=a)
    if t >= 18.8:
        sc = track(t, [(18.8, 0.2), (19.15, 1.0, "back")])
        paste_center(out, S["merry"], W / 2, 330 + 10 * math.sin(t * 4), scale=sc, rot=2 * math.sin(t * 3))
        if t >= 19.6:
            paste_center(out, S["merry2"], W / 2, 560, scale=track(t, [(19.6, 0.4), (19.8, 1.0, "back")]))
    return np.asarray(out.convert("RGB")).tobytes()


# ================================================================== audio ==

SR = 44100


def _t(d): return np.arange(int(d * SR)) / SR
def midi(n): return 440.0 * 2 ** ((n - 69) / 12.0)
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def nm(s):  # "G4" -> midi
    return 12 * (int(s[-1]) + 1) + NOTE[s[:-1]]


def place(buf, sig, t0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 >= len(buf):
        return
    n = min(len(sig), len(buf) - i0)
    buf[i0:i0 + n] += sig[:n] * gain


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def sweep(f0, f1, d, wave="sine", vib=0.0, vib_rate=0.0, expo=True):
    t = _t(d)
    u = t / d
    f = f0 * (f1 / f0) ** u if expo else f0 + (f1 - f0) * u
    if vib:
        f = f * (1 + vib * np.sin(2 * np.pi * vib_rate * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if wave == "sine":
        return np.sin(ph)
    if wave == "square":
        return np.sign(np.sin(ph)) * 0.6
    if wave == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    return 2 / np.pi * np.arcsin(np.sin(ph))


def env(n, a=0.005, decay=6.0):
    t = np.arange(n) / SR
    e = np.exp(-t * decay)
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def fade(sig, tail=0.02):
    n = min(len(sig), int(tail * SR))
    sig[-n:] *= np.linspace(1, 0, n)
    return sig


def pluck(f, d=0.35, bright=6):
    t = _t(d)
    s = sum((1.0 / h) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (7 + 5 * h)) for h in range(1, bright))
    return fade(s * env(len(t), 0.002, 2.0))


def bell(f, d=1.4, amp=1.0):
    t = _t(d)
    s = np.zeros_like(t)
    for ratio, a, dec in ((1, 1, 2.6), (2.0, 0.45, 3.5), (2.76, 0.35, 5), (5.4, 0.18, 8), (8.93, 0.08, 12)):
        s += a * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec)
    return fade(s * env(len(t), 0.002, 0.0) * amp)


def lead(f, d):
    t = _t(d)
    s = 0.55 * np.sign(np.sin(2 * np.pi * f * t)) + 0.6 * np.sin(2 * np.pi * f * t)
    k = np.ones(6) / 6
    s = np.convolve(s, k, "same")
    e = np.minimum(1, t / 0.006) * np.exp(-t * 3.0)
    return fade(s * e)


def noise(d, seed=0):
    return np.random.RandomState(seed).normal(0, 1, int(d * SR))


def build_audio(path):
    buf = np.zeros(int((DUR + 0.5) * SR))

    # --- music box "Silent Night" while the cat sleeps
    q = 0.36
    for n, beat, ln in (("G5", 0, 1.5), ("A5", 1.5, 0.5), ("G5", 2, 1), ("E5", 3, 3),
                        ("G5", 6, 1.5), ("A5", 7.5, 0.5), ("G5", 8, 1)):
        place(buf, bell(midi(nm(n)), 1.6), 0.15 + beat * q, 0.22)
    for n, beat in (("C4", 0), ("G3", 3)):
        place(buf, bell(midi(nm(n)), 2.2), 0.15 + beat * q, 0.12)

    # --- snoring (0 - 7.8)
    for k in range(5):
        t0 = 0.1 + k * 1.8
        if t0 > 7.6:
            break
        g = 0.5 if t0 < 2.6 else 0.3
        n_in = bandpass(noise(0.9, k), 180, 900)
        n_in *= (0.6 + 0.4 * np.sin(2 * np.pi * 34 * _t(0.9))) * np.sin(np.pi * _t(0.9) / 0.9)
        place(buf, n_in / (np.abs(n_in).max() + 1e-9), t0, 0.35 * g)
        wh = sweep(760, 1150, 0.6) * np.sin(np.pi * _t(0.6) / 0.6) ** 2
        place(buf, wh, t0 + 0.95, 0.10 * g)
    place(buf, bandpass(noise(0.12, 99), 150, 800) * env(int(0.12 * SR), 0.002, 25), 7.8, 0.5)  # snort

    # --- sneaky pizzicato (2.6 - 7.8)
    line = ["E3", "G3", "A3", "A#3", "B3", "A#3", "A3", "G3"]
    k = 0
    tt = 2.6
    while tt < 7.75:
        g = 0.55 if tt < 5.0 else 0.32
        place(buf, pluck(midi(nm(line[k % 8])), 0.3), tt, g)
        if tt < 5.0:
            place(buf, pluck(midi(nm("E5")), 0.15, 3), tt + 0.225, 0.18)
        k += 1
        tt += 0.45

    # --- mouse hop / land / crunches
    place(buf, sweep(160, 620, 0.42, vib=0.08, vib_rate=18) * env(int(0.42 * SR), 0.005, 4), 5.35, 0.35)
    place(buf, bandpass(noise(0.08, 5), 60, 500) * env(int(0.08 * SR), 0.001, 40), 5.8, 0.7)

    def crunch(t0, seed):
        rng = np.random.RandomState(seed)
        for _ in range(16):
            c = bandpass(noise(0.012, rng.randint(1e6)), 1200, 7000) * env(int(0.012 * SR), 0.0005, 260)
            place(buf, c, t0 + rng.uniform(0, 0.22), rng.uniform(0.3, 0.6))
        body = bandpass(noise(0.18, seed), 200, 1500) * env(int(0.18 * SR), 0.002, 22)
        place(buf, body, t0, 0.4)
    for tb, sd in ((6.5, 1), (7.2, 2), (12.55, 3), (12.95, 4)):
        crunch(tb, sd)

    # --- double take
    place(buf, sweep(480, 1900, 0.28, vib=0.03, vib_rate=9) * env(int(0.28 * SR), 0.01, 1.5), 8.3, 0.3)
    stab = sum(np.sign(np.sin(2 * np.pi * midi(nm(n)) * _t(0.5))) for n in ("C4", "E4", "G4", "C5"))
    place(buf, stab * env(int(0.5 * SR), 0.003, 7) * 0.25, 8.33, 0.5)
    place(buf, bandpass(noise(0.6, 8), 3000, 12000) * env(int(0.6 * SR), 0.002, 6), 8.33, 0.25)
    place(buf, sweep(420, 140, 0.12) * env(int(0.12 * SR), 0.003, 10), 8.6, 0.45)        # gulp
    place(buf, sweep(320, 120, 0.1) * env(int(0.1 * SR), 0.003, 12), 8.75, 0.35)
    rev_t = _t(0.5)
    rev = sweep(55, 150, 0.5, "saw") * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * rev_t))) * (rev_t / 0.5)
    place(buf, np.convolve(rev, np.ones(8) / 8, "same"), 8.7, 0.35)
    zipn = bandpass(noise(0.35, 12), 800, 9000) * np.exp(-_t(0.35) * 6)
    place(buf, zipn, 9.2, 0.45)
    place(buf, sweep(2000, 280, 0.32) * env(int(0.32 * SR), 0.003, 5), 9.2, 0.25)

    # --- chase: Jingle Bells chorus, fast (9.25 - 14.2)
    q = 0.155
    t0 = 9.25
    mel = [("B4", 1), ("B4", 1), ("B4", 2), ("B4", 1), ("B4", 1), ("B4", 2), ("B4", 1), ("D5", 1),
           ("G4", 1.5), ("A4", 0.5), ("B4", 4), ("C5", 1), ("C5", 1), ("C5", 1.5), ("C5", 0.5),
           ("C5", 1), ("B4", 1), ("B4", 1), ("B4", 1), ("B4", 1), ("A4", 1), ("A4", 1), ("B4", 1),
           ("A4", 2), ("D5", 2)]
    tt = t0
    for n, ln in mel:
        place(buf, lead(midi(nm(n)), ln * q + 0.05), tt, 0.22)
        place(buf, lead(midi(nm(n)) * 2, ln * q + 0.05), tt, 0.05)
        tt += ln * q
    chords = ["G2", "G2", "G2", "G2", "C3", "G2", "D3", "D3"]
    for b, root in enumerate(chords):
        r = nm(root)
        place(buf, pluck(midi(r), 0.3, 4), t0 + b * 4 * q, 0.55)
        place(buf, pluck(midi(r + 7), 0.3, 4), t0 + (b * 4 + 2) * q, 0.45)
    for k in range(64):
        sb = bandpass(noise(0.06, 200 + k), 5000, 14000) * env(int(0.06 * SR), 0.001, 60)
        place(buf, sb, t0 + k * q / 2, 0.16 if k % 2 == 0 else 0.09)
    # whooshes as runners pass the front of the tree
    def whoosh(tw, g=0.28):
        n = bandpass(noise(0.32, int(tw * 100)), 300, 3000) * np.sin(np.pi * _t(0.32) / 0.32) ** 2
        place(buf, n, tw - 0.16, g)
    for k in range(2):
        whoosh(9.25 + (0.75 + k) * 1.375, 0.22)
    for k in range(3):
        whoosh(9.45 + (0.75 + k) * (3.55 / 3), 0.3)

    # --- spin out + dizzy
    sp_t = _t(1.2)
    rate = 6 + 18 * np.sin(np.pi * sp_t / 1.2)
    spin = sweep(300, 180, 1.2, "tri") * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR))
    place(buf, spin * np.minimum(1, (1.2 - sp_t) * 4), 13.0, 0.25)
    place(buf, bandpass(noise(0.2, 77), 50, 400) * env(int(0.2 * SR), 0.002, 18), 14.15, 0.8)   # thump
    for k in range(8):
        place(buf, sweep(2600, 3800, 0.06) * env(int(0.06 * SR), 0.002, 20), 14.25 + k * 0.1 + (k % 2) * 0.03, 0.12)

    # --- star, hops, plug, zap
    for k, n in enumerate(("C6", "E6", "G6", "C7")):
        place(buf, bell(midi(nm(n)), 0.8), 14.3 + k * 0.06, 0.2)
    place(buf, sweep(150, 700, 0.45, vib=0.07, vib_rate=16) * env(int(0.45 * SR), 0.005, 3.5), 14.6, 0.32)
    place(buf, bell(midi(nm("E7")), 0.6), 15.2, 0.25)
    place(buf, sweep(700, 150, 0.42, vib=0.07, vib_rate=16) * env(int(0.42 * SR), 0.005, 3.5), 15.3, 0.3)
    for k in range(7):
        place(buf, pluck(midi(nm("C6")) * (1 + 0.06 * (k % 3)), 0.08, 3), 15.92 + k * 0.064, 0.2)
    clk = bandpass(noise(0.02, 31), 2000, 9000) * env(int(0.02 * SR), 0.0002, 300)
    place(buf, clk, 16.4, 0.9)
    zt = _t(0.6)
    zap = (np.sign(np.sin(2 * np.pi * 110 * zt)) * 0.5 + bandpass(noise(0.6, 41), 1500, 8000) * 0.6)
    zap *= (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 21 * zt + np.sin(zt * 60)))) * np.minimum(1, (0.6 - zt) * 8)
    place(buf, zap, 16.45, 0.32)
    place(buf, sweep(200, 2400, 0.45, "tri") * env(int(0.45 * SR), 0.01, 1), 16.45, 0.15)
    for k, n in enumerate(("G5", "B5", "D6", "G6", "B6", "D7")):
        place(buf, bell(midi(nm(n)), 1.0), 17.0 + k * 0.05, 0.14)
    for k in range(5):
        hee = sweep(1300 - k * 60, 1150 - k * 60, 0.07, vib=0.05, vib_rate=40) * env(int(0.07 * SR), 0.004, 18)
        place(buf, hee, 17.6 + k * 0.11, 0.2)

    # --- finale: "oh what fun it is to ride in a one-horse open sleigh"
    q = 0.3
    t0 = 17.2
    fin = [("C5", 1), ("C5", 1), ("C5", 1), ("C5", 1), ("C5", 1), ("B4", 1), ("B4", 1), ("B4", 0.5),
           ("B4", 0.5), ("D5", 1), ("D5", 1), ("C5", 1), ("A4", 1), ("G4", 4)]
    tt = t0
    for n, ln in fin:
        place(buf, lead(midi(nm(n)), min(ln * q + 0.08, 1.4)), tt, 0.16)
        place(buf, bell(midi(nm(n)) * 2, 1.0), tt, 0.13)
        tt += ln * q
    for b, root in enumerate(["C3", "G2", "D3", "G2"]):
        r = nm(root)
        place(buf, pluck(midi(r), 0.5, 4), t0 + b * 4 * q, 0.5)
        place(buf, pluck(midi(r + 7), 0.4, 4), t0 + (b * 4 + 2) * q, 0.4)
    for k in range(28):
        sb = bandpass(noise(0.06, 500 + k), 5000, 14000) * env(int(0.06 * SR), 0.001, 60)
        place(buf, sb, t0 + k * q / 2, 0.14 if k % 2 == 0 else 0.08)
    for n in ("G3", "B3", "D4", "G4", "D5", "G5"):
        place(buf, bell(midi(nm(n)), 1.6), 20.8, 0.12)

    buf = buf[:int(DUR * SR)]
    buf[-int(0.35 * SR):] *= np.linspace(1, 0, int(0.35 * SR))
    buf = buf / (np.abs(buf).max() + 1e-9) * 1.1
    buf = np.tanh(buf * 1.1) / np.tanh(1.1) * 0.93
    pcm = (buf * 32767).astype(np.int16)
    st = np.stack([pcm, pcm], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())


# ================================================================== main ==

def main():
    os.makedirs(f"{OUT}/output", exist_ok=True)
    os.makedirs(f"{OUT}/audio", exist_ok=True)
    os.makedirs(f"{OUT}/debug", exist_ok=True)

    if "--preview" in sys.argv:
        init_worker()
        times = [0.5, 3.5, 5.6, 6.6, 8.4, 8.9, 10.2, 11.0, 13.4, 14.4, 15.0, 15.4, 16.2, 16.6, 17.8, 20.0]
        thumbs = []
        for t in times:
            fr = Image.frombytes("RGB", (W, H), render_frame(int(t * FPS)))
            thumbs.append(fr.resize((270, 480), Image.LANCZOS))
        sheet = Image.new("RGB", (270 * 8, 480 * 2), (0, 0, 0))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % 8) * 270, (k // 8) * 480))
        sheet.save(f"{OUT}/debug/contact_sheet.png")
        print("preview ->", f"{OUT}/debug/contact_sheet.png")
        return

    wav = f"{OUT}/audio/xmas_cookie_heist_mix.wav"
    print("Synthesizing soundtrack...")
    build_audio(wav)

    out = f"{OUT}/output/xmas_cookie_heist_short_9x16.mp4"
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    workers = max(2, min(12, (os.cpu_count() or 4) - 2))
    print(f"Rendering {NF} frames on {workers} processes...")
    with Pool(workers, initializer=init_worker) as pool:
        for k, data in enumerate(pool.imap(render_frame, range(NF), chunksize=4)):
            proc.stdin.write(data)
            if k % 60 == 0:
                print(f"  frame {k}/{NF}")
    proc.stdin.close()
    proc.wait()
    # thumbnail frame
    init_worker()
    Image.frombytes("RGB", (W, H), render_frame(int(16.75 * FPS))).save(f"{OUT}/output/xmas_cookie_heist_thumb.jpg", quality=92)
    print("done ->", out)


if __name__ == "__main__":
    main()

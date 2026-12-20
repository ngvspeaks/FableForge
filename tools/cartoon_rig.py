# -*- coding: utf-8 -*-
"""
cartoon_rig.py - tiny cut-out cartoon engine (CPU only, Pillow + NumPy).

Pieces:
  * easing + keyframe tracks      -> track(t, keys)
  * Pen: affine transform stack   -> rotate / squash parts around joints
  * draw_cat / draw_mouse          -> pose-driven original characters
  * props: cookie, star
  * render_tile()                  -> draws one character into a small
                                      supersampled RGBA tile (fast compositing)

Coordinates: each character is drawn in local units with its feet at (0, 0),
y pointing down (PIL convention), facing right. A pose dict controls it.
"""

import math
import numpy as np
from PIL import Image, ImageDraw

SS = 2  # supersampling factor (draw 2x, reduce -> anti-aliased edges)

INK = (38, 26, 24, 255)

# ---------------------------------------------------------------- easing ---

def _lin(x): return x
def _in(x): return x * x
def _out(x): return 1 - (1 - x) * (1 - x)
def _io(x): return x * x * (3 - 2 * x)
def _back(x):  # overshoot then settle
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def _step(x): return 0.0 if x < 1 else 1.0
def _elastic(x):
    if x in (0, 1): return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi / 3)) + 1

EASES = {"lin": _lin, "in": _in, "out": _out, "io": _io, "back": _back,
         "step": _step, "elastic": _elastic}


def lerp(a, b, u):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def track(t, keys, ease="io"):
    """keys: [(time, value[, ease_for_segment_ending_here]), ...]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t <= keys[i][0]:
            t0, v0 = keys[i - 1][0], keys[i - 1][1]
            t1, v1 = keys[i][0], keys[i][1]
            e = keys[i][2] if len(keys[i]) > 2 else ease
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            return lerp(v0, v1, EASES[e](u))
    return keys[-1][1]


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, t0, t1):
    """0..1 progress of t through [t0, t1]."""
    return clamp((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def arc(t, t0, t1, p0, p1, height):
    """Jump arc between points p0 -> p1 with apex `height` px above."""
    u = seg(t, t0, t1)
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u - height * 4 * u * (1 - u)
    return x, y


# ------------------------------------------------------------------- pen ---

class Pen:
    def __init__(self, img, origin):
        self.d = ImageDraw.Draw(img)
        self.m = np.array([[SS, 0, origin[0] * SS], [0, SS, origin[1] * SS], [0, 0, 1]], float)
        self.stack = []
        self.glow = []      # (x, y, radius, rgb) in tile-SS pixels
        self.anchors = {}   # name -> (x, y) in tile-SS pixels

    # transforms
    def push(self): self.stack.append(self.m.copy())
    def pop(self): self.m = self.stack.pop()
    def translate(self, x, y):
        self.m = self.m @ np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
    def rotate(self, deg):
        r = math.radians(deg); c, s = math.cos(r), math.sin(r)
        self.m = self.m @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
    def scale(self, sx, sy=None):
        sy = sx if sy is None else sy
        self.m = self.m @ np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)
    def pivot_rotate(self, px, py, deg):
        self.translate(px, py); self.rotate(deg); self.translate(-px, -py)

    def tp(self, pts):
        a = np.asarray(pts, float).reshape(-1, 2)
        return a @ self.m[:2, :2].T + self.m[:2, 2]

    def k(self):  # linear scale factor of current transform
        return math.sqrt(abs(np.linalg.det(self.m[:2, :2])))

    def anchor(self, name, x, y):
        self.anchors[name] = tuple(self.tp([(x, y)])[0])

    def add_glow(self, x, y, r, rgb):
        p = self.tp([(x, y)])[0]
        self.glow.append((p[0], p[1], r * self.k(), rgb))

    # primitives
    def poly(self, pts, fill, outline=INK, width=5):
        P = [tuple(p) for p in self.tp(pts)]
        if outline:
            self.d.polygon(P, fill=fill, outline=outline, width=max(1, int(round(width * self.k()))))
        else:
            self.d.polygon(P, fill=fill)

    def ellipse(self, cx, cy, rx, ry, fill, outline=INK, width=5, n=44, rot=0.0):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        ex, ey = rx * np.cos(a), ry * np.sin(a)
        pts = np.stack([cx + ex * c - ey * s, cy + ex * s + ey * c], 1)
        self.poly(pts, fill, outline, width)

    def stroke(self, pts, width, color=INK):
        P = self.tp(pts)
        w = max(1, int(round(width * self.k())))
        self.d.line([tuple(p) for p in P], fill=color, width=w, joint="curve")
        r = w / 2.0
        for p in (P[0], P[-1]):
            self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)

    def capsule(self, p1, p2, r, fill, outline=INK, width=5):
        """Limb segment with ink outline."""
        if outline:
            self.stroke([p1, p2], 2 * r + 2 * width, outline)
        self.stroke([p1, p2], 2 * r, fill)

    def tube(self, pts, r, fill, outline=INK, width=4):
        if outline:
            self.stroke(pts, 2 * r + 2 * width, outline)
        self.stroke(pts, 2 * r, fill)


def smooth(points, n=6):
    """Catmull-Rom through points."""
    P = np.asarray(points, float)
    if len(P) < 3:
        return P
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


# ----------------------------------------------------------------- props ---

COOKIE = (214, 158, 92, 255)
CHIP = (92, 52, 30, 255)


def draw_cookie(pen, cx, cy, r, bites=0, rot=0.0):
    if bites >= 4:
        return
    bite_angles = [-30, 20, -80, 60][:bites]
    pts = []
    for a in np.linspace(0, 360, 72, endpoint=False):
        rr = r
        for b in bite_angles:
            d = (a - b + 540) % 360 - 180
            if abs(d) < 32:
                rr = min(rr, r - r * 0.42 * math.cos(math.radians(d * 2.8)) ** 0.5
                         if abs(d) < 32 else rr)
        ar = math.radians(a + rot)
        pts.append((cx + rr * math.cos(ar), cy + rr * math.sin(ar)))
    pen.poly(pts, COOKIE, width=4)
    for (dx, dy) in [(-0.4, -0.3), (0.25, -0.45), (0.1, 0.1), (-0.35, 0.35), (0.45, 0.25), (-0.05, 0.55)]:
        px, py = cx + dx * r, cy + dy * r
        # skip chips that fall into a bite
        a = math.degrees(math.atan2(py - cy, px - cx)) - rot
        if any(abs((a - b + 540) % 360 - 180) < 34 and math.hypot(dx, dy) > 0.35 for b in bite_angles):
            continue
        pen.ellipse(px, py, r * 0.11, r * 0.09, CHIP, outline=None, n=12)


STAR = (255, 214, 64, 255)


def draw_star(pen, cx, cy, r, rot=0.0, lit=False, fill=STAR):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(-90 + i * 36 + rot)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.poly(pts, fill, width=4)
    pen.ellipse(cx - r * 0.15, cy - r * 0.2, r * 0.12, r * 0.12, (255, 250, 220, 255), outline=None, n=10)
    if lit:
        pen.add_glow(cx, cy, r * 2.2, (255, 220, 90))


# ------------------------------------------------------------------- eyes ---

def draw_eye(pen, cx, cy, rx, ry, state, look=(0, 0), skin=(0, 0, 0, 255), es=1.0):
    rx *= es; ry *= es
    lx, ly = look
    if state == "closed":
        pen.stroke([(cx - rx * 0.85, cy), (cx, cy + ry * 0.35), (cx + rx * 0.85, cy)], 5)
        return
    if state == "happy":
        pen.stroke([(cx - rx * 0.85, cy + ry * 0.2), (cx, cy - ry * 0.4), (cx + rx * 0.85, cy + ry * 0.2)], 5)
        return
    if state == "dizzy":
        sp = [(cx + math.cos(a) * rx * (a / 12.0), cy + math.sin(a) * ry * (a / 12.0))
              for a in np.linspace(0.5, 12, 30)]
        pen.ellipse(cx, cy, rx, ry, (255, 255, 255, 255), width=4)
        pen.stroke(sp, 3.5)
        return
    pen.ellipse(cx, cy, rx, ry, (255, 255, 255, 255), width=4)
    pr = min(rx, ry) * 0.48
    px, py = cx + lx * rx * 0.42, cy + ly * ry * 0.4
    pen.ellipse(px, py, pr, pr * 1.15, (25, 20, 20, 255), outline=None, n=20)
    pen.ellipse(px - pr * 0.35, py - pr * 0.45, pr * 0.32, pr * 0.32, (255, 255, 255, 255), outline=None, n=10)
    if state in ("half", "flat"):
        # upper eyelid covering top half
        a = np.linspace(math.pi, 2 * math.pi, 20)
        top = [(cx + rx * 1.05 * math.cos(q), cy + ry * 1.05 * math.sin(q)) for q in a]
        lid_y = cy + (ry * 0.05 if state == "half" else ry * 0.15)
        pts = top + [(cx + rx * 1.05, lid_y), (cx - rx * 1.05, lid_y)]
        pen.poly(pts, skin, outline=None)
        pen.stroke([(cx - rx * 1.02, lid_y), (cx + rx * 1.02, lid_y)], 5)
    elif state == "angry":
        pen.poly([(cx - rx * 1.1, cy - ry * 1.1), (cx + rx * 1.1, cy - ry * 1.1),
                  (cx + rx * 1.1, cy - ry * 0.2), (cx - rx * 1.1, cy - ry * 0.75)], skin, outline=None)
        pen.stroke([(cx - rx * 1.0, cy - ry * 0.7), (cx + rx * 1.0, cy - ry * 0.25)], 5)


# -------------------------------------------------------------------- cat ---

CAT_FUR = (243, 141, 44, 255)
CAT_FUR_D = (204, 106, 30, 255)
CAT_CREAM = (255, 231, 190, 255)
PINK = (241, 122, 152, 255)
MOUTH_D = (110, 30, 36, 255)

BULB_COLORS = [(255, 60, 60), (60, 220, 90), (70, 140, 255), (255, 210, 40), (255, 90, 220)]

CAT_DEFAULT = dict(
    sx=1.0, sy=1.0, scale=1.0, face=1, lean=0.0, spin=0.0, bob=0.0,
    phase=0.0, stride=0.0, lift=30.0,
    arm_f=10.0, arm_b=-10.0, elbow_f=20.0, elbow_b=20.0,
    tilt=0.0, eye_b="open", eye_f="open", es=1.0, look=(0.3, 0.0),
    mouth="smile", brow=0.0, tail=0.0,
    wrap=0.0, lit=False, t=0.0, star=False, frizz=0.0, blush=False,
)


def _leg(pen, hip, ang, bend, color, thigh, shin, r, foot):
    a = math.radians(ang)
    knee = (hip[0] + thigh * math.sin(a), hip[1] + thigh * math.cos(a))
    a2 = math.radians(ang - bend)
    ank = (knee[0] + shin * math.sin(a2), knee[1] + shin * math.cos(a2))
    pen.capsule(hip, knee, r, color)
    pen.capsule(knee, ank, r * 0.9, color)
    pen.ellipse(ank[0] + foot[0] * 0.55, ank[1] + foot[1] * 0.3, foot[0], foot[1], color, rot=-ang * 0.3)
    return ank


def _arm(pen, sh, ang, bend, color, upper, fore, r, paw):
    a = math.radians(ang)
    el = (sh[0] + upper * math.sin(a), sh[1] + upper * math.cos(a))
    a2 = math.radians(ang + bend)
    hand = (el[0] + fore * math.sin(a2), el[1] + fore * math.cos(a2))
    pen.capsule(sh, el, r, color)
    pen.capsule(el, hand, r * 0.92, color)
    pen.ellipse(hand[0], hand[1], paw, paw, color)
    return hand


def _cat_mouth(pen, m):
    if m == "smile":
        pen.stroke([(52, 40), (63, 48), (76, 42), (89, 48), (100, 40)], 4.5)
    elif m == "open":
        pen.ellipse(76, 54, 22, 21, MOUTH_D, width=4.5)
        pen.ellipse(76, 64, 13, 7, PINK, outline=None)
    elif m == "o":
        pen.ellipse(78, 52, 11, 14, MOUTH_D, width=4.5)
    elif m == "scream":
        pen.ellipse(74, 60, 30, 32, MOUTH_D, width=4.5)
        pen.ellipse(74, 76, 17, 9, PINK, outline=None)
        pen.poly([(56, 36), (66, 36), (61, 46)], (255, 255, 255, 255), width=2)
        pen.poly([(84, 36), (94, 36), (89, 46)], (255, 255, 255, 255), width=2)
    elif m == "grin":
        pen.poly([(46, 38), (106, 33), (96, 64), (58, 66)], (255, 255, 255, 255), width=4.5)
        pen.stroke([(48, 50), (103, 47)], 3)
    elif m == "frown":
        pen.stroke([(55, 54), (76, 43), (98, 53)], 4.5)
    elif m == "flat":
        pen.stroke([(57, 48), (98, 46)], 4.5)
    elif m == "wavy":
        pen.stroke([(52, 48), (62, 42), (72, 50), (82, 42), (92, 50), (100, 44)], 4)


def _cat_lights(pen, w, lit, t, front=True):
    """Light strand wrapped around the torso (torso centre (0,-270), rx 80, ry 112)."""
    if w <= 0:
        return
    for i in range(4):
        f = clamp(w * 4 - i)
        if f <= 0:
            break
        y0 = -175 - i * 52
        pts, bulbs = [], []
        for u in np.linspace(0, f, 18):
            y = y0 + 14 - 40 * u + math.sin(u * math.pi) * 10
            half = 80 * math.sqrt(max(0.0, 1 - ((y + 270) / 112.0) ** 2)) + 6
            x = -half + 2 * half * u
            pts.append((x, y))
        pen.stroke(pts, 5, (30, 90, 40, 255))
        for k, u in enumerate((0.1, 0.3, 0.5, 0.7, 0.9)):
            if u > f:
                break
            j = int(u * (len(pts) - 1) / max(f, 1e-6)) if f > 0 else 0
            j = min(j, len(pts) - 1)
            bx, by = pts[j]
            idx = i * 5 + k
            col = BULB_COLORS[idx % 5]
            on = lit and ((idx + int(t * 7)) % 3 != 0)
            if on:
                c = col + (255,)
                pen.add_glow(bx, by + 8, 26, col)
            elif lit:
                c = tuple(int(v * 0.55) for v in col) + (255,)
            else:
                c = tuple(int(v * 0.7 + 40) for v in col) + (255,)
            pen.poly([(bx - 4, by - 2), (bx + 4, by - 2), (bx + 4, by + 3), (bx - 4, by + 3)], (60, 60, 60, 255), outline=None)
            pen.ellipse(bx, by + 10, 7.5, 11, c, width=3)


def draw_cat(pen, P):
    p = dict(CAT_DEFAULT); p.update(P)
    S = p["scale"]
    pen.translate(0, -p["bob"])
    pen.scale(p["face"] * p["sx"] * S, p["sy"] * S)
    pen.pivot_rotate(0, -290, p["spin"] * p["face"])

    ph, st = p["phase"], p["stride"]
    a_front = st * math.sin(ph)
    a_back = -st * math.sin(ph)
    b_front = max(0.0, math.cos(ph)) * p["lift"] * (st > 0)
    b_back = max(0.0, -math.cos(ph)) * p["lift"] * (st > 0)

    skin = CAT_FUR
    hip_y = -150

    # ---- upper body frame (lean); upper-body art is authored 25px higher ----
    def upper():
        pen.pivot_rotate(0, hip_y, p["lean"])
        pen.translate(0, 25)

    # tail (behind everything)
    pen.push(); upper()
    tw = p["tail"]
    tail = [(-62 - 14 * k, -215 - 20 * k + math.sin(tw + k * 0.7) * k * 4.5 + (k * k * 1.6))
            for k in range(9)]
    tail = [(x, y - 0 if i < 5 else y - (i - 4) * 14) for i, (x, y) in enumerate(tail)]
    pen.tube(smooth(tail, 4), 13, CAT_FUR)
    pen.stroke(smooth(tail[-3:], 4), 18, CAT_FUR_D)
    pen.pop()

    # back leg
    _leg(pen, (-18, hip_y), a_back, b_back, CAT_FUR_D, 74, 66, 23, (34, 18))
    # back arm
    pen.push(); upper()
    _arm(pen, (-8, -330), p["arm_b"], p["elbow_b"], CAT_FUR_D, 64, 58, 15, 20)
    pen.pop()

    # torso
    pen.push(); upper()
    if p["frizz"] > 0:
        spikes = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            rr = 1.0 + (0.28 * p["frizz"] if i % 2 == 0 else 0.0)
            spikes.append((80 * rr * math.cos(a), -270 + 112 * rr * math.sin(a)))
        pen.poly(spikes, skin, width=4)
    pen.ellipse(0, -270, 80, 112, skin)
    pen.ellipse(20, -255, 48, 80, CAT_CREAM, outline=None)
    pen.anchor("wire", -50, -205)
    pen.pop()

    # front leg
    _leg(pen, (18, hip_y), a_front, b_front, skin, 74, 66, 23, (34, 18))

    # head
    pen.push(); upper()
    pen.translate(32, -455)
    pen.rotate(p["tilt"])
    if p["frizz"] > 0:
        sp = []
        for i in range(30):
            a = 2 * math.pi * i / 30
            rr = 1.0 + (0.3 * p["frizz"] if i % 2 == 0 else 0.0)
            sp.append((100 * rr * math.cos(a), 88 * rr * math.sin(a)))
        pen.poly(sp, skin, width=4)
    pen.poly([(-82, -28), (-74, -138), (-16, -82)], skin)
    pen.poly([(-70, -44), (-66, -114), (-32, -78)], PINK, outline=None)
    pen.poly([(8, -86), (55, -152), (86, -50)], skin)
    pen.poly([(24, -80), (53, -130), (72, -58)], PINK, outline=None)
    pen.poly([(-90, 8), (-122, 26), (-96, 36), (-112, 58), (-70, 62)], skin, width=4)
    pen.ellipse(0, 0, 100, 88, skin)
    pen.ellipse(52, 32, 55, 38, CAT_CREAM, width=4)
    es = p["es"]
    look = p["look"]
    draw_eye(pen, 2, -22, 23, 31, p["eye_b"], look, skin, es * 0.94)
    draw_eye(pen, 62, -26, 24, 32, p["eye_f"], look, skin, es)
    if p["brow"]:
        b = p["brow"]  # + angry, - worried
        pen.stroke([(-18, -62 - 6 * b), (20, -60 + 8 * b)], 5)
        pen.stroke([(42, -62 + 8 * b), (84, -66 - 6 * b)], 5)
    if p["blush"]:
        pen.ellipse(-30, 30, 16, 9, (255, 140, 150, 255), outline=None)
    pen.ellipse(98, 14, 14, 10, PINK, width=3.5)
    _cat_mouth(pen, p["mouth"])
    for dy in (-12, 6, 24):
        pen.stroke([(102, 30), (168, 22 + dy)], 2.5)
    if p["star"]:
        draw_star(pen, 8, -118, 40, rot=8, lit=p["lit"])
    pen.anchor("head_top", 8, -110)
    pen.pop()

    # front arm
    pen.push(); upper()
    _arm(pen, (22, -332), p["arm_f"], p["elbow_f"], skin, 64, 58, 15, 21)
    pen.pop()

    # lights strand (on top)
    pen.push(); upper()
    _cat_lights(pen, p["wrap"], p["lit"], p["t"])
    pen.pop()


# ------------------------------------------------------------------ mouse ---

M_FUR = (160, 166, 178, 255)
M_FUR_D = (122, 128, 142, 255)
M_BELLY = (228, 230, 236, 255)
HAT_G = (36, 158, 82, 255)

MOUSE_DEFAULT = dict(
    sx=1.0, sy=1.0, scale=1.0, face=1, lean=0.0, spin=0.0, bob=0.0,
    phase=0.0, stride=0.0, lift=40.0,
    arm_f=20.0, arm_b=-20.0, elbow_f=30.0, elbow_b=30.0,
    tilt=0.0, eye_b="open", eye_f="open", es=1.0, look=(0.4, 0.0),
    mouth="smile", tail=0.0, hold=None, bites=0, sweat=False, chew=0.0,
)


def draw_mouse(pen, P):
    p = dict(MOUSE_DEFAULT); p.update(P)
    S = p["scale"]
    pen.translate(0, -p["bob"])
    pen.scale(p["face"] * p["sx"] * S, p["sy"] * S)
    pen.pivot_rotate(0, -100, p["spin"] * p["face"])
    ph, st = p["phase"], p["stride"]
    a_front = st * math.sin(ph)
    a_back = -st * math.sin(ph)
    b_front = max(0.0, math.cos(ph)) * p["lift"] * (st > 0)
    b_back = max(0.0, -math.cos(ph)) * p["lift"] * (st > 0)
    hip_y = -46

    def upper():
        pen.pivot_rotate(0, hip_y, p["lean"])

    # tail
    pen.push(); upper()
    tw = p["tail"]
    tail = [(-26 - 10 * k, -56 + 2.5 * k - (k * k * 0.9) + math.sin(tw + k * 0.8) * k * 1.8) for k in range(12)]
    sm = smooth(tail, 4)
    pen.stroke(sm, 8, INK)
    pen.stroke(sm, 4, PINK)
    pen.pop()

    _leg(pen, (-8, hip_y), a_back, b_back, M_FUR_D, 23, 22, 7, (14, 7))
    pen.push(); upper()
    _arm(pen, (0, -106), p["arm_b"], p["elbow_b"], M_FUR_D, 21, 19, 6, 8)
    pen.pop()

    pen.push(); upper()
    pen.ellipse(0, -82, 33, 42, M_FUR, width=4)
    pen.ellipse(9, -78, 21, 30, M_BELLY, outline=None)
    pen.pop()

    _leg(pen, (8, hip_y), a_front, b_front, M_FUR, 23, 22, 7, (14, 7))

    # head
    pen.push(); upper()
    pen.translate(22, -152)
    pen.rotate(p["tilt"])
    pen.ellipse(-24, -30, 28, 28, M_FUR, width=4)
    pen.ellipse(-24, -30, 17, 17, PINK, outline=None)
    pen.ellipse(0, 0, 38, 34, M_FUR, width=4)
    pen.ellipse(36, 8 + p["chew"] * 3, 27, 17, M_FUR, width=4)
    pen.ellipse(62, 2, 7.5, 7, (30, 24, 24, 255), outline=None)
    draw_eye(pen, 2, -6, 9.5, 13, p["eye_b"], p["look"], M_FUR, p["es"] * 0.92)
    draw_eye(pen, 26, -9, 10.5, 14.5, p["eye_f"], p["look"], M_FUR, p["es"])
    pen.ellipse(14, 14, 7, 4, (255, 150, 170, 255), outline=None)
    m = p["mouth"]
    if m == "smile":
        pen.stroke([(34, 20), (42, 25), (52, 21)], 3)
    elif m == "open":
        pen.ellipse(44, 24, 9, 8 + p["chew"] * 3, MOUTH_D, width=3)
    elif m == "grin":
        pen.poly([(30, 18), (58, 16), (52, 30), (36, 31)], (255, 255, 255, 255), width=3)
    elif m == "o":
        pen.ellipse(46, 24, 5, 6, MOUTH_D, width=3)
    elif m == "chew":
        pen.stroke([(34, 22), (42, 22 + 4 * p["chew"]), (52, 22)], 3)
    for dy in (-6, 4, 14):
        pen.stroke([(58, 10), (86, 6 + dy)], 1.8)
    # front ear (over head)
    pen.ellipse(20, -38, 28, 28, M_FUR, width=4)
    pen.ellipse(20, -38, 17, 17, PINK, outline=None)
    # elf hat
    pen.poly([(-26, -34), (22, -42), (4, -72), (-28, -100), (-50, -92), (-32, -66)], HAT_G, width=4)
    pen.capsule((-30, -32), (26, -41), 6, (255, 255, 255, 255), width=3)
    pen.ellipse(-52, -94, 9, 9, (255, 255, 255, 255), width=3)
    if p["sweat"]:
        pen.poly([(-36, -8), (-30, 6), (-36, 12), (-42, 6)], (150, 210, 255, 255), width=2.5)
    pen.pop()

    # held props + front arm
    pen.push(); upper()
    hold = p["hold"]
    if hold == "cookie":
        draw_cookie(pen, 42, -96, 30, p["bites"])
    elif hold == "star":
        draw_star(pen, 14, -292, 30, rot=-10)
    hand = _arm(pen, (16, -108), p["arm_f"], p["elbow_f"], M_FUR, 21, 19, 6, 8)
    pen.anchor("hand", hand[0], hand[1])
    if hold == "plug":
        pen.poly([(hand[0] + 4, hand[1] - 9), (hand[0] + 24, hand[1] - 9),
                  (hand[0] + 24, hand[1] + 9), (hand[0] + 4, hand[1] + 9)], (240, 240, 235, 255), width=3)
        pen.stroke([(hand[0] + 24, hand[1] - 4), (hand[0] + 34, hand[1] - 4)], 3, (200, 170, 60, 255))
        pen.stroke([(hand[0] + 24, hand[1] + 4), (hand[0] + 34, hand[1] + 4)], 3, (200, 170, 60, 255))
        pen.ellipse(hand[0], hand[1], 8, 8, M_FUR, width=3)
    pen.pop()


# ------------------------------------------------------------- rendering ---

def render_tile(draw_fn, pose, size, origin):
    """Draw a character into a (w, h) tile; origin = feet position inside the tile.
    Returns (RGBA PIL tile at final res, glow list, anchors) with coords in tile px."""
    w, h = size
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    pen = Pen(img, origin)
    draw_fn(pen, pose)
    tile = img.reduce(SS)
    glow = [(x / SS, y / SS, r / SS, c) for (x, y, r, c) in pen.glow]
    anchors = {k: (v[0] / SS, v[1] / SS) for k, v in pen.anchors.items()}
    return tile, glow, anchors


def paste(frame, tile, x0, y0):
    """alpha_composite with clipping (x0, y0 may be negative / off-frame)."""
    W, H = frame.size
    w, h = tile.size
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(w, W - x0), min(h, H - y0)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    frame.alpha_composite(tile.crop((cx0, cy0, cx1, cy1)) if (cx0, cy0, cx1, cy1) != (0, 0, w, h) else tile,
                          dest=(x0 + cx0, y0 + cy0))

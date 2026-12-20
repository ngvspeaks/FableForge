# -*- coding: utf-8 -*-
"""
Shared rendering engine for 'Die Geburt Jesu' (used by the 16:9 and 9:16 builders).
- Sub-pixel smooth Ken Burns (cv2.warpAffine, no integer-crop jitter)
- 1s cross-dissolves between scenes, fade in / fade out
- Animated light effects: twinkling stars, drifting dust, flickering lantern/candle light,
  rotating god-rays, heavenly glow pulse, falling golden sparkles
- Karaoke subtitles: current spoken word highlighted in gold (edge-tts word timings)
"""
import os
import math
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
GOLD = (245, 158, 11)
GOLD_TXT = (255, 214, 102)


def font(size):
    return ImageFont.truetype(FONT_B, size)


def load_image(path, w, h):
    """Load and cover-resize to at least 1.0x output (keeps aspect)."""
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(path)
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    if abs(s - 1) > 1e-3:
        img = cv2.resize(img, (round(iw * s), round(ih * s)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    return img


def ease(p):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(p, 0.0), 1.0))


def ken_burns(img, p, kb, w, h):
    z0, z1, px, py = kb
    p = ease(p) * 0.85 + p * 0.15
    z = z0 + (z1 - z0) * p
    ih, iw = img.shape[:2]
    base = max(w / iw, h / ih)
    s = base * z
    cx = iw * (0.5 + px * p)
    cy = ih * (0.5 + py * p)
    # clamp so we never show outside the image
    half_w, half_h = w / (2 * s), h / (2 * s)
    cx = min(max(cx, half_w), iw - half_w)
    cy = min(max(cy, half_h), ih - half_h)
    M = np.float32([[s, 0, w / 2 - s * cx], [0, s, h / 2 - s * cy]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------------------
# Effects
# ---------------------------------------------------------------------------
def _soft_dot(r, color):
    d = 2 * r + 1
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    g = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 2.2) ** 2))
    return (g[:, :, None] * np.array(color, np.float32)[None, None, :])  # BGR float


def _star_sprite(r, color):
    spr = _soft_dot(r, color) * 0.9
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    cross = np.exp(-np.abs(xx) * 1.6) * np.exp(-(yy / r) ** 2 * 3) + np.exp(-np.abs(yy) * 1.6) * np.exp(-(xx / r) ** 2 * 3)
    return spr + cross[:, :, None] * np.array(color, np.float32) * 0.8


def _blit_add(acc, spr, x, y, a):
    r = spr.shape[0] // 2
    H, W = acc.shape[:2]
    x0, y0 = int(x) - r, int(y) - r
    x1, y1 = x0 + spr.shape[1], y0 + spr.shape[0]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x0c >= x1c or y0c >= y1c:
        return
    acc[y0c:y1c, x0c:x1c] += spr[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)] * a


class Effects:
    def __init__(self, w, h, seed=7):
        self.w, self.h = w, h
        rng = np.random.default_rng(seed)
        self.rng = rng
        sc = min(w, h) / 1080
        self.sc = sc
        # twinkling stars (upper sky band)
        n = 70
        self.stars = np.stack([rng.uniform(0, w, n), rng.uniform(0, h * 0.38, n),
                               rng.uniform(0.5, 3.0, n), rng.uniform(0, 6.28, n), rng.uniform(0.25, 1.0, n)], 1)
        self.star_spr = [_star_sprite(int(r * sc), (255, 245, 225)) for r in (5, 8, 12)]
        # drifting motes / sparkles
        m = 90
        self.motes = np.stack([rng.uniform(0, w, m), rng.uniform(0, h, m), rng.uniform(-6, 18, m) * sc,
                               rng.uniform(-22, -4, m) * sc, rng.uniform(0, 6.28, m), rng.uniform(0.3, 1.0, m),
                               rng.integers(0, 3, m)], 1)
        self.dust_spr = [_soft_dot(int(r * sc), (120, 190, 255)) for r in (3, 5, 8)]  # warm (BGR)
        self.gold_spr = [_star_sprite(int(r * sc), (90, 200, 255)) for r in (4, 6, 9)]
        # sparkles falling
        k = 80
        self.fall = np.stack([rng.uniform(0, w, k), rng.uniform(-h, h, k), rng.uniform(30, 90, k) * sc,
                              rng.uniform(0, 6.28, k), rng.integers(0, 3, k)], 1)
        # god rays texture (low-res, rotated each frame)
        self.rw, self.rh = w // 4, h // 4
        ang = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        prof = np.clip(np.sum([np.cos(ang * f + ph) for f, ph in ((7, 0), (11, 1.3), (17, 2.1), (23, 0.4))], 0) / 4, 0, 1) ** 2.5
        yy, xx = np.mgrid[0:self.rh * 2, 0:self.rw * 2].astype(np.float32)
        cx, cy = self.rw, self.rh
        th = (np.arctan2(yy - cy, xx - cx) + np.pi) / (2 * np.pi) * 720
        rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (self.rw * 1.2)
        self.rays = (prof[th.astype(int) % 720] * np.exp(-rad * 1.8)).astype(np.float32)
        # vignette
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        self.vig = np.clip(1.0 - 0.38 * np.clip(d - 0.55, 0, None) ** 1.5, 0.45, 1.0)[:, :, None].astype(np.float32)

    # each effect returns an additive BGR float layer (or None) and a brightness gain
    def _stars(self, t, acc, amt=1.0):
        for x, y, sp, ph, a in self.stars:
            tw = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * sp + ph)) ** 3
            spr = self.star_spr[0 if a < 0.55 else (1 if a < 0.85 else 2)]
            _blit_add(acc, spr, x, y, tw * a * 0.55 * amt)

    def _motes(self, t, acc, spr_set, amt=1.0):
        w, h = self.w, self.h
        for x, y, vx, vy, ph, a, k in self.motes:
            px = (x + vx * t + 14 * self.sc * math.sin(t * 0.7 + ph)) % w
            py = (y + vy * t) % h
            fl = 0.5 + 0.5 * math.sin(t * 2.3 + ph * 3)
            _blit_add(acc, spr_set[int(k)], px, py, a * fl * 0.6 * amt)

    def _falling(self, t, acc, amt=1.0):
        h = self.h
        for x, y, v, ph, k in self.fall:
            py = (y + v * t) % (h * 1.2) - h * 0.1
            px = x + 20 * self.sc * math.sin(t * 0.9 + ph)
            fl = 0.4 + 0.6 * abs(math.sin(t * 3.1 + ph))
            _blit_add(acc, self.gold_spr[int(k)], px, py, fl * 0.7 * amt)

    def _rays(self, t, acc, cx_rel, cy_rel, strength, color):
        M = cv2.getRotationMatrix2D((self.rw, self.rh), t * 4.0, 1.0)
        rot = cv2.warpAffine(self.rays, M, (self.rw * 2, self.rh * 2))
        ox, oy = int(self.rw - cx_rel * self.rw), int(self.rh - cy_rel * self.rh)
        crop = rot[oy:oy + self.rh, ox:ox + self.rw]
        big = cv2.resize(crop, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        pulse = 0.8 + 0.2 * math.sin(t * 1.3)
        acc += big[:, :, None] * (np.array(color, np.float32) * strength * pulse)

    def apply(self, frame, effect, t, amt=1.0):
        """frame uint8 BGR -> uint8 BGR with animated effect."""
        f = frame.astype(np.float32)
        acc = np.zeros_like(f)
        gain = 1.0
        if effect == "stars":
            self._stars(t, acc, amt)
            self._rays(t, acc, 0.5, 0.12, 70 * amt, (0.85, 0.95, 1.0))
        elif effect in ("godrays", "godrays_left"):
            cx = 0.12 if effect == "godrays_left" else 0.78
            self._rays(t, acc, cx, 0.02, 120 * amt, (0.75, 0.92, 1.0))
            self._motes(t, acc, self.gold_spr, amt * 0.8)
        elif effect == "dust":
            self._motes(t, acc, self.dust_spr, amt)
        elif effect == "lanterns":
            gain = 1.0 + 0.05 * amt * (math.sin(t * 9.1) * 0.5 + math.sin(t * 13.7 + 1) * 0.3 + math.sin(t * 3.3) * 0.2)
            self._motes(t, acc, self.dust_spr, amt * 0.6)
        elif effect == "candle":
            gain = 1.0 + 0.035 * amt * (math.sin(t * 7.3) * 0.6 + math.sin(t * 11.9 + 2) * 0.4)
            self._rays(t * 0.5, acc, 0.5, 0.45, 55 * amt, (0.55, 0.85, 1.0))
            self._motes(t, acc, self.dust_spr, amt * 0.7)
        elif effect == "heaven":
            self._rays(t, acc, 0.5, 0.32, 120 * amt, (0.85, 0.95, 1.0))
            self._stars(t, acc, amt)
            self._falling(t, acc, amt * 0.8)
            gain = 1.0 + 0.05 * amt * math.sin(t * 1.6)
        elif effect == "sparkle":
            self._stars(t, acc, amt)
            self._falling(t, acc, amt)
            self._rays(t, acc, 0.5, 0.12, 60 * amt, (0.85, 0.95, 1.0))
        f = f * gain + acc
        f *= self.vig
        return np.clip(f, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Karaoke subtitles
# ---------------------------------------------------------------------------
class Subtitles:
    def __init__(self, w, box, font_size, tag_size, max_text_w, line_h):
        self.w = w
        self.x1, self.y1, self.x2, self.y2 = box
        self.f = font(font_size)
        self.ft = font(tag_size)
        self.max_w = max_text_w
        self.line_h = line_h
        self.pad_top = tag_size + 10
        self.cache_key = None
        self.cache = None

    def slice(self):
        return self.y1 - self.pad_top, self.y2 + 6

    def _wrap(self, words):
        lines, cur = [], []
        for i, wd in enumerate(words):
            cand = " ".join([words[j] for j in cur] + [wd])
            if cur and self.f.getlength(cand) > self.max_w:
                lines.append(cur)
                cur = [i]
            else:
                cur.append(i)
        if cur:
            lines.append(cur)
        return lines

    def render(self, text, active_idx, tag):
        key = (text, active_idx, tag)
        if key == self.cache_key:
            return self.cache
        s0, s1 = self.slice()
        H = s1 - s0
        img = Image.new("RGBA", (self.w, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        bt, bb = self.pad_top, self.pad_top + (self.y2 - self.y1)
        d.rounded_rectangle([self.x1, bt, self.x2, bb], radius=22, fill=(12, 14, 30, 215), outline=GOLD, width=2)
        if tag:
            tw = self.ft.getlength(tag) + 44
            tx = self.x1 + 28
            ty = bt - self.ft.size // 2 - 10
            d.rounded_rectangle([tx, ty, tx + tw, ty + self.ft.size + 16], radius=10, fill=(24, 28, 52, 255), outline=GOLD, width=2)
            cy = ty + (self.ft.size + 16) // 2
            d.ellipse([tx + 12, cy - 6, tx + 24, cy + 6], fill=GOLD)
            d.text((tx + 32, ty + 6), tag, font=self.ft, fill=GOLD_TXT)
        words = list(text)
        lines = self._wrap(words)
        total_h = len(lines) * self.line_h
        y = bt + ((bb - bt) - total_h) // 2 + 2
        space = self.f.getlength(" ")
        for ln in lines:
            lw = self.f.getlength(" ".join(words[i] for i in ln))
            x = (self.w - lw) / 2
            for i in ln:
                wd = words[i]
                col = GOLD_TXT if i == active_idx else ((255, 255, 255) if active_idx is None or i > active_idx else (225, 230, 240))
                d.text((x + 2, y + 2), wd, font=self.f, fill=(0, 0, 0, 230))
                d.text((x, y), wd, font=self.f, fill=col)
                x += self.f.getlength(wd) + space
            y += self.line_h
        rgba = np.array(img, np.uint8)
        self.cache_key = key
        self.cache = (rgba[:, :, :3][:, :, ::-1].astype(np.float32), rgba[:, :, 3:4].astype(np.float32) / 255.0)
        return self.cache

    def composite(self, frame, text, active_idx, tag, alpha_mul=1.0):
        if not text or alpha_mul <= 0:
            return
        bgr, a = self.render(text, active_idx, tag)
        s0, s1 = self.slice()
        a = a * alpha_mul
        region = frame[s0:s1].astype(np.float32)
        frame[s0:s1] = (region * (1 - a) + bgr * a).astype(np.uint8)


def active_sub(subs, t):
    """Return (tuple_of_tokens, active_token_idx) for time t, or (None, None)."""
    for c in subs:
        if c["start_s"] - 0.1 <= t < c["end_s"] + 0.4:
            idx = None
            for i, tok in enumerate(c["tokens"]):
                if t >= tok["start"]:
                    idx = i
            return tuple(tok["t"] for tok in c["tokens"]), idx
    return None, None


def sub_track(chunks):
    """Flatten chunks (each may carry a 'meta' key) and mark where the box should fade in/out:
    only when there is a real gap to the neighbouring chunk, never between back-to-back lines."""
    out = sorted(chunks, key=lambda c: c["start_s"])
    for i, c in enumerate(out):
        prev = out[i - 1] if i else None
        nxt = out[i + 1] if i + 1 < len(out) else None
        c["_fin"] = prev is None or prev["end_s"] < c["start_s"] - 0.02
        c["_fout"] = nxt is None or nxt["start_s"] > c["end_s"] + 0.02
    return out


def pick_sub(track, t, lead=0.08, tail=0.35):
    """Return (chunk, tokens, active_idx, alpha) for the newest chunk visible at t, or None."""
    best = None
    for c in track:
        if c["start_s"] - lead <= t < c["end_s"] + (tail if c["_fout"] else 0.0):
            best = c
        elif c["start_s"] - lead > t:
            break
    if best is None:
        return None
    a = 1.0
    if best["_fin"]:
        a = min(a, (t - (best["start_s"] - lead)) / (lead + 0.12))
    if best["_fout"] and t > best["end_s"]:
        a = min(a, 1 - (t - best["end_s"]) / tail)
    idx = None
    for i, tok in enumerate(best["tokens"]):
        if t >= tok["start"]:
            idx = i
    return best, tuple(tok["t"] for tok in best["tokens"]), idx, max(0.0, min(1.0, a))


def overlay_rgba(img_rgba):
    a = np.array(img_rgba, np.uint8)
    return a[:, :, :3][:, :, ::-1].astype(np.float32), a[:, :, 3:4].astype(np.float32) / 255.0


def paste(frame, bgr, a, y0, alpha_mul=1.0):
    h = bgr.shape[0]
    region = frame[y0:y0 + h].astype(np.float32)
    aa = a * alpha_mul
    frame[y0:y0 + h] = (region * (1 - aa) + bgr * aa).astype(np.uint8)


def open_encoder(w, h, fps, audio, out):
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{w}x{h}",
           "-pix_fmt", "bgr24", "-r", str(fps), "-i", "-", "-i", audio,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)

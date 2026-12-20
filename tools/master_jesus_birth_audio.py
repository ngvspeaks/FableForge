# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - audio mastering.
- Builds the timeline (scene starts/ends + word-synced subtitle chunks) from real narration timings
- Synthesizes a gentle music-box + strings arrangement of "Stille Nacht" (Gruber, 1818 - public domain)
- Mixes 16:9 master and the 9:16 Short master
Outputs (storage/jesus_birth/audio): timeline.json, short_timeline.json, master_audio.mp3, short_master.mp3
"""
import os
import sys
import json
import wave
import subprocess
import numpy as np
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S

sys.stdout.reconfigure(encoding="utf-8")
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
A = S.AUDIO_DIR


def duration(path):
    res = subprocess.run([ffmpeg, "-i", path], stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return float(h) * 3600 + float(m) * 60 + float(s)
    raise RuntimeError(f"no duration for {path}")


def align(words, text):
    """edge-tts drops punctuation and may merge words; map tokens back onto the original text."""
    out, cur = [], 0
    for w in words:
        i = text.find(w["w"], cur)
        if i < 0:  # fall back to the raw token
            out.append(dict(w))
            continue
        j = i + len(w["w"])
        while j < len(text) and text[j] not in " ":
            j += 1
        out.append({"w": text[i:j].strip(), "start": w["start"], "end": w["end"]})
        cur = j
    return out


def chunk_words(words, offset, text, max_words=8):
    """Group word timings into subtitle chunks, breaking on punctuation."""
    words = align(words, text)
    chunks, cur = [], []
    END = (".", "!", "?", ":", ";")
    for k, w in enumerate(words):
        cur.append(w)
        t = w["w"]
        n = sum(len(x["w"].split()) for x in cur)
        nxt_ends = k + 1 < len(words) and words[k + 1]["w"].endswith(END)
        if t.endswith(END) or (t.endswith(",") and n >= 4) or (n >= max_words and not nxt_ends) or n >= max_words + 2:
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    out = []
    for c in chunks:
        out.append({"text": " ".join(x["w"] for x in c),
                    "tokens": [{"t": x["w"], "start": round(offset + x["start"], 3), "end": round(offset + x["end"], 3)} for x in c],
                    "start_s": round(offset + c[0]["start"], 3),
                    "end_s": round(offset + c[-1]["end"], 3)})
    # stretch each chunk to the next one so subtitles never flicker off mid-scene
    for a, b in zip(out, out[1:]):
        a["end_s"] = b["start_s"]
    return out


def load_words(mp3):
    with open(mp3.replace(".mp3", "_words.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Stille Nacht melody (6/8, eighth-note units) + one chord per bar
# ---------------------------------------------------------------------------
NOTE = {"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46}
MELODY = [("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
          ("D5", 4), ("D5", 2), ("B4", 6), ("C5", 4), ("C5", 2), ("G4", 6),
          ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
          ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
          ("D5", 4), ("D5", 2), ("F5", 3), ("D5", 1), ("B4", 2), ("C5", 6), ("E5", 6),
          ("C5", 3), ("G4", 1), ("E4", 2), ("G4", 3), ("F4", 1), ("D4", 2), ("C4", 12)]
CH = {"C": [130.81, 196.00, 261.63, 329.63], "F": [174.61, 220.00, 261.63, 349.23],
      "G": [98.00, 196.00, 246.94, 293.66], "G7": [98.00, 174.61, 246.94, 293.66]}
BARS = ["C", "C", "C", "C", "G", "G", "C", "C", "F", "C", "C", "C", "F", "C", "C", "C",
        "G", "G", "C", "C", "C", "G7", "C", "C"]
EIGHTH = 0.36  # seconds -> one verse ~52s


def render_verse():
    bar = EIGHTH * 6
    n = int(len(BARS) * bar * SR)
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)
    # string pad
    for b, name in enumerate(BARS):
        s = int(b * bar * SR)
        e = min(n, int((b + 1) * bar * SR + 0.4 * SR))
        t = np.arange(e - s) / SR
        env = np.clip(t / 0.5, 0, 1) * np.clip((e - s) / SR - t, 0, 0.5) / 0.5
        pad = np.zeros(e - s, np.float32)
        for f in CH[name]:
            pad += 0.05 * np.sin(2 * np.pi * f * t) + 0.02 * np.sin(2 * np.pi * f * 1.003 * t + 1.0)
        L[s:e] += pad * env
        R[s:e] += pad * env * 0.94
        # soft harp arpeggio
        for k in range(6):
            f = CH[name][k % 4] * (2 if k >= 3 else 1)
            ns = s + int(k * EIGHTH * SR)
            ne = min(n, ns + int(1.4 * SR))
            if ns >= n:
                continue
            tt = np.arange(ne - ns) / SR
            pl = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 3.5) * 0.022
            L[ns:ne] += pl * (0.7 if k % 2 else 0.4)
            R[ns:ne] += pl * (0.4 if k % 2 else 0.7)
    # music-box melody (bell-like partials)
    pos = 0
    for name, units in MELODY:
        f = NOTE[name] * 2  # one octave up = music box
        ns = int(pos * EIGHTH * SR)
        ne = min(n, ns + int(max(units * EIGHTH, 0.6) * SR + 1.2 * SR))
        tt = np.arange(ne - ns) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt)
                + 0.12 * np.sin(2 * np.pi * f * 3.01 * tt)) * np.exp(-tt * 2.2) * 0.06
        L[ns:ne] += tone
        R[ns:ne] += tone
        pos += units
    return L, R


def music_bed(total, env_points):
    vL, vR = render_verse()
    reps = int(np.ceil(total * SR / len(vL))) + 1
    n = int(total * SR)
    L = np.tile(vL, reps)[:n]
    R = np.tile(vR, reps)[:n]
    # cheap reverb: feedback-free multi-tap echo
    for d, g in [(0.083, 0.35), (0.137, 0.25), (0.211, 0.18), (0.297, 0.12)]:
        k = int(d * SR)
        L[k:] += R[:-k] * g
        R[k:] += L[:-k] * g
    times, vols = zip(*env_points)
    env = np.interp(np.arange(n) / SR, times, vols).astype(np.float32)
    L *= env
    R *= env
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-4)
    return L / peak * 0.5, R / peak * 0.5


def write_wav(path, L, R):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        inter = np.empty(len(L) * 2, np.int16)
        inter[0::2] = (np.clip(L, -1, 1) * 32767).astype(np.int16)
        inter[1::2] = (np.clip(R, -1, 1) * 32767).astype(np.int16)
        wf.writeframes(inter.tobytes())


def mix(bed, clips, out_mp3, voice_gain):
    inputs = ["-i", bed]
    parts, labels = [], ["[0:a]"]
    for i, (path, start) in enumerate(clips, 1):
        inputs += ["-i", path]
        ms = int(start * 1000)
        parts.append(f"[{i}:a]adelay={ms}|{ms},volume={voice_gain}[v{i}]")
        labels.append(f"[v{i}]")
    parts.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0[m]")
    parts.append("[m]alimiter=limit=0.95[out]")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(parts),
                    "-map", "[out]", "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", out_mp3], check=True)


# ---------------------------------------------------------------------------
# 16:9 timeline
# ---------------------------------------------------------------------------
INTRO, GAP, OUTRO = 3.0, 1.4, 6.0
t = INTRO
scenes = []
for i, sc in enumerate(S.SCENES, 1):
    p = os.path.join(A, f"scene_{i}.mp3")
    d = duration(p)
    scenes.append({"scene": i, "title": sc["title"], "image": sc["image"], "effect": sc["effect"], "kb": sc["kb"],
                   "file": p, "start_s": round(t, 3), "end_s": round(t + d, 3),
                   "subs": chunk_words(load_words(p), t, sc["text"])})
    t += d + GAP
speech_end = scenes[-1]["end_s"]
total = round(speech_end + OUTRO, 2)
# visual boundaries: each scene owns the time up to the next scene's speech start
for a, b in zip(scenes, scenes[1:]):
    a["vis_end"] = b["start_s"] - 0.6
scenes[0]["vis_start"] = 0.0
for a, b in zip(scenes, scenes[1:]):
    b["vis_start"] = a["vis_end"]
scenes[-1]["vis_end"] = total
with open(os.path.join(A, "timeline.json"), "w", encoding="utf-8") as f:
    json.dump({"total_duration": total, "speech_end": speech_end, "scenes": scenes}, f, ensure_ascii=False, indent=1)
print(f"16:9 timeline: {len(scenes)} scenes, total {total:.1f}s ({total/60:.2f} min)")

bed = os.path.join(A, "music_bed.wav")
L, R = music_bed(total, [(0, 0.9), (INTRO - 0.4, 0.9), (INTRO + 0.3, 0.2), (speech_end, 0.2),
                         (speech_end + 1.0, 0.95), (total - 2.0, 0.95), (total, 0.0)])
write_wav(bed, L, R)
mix(bed, [(s["file"], s["start_s"]) for s in scenes], os.path.join(A, "master_audio.mp3"), 1.5)
print("  -> master_audio.mp3")

# ---------------------------------------------------------------------------
# 9:16 Short timeline (instant hook: voice starts at 0.15s)
# ---------------------------------------------------------------------------
t = 0.15
lines = []
for i, ln in enumerate(S.SHORT_LINES, 1):
    p = os.path.join(A, f"short_{i}.mp3")
    d = duration(p)
    lines.append({"line": i, "image": ln["image"], "effect": ln["effect"], "file": p,
                  "start_s": round(t, 3), "end_s": round(t + d, 3), "subs": chunk_words(load_words(p), t, ln["text"], max_words=5)})
    t += d + 0.25
s_end = lines[-1]["end_s"]
s_total = round(s_end + 1.6, 2)
lines[0]["vis_start"] = 0.0
for a, b in zip(lines, lines[1:]):
    a["vis_end"] = b["start_s"] - 0.1
    b["vis_start"] = a["vis_end"]
lines[-1]["vis_end"] = s_total
with open(os.path.join(A, "short_timeline.json"), "w", encoding="utf-8") as f:
    json.dump({"total_duration": s_total, "lines": lines}, f, ensure_ascii=False, indent=1)
sbed = os.path.join(A, "short_bed.wav")
L, R = music_bed(s_total, [(0, 0.5), (0.4, 0.22), (s_end, 0.22), (s_end + 0.5, 0.8), (s_total, 0.3)])
write_wav(sbed, L, R)
mix(sbed, [(x["file"], x["start_s"]) for x in lines], os.path.join(A, "short_master.mp3"), 1.6)
print(f"Short timeline: {s_total:.1f}s  -> short_master.mp3")

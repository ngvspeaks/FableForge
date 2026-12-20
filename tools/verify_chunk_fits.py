# -*- coding: utf-8 -*-
import json
from PIL import Image, ImageDraw, ImageFont

with open("storage/gamemesh_podcast/audio/podcast_timeline.json", "r", encoding="utf-8") as f:
    timeline_data = json.load(f)

def create_sub_chunks(turns, max_words=9):
    chunks = []
    for turn in turns:
        words = turn["text"].split()
        tot_w = len(words)
        dur = turn["end_s"] - turn["start_s"]
        
        c_list = []
        curr = []
        for w in words:
            curr.append(w)
            has_punct = w.endswith(('.', '!', '?', ';', ':'))
            has_comma = w.endswith(',') and len(curr) >= 5
            is_long = len(curr) >= max_words
            if has_punct or has_comma or is_long:
                c_list.append(" ".join(curr))
                curr = []
        if curr:
            c_list.append(" ".join(curr))
            
        t_ptr = turn["start_s"]
        for c_text in c_list:
            c_len = len(c_text.split())
            c_dur = dur * (c_len / tot_w)
            chunks.append({
                "turn": turn["turn"],
                "speaker": turn["speaker"],
                "slide": turn["slide"],
                "start_s": t_ptr,
                "end_s": t_ptr + c_dur,
                "text": c_text
            })
            t_ptr += c_dur
    return chunks

# Test wrapping for 9:16
font_916 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
short_turns = [t for t in timeline_data["turns"] if t["turn"] in (9, 10, 11, 12)]
short_chunks = create_sub_chunks(short_turns, max_words=8)

max_w_916 = 840
print(f"Testing 9:16 Short ({len(short_chunks)} chunks)...")
for c in short_chunks:
    words = c["text"].split()
    lines = []
    curr = []
    for w in words:
        cand = " ".join(curr + [w])
        bw = font_916.getbbox(cand)[2] - font_916.getbbox(cand)[0]
        if bw > max_w_916:
            lines.append(" ".join(curr))
            curr = [w]
        else:
            curr.append(w)
    if curr:
        lines.append(" ".join(curr))
    for l in lines:
        w = font_916.getbbox(l)[2] - font_916.getbbox(l)[0]
        assert w <= max_w_916, f"Line too long! {w}px: {l}"

print("All 9:16 Short chunks fit strictly within max width!")

# Test wrapping for 16:9
font_169 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
full_chunks = create_sub_chunks(timeline_data["turns"], max_words=12)
max_w_169 = 1420
print(f"Testing 16:9 Full HD ({len(full_chunks)} chunks)...")
for c in full_chunks:
    words = c["text"].split()
    lines = []
    curr = []
    for w in words:
        cand = " ".join(curr + [w])
        bw = font_169.getbbox(cand)[2] - font_169.getbbox(cand)[0]
        if bw > max_w_169:
            lines.append(" ".join(curr))
            curr = [w]
        else:
            curr.append(w)
    if curr:
        lines.append(" ".join(curr))
    for l in lines:
        w = font_169.getbbox(l)[2] - font_169.getbbox(l)[0]
        assert w <= max_w_169, f"Line too long! {w}px: {l}"

print("All 16:9 Full HD chunks fit strictly within max width!")


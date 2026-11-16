# -*- coding: utf-8 -*-
import json
import re

with open("storage/gamemesh_podcast/audio/podcast_timeline.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def chunk_turn(turn, max_words_per_chunk=9):
    text = turn["text"]
    words = text.split()
    total_words = len(words)
    start_s = turn["start_s"]
    end_s = turn["end_s"]
    dur = end_s - start_s
    
    # Break into sentences or clauses
    chunks = []
    current_chunk = []
    
    for word in words:
        current_chunk.append(word)
        # Break condition: clause punctuation or reaching max words
        has_break = word.endswith(('.', '!', '?', ';', ':')) or (len(current_chunk) >= max_words_per_chunk and word.endswith(',')) or (len(current_chunk) >= max_words_per_chunk + 2)
        if has_break:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        
    # Allocate time proportionally by word count
    result = []
    t_curr = start_s
    for c in chunks:
        c_words = len(c.split())
        c_dur = dur * (c_words / total_words)
        result.append({
            "turn": turn["turn"],
            "speaker": turn["speaker"],
            "slide": turn["slide"],
            "start_s": round(t_curr, 2),
            "end_s": round(t_curr + c_dur, 2),
            "text": c
        })
        t_curr += c_dur
    return result

all_chunks = []
for t in data["turns"]:
    chunks = chunk_turn(t, max_words_per_chunk=9)
    all_chunks.extend(chunks)

print(f"Original turns: {len(data['turns'])} -> Generated chunks: {len(all_chunks)}")
for c in all_chunks[:10]:
    print(f"[{c['start_s']:.2f}s - {c['end_s']:.2f}s] {c['speaker'].upper()}: {c['text']}")

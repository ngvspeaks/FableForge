import json

with open("storage/aws_saa/episodes/ep02_50_mcqs/audio/ep02_timeline.json", "r", encoding="utf-8") as f:
    data = json.load(f)

turns = data.get("turns", [])
print(f"Total turns: {len(turns)}")
print(f"Keys in data: {list(data.keys())}")
for t in turns[:20]:
    print(f"Turn {t.get('turn','?')} | {t.get('speaker','?')} | {t.get('start_s',0):.1f}s-{t.get('end_s',0):.1f}s | {str(t.get('text',''))[:90]}")

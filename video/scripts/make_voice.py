"""Voiceover for the NCISC video, using the free offline Kokoro voice
(the same voice engine the claude-animation-skills kit uses).

Run:  /home/user/voice/.venv/bin/python scripts/make_voice.py
Writes build/vo.wav and build/timing.json (start/end seconds of every sentence and word).
"""
import json, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

MODELS = os.environ.get("KOKORO_MODELS", "/home/user/voice/models")
VOICE = os.environ.get("KOKORO_VOICE", "bm_george")
SPEED = float(os.environ.get("KOKORO_SPEED", "1.1"))
LEAD, GAP, TAIL = 0.7, 0.28, 2.6

SCRIPT = json.load(open("scripts/script.json"))

k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
parts, sr = [], 24000
t = LEAD
timing = []
parts.append(np.zeros(int(LEAD * sr), dtype=np.float32))
for i, line in enumerate(SCRIPT):
    wav, sr = k.create(line, voice=VOICE, speed=SPEED, lang="en-gb")
    dur = len(wav) / sr
    words = line.split()
    weights = np.array([len(w.strip(".,;:?!")) + 2 for w in words], float)
    edges = np.concatenate([[0], np.cumsum(weights) / weights.sum()]) * dur
    timing.append({
        "text": line, "start": round(t, 3), "end": round(t + dur, 3),
        "words": [{"w": w, "s": round(t + edges[j], 3), "e": round(t + edges[j + 1], 3)} for j, w in enumerate(words)],
    })
    parts.append(wav.astype(np.float32))
    parts.append(np.zeros(int(GAP * sr), dtype=np.float32))
    t += dur + GAP
parts.append(np.zeros(int(TAIL * sr), dtype=np.float32))
vo = np.concatenate(parts)
os.makedirs("build", exist_ok=True)
sf.write("build/vo.wav", vo, sr)
json.dump({"sr": sr, "duration": len(vo) / sr, "lines": timing}, open("build/timing.json", "w"), indent=1)
print("duration", round(len(vo) / sr, 2), "s;", sum(len(l["words"]) for l in timing), "words")
for l in timing:
    print(f'{l["start"]:6.2f} {l["end"]:6.2f}  {l["text"][:70]}')

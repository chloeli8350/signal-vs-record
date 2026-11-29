"""Voiceover for the second cinematic cut: a brighter, more upbeat Kokoro voice (af_sarah) reading a
plain-language script, with word times taken from the speech recogniser so the visuals can hit each word.

Run:  /home/user/voice/.venv/bin/python scripts/make_voice2.py
Writes build/vo2.wav and build/timing2.json (same shape as timing.json).
"""
import difflib, glob, json, os, re
import numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
import sherpa_onnx

MODELS = os.environ.get("KOKORO_MODELS", "/home/user/voice/models")
VOICE = os.environ.get("KOKORO_VOICE", "af_sarah")
SPEED = float(os.environ.get("KOKORO_SPEED", "1.18"))
LEAD, GAP, TAIL = 0.7, 0.28, 2.6
SCRIPT = json.load(open("scripts/script2.json"))

k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
d = glob.glob(f"{MODELS}/sherpa-onnx-nemo-parakeet*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx",
                                                    joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer")
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def heard(wav, sr):
    a = signal.resample_poly(wav, 16000, sr).astype(np.float32)
    s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s)
    words = []
    for tok, ts in zip(s.result.tokens, s.result.timestamps):
        if tok.startswith((" ", "▁")) or not words: words.append([tok.strip(" ▁"), float(ts)])
        else: words[-1][0] += tok
    return [w for w in words if w[0]]


def align(script_words, hw, dur):
    sm = difflib.SequenceMatcher(a=[norm(w) for w in script_words], b=[norm(w[0]) for w in hw], autojunk=False)
    st = [None] * len(script_words)
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            st[blk.a + j] = hw[blk.b + j][1]
    for i in range(len(st)):                       # words the recogniser missed: spread between neighbours
        if st[i] is None:
            lo = next((j for j in range(i - 1, -1, -1) if st[j] is not None), None)
            hi = next((j for j in range(i + 1, len(st)) if st[j] is not None), None)
            if lo is not None and hi is not None: st[i] = st[lo] + (st[hi] - st[lo]) * (i - lo) / (hi - lo)
            elif lo is not None: st[i] = st[lo] + 0.25
            else: st[i] = 0.0
    return st


parts, t = [np.zeros(int(LEAD * 24000), dtype=np.float32)], LEAD
timing = []
for line in SCRIPT:
    wav, sr = k.create(line, voice=VOICE, speed=SPEED, lang="en-us")
    wav = wav.astype(np.float32)
    dur = len(wav) / sr
    words = line.split()
    st = align(words, heard(wav, sr), dur)
    ends = st[1:] + [dur]
    timing.append({"text": line, "start": round(t, 3), "end": round(t + dur, 3),
                   "words": [{"w": w, "s": round(t + s_, 3), "e": round(t + min(e_, s_ + 1.2), 3)} for w, s_, e_ in zip(words, st, ends)]})
    parts += [wav, np.zeros(int(GAP * sr), dtype=np.float32)]
    t += dur + GAP
parts.append(np.zeros(int(TAIL * 24000), dtype=np.float32))
vo = np.concatenate(parts)
os.makedirs("build", exist_ok=True)
sf.write("build/vo2.wav", vo, 24000)
json.dump({"sr": 24000, "duration": len(vo) / 24000, "lines": timing}, open("build/timing2.json", "w"), indent=1)
print("duration", round(len(vo) / 24000, 2), "s;", sum(len(l["words"]) for l in timing), "words")
for l in timing:
    print(f'{l["start"]:6.2f} {l["end"]:6.2f}  {l["text"][:60]}')

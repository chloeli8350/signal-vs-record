"""Audio for the 9:16 "edit breakdown" reel about the paper.

Everything is original: the narration is the free offline Kokoro voice, and the sound design is
synthesised in code to follow the structure measured from the reference reel the user supplied
(gated sub-bass hits, a riser under the voice, a 34 Hz drone, a 128 BPM click grid, loud master).

Run:  /home/user/voice/.venv/bin/python scripts/reel_audio.py
Writes build/reel_vo.wav, src/reel/words.json, src/reel/audio_data.json and public/reel_audio.mp3
"""
import glob, json, os, subprocess
import numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro

SR = 44100
DUR = 17.45
N = int(DUR * SR)
rng = np.random.default_rng(11)
os.makedirs("build", exist_ok=True)
os.makedirs("src/reel", exist_ok=True)
os.makedirs("public", exist_ok=True)
T = lambda n: np.arange(n) / SR


def lp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), "low"); return signal.lfilter(b, a, x)
def hp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), "high"); return signal.lfilter(b, a, x)
def bp(x, lo, hi, o=2):
    b, a = signal.butter(o, [lo / (SR / 2), min(hi / (SR / 2), .99)], "band"); return signal.lfilter(b, a, x)
def place(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    j = min(len(buf), i + len(x)); k = max(0, -i)
    buf[max(i, 0):j] += x[k:k + (j - max(i, 0))] * g


# ------------------------------------------------------------------ voice
LINES = [
    ("And what if the lab says active, but the record says nothing?", 2.72, 5.50),
    ("That doesn't even enter the literature.", 5.68, 7.45),
]
SPEED = 1.36
kk = Kokoro("/home/user/voice/models/kokoro-v1.0.onnx", "/home/user/voice/models/voices-v1.0.bin")
vo = np.zeros(N, dtype=np.float32)
for text, t0, t1 in LINES:
    w, sr = kk.create(text, voice="am_michael", speed=SPEED, lang="en-us")
    w = signal.resample_poly(w, SR, sr).astype(np.float32)
    want = (t1 - t0) * SR
    ratio = len(w) / want
    if abs(ratio - 1) > 0.02:                      # nudge to the exact window with a gentle time-stretch
        r = float(np.clip(ratio, 0.85, 1.25))
        tmp = f"build/_tmp.wav"; sf.write(tmp, w, SR)
        out = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={r:.4f}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        w = np.frombuffer(out, dtype=np.float32)
    place(vo, w, t0)
vo = hp(vo, 85)
vo = np.tanh(vo * 1.8) / np.tanh(1.8)
sf.write("build/reel_vo.wav", vo, SR)

# word times from the speech recogniser (drives the captions)
import sherpa_onnx
d = glob.glob("/home/user/voice/models/sherpa-onnx-nemo-parakeet*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx",
                                                    joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer")
a16 = signal.resample_poly(vo, 16000, SR).astype(np.float32)
st = rec.create_stream(); st.accept_waveform(16000, a16); rec.decode_stream(st)
words = []
for tok, ts in zip(st.result.tokens, st.result.timestamps):
    if tok.startswith((" ", "▁")) or not words: words.append([tok.strip(" ▁"), round(float(ts), 3)])
    else: words[-1][0] += tok
words = [w for w in words if w[0]]
print("heard:", st.result.text)
json.dump(words, open("src/reel/words.json", "w"))

# ------------------------------------------------------------------ sound design
def thud(f0=55, dur=.35, g=1.0, crack=0.5):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 2.4 * np.exp(-t * 26))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (5 / dur))
    x += lp(rng.standard_normal(n), 900) * np.exp(-t * 45) * crack
    x += hp(rng.standard_normal(n), 3000) * np.exp(-t * 120) * crack * .5
    return x * g
def boom(dur=2.2, g=1.0):
    n = int(dur * SR); t = T(n)
    x = thud(40, dur, 1.0, .6)[:n] + lp(rng.standard_normal(n), 300) * np.exp(-t * 2.5) * .45
    return x * g
def whoosh(dur=.5, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    y = bp(x, 300, 1800) * (1 - k) + bp(x, 2200, 9000) * k
    return y * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * 1.4
def tick(g=1.0):
    n = int(.03 * SR); t = T(n)
    return (hp(rng.standard_normal(n), 3500) * np.exp(-t * 220) * .8 + np.sin(2 * np.pi * 4200 * t) * np.exp(-t * 260) * .35) * g
def paper(dur=.35):
    n = int(dur * SR); t = T(n)
    return bp(rng.standard_normal(n), 1500, 7000) * np.exp(-t * 9) * (0.6 + 0.4 * np.sign(np.sin(t * 90))) * .9
def riser(dur, g=1.0):
    n = int(dur * SR); t = T(n); x = rng.standard_normal(n); out = np.zeros(n)
    fc = 250 * (28 ** (t / dur)); blk = 2048
    for i in range(0, n, blk):
        f = fc[min(i, n - 1)]
        b, a = signal.butter(2, [f / (SR / 2) * .65, min(f / (SR / 2) * 1.5, .99)], "band")
        out[i:i + blk] = signal.lfilter(b, a, x[i:i + blk])
    ph = 2 * np.pi * np.cumsum(70 * (9 ** (t / dur))) / SR
    tone = np.sin(ph) * .35
    return (out * 1.2 + tone) * (t / dur) ** 1.8 * g
def charge(dur=1.2):
    n = int(dur * SR); t = T(n)
    ph = 2 * np.pi * np.cumsum(180 * (12 ** (t / dur))) / SR
    return np.sin(ph) * (t / dur) ** 2 * .5 * (1 + .6 * np.sin(2 * np.pi * 14 * t))

music = np.zeros(N); sfx = np.zeros(N)
F = lambda f: f / 30.0

# 1) gated sub-bass hits during the opening flicker, hard silence between them
for f, g in [(1, 1.0), (15, .95), (20, .8), (29, .9), (43, .9), (52, 1.0), (57, .8), (66, 1.0)]:
    place(sfx, thud(55, .16, g, .55), F(f) - .005)

# 2) riser and charge under the voice, tremolo pad, impact + drone from 7.47 s
place(sfx, riser(7.4 - 3.84, .55), 3.84)
place(sfx, charge(1.2), 6.3, .55)
n = int(.7 * SR); t = T(n)
place(sfx, np.sin(2 * np.pi * 240 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) * np.exp(-t * 2) * .22, 6.75)   # tremolo
place(sfx, thud(52, .5, 1.0, .5), F(205))                 # thud as the silhouette appears
place(sfx, boom(2.4, 1.0), F(224))                        # impact on the single word
place(sfx, whoosh(.45, True), F(224) - .3, .8)

t0 = F(224)
drone_t = T(N)
drone = np.sin(2 * np.pi * 34 * drone_t) + .45 * np.sin(2 * np.pi * 68 * drone_t + 1) + .2 * np.sin(2 * np.pi * 102 * drone_t)
drone = np.tanh(drone * 1.6) * .42
drone *= np.clip((drone_t - t0) / .25, 0, 1) * (drone_t > t0)
drone *= 1 - .22 * (np.sin(2 * np.pi * drone_t * (128.6 / 60) / 2) > .85)   # pumping dips on the beat grid
music += drone

# 3) 128 BPM click grid
beat = 60 / 128.6
k = 0
while t0 + k * beat < DUR - .05:
    at = t0 + k * beat
    place(sfx, tick(.85 if k % 4 else 1.2), at)
    if k % 2 == 1: place(sfx, tick(.45), at + beat / 2)
    k += 1

# 4) hits, whooshes, flicks, hiss, mechanical clicks
for f, g in [(270, .8), (344, .8), (372, .9), (418, .8), (446, .8), (492, 1.0)]:
    place(sfx, thud(50, .45, g, .6), F(f))
for f in (225, 242, 259, 350, 390, 443):
    place(sfx, whoosh(.4, f % 2 == 0), F(f) - .12, .8)
for f in (402, 417):
    place(sfx, paper(.4), F(f), .9)
place(sfx, hp(rng.standard_normal(int(.5 * SR)), 6000) * np.linspace(1, 0, int(.5 * SR)) * .5, F(359))
for i in range(14):
    place(sfx, tick(.8), 14.9 + i * .075 + rng.random() * .02)
for i in range(10):
    place(sfx, tick(.8), 16.0 + i * .11 + rng.random() * .03)

# ------------------------------------------------------------------ mix + master
mix = vo * 1.05 + sfx * 0.55 + music * 0.8
mix = np.tanh(mix * 1.5) / np.tanh(1.5)
cut = np.minimum(1, (DUR - T(N)) / .12)
mix *= cut
sf.write("build/reel_mix_raw.wav", mix.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "build/reel_mix_raw.wav", "-af",
                "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-13:TP=-0.5:LRA=6",
                "-b:a", "192k", "-ar", "44100", "public/reel_audio.mp3"], check=True)

# data for the timeline panel: waveform envelope and SFX clip list
final, _ = sf.read("public/reel_audio.mp3", dtype="float32")
final = final.mean(1) if final.ndim > 1 else final
hop = int(SR * 0.05)
env = [round(float(np.sqrt((final[i:i + hop] ** 2).mean())), 4) for i in range(0, len(final) - hop, hop)]
json.dump({"envelope": env, "dur": DUR, "words": words}, open("src/reel/audio_data.json", "w"))
print("rms dBFS:", round(20 * np.log10(np.sqrt((final ** 2).mean())), 1), "peak:", round(20 * np.log10(np.abs(final).max()), 2))

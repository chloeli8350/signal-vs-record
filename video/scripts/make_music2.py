"""Second-cut score + sound design for the NCISC video, synthesised in code (no samples,
no downloads), then mixed under the voiceover with automatic ducking.

Run:  /home/user/voice/.venv/bin/python scripts/make_music.py
Needs build/vo2.wav and build/timing2.json (from make_voice.py).
Writes build/music2.wav, build/mix2.wav and public/audio2.mp3.
"""
import json, os, subprocess
import numpy as np, soundfile as sf
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)

vo, vsr = sf.read("build/vo2.wav", dtype="float32")
if vo.ndim > 1:
    vo = vo.mean(1)
if vsr != SR:
    vo = signal.resample_poly(vo, SR, vsr).astype(np.float32)
timing = json.load(open("build/timing2.json"))
DUR = len(vo) / SR
N = len(vo)
T = lambda n: np.arange(n) / SR


def lp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), "low"); return signal.lfilter(b, a, x)
def hp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), "high"); return signal.lfilter(b, a, x)
def bp(x, lo, hi, o=2):
    b, a = signal.butter(o, [lo / (SR / 2), min(hi / (SR / 2), .99)], "band"); return signal.lfilter(b, a, x)
def place(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0 or i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i] * g


# ---------- score ----------
BPM = 72
BAR = 4 * 60 / BPM
CH = [  # Am, F, C, G (midi)
    [45, 52, 57, 60, 64],
    [41, 48, 53, 57, 60],
    [48, 55, 60, 64, 67],
    [43, 50, 55, 59, 62],
]
mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def saw(f, n, detune=(0.994, 1.0, 1.006)):
    t = T(n); out = np.zeros(n)
    for d in detune:
        for k in range(1, 9):
            out += np.sin(2 * np.pi * f * d * k * t + rng.uniform(0, 6.28)) / k
    return out / len(detune)

pad = np.zeros(N)
nbars = int(DUR / BAR) + 2
for b in range(nbars):
    notes = CH[b % 4]
    n = int((BAR + 2.0) * SR)
    chord = sum(saw(mf(m), n) * (1.0 if i else 1.3) for i, m in enumerate(notes)) / len(notes)
    chord = lp(chord, 1100 + 500 * np.sin(b / 3.0), 2)
    t = T(n)
    env = np.minimum(1, t / 1.4) * np.minimum(1, (n / SR - t) / 1.6)
    env = np.sin(np.clip(env, 0, 1) * np.pi / 2)
    place(pad, chord * env, b * BAR - 0.6)

# dynamic arc: quiet intro, build to the reveal, resolve
t_all = T(N)
reveal_t = next(w["s"] for l in timing["lines"] for w in l["words"] if w["w"].lower().startswith("eighty"))
arc = np.interp(t_all, [0, 6, 16, 28, reveal_t - 1, reveal_t + 3, 52, DUR - 3, DUR],
                [0.25, 0.4, 0.55, 0.65, 0.8, 1.0, 0.7, 0.5, 0.0])
pad *= arc

sub = np.zeros(N)
for b in range(nbars):
    f = mf(CH[b % 4][0]) / 2
    n = int(BAR * SR); t = T(n)
    env = np.minimum(1, t / .3) * np.minimum(1, (BAR - t) / .5)
    place(sub, np.sin(2 * np.pi * f * t) * env, b * BAR)
sub *= np.interp(t_all, [0, 8, 20, DUR - 4, DUR], [0.0, 0.5, 0.9, 0.8, 0.0])

def thud(f0=60, dur=.5, g=1.0):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 2.2 * np.exp(-t * 28))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    x += lp(rng.standard_normal(n), 700) * np.exp(-t * 35) * .5
    return x * g

pulse = np.zeros(N)
for b in range(nbars):
    for beat in (0, 2):
        at = b * BAR + beat * BAR / 4
        if at > 7.0 and at < DUR - 3:
            place(pulse, thud(55, .6, .55 if beat == 0 else .3), at)

def pluck(f, dur=.7):
    n = int(dur * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        j = i % p; k = (i + 1) % p
        out[i] = buf[j]; buf[j] = .5 * (buf[j] + buf[k]) * .996
    return lp(out, 3500)

arp = np.zeros(N)
step = BAR / 8
pat = [0, 2, 4, 2, 3, 2, 4, 2]
for b in range(nbars):
    notes = CH[b % 4][1:]
    for s in range(8):
        at = b * BAR + s * step
        if 15 < at < DUR - 3.5:
            m = notes[pat[s] % len(notes)] + 12
            place(arp, pluck(mf(m)) * (0.7 if s % 2 else 1.0), at)
arp *= np.interp(t_all, [0, 15, 24, 44, DUR - 4], [0, 0.35, 0.55, 0.7, 0.0])

ticks = np.zeros(N)  # soft tape-hiss ticks, adds motion
for b in range(nbars):
    for s in range(8):
        at = b * BAR + s * step + (step / 2 if s % 2 else 0)
        if 24 < at < DUR - 4:
            n = int(.05 * SR)
            place(ticks, hp(rng.standard_normal(n), 5000) * np.exp(-T(n) * 120) * .08, at)

# reverb on the tonal bus
def reverb(x, secs=3.2, wet=.45):
    n = int(secs * SR); t = T(n)
    ir = rng.standard_normal((2, n)) * np.exp(-t * 2.4)
    ir = lp(ir, 5000)
    L = signal.fftconvolve(x, ir[0])[: len(x)]; R = signal.fftconvolve(x, ir[1])[: len(x)]
    L /= np.abs(L).max() + 1e-9; R /= np.abs(R).max() + 1e-9
    xs = x / (np.abs(x).max() + 1e-9)
    return np.stack([xs * (1 - wet) + L * wet, xs * (1 - wet) + R * wet], 1)

tonal = (pad * 0.9 + arp * 0.8)
tonal_st = reverb(tonal) * (np.abs(tonal).max())
mono_low = (sub * 0.6 + pulse * 0.8 + ticks)
music = tonal_st + mono_low[:, None]

# ---------- sound design (timed to the story) ----------
sfx = np.zeros((N, 2))
def whoosh(dur=.55, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    y = bp(x, 300, 1500) * (1 - k) + bp(x, 1800, 7000) * k
    return y * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6 * 1.4
def boom(g=1.0):
    n = int(2.6 * SR); t = T(n)
    x = thud(42, 2.6, 1.0)[:n] + lp(rng.standard_normal(n), 400) * np.exp(-t * 3) * .5
    return x * g
def riser(dur=2.2):
    n = int(dur * SR); t = T(n); x = rng.standard_normal(n)
    sweep = np.zeros(n); fc = 300 * (14 ** (t / dur))
    # time-varying band via block filtering
    blk = 2048
    for i in range(0, n, blk):
        f = fc[min(i, n - 1)]
        seg = x[i:i + blk]
        b, a = signal.butter(2, [f / (SR / 2) * .7, min(f / (SR / 2) * 1.3, .99)], "band")
        sweep[i:i + blk] = signal.lfilter(b, a, seg)
    return sweep * (t / dur) ** 2 * 1.2
def tick_hit():
    n = int(.08 * SR); t = T(n)
    return (hp(rng.standard_normal(n), 2500) * np.exp(-t * 90) * .7 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 80) * .5)

def word_time(sent_idx, prefix):
    for w in timing["lines"][sent_idx]["words"]:
        if w["w"].lower().startswith(prefix):
            return w["s"]
    return timing["lines"][sent_idx]["start"]

starts = [l["start"] for l in timing["lines"]]
for s in starts[1:]:                       # scene changes
    w = whoosh()
    place(sfx[:, 0], w, s - 0.45, .35); place(sfx[:, 1], w[::-1] if False else w, s - 0.45, .35)
t_six = word_time(4, "six")
for ch in (0, 1):
    place(sfx[:, ch], boom(.55), t_six - 0.03)
    place(sfx[:, ch], riser(2.0), reveal_t - 2.0, .5)
    place(sfx[:, ch], boom(.95), reveal_t - 0.03)
for gate in (starts[2] + 1.2, starts[2] + 2.8, starts[2] + 4.4):  # funnel gates
    for ch in (0, 1):
        place(sfx[:, ch], tick_hit(), gate, .5)

# ---------- ducking and mix ----------
env = lp(np.abs(vo), 8, 2)
env = env / (np.percentile(env, 97) + 1e-9)
duck = 1 - 0.62 * np.clip(env * 1.6, 0, 1)
duck = lp(duck, 4, 1)
music_g = np.interp(t_all, [0, DUR], [0.2, 0.2])
mix = music * (duck * music_g)[:, None] * 0.9 + sfx * 0.4
voice = hp(vo, 70)
voice = np.tanh(voice * 1.5) / np.tanh(1.5)           # gentle saturation / levelling
mix = mix + np.stack([voice, voice], 1) * 1.15
mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
fade = np.minimum(1, (DUR - t_all) / 1.5)
mix *= fade[:, None]
sf.write("build/music2.wav", (music * duck[:, None]).astype(np.float32), SR)
sf.write("build/mix2.wav", mix.astype(np.float32), SR)
os.makedirs("public", exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "build/mix2.wav", "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=9", "-b:a", "192k", "public/audio2.mp3"], check=True)
print("music/mix done, duration", round(DUR, 2), "s; reveal at", round(reveal_t, 2), "s")

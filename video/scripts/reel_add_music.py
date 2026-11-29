"""Layer the supplied music (from 7.0 s onward in the user's original audio file) on top of the reel's mix.

Everything already in the mix (my narration and my sound design) stays exactly as it was; the music is added
on top at the same time position (7.0 s in the source lands at 7.0 s in the reel), so its own hits line up
with the cuts. The combined result is mastered with the same chain as before.

Run:  /home/user/voice/.venv/bin/python scripts/reel_add_music.py [path/to/music.mp3] [gain]
Needs build/reel_mix_raw.wav (from reel_audio.py).
Writes public/reel_audio.mp3 (the previous mix is kept as public/reel_audio_v1.mp3).
"""
import os, shutil, subprocess, sys
import numpy as np, soundfile as sf

SR = 44100
SRC = sys.argv[1] if len(sys.argv) > 1 else "/root/.claude/uploads/90c09f43-c2a5-5f70-9db0-ffd71c803af6/64773d0c-snapgram.io_DdFEHlRKiB.mp3"
GAIN = float(sys.argv[2]) if len(sys.argv) > 2 else 1.8   # their track is ~5 dB quieter than the existing bed; this puts it level with it
START = 7.0   # where the music begins in the source file

mine, sr = sf.read("build/reel_mix_raw.wav", dtype="float32")
assert sr == SR
if mine.ndim > 1:
    mine = mine.mean(1)
N = len(mine)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
mus = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
seg = mus[int(START * SR):].copy()
fade = int(0.03 * SR)
seg[:fade] *= np.linspace(0, 1, fade)[:, None]          # 30 ms fade-in so the cut-in doesn't click

out = np.stack([mine, mine], 1)
i = int(START * SR)
j = min(N, i + len(seg))
out[i:j] += seg[: j - i] * GAIN

peak = np.abs(out).max()
print("music segment rms dBFS:", round(20 * np.log10(np.sqrt((seg ** 2).mean())), 1), "| mix peak before master:", round(20 * np.log10(peak), 2))
sf.write("build/reel_mix_music_raw.wav", out.astype(np.float32), SR)

os.makedirs("public", exist_ok=True)
if os.path.exists("public/reel_audio.mp3") and not os.path.exists("public/reel_audio_v1.mp3"):
    shutil.copy2("public/reel_audio.mp3", "public/reel_audio_v1.mp3")   # keep the previous mix
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "build/reel_mix_music_raw.wav", "-af",
                "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,alimiter=limit=0.8:attack=3:release=40:level=disabled,loudnorm=I=-13:TP=-1.5:LRA=6,alimiter=limit=0.8:attack=2:release=30:level=disabled",
                "-b:a", "192k", "-ar", "44100", "public/reel_audio.mp3"], check=True)
print("wrote public/reel_audio.mp3")

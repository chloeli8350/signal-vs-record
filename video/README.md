# Demo video

Two Remotion compositions, rendered from the project's real result files.

- `Cinematic`: the ~1 minute narrated version (voiceover, score, web photos).
- `SignalVsRecord`: the earlier silent 71 s version.

## Rebuild the cinematic version

```bash
cd video && npm install
python3 scripts/fetch_images.py          # photos from Wikimedia Commons -> public/img (+ credits.json)
bash scripts/setup_assets.sh             # fonts and film-grain textures -> public/
python3 -m venv /home/user/voice/.venv && /home/user/voice/.venv/bin/pip install numpy scipy soundfile kokoro-onnx
#   download kokoro-v1.0.onnx and voices-v1.0.bin (kokoro-onnx releases, model-files-v1.0) into /home/user/voice/models
/home/user/voice/.venv/bin/python scripts/make_voice.py   # edit scripts/script.json first if the wording changes
/home/user/voice/.venv/bin/python scripts/make_music.py   # score, sound design, ducked mix -> public/audio.mp3
cp build/timing.json src/timing.json && cp public/img/credits.json src/credits.json
npx remotion render src/index.ts Cinematic out/signal-vs-record-cinematic.mp4
```

Generated media (`public/`, `build/`, `out/`) is not committed. The scripts regenerate it.

## Credits

Photos come from Wikimedia Commons; authors and licences are written to `public/img/credits.json`
and shown on the end card. The 96-well plate photo is CC BY-SA 4.0, so keep its credit if you reuse the video.
The voice is the free offline Kokoro model and the workflow follows the
[claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) kit
(offline voice, word-timed captions, music and effects synthesised in code).

## The reel (9:16, 17.5 s)

`Reel` mimics the structure of a reference edit-breakdown reel: a letterboxed footage band on top, staircase
captions, flash cuts, whip transitions, and an annotated edit timeline underneath with a sweeping playhead.
Every shot, caption time and sound event follows measurements taken from the reference frame by frame
(`src/reel/data.ts`). The footage, voice and sound are all original to this project.

```bash
/home/user/voice/.venv/bin/python scripts/reel_audio.py     # voice, sound design, word times, waveform data
npx remotion render src/index.ts Reel out/signal-vs-record-reel.mp4 --scale=1.5
```

Photo credits for anything you post with the reel: see `public/img/credits.json`
(two photos are CC BY-SA 4.0 and need attribution).

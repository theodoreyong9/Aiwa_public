#!/bin/sh
# the whole chain, once the 3D shots are rendered: base pictures, frames, voice, sound, film
set -e
cd "$(dirname "$0")"
python3 build_base.py hook recruit sell notbot each want give os aiwa
rm -rf frames
(cd ../../.. && node skills/kit/video-kit/src/cli.js render docs/videos/aiwa-real/video.html docs/videos/aiwa-real/frames --seconds=58.98 --width=1920 --height=1080)
python3 ../../../skills/kit/video-kit/src/voice.py cues.json vo.wav 59 --lang=en --engine=kokoro >/dev/null
python3 mix.py 58.983 && mv mix3d_raw.wav mix.wav
ffmpeg -loglevel error -y -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 mixn.wav
(cd ../../.. && node skills/kit/video-kit/src/cli.js assemble docs/videos/aiwa-real/frames docs/videos/aiwa-real/aiwa-real-1080p.mp4 --audio=docs/videos/aiwa-real/mixn.wav)

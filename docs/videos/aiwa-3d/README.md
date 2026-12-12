# aiwa-3d

The film made from the real 3D head of the agent (`aiwa-head.bin`, packed in `head-data.js`), rendered image by image in WebGL (software, in Chromium) by `video.html`; the voice (Kokoro) drives the mouth through `lip.js` (the loudness of the voice at 30 images a second); the music is « Bet You Can ver 2 » (Kevin MacLeod, CC BY 4.0).
Render: `node skills/kit/video-kit/src/cli.js render video.html frames --seconds=58.98 --width=1920 --height=1080`; sound: `mix3d.py` (kept in `docs/videos/aiwa-3d/`); assemble with `video-kit assemble frames out.mp4 --audio=mix.wav`.
Head credit: `aiwa-head.credit.txt`.

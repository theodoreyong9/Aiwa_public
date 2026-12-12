# aiwa-whisper

« A call, whispered »: 27 s, 1920×1080. `facts.md` → `brief.md` → `script.md` → `video.html` (the storyboard `SHOTS`) → `critique.md`.
Render: `node skills/kit/video-kit/src/cli.js render video.html frames --seconds=27.4 --width=1920 --height=1080`, `python3 skills/kit/video-kit/src/beat.py bed.wav 27.4 --cuts-file=frames/cuts.json`, `node skills/kit/video-kit/src/cli.js assemble frames out.mp4 --audio=bed.wav`.
The film: `aiwa-whisper-720p.mp4` (the 1080p render is not kept in Git).

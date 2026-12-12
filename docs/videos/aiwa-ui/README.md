# aiwa-ui

The second film of « Your universe. Your will. » (59 s). No face and no mouth: the AIs are orbs (one colour per person), the contexts are sealed packets, the three phones in the « operating system » scene are the **real screens of the application** (`shots/`, made by the workflow `phone-views` from the real APK in an emulator: Production, Wallet, Power). The text is the author's, unchanged (`script.md` of `../aiwa-3d/`).
- `video.html`: the whole film, a pure function of time drawn on one canvas (`window.render(t)`); `cues.json`: the voice lines; `sched3d.json`: the scene starts; `mix.py`: the sound (music, voice, hits on every word that lands).
- Render: `node skills/kit/video-kit/src/cli.js render docs/videos/aiwa-ui/video.html frames --seconds=58.98 --width=1920 --height=1080`; voice: `python3 skills/kit/video-kit/src/voice.py cues.json vo.wav 59 --lang=en --engine=kokoro`; music: `incompetech.com` « Bet You Can ver 2 » (download it as `music.mp3`); `python3 mix.py 58.983`, then `loudnorm` to -14 LUFS and `video-kit assemble`.
- Music: « Bet You Can ver 2 », Kevin MacLeod (incompetech.com), CC BY 4.0, credited in the last frames. Voice: Kokoro (local).
- Honest limits: the voice is a neural voice, not a studio narrator; the orbs and packets are drawings of the mechanism, not captures; the three phones show the empty state of the app (no account, no data).

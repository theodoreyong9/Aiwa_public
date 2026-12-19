#!/bin/sh
# Builds « Le recommencement » (76,9 s) from this folder. Needs: node + playwright (the video-kit), ffmpeg, python3 with numpy, the voices of voice.py (Piper « siwis », Kokoro).
#   sh compose.sh OUTDIR
# 1. the picture of the story: video.html → frames → base.mp4 (silent); 2. the voices (cues-*.json) and their treatment; 3. the bed (bed.py); 4. the archive (the film aiwa-ui) laid on 0:46–0:57 with a thin frame,
# grain, a timecode and colours that come back; 5. the mix (loudnorm) and the film.
set -e
OUT="${1:-/tmp/dys}"; HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../../.."; mkdir -p "$OUT/audio" "$OUT/frames"
VOICE="$ROOT/skills/kit/video-kit/src/voice.py"; ARCH="$HERE/../aiwa-ui/aiwa-ui-1080p.mp4"
[ -f "$OUT/frames/00000.jpg" ] || node "$ROOT/skills/kit/video-kit/src/cli.js" render "$HERE/video.html" "$OUT/frames" --seconds=76.9 --width=1920 --height=1080 --fps=24
ffmpeg -y -loglevel error -framerate 24 -i "$OUT/frames/%05d.jpg" -c:v libx264 -crf 14 -pix_fmt yuv420p "$OUT/base.mp4"
cd "$OUT/audio"
python3 "$VOICE" "$HERE/cues-v1.json" v1.raw.wav 77 --lang=fr --engine=piper > v1.log
python3 "$VOICE" "$HERE/cues-v2.json" v2.raw.wav 77 --lang=fr --engine=piper > v2.log
python3 "$VOICE" "$HERE/cues-v3.json" v3.raw.wav 77 --lang=fr --engine=kokoro > v3.log
python3 "$VOICE" "$HERE/cues-v2-en.json" v2en.raw.wav 77 --lang=en > v2en.log
python3 "$HERE/bed.py" bed.wav
# the treatment of each voice (the pitch moves, the length does not): V1 deeper and closer, V2 higher, drier, V2's last line whispered, V3 as it is with a little room
ffmpeg -y -loglevel error -i v1.raw.wav -af "asetrate=44100*0.86,aresample=44100,atempo=1.1628,highpass=f=70,equalizer=f=190:t=q:w=1.2:g=3,lowpass=f=6200,acompressor=threshold=-22dB:ratio=3,aecho=0.7:0.5:70:0.10,volume=1.5" v1.wav
ffmpeg -y -loglevel error -i v2.raw.wav -af "asetrate=44100*1.06,aresample=44100,atempo=0.9434,highpass=f=190,lowpass=f=7500,aecho=0.6:0.4:35:0.08,volume=1.3" v2.wav
ffmpeg -y -loglevel error -i v2en.raw.wav -af "highpass=f=260,lowpass=f=7000,aecho=0.7:0.6:90:0.25,volume=0.85" v2en.wav
ffmpeg -y -loglevel error -i v3.raw.wav -af "highpass=f=90,aecho=0.6:0.4:50:0.07,volume=1.2" v3.wav
cd "$OUT"
# the archive: 14.7 s of the film aiwa-ui (source 23.8 → 38.5, no counter in it), laid at 0:44, found-footage look; its own sound stays
ffmpeg -y -loglevel error -i base.mp4 -ss 23.8 -t 14.7 -i "$ARCH" -ss 23.8 -t 14.7 -i "$ARCH" \
  -i audio/bed.wav -i audio/v1.wav -i audio/v2.wav -i audio/v2en.wav -i audio/v3.wav \
  -filter_complex "
  [1:v]fps=24,scale=1600:900,hue=s='min(1,t/4)',noise=alls=16:allf=t,drawbox=x=0:y=0:w=iw:h=ih:color=0xd9d6cf@0.4:t=3,drawtext=text='ARCHIVE · AIWA · %{pts\:hms\:23.8}':x=24:y=h-44:fontcolor=0xd9d6cf:fontsize=22,pad=1920:1080:160:90:black,setpts=PTS-STARTPTS+44/TB,fade=t=in:st=44:d=0.5,fade=t=out:st=58.2:d=0.7[arch];
  [0:v][arch]overlay=enable='between(t,44,58.9)':eof_action=pass[v];
  [2:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:st=0:d=0.5,afade=t=out:st=14.0:d=0.7,adelay=44000|44000,volume=0.9[ar];
  [3:a]volume=0.8[b];[4:a]aformat=channel_layouts=stereo[v1];[5:a]aformat=channel_layouts=stereo[v2];[6:a]aformat=channel_layouts=stereo[v2e];[7:a]aformat=channel_layouts=stereo[v3];
  [b][v1][v2][v2e][v3][ar]amix=inputs=6:normalize=0:duration=longest,loudnorm=I=-17:TP=-3:LRA=9,alimiter=limit=0.7:level=0[a]" \
  -map "[v]" -map "[a]" -t 76.9 -c:v libx264 -crf 22 -maxrate 14M -bufsize 28M -preset medium -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart "$OUT/le-recommencement.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/le-recommencement.mp4"

#!/usr/bin/env python3
"""Builds « Le recommencement » (version 2) from this folder.   python3 compose.py OUTDIR
Needs: node + playwright (the video-kit), ffmpeg, python3 + numpy, the voices of voice.py (Piper « siwis », Kokoro), and the last film (../aiwa-real/aiwa-real-1080p.mp4) with its footage.
1. base.mp4: the footage of the repository (graded cold) and the three inserts of the last film, untouched; 2. overlay frames (video.html: type, particles, clocks) on black; 3. the two put together
(« screen »); 4. the voices (the author's text, word for word), the bed (bed.py), the inserts' own sound; 5. the mix and the film."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/tmp/dys2"); os.makedirs(os.path.join(OUT, "seg"), exist_ok=True); os.makedirs(os.path.join(OUT, "audio"), exist_ok=True)
WITNESS = os.environ.get("AIWA_WITNESS", "siwis")      # « siwis » (deepened and slowed), or « tom » (a man's Piper voice, slowed without changing its pitch)
K = 0.92 if WITNESS == "tom" else 0.86                   # the speed at which the Witness is played
FPS = 24
VOICE = os.path.join(ROOT, "skills/kit/video-kit/src/voice.py")
def synth(cues_path, wav, total, lang, engine, env=None):
    subprocess.run(["python3", VOICE, cues_path, wav, str(total), f"--lang={lang}", f"--engine={engine}"], check=True, capture_output=True, text=True, env={**os.environ, **(env or {})})
    return None
# the lines are measured again with the voice that is used (a different voice has other durations), then the timeline is made again
if os.environ.get("AIWA_REMEASURE") or not os.path.exists(os.path.join(HERE, "measures.json")):
    sys.path.insert(0, HERE)
    lines = [l["text"] for l in json.load(open(os.path.join(HERE, "cues-v1.json")))]
    cm = [{"at": i * 8.0 + 0.3, "text": t} for i, t in enumerate(lines)]; json.dump(cm, open(os.path.join(OUT, "audio", "m1.json"), "w"), ensure_ascii=False)
    env = {"AIWA_FR_PIPER": "tom-medium"} if WITNESS == "tom" else {}
    r1 = subprocess.run(["python3", VOICE, os.path.join(OUT, "audio", "m1.json"), os.path.join(OUT, "audio", "m1.wav"), str(len(lines) * 8 + 4), "--lang=fr", "--engine=piper"], capture_output=True, text=True, env={**os.environ, **env}).stdout.strip().splitlines()[-1]
    json.dump([{"at": 0.3, "text": json.load(open(os.path.join(HERE, "cues-elle.json")))[0]["text"]}], open(os.path.join(OUT, "audio", "m3.json"), "w"), ensure_ascii=False)
    r3 = subprocess.run(["python3", VOICE, os.path.join(OUT, "audio", "m3.json"), os.path.join(OUT, "audio", "m3.wav"), "12", "--lang=fr", "--engine=kokoro"], capture_output=True, text=True).stdout.strip().splitlines()[-1]
    json.dump({"lines": [round(x["seconds"], 2) for x in json.loads(r1)["lines"]], "elle": round(json.loads(r3)["lines"][0]["seconds"], 2), "slow": round(1 / K, 4)}, open(os.path.join(HERE, "measures.json"), "w"))
    subprocess.run(["python3", os.path.join(HERE, "plan.py")], check=True)
TL = json.load(open(os.path.join(HERE, "timeline.json")))
REAL = os.path.join(HERE, "..", "aiwa-real", "aiwa-real-1080p.mp4"); FOOT = os.path.join(HERE, "..", "aiwa-real", "footage")
def run(*a, **k): subprocess.run(list(a), check=True, **k)
def ff(*a): run("ffmpeg", "-y", "-loglevel", "error", *a)
F = lambda t: int(round(t * FPS))
# the 1080p of the last film is not kept in the repository (it is a release file): the 720p that is kept is brought to 1920x1080 (no crop, same picture)
if not os.path.exists(REAL):
    small = os.path.join(HERE, "..", "aiwa-real", "aiwa-real-720p.mp4")
    REAL = os.path.join(__import__("tempfile").gettempdir(), "aiwa-real-1080p-from720.mp4")
    if not os.path.exists(REAL): ff("-i", small, "-vf", "scale=1920:1080:flags=lanczos,setsar=1", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", REAL)
COLD = "eq=saturation=0.22:contrast=1.12:brightness=-0.07,colorbalance=bs=0.2:bm=0.12:bh=0.06,noise=alls=11:allf=t,vignette=PI/4"
V = "-c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -r 24".split()
segs = []            # (name, start_s, end_s, kind, args)
S = TL["seqs"]; I = TL["inserts"]
s2stop = [l for l in TL["v1"] if l["seq"] == "S2"][2]["at"] - 0.25
plan = [("s1", S["S1"]["start"], S["S1"]["end"], "foot", ("chicago-night.webm", 0.0, 1.0, 0.10)),
        ("s2a", S["S2"]["start"], s2stop, "foot", ("iss-city-night.webm", 1.0, 4.0, 0.08)),
        ("s2b", s2stop, S["S5"]["start"], "black", None),
        ("s5a", S["S5"]["start"], I["S5"]["at"], "black", None),
        ("i5", I["S5"]["at"], S["S5"]["end"], "real", (I["S5"]["from"], I["S5"]["to"])),
        ("s6a", S["S6"]["start"], I["S6"]["at"], "foot", ("iss-city-night.webm", 6.0, 0.6, 0.10)),
        ("i6", I["S6"]["at"], S["S6"]["end"], "real", (I["S6"]["from"], I["S6"]["to"])),
        ("s7a", S["S7"]["start"], I["S7"]["at"], "foot", ("chicago-night.webm", 4.0, 0.5, 0.14)),
        ("i7", I["S7"]["at"], I["S7"]["at"] + I["S7"]["dur"], "real", (I["S7"]["from"], I["S7"]["to"])),
        ("tail", I["S7"]["at"] + I["S7"]["dur"], TL["total"], "black", None)]
S3D = os.path.join(OUT, "shots3d")
def make3d(n):
    mp4 = os.path.join(S3D, n + ".mp4"); frames = os.path.join(S3D, n, "%05d.png")
    if not os.path.exists(mp4) and os.path.exists(os.path.join(S3D, n, "00000.png")):
        ff("-framerate", "12", "-i", frames, "-vf", "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "14", mp4)
    return mp4 if os.path.exists(mp4) else None
ALT = {"s1": "city", "s2a": "city", "s6a": "tower", "s7a": "city"}
lst = []
for name, a, b, kind, args in plan:
    n = F(b) - F(a); d = n / FPS; path = os.path.join(OUT, "seg", name + ".mp4"); lst.append(path)
    if os.path.exists(path): continue
    if kind == "black": ff("-f", "lavfi", "-i", f"color=c=black:s=1920x1080:r=24:d={d}", *V, "-frames:v", str(n), path)
    elif kind == "real": ff("-ss", str(args[0]), "-i", REAL, "-an", "-vf", "fps=24,setsar=1", *V, "-frames:v", str(n), path)
    elif kind == "foot" and ALT.get(name) and make3d(ALT[name]):
        src, off, speed, zoom = args
        ff("-stream_loop", "-1", "-i", make3d(ALT[name]), "-an", "-vf", f"setpts=PTS/{speed},fps=24,scale=w='1920*(1+{zoom}*t/{max(d,1):.2f})':h=-2:eval=frame,crop=1920:1080,eq=saturation=0.7:contrast=1.08,noise=alls=7:allf=t,vignette=PI/4,setsar=1", *V, "-frames:v", str(n), path)
    else:
        src, off, speed, zoom = args
        ff("-stream_loop", "-1", "-ss", str(off), "-i", os.path.join(FOOT, src), "-an", "-vf",
           f"fps=24,setpts=PTS/{speed},fps=24,scale=w='1920*(1+{zoom}*t/{max(d,1):.2f})':h=-2:eval=frame,crop=1920:1080,{COLD},setsar=1", *V, "-frames:v", str(n), path)
open(os.path.join(OUT, "seg", "list.txt"), "w").write("".join(f"file '{p}'\n" for p in lst))
ff("-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "seg", "list.txt"), "-c", "copy", os.path.join(OUT, "base.mp4"))
# the overlay frames
if not os.path.exists(os.path.join(OUT, "frames", "00000.jpg")):
    run("node", os.path.join(ROOT, "skills/kit/video-kit/src/cli.js"), "render", os.path.join(HERE, "video.html"), os.path.join(OUT, "frames"), f"--seconds={TL['total']}", "--width=1920", "--height=1080", f"--fps={FPS}")
# voices: the Witness (the author's lines, deeper and slower: the track is made at 86 % of the positions then played at 86 % of the speed), « Elle » (natural), the inserts' own sound
A = os.path.join(OUT, "audio"); VOICE = os.path.join(ROOT, "skills/kit/video-kit/src/voice.py")
cues = [{"at": round(l["at"] * K, 3), "text": l["text"]} for l in TL["v1"]]; json.dump(cues, open(os.path.join(A, "cues-v1-scaled.json"), "w"), ensure_ascii=False)
synth(os.path.join(A, "cues-v1-scaled.json"), os.path.join(A, "v1.raw.wav"), round(TL["total"] * K + 2, 2), "fr", "piper", {"AIWA_FR_PIPER": "tom-medium"} if WITNESS == "tom" else {})
run("python3", VOICE, os.path.join(HERE, "cues-elle.json"), os.path.join(A, "elle.raw.wav"), str(TL["total"]), "--lang=fr", "--engine=kokoro", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
run("python3", os.path.join(HERE, "bed.py"), os.path.join(A, "bed.wav"))
W = ("atempo=0.92," if WITNESS == "tom" else "asetrate=44100*0.86,aresample=44100,") + "highpass=f=70,equalizer=f=190:t=q:w=1.2:g=3,lowpass=f=6200,acompressor=threshold=-22dB:ratio=3,aecho=0.7:0.5:70:0.10,volume=1.5"
ff("-i", os.path.join(A, "v1.raw.wav"), "-af", W, os.path.join(A, "v1.wav"))
ff("-i", os.path.join(A, "elle.raw.wav"), "-af", "highpass=f=120,aecho=0.7:0.6:80:0.18,volume=1.3", os.path.join(A, "elle.wav"))
# the mix: the bed and the voices, the inserts' sound (their own voice and music, untouched but for a 0.2 s fade)
fc = ["[0:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.85[b]", "[1:a]aformat=channel_layouts=stereo[v1]", "[2:a]aformat=channel_layouts=stereo[el]"]
ins = ["-i", os.path.join(A, "bed.wav"), "-i", os.path.join(A, "v1.wav"), "-i", os.path.join(A, "elle.wav")]; labels = ["[b]", "[v1]", "[el]"]
for k, key in enumerate(["S5", "S6", "S7"]):
    x = I[key]; ins += ["-ss", str(x["from"]), "-t", str(x["dur"]), "-i", REAL]; j = 3 + k; ms = int(round(x["at"] * 1000))
    fc.append(f"[{j}:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:st=0:d=0.2,afade=t=out:st={x['dur']-0.2:.2f}:d=0.2,adelay={ms}|{ms}[i{k}]"); labels.append(f"[i{k}]")
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,loudnorm=I=-17:TP=-3:LRA=11,alimiter=limit=0.7:level=0[a]")
ff(*ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-t", str(TL["total"]), "-c:a", "pcm_s16le", os.path.join(A, "mix.wav"))
# the picture: the base and the overlay, « screen »; the final film
ff("-i", os.path.join(OUT, "base.mp4"), "-framerate", str(FPS), "-i", os.path.join(OUT, "frames", "%05d.jpg"), "-i", os.path.join(A, "mix.wav"),
   "-filter_complex", "[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]blend=all_mode=screen:shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-t", str(TL["total"]),
   "-c:v", "libx264", "-crf", "20", "-maxrate", "14M", "-bufsize", "28M", "-preset", "medium", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", os.path.join(OUT, "le-recommencement.mp4"))
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(OUT, "le-recommencement.mp4")], capture_output=True, text=True).stdout.strip())

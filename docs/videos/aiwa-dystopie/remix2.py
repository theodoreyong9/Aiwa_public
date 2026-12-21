#!/usr/bin/env python3
"""« Le recommencement », version 3 : la voix est en anglais et c'est celle de plusieurs personnes (femmes et hommes, américains et britanniques, une voix radio, un robot, un souffle),
par bouts coupés dans le texte de l'auteur (traduit sans rien ajouter), mêlée à la vidéo de présentation d'Aiwa (aiwa-real) qui est là en entier, dans l'ordre, découpée en morceaux entre
lesquels le montage de photos passe, et sous lesquels des voix parlent. Des photos de bureaux et d'ordinateurs surgissent par-dessus. Les effets visuels et sonores sont de plusieurs sortes
et partent ensemble (mosaïque + modem, bande qui saute + bruit numérique, vague + balayage radio, arrêt de bande + image qui gèle…).
  python3 remix2.py OUT AIWA_REAL_FILM PICS_JSON    -> OUT/audio.wav, OUT/tl.json
PICS_JSON: { "role": ["file.jpg", …] }, les photos étant dans le dossier PICS de archive.py.
"""
import os, sys, json, subprocess, math, random
import numpy as np, soundfile as sf
from scipy import signal

OUT = os.path.abspath(sys.argv[1]); REAL = os.path.abspath(sys.argv[2]); PICS = json.load(open(sys.argv[3])); os.makedirs(OUT, exist_ok=True)
SR = 48000
rng = random.Random(23); nrng = np.random.default_rng(23)

# the voices: (speaker of Kokoro, speed, how it is treated). 3 = a warm woman who tells a story (the lead), the others are other people
VOICES = {
    "story": (3, 1.10, "warm"), "adam": (11, 1.05, "warm"), "emma": (21, 1.08, "warm"), "onyx": (17, 1.0, "deep"), "george": (26, 1.04, "warm"), "nova": (7, 1.1, "warm"),
    "puck": (18, 1.1, "warm"), "lewis": (27, 1.04, "radio"), "sky": (10, 1.1, "warm"), "echo": (12, 1.0, "robot"), "nicole": (6, 0.95, "whisper"),
}
# the pieces: (text — a cut of the author's lines, in English —, voice, photo roles, option)
def Pc(text, voice, roles, opt="", anim=None): return dict(text=text, voice=voice, roles=roles, opt=opt, anim=anim)

# the lines the author gave (his last list), in his order, in English
L1 = Pc("It began with an exchange interface.", "story", ["dev", "screen"], anim="interface")
L2 = Pc("Then that interface allowed direct exchange.", "adam", ["screen", "call"], anim="direct")
L3 = Pc("Then the interface disappeared.", "emma", ["screen", "office"], "slow", anim="vanish")
L4 = Pc("Then the exchange itself.", "george", ["home", "dev"], "slow", anim="itself")
L5a = Pc("What is on the server stays on the server.", "onyx", ["server", "dev"], anim="server")
L5b = Pc("What is with the user stays with the user.", "emma", ["home", "office", "team"], anim="server")
L6 = Pc("Only inference crosses.", "adam", ["server", "trade"], anim="inference")
L7 = Pc("Unpredictable.", "sky", ["trade", "crowd"], "echo", anim="unpredictable")
L8 = Pc("Science no longer concerned us.", "george", ["meeting", "server"], anim="science")
L9 = Pc("Only the economy mattered.", "onyx", ["trade", "meeting"], "echo", anim="economy")
L10 = Pc("To give, and to forgive.", "emma", ["team", "meeting"], anim="give")
L11 = Pc("Self-amplification.", "nova", ["screen", "trade", "server"], anim="amplify")
L12 = Pc("The new beginning.", "chorus", ["team", "dev"], "chorus", anim="begin")
L13 = Pc("For everyone.", "story", ["crowd"], "slow", anim="everyone")
def burst(roles, d): return dict(text=None, voice="story", roles=roles, opt="burst", dur=d)

# over the clip: (offset in the piece, piece)
# the presentation film, whole and in order. Its own sentences are never cut: the film plays them through (a few begin with a stutter: the first word, a burst of photographs, then the whole sentence again).
# Only its silences are cut into short pieces, between which photographs burst in; the lines of the author come at the silences, never over the voice of the film.
def speech_segments(path):
    """Where the voice of the presentation film speaks (measured on its voice track alone), sentence by sentence."""
    y, sr = sf.read(path); y = y if y.ndim == 1 else y.mean(1)
    fr = int(sr * 0.02); e = np.array([np.sqrt(np.mean(y[i:i + fr] ** 2)) for i in range(0, len(y) - fr, fr)]); v = e > max(e.max() * 0.04, 1e-4)
    segs = []; i = 0; n = len(v)
    while i < n:
        if v[i]:
            j = i
            while j < n and (v[j] or (j + 9 < n and v[j:j + 9].any())): j += 1
            segs.append((round(i * 0.02, 2), round(j * 0.02, 2))); i = j
        else: i += 1
    return segs
_VO = os.environ.get("AIWA_REAL_VO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "aiwa-real", "vo.wav")
SENT = speech_segments(_VO)
_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", REAL], capture_output=True, text=True).stdout.strip())
END = round(_dur - 0.05, 2)
# the film in two parts: first everything that is not the presentation film (the voices and their animations, nothing else), then the presentation film of Aiwa, whole, clean, to its end
LINES = [L1, L2, L3, L4, L5a, L5b, L6, L7, L8, L9, L10, L11, L12, L13]
# the film in four blocks: the opening lines (their animations), the presentation film up to « Forget mails… », three lines (the old world, and what is given), the presentation film up to « Just grow with her. »,
# three lines (the amplification, the new beginning, for everyone), the end of the presentation film. All in the style of the presentation film.
# the film: the opening lines with their scenes, then the presentation film, whole (what lay between « Forget mails… » and « Discover a social and economic operating system » is gone)
# the opening lines, the presentation film whole, then the passage that was left out (science, the economy, to give and to forgive, self-amplification, the new beginning, for everyone), in the same disorder
PLAN = [("V", LINES[:8]), ("C", 0.0, END, [], True, True), ("V", LINES[8:])]
GLITCH = {"V": 0.55, "C": 0.45}
_used = {}

def photo(role):
    L = PICS.get(role) or PICS.get("office") or []
    k = _used.get(role, 0); _used[role] = k + 1
    return "f:" + L[k % len(L)] if L else None


# --------------------------------------------------------------------------- the voices
def load_tts():
    import sherpa_onnx as so
    d = os.path.join(os.path.expanduser("~"), ".cache", "aiwa-video", "kokoro-multi-lang-v1_0")
    k = so.OfflineTtsKokoroModelConfig(model=os.path.join(d, "model.onnx"), voices=os.path.join(d, "voices.bin"), tokens=os.path.join(d, "tokens.txt"), data_dir=os.path.join(d, "espeak-ng-data"),
                                       dict_dir=os.path.join(d, "dict"), lexicon=os.path.join(d, "lexicon-us-en.txt") + "," + os.path.join(d, "lexicon-zh.txt"), lang="en-us")
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=k, num_threads=4), max_num_sentences=1))
TTS = load_tts()

def raw(text, sid, speed):
    a = TTS.generate(text, sid=sid, speed=speed); x = np.array(a.samples, np.float32)
    return signal.resample_poly(x, SR, a.sample_rate).astype(np.float32) if a.sample_rate != SR else x

def trim(x, thr=0.012):
    i = np.where(np.abs(x) > thr)[0]
    return x[max(0, i[0] - 120): i[-1] + 480] if len(i) else x

def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "lp", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "hp", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], "bp", fs=SR, output="sos"), x)

def treat(x, how):
    """What makes a voice another person: a warm one, a deep one, a voice on the radio, a machine, a breath."""
    x = hp(x, 75)
    if how == "warm": x = x + 0.35 * lp(x, 260); x = lp(x, 7600)
    elif how == "deep": x = x + 0.6 * lp(x, 200); x = lp(x, 5200)
    elif how == "radio": x = np.tanh(bp(x, 380, 3300) * 4.0) * 0.5 + nrng.normal(0, 0.01, len(x))
    elif how == "robot":
        t = np.arange(len(x)) / SR; x = x * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 70 * t))); x = np.round(x * 12) / 12; x = bp(x, 200, 5000)
    elif how == "whisper": x = hp(x, 400) * 1.4 + hp(nrng.normal(0, 0.012, len(x)), 3000) * np.abs(x) * 7
    env = np.maximum(np.abs(x), 1e-4); g = np.minimum(1.0, 0.25 / (lp(env, 12, 1) + 1e-3)) ** 0.6
    return (np.tanh(x * g * 1.8) * 0.6).astype(np.float32)

def fade(x, a=64, b=96):
    x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x

def echo(x, d=0.19, g=0.34, k=3):
    y = np.concatenate([x, np.zeros(int(SR * d * k), np.float32)])
    for i in range(1, k + 1): o = int(SR * d * i); y[o:o + len(x)] += x * (g ** i)
    return y

def match(x, whisper=False):
    """The same loudness for every line (a line spoken softly was not heard): the level of the voice itself, not of the silences."""
    v = x[np.abs(x) > 0.02]
    if len(v) < 100: return x
    r = float(np.sqrt(np.mean(v ** 2))); g = (0.105 if whisper else 0.17) / max(r, 1e-4)
    return (np.tanh(x * g * 1.4) / 1.4 * 1.15).astype(np.float32)

def voice_line(p):
    v = p["voice"]
    if v == "chorus":      # several people at once, a little apart
        parts = []
        for j, name in enumerate(["story", "adam", "emma", "onyx"]):
            sid, sp, how = VOICES[name]; x = fade(treat(trim(raw(p["text"], sid, sp)), how)); parts.append((j * 0.045, x * (0.9 - 0.08 * j)))
        n = max(int(o * SR) + len(x) for o, x in parts); y = np.zeros(n, np.float32)
        for o, x in parts: y[int(o * SR):int(o * SR) + len(x)] += x
        return echo(y, 0.23, 0.4, 3)
    sid, sp, how = VOICES[v]
    x = match(fade(treat(trim(raw(p["text"], sid, sp * (0.93 if p["opt"] == "slow" else 1.0))), how)), p["opt"] == "whisper")
    if p["opt"] == "x": x = np.concatenate([x, np.zeros(int(SR * 0.08), np.float32), x * 0.85])
    if p["opt"] in ("echo", "whisper"): x = echo(x, 0.19 if p["opt"] == "echo" else 0.3, 0.34, 3)
    return x


# --------------------------------------------------------------------------- the sounds of a set that breaks, and the picture that goes with each
def fx_dialup(d=0.45):
    n = int(SR * d); t = np.arange(n) / SR; step = (t // 0.035).astype(int); f = np.where(step % 2 == 0, 1200, 2200) + 400 * (step % 3)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * np.hanning(n)).astype(np.float32)
def fx_sweep(d=0.4):
    n = int(SR * d); t = np.arange(n) / SR; f = 300 * (10 ** (t / d)); return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.2 + nrng.normal(0, 0.05, n)) * np.hanning(n)).astype(np.float32)
def fx_digital(d=0.18):
    n = int(SR * d); x = np.sign(nrng.normal(0, 1, n // 40 + 1)).repeat(40)[:n] * 0.25; return (np.round(x * 4) / 4 * np.hanning(n)).astype(np.float32)
def fx_drop(d=1.3):
    n = int(SR * d); t = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 2.2) + 28) / SR) * np.exp(-t * 2.4) * 0.8).astype(np.float32)
def fx_static(d=0.3):
    n = int(SR * d); x = np.zeros(n, np.float32); idx = nrng.integers(0, n, n // 60); x[idx] = nrng.normal(0, 0.6, len(idx)); return (hp(x, 800) * 1.5 + nrng.normal(0, 0.04, n) * np.hanning(n)).astype(np.float32)
def fx_ping(f=1500, d=0.9):
    n = int(SR * d); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.minimum(1, tt / 0.004) * np.exp(-tt / 0.3) * 0.22).astype(np.float32)
def fx_swell(x, d=0.9):
    tail = x[-int(SR * d):] if len(x) > SR * d else x; e = echo(tail, 0.12, 0.5, 4)[: int(SR * d * 1.4)]; return (e[::-1] * np.linspace(0, 1, len(e)) ** 1.5 * 0.7).astype(np.float32)
def tape_stop(x, d=0.4):
    n = int(SR * d); head, tail = x[:-n], x[-n:]
    if len(tail) < n: return x
    pos = np.cumsum(np.linspace(1.0, 0.25, n)); pos = pos[pos < len(tail) - 1]
    return np.concatenate([head, np.interp(pos, np.arange(len(tail)), tail).astype(np.float32) * np.linspace(1, 0.2, len(pos))])
FXS = [("mosaic", fx_dialup), ("blockshift", fx_digital), ("wave", None), ("rgbsplit", None), ("negative", fx_drop), ("posterize", None)]


def main():
    tl = {"segments": [], "shots": [], "flashes": [], "fx": [], "pieces": [], "anim": []}
    total_guess = 260; track = np.zeros((2, int(SR * total_guess)), np.float32); clipaud = np.zeros((2, int(SR * total_guess)), np.float32); duck = np.ones(int(SR * total_guess), np.float32)
    # the whole presentation film, its own sound
    tmp = os.path.join(OUT, "real.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", REAL, "-vn", "-ac", "2", "-ar", str(SR), tmp], check=True)
    real, _ = sf.read(tmp, dtype="float32")
    t = 0.5; k = 0; voices_at = []      # half a second of snow first
    def place(x, at, gain=1.0, pan=0.5):
        i0 = int(at * SR); track[0, i0:i0 + len(x)] += x * (1 - pan) * 2.4 * gain; track[1, i0:i0 + len(x)] += x * pan * 2.4 * gain
        voices_at.append((at, at + len(x) / SR))
    def sfx(kind_i, at):
        return
    def sfx_old(kind_i, at):
        name, f = FXS[kind_i % len(FXS)]; ev = {"t": round(at, 2), "kind": name, "dur": 0.25}
        if f is not None:
            y = f(); i0 = int(at * SR); track[0, i0:i0 + len(y)] += y * 0.5; track[1, i0:i0 + len(y)] += y * 0.5; ev["dur"] = round(min(0.5, len(y) / SR), 2)
        tl["fx"].append(ev)
    for b in PLAN:
        seq_name = b[0]
        if b[0] == "V":
            for p in b[1]:
                if p["text"] is None:
                    roles = p["roles"]; n = len(roles); d = p["dur"]
                    for i, r in enumerate(roles): tl["shots"].append({"t0": round(t + d * i / n, 2), "img": photo(r), "ghost": None, "k": k + i})
                    
                    if rng.random() < 0.2: sfx(rng.choice([0, 1, 5]), t + 0.05)
                    t += d; k += 1; continue
                x = voice_line(p); d = len(x) / SR; pan = 0.5 + 0.2 * math.sin(k * 1.9); dry = d - (0.19 * 3 if p["opt"] in ("echo", "whisper") else 0.0)
                if p["opt"] == "chorus" or p["text"] == "The new beginning.":
                    place(fx_drop(), t - 0.05, 0.9); sfx(4, t)
                    sw = fx_swell(x); place(sw, max(0.0, t - len(sw) / SR), 0.5)
                place(x, t, 1.0, pan)
                roles = p["roles"] or ["office"]; n = len(roles); span = max(0.45 * n, dry)
                for i, r in enumerate(roles):
                    tl["shots"].append({"t0": round(t + span * i / n, 2), "img": photo(r), "ghost": photo(roles[(i + 1) % n]) if n > 1 else None, "k": k + i})
                tl["pieces"].append({"at": round(t, 2), "dur": round(d, 2), "text": p["text"], "voice": p["voice"]})
                if p.get("anim"):
                    t1a = t + max(dry + 0.15, 1.2)
                    if tl["anim"] and tl["anim"][-1]["scene"] == p["anim"] and abs(tl["anim"][-1]["t1"] - t) < 0.5: tl["anim"][-1]["t1"] = round(t1a, 2)
                    else: tl["anim"].append({"t0": round(t, 2), "t1": round(t1a, 2), "scene": p["anim"]})
                if rng.random() < 0.25: sfx(rng.randint(0, 5), t + rng.uniform(0.2, max(0.3, dry - 0.2)))
                if rng.random() < 0.18: x2 = tape_stop(x); place(x2[len(x) - int(SR * 0.4):], t + (d - 0.4), 0.0)
                t += max(dry + rng.choice([0.08, 0.14, 0.2, 0.26]) + (0.3 if p["opt"] == "slow" else 0), 1.2 if p.get("anim") else 0); k += 1
            tl["segments"].append({"kind": "V", "t1": round(t, 2)})
        else:
            _, a, bb, overs = b[:4]; insent = len(b) > 4 and b[4]; clean = len(b) > 5 and b[5]; dur = bb - a; i0 = int(t * SR); y = real[int(a * SR):int(bb * SR)]
            clipaud[0, i0:i0 + len(y)] += y[:, 0]; clipaud[1, i0:i0 + len(y)] += y[:, 1]
            tl["segments"].append({"kind": "C", "t0": round(t, 2), "t1": round(t + dur, 2), "src": a, "clean": bool(clean)})
            for off, p in overs:
                x = voice_line(p); at = t + off; pan = 0.5 + 0.25 * math.sin(k * 2.3)
                place(x, at, 1.0, pan); tl["pieces"].append({"at": round(at, 2), "dur": round(len(x) / SR, 2), "text": p["text"], "voice": p["voice"]}); k += 1
                duck[int(max(0, at - 0.15) * SR):int((at + len(x) / SR + 0.2) * SR)] = 0.28
                tl["flashes"].append({"t0": round(at, 2), "t1": round(at + min(0.7, 0.3 + len(x) / SR * 0.3), 2), "img": photo(rng.choice(["office", "screen", "dev", "meeting", "server", "trade", "call"])), "k": k})
            q = t + rng.uniform(0.3, 0.6)
            if clean: q = t + dur + 1
            elif insent:
                if rng.random() < 0.7: sfx(rng.choice([3, 5]), t + dur * 0.5)      # a break of the picture only, no photograph over the words
                q = t + dur + 1
            while q < t + dur - 0.3:
                tl["flashes"].append({"t0": round(q, 2), "t1": round(q + rng.uniform(0.18, 0.4), 2), "img": photo(rng.choice(["office", "screen", "dev", "meeting", "server", "trade", "call", "home"])), "k": k + int(q * 10)})
                if rng.random() < 0.25: sfx(rng.randint(0, 5), q)
                q += rng.uniform(0.9, 1.8)
            t += dur
    vs = []; cur = 0.5
    for sg in tl["segments"]:
        if sg["kind"] == "V": vs.append((cur, sg["t1"]))
        cur = sg["t1"]
    for i_ in range(len(tl["anim"]) - 1):
        if 0 < tl["anim"][i_ + 1]["t0"] - tl["anim"][i_]["t1"] < 1.0: tl["anim"][i_]["t1"] = tl["anim"][i_ + 1]["t0"]
    for (va, vb) in vs:
        w_ = [x for x in tl["anim"] if va <= x["t0"] < vb]
        if w_: w_[-1]["t1"] = round(vb, 2)
    end_at = t; total = end_at + 3.0
    # the bed: a drone that rises and falls with the disorder, nothing under the clip but its own music, a heart that accelerates in the second part
    n = int(total * SR); tt = np.arange(n) / SR; bed = np.zeros(n, np.float32)
    vsegs = [s for s in tl["segments"] if s["kind"] == "V"]
    bed += (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt + 1.3)) * 0.045 * (0.8 + 0.2 * np.sin(tt * 0.31))
    cl = np.zeros(n, np.float32)
    for s in tl["segments"]:
        if s["kind"] == "C": cl[int(s["t0"] * SR):int(s["t1"] * SR)] = 1.0
    bed *= (1 - 0.8 * lp(cl, 4, 2).clip(0, 1))
    track = track[:, :n] + clipaud[:, :n] * duck[:n] * 1.0 + bed
    peak = np.abs(track).max(); track = track / max(peak, 1e-6) * 0.89
    sf.write(os.path.join(OUT, "audio.wav"), track.T, SR)
    tl["total"] = round(total, 2); tl["end_at"] = round(end_at, 2); tl["dynamic"] = True; tl["uniform"] = True
    json.dump(tl, open(os.path.join(OUT, "tl.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(OUT, "anim-plan.js"), "w").write("window.APLAN = " + json.dumps({"total": tl["total"], "windows": tl["anim"]}) + ";\n")
    print("total", tl["total"], "pieces", len(tl["pieces"]), "shots", len(tl["shots"]), "flashes", len(tl["flashes"]), "fx", len(tl["fx"]))


if __name__ == "__main__":
    main()

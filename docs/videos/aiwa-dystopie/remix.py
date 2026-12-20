#!/usr/bin/env python3
"""« Le recommencement », montage en morceaux : la voix d'une femme qui raconte, vite, chaleureuse, par bouts de phrases coupés dans le texte de l'auteur (rien n'est réécrit : chaque
morceau est une coupe de ses phrases), serrés les uns contre les autres, saccadés comme l'image d'un téléviseur (répétitions, trous, écrasements, tremblement de bande). Chaque morceau
change d'image, et plusieurs images se succèdent sous un même morceau.
  python3 remix.py OUT AIWA_REAL_FILM        -> OUT/audio.wav (la voix, la musique, les extraits d'aiwa-real) et OUT/tl.json (la minute : séquences, images, changements de chaîne, saccades)
Puis : AIWA_TL=OUT/tl.json python3 archive.py SRC OUT/audio.wav OUT/film
"""
import os, sys, json, subprocess, math, random
import numpy as np, soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skills", "kit", "video-kit", "src"))
OUT = os.path.abspath(sys.argv[1]); REAL = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
SR = 48000
rng = random.Random(11); nrng = np.random.default_rng(11)

# --------------------------------------------------------------------------- the pieces: (sequence, text cut from the author's lines, [photos], how it is said)
# photos: numbers of people/index.json (the line of the picture); « x » = said twice, « echo » = with a tail, « slow » = slower, « whisper » = near and soft (the Elle line)
P = [
 ("S1", "C'était devant nos yeux.", [3, 9], ""), ("S1", "Mais on n'était pas prêts.", [4], ""), ("S1", "Transformer une question en une réponse.", [51, 60], ""),
 ("S1", "Rien à voir avec de l'automatisation.", [19, 1], ""), ("S1", "Personne ne connaît le résultat d'avance.", [6, 12], "echo"),
 ("S2", "Compresser le temps entre une idée et une création.", [26, 55, 28], ""), ("S2", "Avec un ratio illimité.", [66, 62], ""), ("S2", "L'auto-amplification.", [19, 14, 17], "x"),
 ("S2", "Et on regardait ailleurs.", [6], ""), ("S2", "Mais comment éviter ça ?", [5], "echo"),
 ("S3", "Elle était là.", [9], "slow"), ("S3", "Pour tout le monde.", [69, 7, 8], ""), ("S3", "On parlait avec elle.", [51, 40], ""), ("S3", "De plus en plus vite.", [69, 67], ""),
 ("S3", "Même avant de parler. Même après. Même sans.", [3, 47, 9], "echo"),
 ("S4", "Dis-moi qui tu veux être. Et je te dirai où tu vas renaître.", [47, 53], "whisper"), ("S4", "Renaître.", [47], "x"), ("S4", "Le recommencement.", [62, 26], ""), ("S4", "À coût zéro.", [68], ""),
 ("S4", "L'anéantissement total de la peur du recommencement.", [9, 53, 3], "echo"),
 ("S5", "C'est comme ça qu'elle est née.", [51], ""), ("S5", "Nous avons commencé à parler l'humanité elle-même.", [54, 40, 69], ""), ("S5", "À la vitesse de la pensée.", [69, 6], ""),
 ("S5", "Donner et pardonner.", [53], ""), ("S5", "On avait enfin compris.", [60, 3], "slow"),
 ("S6", "Toutes les prophéties annonçaient la même chose.", [57], ""), ("S6", "Un recrutement.", [60, 57], ""), ("S6", "Et puis une vente.", [7, 8, 68], ""), ("S6", "Tout était devenu logique.", [19], ""),
 ("S6", "L'économie était redevenue ce qu'elle avait toujours été.", [35, 14, 17], ""), ("S6", "Notre religion.", [9], "slow"), ("S6", "Notre protocole de création de valeur.", [57, 1], ""), ("S6", "Notre raison d'exister.", [3, 47], "echo"),
 ("S7", "Un système qui compose avec de multiples réalités temporelles.", [1, 6, 62], ""), ("S7", "Interplanétaire.", [24], "echo"), ("S7", "Universel.", [66, 24], "slow"),
]
# an insert (the last film of Aiwa, with its own sound) after these sequences: (from, duration) in its own seconds
INSERTS = {"S5": (20.0, 13.0), "S6": (3.0, 15.0), "S7": (33.0, 19.0)}
GLITCH = {"S1": 0.25, "S2": 0.7, "S3": 0.18, "S4": 0.55, "S5": 0.3, "S6": 0.5, "S7": 0.3}   # how likely a piece is broken, by sequence


# --------------------------------------------------------------------------- the voice
def voice():
    import sherpa_onnx as so
    d = os.path.join(os.path.expanduser("~"), ".cache", "aiwa-video", "kokoro-multi-lang-v1_0")
    if not os.path.exists(os.path.join(d, "model.onnx")): raise SystemExit("the Kokoro voice is not installed (video-kit/src/voice-setup.sh --with-kokoro)")
    k = so.OfflineTtsKokoroModelConfig(model=os.path.join(d, "model.onnx"), voices=os.path.join(d, "voices.bin"), tokens=os.path.join(d, "tokens.txt"), data_dir=os.path.join(d, "espeak-ng-data"),
                                       dict_dir=os.path.join(d, "dict"), lexicon=os.path.join(d, "lexicon-us-en.txt") + "," + os.path.join(d, "lexicon-zh.txt"), lang="fr")
    tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=k, num_threads=4), max_num_sentences=1))
    def say(text, speed):
        a = tts.generate(text, sid=30, speed=speed)       # ff_siwis: a French woman
        x = np.array(a.samples, np.float32)
        return signal.resample_poly(x, SR, a.sample_rate).astype(np.float32) if a.sample_rate != SR else x
    return say

def trim(x, thr=0.012):
    i = np.where(np.abs(x) > thr)[0]
    return x[max(0, i[0] - 120): i[-1] + 480] if len(i) else x

def warm(x, whisper=False):
    """A warm, close voice: the low of the chest a little up, the harshness down, a touch of air; compressed so that it stays in front."""
    sos = signal.butter(2, 75, "hp", fs=SR, output="sos"); x = signal.sosfilt(sos, x)
    lo = signal.sosfilt(signal.butter(2, 260, "lp", fs=SR, output="sos"), x); x = x + 0.35 * lo
    x = signal.sosfilt(signal.butter(2, 7600, "lp", fs=SR, output="sos"), x)
    env = np.maximum(np.abs(x), 1e-4); g = np.minimum(1.0, 0.25 / (signal.sosfilt(signal.butter(1, 12, "lp", fs=SR, output="sos"), env) + 1e-3)) ** 0.6
    x = np.tanh(x * g * 1.8) * 0.6
    if whisper: x = x * 0.8 + signal.sosfilt(signal.butter(2, 3500, "hp", fs=SR, output="sos"), nrng.normal(0, 0.012, len(x))) * np.abs(x) * 6
    return x.astype(np.float32)

def fade(x, a=64, b=96):
    x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x

def glitch(x, p, events, at):
    """The break of a set that loses its hold: a syllable that repeats, a hole, a crushed passage, a tape that wobbles."""
    x = x.copy(); n = len(x)
    if rng.random() > p or n < SR * 0.5: return x
    for _ in range(1 + (rng.random() < p * 0.8)):
        kind = rng.choice(["stutter", "hole", "crush", "wobble", "stutter"]); s = rng.randint(int(n * 0.08), int(n * 0.7)); ev = at + s / SR
        if kind == "stutter":
            L = rng.randint(int(SR * 0.05), int(SR * 0.12)); sl = x[s:s + L].copy(); k = rng.randint(2, 4)
            rep = np.concatenate([sl * np.hanning(len(sl)) ** 0.3] * k) if len(sl) else sl
            x = np.concatenate([x[:s], rep, x[s + L:]]); events.append(ev)
        elif kind == "hole":
            L = rng.randint(int(SR * 0.03), int(SR * 0.08)); x[s:s + L] *= 0.0
            x[s:s + L] += nrng.normal(0, 0.05, len(x[s:s + L])).astype(np.float32); events.append(ev)
        elif kind == "crush":
            L = rng.randint(int(SR * 0.10), int(SR * 0.25)); seg = x[s:s + L]
            seg = np.round(seg * 6) / 6; seg = np.repeat(seg[::6], 6)[:len(seg)]; x[s:s + len(seg)] = seg; events.append(ev)
        else:
            L = rng.randint(int(SR * 0.15), int(SR * 0.3)); seg = x[s:s + L]
            w = signal.resample(seg, int(len(seg) / 0.82)); x = np.concatenate([x[:s], w, x[s + L:]]); events.append(ev)
    return x

def echo(x, d=0.17, g=0.38, k=3):
    y = np.concatenate([x, np.zeros(int(SR * d * k), np.float32)])
    for i in range(1, k + 1):
        o = int(SR * d * i); y[o:o + len(x)] += x * (g ** i)
    return y


def main():
    say = voice(); tl = {"seqs": {}, "shots": [], "inserts": [], "glitches": [], "pieces": []}
    total_guess = 260; track = np.zeros((2, int(SR * total_guess)), np.float32); t = 0.5     # half a second of snow before the first word
    insert_audio = []
    events = tl["glitches"]; seq_start = {}; seq_end = {}; cur = None
    for k, (sq, text, photos, how) in enumerate(P):
        if sq != cur:
            if cur in INSERTS:      # the insert of the sequence that ends
                a, d = INSERTS[cur]; tl["inserts"].append([round(t, 2), a, d]); insert_audio.append((t, a, d)); t += d
            if cur: seq_end[cur] = t
            cur = sq; seq_start[sq] = t
        speed = 1.0 if how == "whisper" else (0.98 if how == "slow" else 1.10)
        x = trim(say(text, speed)); x = warm(x, how == "whisper"); x = fade(x)
        if how == "x": x = np.concatenate([x, np.zeros(int(SR * 0.08), np.float32), x * 0.85])
        x = glitch(x, GLITCH[sq], events, t)
        if how in ("echo", "whisper"): x = echo(x, 0.19 if how == "echo" else 0.3, 0.34 if how == "echo" else 0.42, 3)
        d = len(x) / SR; pan = 0.5 + 0.18 * math.sin(k * 1.7)
        i0 = int(t * SR); track[0, i0:i0 + len(x)] += x * (1 - pan) * 1.25; track[1, i0:i0 + len(x)] += x * pan * 1.25
        dry = len(trim(x)) / SR if how not in ("echo", "whisper") else d - 0.19 * 3
        # the cuts of the picture: the pictures of the piece, one after the other, each one 0.5 s at the least
        n = len(photos); span = max(0.5 * n, dry); starts = [t + span * i / n for i in range(n)]
        for i, (ph, st) in enumerate(zip(photos, starts)): tl["shots"].append({"t0": round(st, 2), "n": ph, "ghost": photos[(i + 1) % n] if n > 1 else None, "seq": sq, "k": k + i})
        tl["pieces"].append({"seq": sq, "at": round(t, 2), "dur": round(d, 2), "text": text})
        # the next piece comes at once: a very short breath, and sometimes it starts before the end of the echo
        gap = rng.choice([0.10, 0.16, 0.22, 0.30]) if how != "slow" else 0.4
        t += dry + gap - (0.0 if how not in ("echo", "whisper") else 0.0)
    if cur in INSERTS:
        a, d = INSERTS[cur]; tl["inserts"].append([round(t, 2), a, d]); insert_audio.append((t, a, d)); t += d
    seq_end[cur] = t
    end_at = t; total = end_at + 3.0
    # the sound of the inserts: their own voice and music, untouched but for a short fade
    for at, a, d in insert_audio:
        tmp = os.path.join(OUT, "ins.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(d), "-i", REAL, "-vn", "-ac", "2", "-ar", str(SR), "-af", "afade=t=in:st=0:d=0.15,afade=t=out:st=%.2f:d=0.25" % (d - 0.25), tmp], check=True)
        y, _ = sf.read(tmp, dtype="float32"); i0 = int(at * SR)
        track[0, i0:i0 + len(y)] += y[:, 0] * 0.9; track[1, i0:i0 + len(y)] += y[:, 1] * 0.9
    # the bed: a low drone that rises with the disorder, the heart that accelerates in the second sequence (and stops dead), the impact on « Renaître » — and nothing under the inserts
    n = int(total * SR); tt = np.arange(n) / SR; bed = np.zeros(n, np.float32)
    inserts = [(a, a + d) for a, _, d in insert_audio]
    duck = np.ones(n, np.float32)
    for a, b in inserts: duck[int(a * SR):int(b * SR)] = 0.0
    duck = signal.sosfiltfilt(signal.butter(2, 4, "lp", fs=SR, output="sos"), duck).clip(0, 1)
    lvl = np.interp(tt, [0, seq_start["S2"], seq_end["S2"], seq_end["S3"], seq_end["S4"], end_at], [0.3, 0.4, 0.9, 0.25, 0.8, 0.3])
    bed += (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt + 1.3) + 0.35 * np.sin(2 * np.pi * 110.5 * tt)) * (0.05 + 0.05 * lvl) * (0.8 + 0.2 * np.sin(tt * 0.31))
    a, b = seq_start["S2"], seq_end["S2"]; p = a
    while p < b - 0.4:
        i0 = int(p * SR); L = int(0.22 * SR); k = np.exp(-np.arange(L) / (SR * 0.05)); bed[i0:i0 + L] += np.sin(2 * np.pi * (48 + 40 * k) * np.arange(L) / SR) * k * 0.5
        p += max(0.18, 1.0 - 0.8 * ((p - a) / (b - a)) ** 1.2)
    ren = [q for q in tl["pieces"] if q["text"] == "Renaître."][0]["at"]
    L = int(2.2 * SR); r = np.arange(L) / SR; bed[int((ren - 1.6) * SR):int((ren - 1.6) * SR) + L] += (nrng.normal(0, 1, L) * np.hanning(L) ** 2 * 0.04 * np.linspace(0.2, 1, L)).astype(np.float32)
    L = int(1.4 * SR); k = np.exp(-np.arange(L) / (SR * 0.35)); i0 = int(ren * SR); bed[i0:i0 + L] += np.sin(2 * np.pi * 41 * np.arange(L) / SR) * k * 0.7
    bed *= duck
    track = track[:, :n]; track[0] += bed; track[1] += bed
    peak = np.abs(track).max(); track = track / max(peak, 1e-6) * 0.89
    sf.write(os.path.join(OUT, "audio.wav"), track.T, SR)
    tl["seqs"] = {s: [round(seq_start[s], 2), round(seq_end[s], 2)] for s in seq_start}; tl["total"] = round(total, 2); tl["end_at"] = round(end_at, 2)
    json.dump(tl, open(os.path.join(OUT, "tl.json"), "w"), indent=1, ensure_ascii=False)
    print("total", tl["total"], tl["seqs"], "pieces", len(tl["pieces"]), "shots", len(tl["shots"]), "glitches", len(events))



if __name__ == "__main__":
    main()

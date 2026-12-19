#!/usr/bin/env python3
"""The bed and the effects of « Le recommencement » (version 2), all synthesised here (numpy), laid on the timeline of timeline.json. The inserts have their own sound and get none of this.
   python3 bed.py bed.wav"""
import json, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(HERE, "timeline.json")))
SR = 44100; TOTAL = TL["total"]; S = TL["seqs"]; INS = TL["inserts"]
out = np.zeros((int(TOTAL * SR) + SR, 2)); rng = np.random.default_rng(23); T = np.arange(len(out)) / SR

def put(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(out): return
    n = min(len(sig), len(out) - i)
    out[i:i + n, 0] += sig[:n] * gain * (1 - max(0, pan)); out[i:i + n, 1] += sig[:n] * gain * (1 + min(0, pan))
def lp(x, k): c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k; return np.concatenate([np.full(k - 1, y[0]), y])
def hp(x, k): return x - lp(x, k)
def env(a, b, atk=0.0, rel=0.0):
    e = ((T >= a) & (T < b)).astype(float)
    if atk > 0: e *= np.clip((T - a) / atk, 0, 1)
    if rel > 0: e *= np.clip((b - T) / rel, 0, 1)
    return e
def note(f, t0, dur, g, a=0.8, r=1.5, pan=0.0):
    x = np.arange(int(dur * SR)) / SR; e = np.clip(x / a, 0, 1) * np.clip((dur - x) / r, 0, 1)
    put((np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2 * x + 1) + 0.2 * np.sin(2 * np.pi * f * 3 * x)) * e * g, t0, pan, 1)
def key(t, g=1.0):
    n = int(0.05 * SR); x = np.arange(n) / SR
    put(np.exp(-x / 0.007) * (hp(rng.standard_normal(n), 5) * 0.8 + np.sin(2 * np.pi * (110 + rng.random() * 40) * x) * 0.5), t, rng.uniform(-0.3, 0.3), 0.30 * g)

pre = [(S["S1"]["start"], S["S5"]["voEnd"] + 0.3), (S["S6"]["start"], S["S6"]["voEnd"] + 0.3), (S["S7"]["start"], S["S7"]["voEnd"] + 0.3)]
brown = lp(rng.standard_normal(len(T)), 220) * 7
room = brown * 0.020 + np.sin(2 * np.pi * 50 * T) * 0.004
mask = sum(env(a, b, 1.2, 0.6) for a, b in pre)
out += (room * mask)[:, None]
# the voices around (no word is intelligible: nothing is invented): several murmurs shaped like speech, a few at a time, near and far
def voices(a, b, level, count, rise=0.0, pan_spread=0.8):
    for k in range(count):
        n = rng.standard_normal(len(T)); band = lp(n, 10) - lp(n, 48)                      # a vowel-like band
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * (2.6 + 0.9 * k) * T + k * 1.7) * np.sin(2 * np.pi * (0.4 + 0.13 * k) * T + k)
        g = level * (1 + rise * np.clip((T - a) / max(0.1, b - a), 0, 1))
        pan = (k / max(1, count - 1) - 0.5) * 2 * pan_spread
        out[:, 0] += band * syl * env(a, b, 1.5, 1.5) * g * (1 - max(0, pan)); out[:, 1] += band * syl * env(a, b, 1.5, 1.5) * g * (1 + min(0, pan))
voices(S["S1"]["start"] + 2.0, S["S1"]["end"], 0.022, 4)                     # a quiet crowd, far
voices(S["S2"]["start"], [l for l in TL["v1"] if l["seq"] == "S2"][2]["at"] - 0.25, 0.020, 7, rise=3.0)   # more and more voices, until it all stops
voices(S["S3"]["start"], S["S3"]["end"] - 3.0, 0.03, 2, rise=-0.8)           # « on parlait avec elle »: two voices, then breath
voices(S["S6"]["start"], S["S6"]["voEnd"], 0.014, 3)
voices(S["S7"]["start"], S["S7"]["voEnd"], 0.018, 6, pan_spread=1.0)         # many languages at once
# 1 · the finding: the keys of the typed lines
s1 = S["S1"]["start"]
for it in TL["typed"]:
    for i in range(len(it["q"])): key(s1 + it["at"] + 0.07 * i + rng.random() * 0.02)
    for i in range(len(it["a"])): key(s1 + it["at"] + len(it["q"]) * 0.07 + 0.4 + 0.9 * i / len(it["a"]), 0.55)
# 2 · the acceleration: a thump on each change, a rising drone, then it STOPS
s2 = S["S2"]["start"]; stop = [l for l in TL["v1"] if l["seq"] == "S2"][2]["at"] - 0.25
for h in TL["cuts"]:
    t0 = s2 + h
    if t0 > stop: break
    x = np.arange(int(0.5 * SR)) / SR; f = 62 + 40 * np.exp(-x * 14)
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7) * 0.9, t0, 0, 0.75)
out += (np.sin(2 * np.pi * np.cumsum(70 + 170 * np.clip((T - s2) / (stop - s2), 0, 1) ** 2) / SR) * env(s2, stop, 3.0, 0.02) * 0.05)[:, None]
# 3 · she was there: a very quiet pad and a few high, glassy notes
s3 = S["S3"]["start"]
for f, g in [(98, 0.05), (147, 0.035), (196, 0.03)]: note(f, s3, S["S3"]["end"] - s3, g, 5.0, 3.0)
for i, f in enumerate([1318, 1568, 1976, 1760, 2093]): x = np.arange(int(2.2 * SR)) / SR; put(np.sin(2 * np.pi * f * x) * np.exp(-x * 2.2) * 0.05, s3 + 1.5 + 2.6 * i, rng.uniform(-0.5, 0.5), 1)
# 4 · the new start: a hush, a deep boom on « Renaître », a bloom, then a rebuilt pad each time
s4 = S["S4"]["start"]; ren = [l for l in TL["v1"] if l["seq"] == "S4"][0]["at"]
x = np.arange(int(3.4 * SR)) / SR; put(np.sin(2 * np.pi * np.cumsum(46 + 34 * np.exp(-x * 3)) / SR) * np.exp(-x * 1.5) * 0.9, ren, 0, 0.9)
put(hp(rng.standard_normal(int(1.6 * SR)), 6) * np.exp(-np.arange(int(1.6 * SR)) / (0.5 * SR)) * 0.25, ren, 0, 0.5)
for f, g in [(110, 0.05), (165, 0.04), (220, 0.035), (330, 0.02)]: note(f, ren + 0.3, S["S4"]["end"] - ren, g, 1.0, 2.5)
for lt in [l["at"] for l in TL["v1"] if l["seq"] == "S4"][1:]:
    x = np.arange(int(1.2 * SR)) / SR; put(np.sin(2 * np.pi * np.cumsum(300 + 900 * (x / 1.2) ** 2) / SR) * np.exp(-((x - 0.9) ** 2) * 18) * 0.08, lt + 0.4, 0, 1)
# 5 · how she was born: a pad that rises, cut short before the film
s5 = S["S5"]["start"]; e5 = S["S5"]["voEnd"] + 0.3
for f, g in [(82, 0.06), (123, 0.04), (164, 0.035), (246, 0.02)]: note(f, s5, e5 - s5, g, 6.0, 0.3)
# 6 · the prophecies: a cold drone and a soft key for each word typed
s6 = S["S6"]["start"]; e6 = S["S6"]["voEnd"] + 0.3
for f, g in [(73, 0.05), (110, 0.03)]: note(f, s6, e6 - s6, g, 3.0, 0.3)
for l in [l for l in TL["v1"] if l["seq"] == "S6"]:
    for i in range(10): key(l["at"] + 0.05 * i, 0.7)
# 7 · several times: clocks that tick at different rates, then they stop
s7 = S["S7"]["start"]; e7 = S["S7"]["voEnd"] + 0.3
for rate, pan in [(1.0, -0.6), (3.0, -0.2), (0.4, 0.2), (7.0, 0.6)]:
    k = 0.0
    while s7 + 0.4 + k < e7:
        n = int(0.02 * SR); put(np.exp(-np.arange(n) / (0.004 * SR)) * hp(rng.standard_normal(n), 6) * 0.5, s7 + 0.4 + k, pan, 0.22); k += 1.0 / rate
for f, g in [(87, 0.05), (131, 0.03)]: note(f, s7, e7 - s7, g, 2.0, 0.3)
# the end: nothing. (a short silence follows the film's own last words)
out *= 0.9; peak = np.max(np.abs(out)); out = out / max(1.0, peak / 0.9)
pcm = (np.clip(out, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('bed written', sys.argv[1], round(len(out) / SR, 1), 's')

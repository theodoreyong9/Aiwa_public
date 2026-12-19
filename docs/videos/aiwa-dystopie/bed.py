#!/usr/bin/env python3
"""The bed and the sound effects of « Le recommencement »: all synthesised here (numpy), nothing borrowed. Writes a stereo 44.1 kHz wav of 76 s.
   python3 bed.py bed.wav"""
import sys, wave
import numpy as np

SR = 44100; TOTAL = 76.9
D = 0.9   # the archive lasts 0.9 s longer than planned: everything after it moves by D
out = np.zeros((int(TOTAL * SR), 2)); rng = np.random.default_rng(11)
T = np.arange(len(out)) / SR

def put(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(out): return
    n = min(len(sig), len(out) - i)
    out[i:i + n, 0] += sig[:n] * gain * (1 - max(0, pan)); out[i:i + n, 1] += sig[:n] * gain * (1 + min(0, pan))

def lp(x, k):  # one-pole low-pass by a moving average of k samples
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k; return np.concatenate([np.full(k - 1, y[0]), y])
def hp(x, k): return x - lp(x, k)
def env(t0, t1, a=0.0, r=0.0):
    e = ((T >= t0) & (T < t1)).astype(float)
    if a > 0: e *= np.clip((T - t0) / a, 0, 1)
    if r > 0: e *= np.clip((t1 - T) / r, 0, 1)
    return e

# room tone: brown-ish noise, a low hum; gone between 0:44 and 0:46 (the archive has its own sound) and during the silence (1:06 to 1:08)
brown = lp(rng.standard_normal(len(T)), 220) * 7
room = (brown * 0.020 + np.sin(2 * np.pi * 50 * T) * 0.004) * (env(0, 44, 0.5, 0.4) + env(58 + D, 66 + D, 1.5, 0.6))
out += room[:, None]
# the clock of the studio: one tick a second in the first ten seconds, then fewer
for s in range(1, 10):
    tick = np.exp(-np.arange(int(0.03 * SR)) / (0.006 * SR)) * hp(rng.standard_normal(int(0.03 * SR)), 8) * 0.5
    put(tick, s + 0.02, 0.4, 0.5 * (1 if s < 5 else 0.6))
# murmurs without a word, 0:04 to 0:10: noise shaped by a syllable rhythm and a vowel-like band
for k in range(3):
    n = rng.standard_normal(len(T)); band = lp(n, 12) - lp(n, 60)
    syl = 0.5 + 0.5 * np.sin(2 * np.pi * (3.3 + k * 0.7) * T + k)
    out += (band * syl * env(4, 10, 1.2, 1.2) * 0.030 * (1 + (rng.random() * 0.2)))[:, None] * np.array([1 - 0.3 * k, 0.7 + 0.3 * k])
# keys of the lines typed (real lines of the film): a click and a low knock
def key(t, g=0.9):
    c = np.exp(-np.arange(int(0.05 * SR)) / (0.007 * SR)) * (hp(rng.standard_normal(int(0.05 * SR)), 5) * 0.8 + np.sin(2 * np.pi * (110 + rng.random() * 40) * np.arange(int(0.05 * SR)) / SR) * 0.5)
    put(c, t, rng.uniform(-0.3, 0.3), 0.30 * g)
for t0, d, n in [(4.3, 0.8, 8), (5.5, 0.6, 30), (7.3, 0.7, 12), (22.0, 2.6, 28), (27.0, 0.5, 30)]:
    for i in range(n): key(t0 + d * (i + rng.random() * 0.4) / n)
# the pulse of the acceleration, 0:10 to 0:20: a low thump on every change of the picture (they shorten), a rising drone, then it STOPS
t, d, hits = 10.0, 2.4, []
while t < 19.2 and d > 0.1: hits.append(t); t += d; d *= 0.74
hits.append(t)
for h in hits:
    x = np.arange(int(0.5 * SR)) / SR; f = 62 + 40 * np.exp(-x * 14)
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7) * 0.9, h, 0, 0.75)
drone = np.sin(2 * np.pi * np.cumsum(70 + 160 * np.clip((T - 10) / 9.2, 0, 1) ** 2) / SR) * env(10, 19.4, 3.0, 0.02) * 0.05
out += drone[:, None]
# the ping of the answer (sonar), at 0:27
x = np.arange(int(2.6 * SR)) / SR; ping = np.sin(2 * np.pi * 1480 * x) * np.exp(-x * 2.6) * 0.5 + np.sin(2 * np.pi * 2220 * x) * np.exp(-x * 4) * 0.18
put(ping, 27.0, 0, 0.55); put(ping, 27.34, 0.4, 0.18)
# the shelves fill, 0:34 to 0:44: a pad that opens, a small pluck on each pot (pentatonic)
def note(f, t0, dur, g, a=0.8, r=1.5):
    x = np.arange(int(dur * SR)) / SR; e = np.clip(x / a, 0, 1) * np.clip((dur - x) / r, 0, 1)
    s = np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2 * x + 1) + 0.2 * np.sin(2 * np.pi * f * 3 * x)
    put(s * e * g, t0, 0, 1)
for f, g in [(110, 0.07), (164.8, 0.05), (220, 0.05), (261.6, 0.035)]: note(f, 34.0, 12.0, g, 3.5, 2.5)
for i, f in enumerate([440, 523.3, 587.3, 659.3, 784, 659.3, 880, 784]):
    x = np.arange(int(1.4 * SR)) / SR; put(np.sin(2 * np.pi * f * x) * np.exp(-x * 3.2) * 0.12, 35.2 + 0.75 * i, -0.3 + 0.08 * i, 1)
# Inès comes back, 0:58: an open fifth that widens when the second sphere comes near
for f, g in [(146.8, 0.06), (220, 0.05), (330, 0.035)]: note(f, 58.0 + D, 8.4, g, 2.5, 2.5)
x = np.arange(int(2.2 * SR)) / SR; put(np.sin(2 * np.pi * 988 * x) * np.exp(-x * 2.4) * 0.12, 59.5 + D, -0.4, 1); put(np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 2.4) * 0.10, 60.6 + D, 0.4, 1)
# two seconds of silence (1:06 to 1:08), then the name: a deep boom
x = np.arange(int(3.2 * SR)) / SR; put(np.sin(2 * np.pi * np.cumsum(48 + 30 * np.exp(-x * 3)) / SR) * np.exp(-x * 1.6) * 0.85, 68.2 + D, 0, 0.9)
for f, g in [(110, 0.05), (165, 0.04), (220, 0.035)]: note(f, 68.4 + D, 7.4, g, 1.2, 3.0)
out *= 0.9
peak = np.max(np.abs(out)); out = out / max(1.0, peak / 0.9)
pcm = (np.clip(out, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('bed written', sys.argv[1], round(len(out) / SR, 1), 's')

#!/usr/bin/env python3
"""The sound of « Chuchoté »: the music (Kevin MacLeod, CC BY 4.0) shaped by an envelope, the voices, the whispers (breathy, filtered, panned to the earpiece) and synthesised effects.
Everything but the music and the voice is made here from nothing (numpy). usage: mix.py music.mp3 vo_fr.wav vo_en.wav wh_raw.wav marks.json out.wav TOTAL"""
import json, subprocess, sys, wave
import numpy as np
SR = 44100
music, vofr, voen, whraw, marksf, out, total = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], float(sys.argv[7])
N = int(total * SR)
rng = np.random.default_rng(11)

def load(path, start=0.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-i', path, '-t', str(total + 2), '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768
    o = np.zeros((N, 2)); n = min(N, len(a)); o[:n] = a[:n]; return o

def env_db(points):
    t = np.arange(N) / SR
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    return 10 ** (np.interp(t, xs, ys) / 20)

marks = dict(json.load(open(marksf)))
M = marks
# ---- music: first beat of the track at 0.405 s, so the beats fall on the film's beat grid (118 bpm)
mus = load(music, 0.405)
env = env_db([(0, -34), (3.9, -34), (4.07, -19), (13.7, -19), (14.2, -1.5), (22.3, -1.5), (23.4, -4), (31.4, -2), (39.6, -2), (40.7, -1), (50.8, -1), (55.9, 0), (63.9, 0), (64.3, -10), (67.9, -10), (68.4, -60), (70.1, -60), (70.4, -9), (73.2, -9), (73.4, -2), (77.0, -3), (78.3, -40)])
mus *= env[:, None]
# ---- helpers
def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    n = min(len(sig), N - i); l, r = (1 - max(0, pan)) * gain, (1 + min(0, pan)) * gain
    fx[i:i + n, 0] += sig[:n] * l; fx[i:i + n, 1] += sig[:n] * r
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = a * s + (1 - a) * x[i]; y[i] = s
    return y
def bandfft(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def adsr(n, a=0.005, d=0.15): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
fx = np.zeros((N, 2))
def tick(t, g=0.5, f=1900): n = int(0.06 * SR); tt = np.arange(n) / SR; s = np.sin(2 * np.pi * f * tt) * adsr(n, 0.001, 0.012); put(s, t, g)
def ping(t, g=0.45, pan=-0.6, f=1560):
    n = int(1.6 * SR); tt = np.arange(n) / SR; s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.01 * tt)) * adsr(n, 0.004, 0.35); put(s, t, g, pan)
def boom(t, g=0.9): n = int(2.2 * SR); tt = np.arange(n) / SR; f = 70 * np.exp(-tt * 1.6) + 34; ph = np.cumsum(2 * np.pi * f / SR); s = np.sin(ph) * adsr(n, 0.004, 0.7); put(s, t, g)
def whoosh(t, dur=0.5, g=0.35, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); x = bandfft(x, 400, 9000); tt = np.linspace(0, 1, n); s = x * (tt if up else 1 - tt) ** 1.5 * np.hanning(n) * 2; put(s, t, g)
def riser(t0, t1, g=0.3):
    n = int((t1 - t0) * SR); x = rng.standard_normal(n); x = bandfft(x, 800, 12000); tt = np.linspace(0, 1, n); put(x * tt ** 2.2 * g * 1.5, t0, 1.0)
def ring(t, g=0.28):  # a dry phone ring
    for k in range(2):
        n = int(0.38 * SR); tt = np.arange(n) / SR; s = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * 0.5 * np.minimum(1, tt / 0.01) * np.minimum(1, (0.38 - tt) / 0.02); put(s, t + k * 0.5, g, 0.5)
def breath(t, dur=0.9, g=0.22, pan=-0.7):
    n = int(dur * SR); x = bandfft(rng.standard_normal(n), 1200, 7000); e = np.sin(np.linspace(0, np.pi, n)) ** 2; put(x * e * 2.2, t, g, pan)
# ---- room tone under everything
room = bandfft(rng.standard_normal(N), 40, 400) * 0.012 + bandfft(rng.standard_normal(N), 300, 2200) * 0.004
fx += room[:, None]
# ---- effects, per scene (sound.md)
ring(0.15); breath(1.5, 0.8, 0.18)
ping(M['L2'] + 1.5); breath(M['L2'] + 0.2, 0.9, 0.16)
ping(M['L3'] + 1.7); breath(M['L3'] + 0.7, 1.0, 0.16); tick(M['L3'] + 4.5, 0.5, 880)
beat = 60 / 118
for k in ['P1', 'A', 'P2', 'P3', 'B', 'P4', 'P5', 'C', 'P6', 'R', 'CTA']: whoosh(M[k] - 0.28, 0.4, 0.28)
whoosh(M['L2'] - 0.2, 0.3, 0.3); whoosh(M['L3'] - 0.2, 0.3, 0.25)
riser(M['P2'] - 3.0, M['P2'] + 0.0, 0.25); riser(M['P4'] + 8.0, M['P4'] + 10.1, 0.28)
for i in range(7): tick(M['P3'] + 5.9 + 0.2 + i * 0.255 + 0.05, 0.4, 1500 + i * 90)  # one tick per struck word
for i, q in enumerate([2.0, 2.8, 3.6, 4.4]): tick(M['P4'] + q, 0.35, 1100 + i * 140)  # accessories
tick(M['P5'] + 1.9, 0.5, 2300); tick(M['P5'] + 2.2, 0.4, 2700)
for q in [0.2, 7.0, 6.3]: tick(M['P6'] + q, 0.35, 1800)
boom(M['P6'] + 0.2, 0.8); boom(M['CTA'] + 3.1, 0.9); boom(M['CTA'] + 4.9, 0.7)
ping(M['R'] + 1.1, 0.3, -0.5, 1320)
# ---- voices
vf = load(vofr); ve = load(voen); wr = load(whraw)
vo = vf + ve
# the whisper: breathy (the voice plus its own envelope of noise), filtered, small, in the left ear
wm = wr[:, 0]; wenv = lp(np.abs(wm), 60)
wh = bandfft(wm, 250, 5200) * 0.7 + bandfft(rng.standard_normal(N), 1500, 8000) * wenv * 0.9
wh = wh / (np.abs(wh).max() + 1e-9) * 0.8
whs = np.stack([wh * 1.0, wh * 0.28], 1)
# the music ducks under the voices
ve_env = lp(np.abs(vo[:, 0]) + np.abs(wh) * 0.5, 8); ve_env = ve_env / (ve_env.max() + 1e-9)
duck = 1 - 0.38 * np.clip(ve_env * 4, 0, 1)
mus *= duck[:, None]
vo *= 1.0
mix = mus * 0.9 + fx + vo * 1.15 + whs * 0.95
mix /= max(1.0, np.abs(mix).max() / 0.95)
i16 = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(i16.tobytes()); w.close()
print('mix', out, round(total, 1), 's')

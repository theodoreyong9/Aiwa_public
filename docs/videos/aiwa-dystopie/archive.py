#!/usr/bin/env python3
"""« Le recommencement », version archive : le film vu comme une cassette retrouvée, sur un vieux téléviseur.

Des images (les écrans de l'application) en pseudo-3D (perspective qui tourne, fonds flous qui glissent, poussière et traînées à plusieurs profondeurs),
passées dans un téléviseur : courbure, lignes de balayage, décalage des couleurs, bandes qui se déchirent, défilement vertical, neige.
L'intensité varie avec la séquence, et chaque changement d'image est un changement de chaîne (neige, mire de barres, numéro de chaîne, retour de l'image qui se
stabilise). Les trois extraits du dernier film d'Aiwa restent propres : seuls les parasites les encadrent. Le son du film précédent est gardé tel quel,
auquel s'ajoutent le souffle de la bande et la neige de chaque changement de chaîne.

Les images des écrans ne sont PAS dans le dépôt : `python3 archive.py SRC FILM OUT` où SRC est un dossier avec home.jpg projets.jpg fichiers.jpg wallet.jpg relation.jpg monde.jpg,
FILM le film dont on garde la voix et le son (mp4), OUT le dossier de sortie.
"""
import os, sys, subprocess, math, json, random
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, FILM, OUT = [os.path.abspath(a) for a in sys.argv[1:4]] if len(sys.argv) >= 4 else (None, None, None)
REAL = os.environ.get("AIWA_REAL") or os.path.join(HERE, "..", "aiwa-real", "aiwa-real-720p.mp4")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# the sequences of the film (seconds), the three inserts of the last film (at, from, duration) and the end
SEQ = {"S1": (0.0, 21.95), "S2": (21.95, 38.86), "S3": (38.86, 54.49), "S4": (54.49, 73.5), "S5": (73.5, 106.72), "S6": (106.72, 155.01), "S7": (155.01, 185.96)}
INSERTS = [(93.5, 20.0, 13.0), (140.2, 3.0, 15.0), (167.1, 33.0, 19.0)]
TOTAL = 190.12
END_AT = 186.1   # the last insert ends here; the set goes off

# the pictures: photographs of people who work and succeed (Wikimedia Commons, CC0 / public domain / CC BY: see people/credits.md), found by `fetch-images.mjs`; the number is the line of index.json
PEOPLE = os.environ.get("AIWA_PEOPLE") or (os.path.join(SRC, "people") if SRC else None)
INDEX = json.load(open(os.path.join(PEOPLE, "index.json"))) if PEOPLE and os.path.exists(os.path.join(PEOPLE, "index.json")) else []
CROPS = {}

def P(n):
    return "p:" + INDEX[n - 1]["file"]

def shot(t0, n, side="c", yaw=(-10, 10), zoom=(1.0, 1.1), tint=(1.0, 0.85, 1.0), ghost=None):
    return dict(t0=t0, img=P(n), crop="full", side=side, yaw=yaw, zoom=zoom, tint=tint, ghost=P(ghost) if ghost else None)

# the cuts of each sequence: each one is a change of channel
SHOTS = []
def seq(t0, items, tint, step=None):
    """items: photo numbers; each lasts until the next one starts (`step` seconds, or the list of start times)."""
    for k, n in enumerate(items):
        t = t0 + (k * step if isinstance(step, (int, float)) else step[k])
        SHOTS.append(shot(round(t, 2), n, ["r", "l", "c"][k % 3], (12 - 24 * (k % 2), -12 + 24 * (k % 2)), (1.0, 1.1 + 0.03 * (k % 3)), tint, ghost=items[(k + 1) % len(items)]))

# S1 · the observation: people at work, calm, cold
seq(0.0, [16, 27, 8, 11, 55], (0.85, 0.9, 1.1), [0, 4.6, 9.2, 13.8, 18.0])
# S2 · the acceleration: cuts from 2.6 s to 0.3 s, then it stops dead
_t = 21.95; _d = 2.6; _k = 0
_seq2 = [19, 14, 62, 17, 7, 29, 28, 66, 2, 1, 69, 47, 40, 68, 3, 53]
while _t < 37.4:
    n = _seq2[_k % len(_seq2)]
    SHOTS.append(shot(round(_t, 2), n, ["l", "c", "r"][_k % 3], (-14 + 28 * (_k % 2), 14 - 28 * (_k % 2)), (1.0, 1.12), (1.0, 0.85, 1.0), ghost=_seq2[(_k + 5) % len(_seq2)]))
    _t += _d; _d = max(0.28, _d * 0.78); _k += 1
SHOTS.append(shot(37.4, 6, "c", (0, 0), (1.0, 1.0), (1.0, 0.8, 1.0)))      # it stops dead
# S3 · she was there: for everyone, almost still
seq(38.86, [9, 51, 3], (0.95, 0.85, 1.1), [0, 5.2, 10.4])
# S4 · the new beginning: people who start again, pink, each time faster
seq(54.49, [47, 26, 68, 67, 53], (1.1, 0.75, 1.0), [0, 4.6, 8.8, 12.4, 15.4])
# S5 · the revelation (then the insert at 93.5)
seq(73.5, [40, 54, 60, 6], (1.0, 0.85, 1.1), [0, 5.0, 10.0, 15.0])
# S6 · the prophecies: a recruitment, a sale, the economy (then the insert at 140.2)
seq(106.72, [57, 69, 7, 35, 62, 1], (1.0, 0.85, 0.9), [0, 5.4, 10.4, 15.4, 21.0, 27.4])
# S7 · the new universe (then the insert at 167.1)
seq(155.4, [66, 9], (0.9, 0.9, 1.1), [0, 5.8])
TINT = {"S1": (0.85, 0.9, 1.1), "S2": (1.0, 0.85, 1.0), "S3": (0.95, 0.85, 1.1), "S4": (1.1, 0.75, 1.0), "S5": (1.0, 0.85, 1.1), "S6": (1.0, 0.85, 0.9), "S7": (0.9, 0.9, 1.1)}
GLITCHES = []
_TLP = os.environ.get("AIWA_TL"); _TLJ = json.load(open(_TLP)) if _TLP else None
V3 = bool(_TLJ and "segments" in _TLJ)
DYN = bool(_TLJ and _TLJ.get("dynamic"))
UNI = bool(_TLJ and _TLJ.get("uniform"))      # one look, the presentation film's: the television only when it comes on and when it goes off
PICS_DIR = os.environ.get("AIWA_PICS") or (os.path.join(SRC, "pics") if SRC else None)
if _TLJ and not V3:        # the montage in pieces (remix.py): the sequences, the pictures, the inserts and the breaks of the voice come from it
    TL = _TLJ
    SEQ = {k: tuple(v) for k, v in TL["seqs"].items()}; INSERTS = [tuple(x) for x in TL["inserts"]]; TOTAL = TL["total"]; END_AT = TL["end_at"]; GLITCHES = TL["glitches"]
    SHOTS.clear()
    for sh in TL["shots"]:
        k = sh["k"]
        SHOTS.append(shot(sh["t0"], sh["n"], ["r", "l", "c"][k % 3], (12 - 24 * (k % 2), -12 + 24 * (k % 2)), (1.0, 1.1 + 0.03 * (k % 3)), TINT[sh["seq"]], ghost=sh["ghost"]))
FLASHES, FXE, SEGL, ANIM, CLEAN = [], [], [], [], []
OPEN_END = 0.0
CLOSE_START = 0.0       # where the last block of voices begins (after the presentation film); 0 when there is none
RESTARTS = []           # the moments when the set shuts and comes back on
ANIM_DIR = os.environ.get("AIWA_ANIM")
if V3:
    TL = _TLJ; TOTAL = TL["total"]; END_AT = TL["end_at"]; INSERTS = []; SEQ = {}; FLASHES = TL["flashes"]; FXE = TL["fx"]; ANIM = TL.get("anim", []) if ANIM_DIR else []
    _c = 0.5
    for sg in TL["segments"]:
        if sg["kind"] == "V": SEGL.append((_c, sg["t1"], "V", 0.0)); _c = sg["t1"]
        else:
            SEGL.append((sg["t0"], sg["t1"], "C", sg["src"])); _c = sg["t1"]
            if sg.get("clean"): CLEAN.append((sg["t0"], sg["t1"]))
    OPEN_END = next((x[0] for x in SEGL if x[2] == "C"), TOTAL)
    if SEGL and SEGL[-1][2] == "V" and any(x[2] == "C" for x in SEGL): CLOSE_START = [x for x in SEGL if x[2] == "C"][-1][1]
    RESTARTS = [OPEN_END] + ([CLOSE_START] if CLOSE_START else [])
    SHOTS.clear()
    for sh in TL["shots"]:
        k = sh["k"]
        SHOTS.append(dict(t0=sh["t0"], img=sh["img"], crop="full", side=["r", "l", "c"][k % 3], yaw=(12 - 24 * (k % 2), -12 + 24 * (k % 2)), zoom=(1.0, 1.1 + 0.03 * (k % 3)),
                          tint=[(0.9, 0.9, 1.1), (1.1, 0.8, 1.0), (1.0, 0.9, 0.9)][k % 3], ghost=sh["ghost"]))
    GLITCHES = [e["t"] for e in FXE]
SHOTS.sort(key=lambda s: s["t0"])
# the changes of channel: at every cut, and around the inserts (in, out); the middle of each
_cuts = [s["t0"] for s in SHOTS[1:]] + [x for a_, f_, d_ in INSERTS for x in (a_, a_ + d_)] + ([z for i_, (a_, b_, k_, f_) in enumerate(SEGL) if k_ == "C" for z in ((a_ - (0.0 if DYN else 0.34),) if i_ > 0 and SEGL[i_ - 1][2] == "V" else ()) + ((b_ + (0.0 if DYN else 0.22),) if i_ + 1 < len(SEGL) and SEGL[i_ + 1][2] == "V" else ())] if V3 else [])
if not os.environ.get("AIWA_TL"): _cuts += [63.1, 66.8, 70.2]   # extra, in the fourth sequence (the first montage)
ZAPS = []; HARD = []
for z in sorted(set(round(z, 2) for z in _cuts)):
    if not ZAPS or z - ZAPS[-1] >= 0.75: ZAPS.append(z)
    else: HARD.append(z)
ZAP_BEFORE, ZAP_AFTER = 0.22, 0.34


def level(t):
    """How much the set is disturbed, 0..1, at the time t: it follows the sequences, comes and goes slowly, and has short bursts."""
    base = 0.28
    if V3:
        base = 0.1 if any(a <= t < b and k == "C" for a, b, k, f in SEGL) else 0.5
    for name, (a, b) in SEQ.items():
        if a <= t < b:
            u = (t - a) / (b - a)
            base = {"S1": 0.22 + 0.1 * u, "S2": 0.4 + 0.55 * u, "S3": 0.1 + 0.05 * math.sin(u * 6), "S4": 0.3 + 0.5 * u, "S5": 0.18, "S6": 0.4, "S7": 0.28 - 0.15 * u}[name]
    slow = 0.12 * math.sin(t * 0.9) + 0.08 * math.sin(t * 2.3 + 1.0)
    burst = max(0.0, math.sin(t * 7.1)) ** 24 * 0.5
    for g in GLITCHES + HARD:
        if g - 0.04 <= t <= g + 0.16: burst = max(burst, 0.7)
    return float(np.clip(base + slow + burst, 0.02, 1.0))


def zap_phase(t):
    """None, or (phase, u): -1 before the change (the picture tears), 0 snow and bars, 1 after (the picture comes back)."""
    for z in ZAPS:
        if z - ZAP_BEFORE <= t <= z + ZAP_AFTER:
            return z, (t - (z - ZAP_BEFORE)) / (ZAP_BEFORE + ZAP_AFTER)
    return None


# ------------------------------------------------------------------ pictures
_cache = {}

def load(name):
    if name not in _cache:
        im = cv2.imread(os.path.join(PICS_DIR, name[2:]) if name.startswith("f:") else os.path.join(PEOPLE, name[2:]) if name.startswith("p:") else os.path.join(SRC, name + ".jpg"))
        _cache[name] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _cache[name]

def panel_of(s, scale=1.0):
    key = ("panel", s["img"], s["crop"], s["side"], scale)
    if key not in _cache:
        full = load(s["img"]); box = CROPS.get(s["img"], {}).get(s["crop"])
        p = full if box is None else full[box[1]:box[3], box[0]:box[2]]
        ph, pw = p.shape[:2]
        k = scale * (min(W * (0.84 if s["side"] == "c" else 0.62) / pw, H * 0.88 / ph))
        p = cv2.resize(p, (int(pw * k), int(ph * k)), interpolation=cv2.INTER_AREA)
        # a thin neon edge and an alpha
        a = np.full(p.shape[:2], 255, np.uint8)
        p = p.copy(); cv2.rectangle(p, (0, 0), (p.shape[1] - 1, p.shape[0] - 1), (190, 120, 255), 3)
        _cache[key] = np.dstack([p, a])
    return _cache[key]

def bg_of(s):
    key = ("bg", s["img"], s["crop"], s["tint"])
    if key not in _cache:
        full = load(s["img"]); fh, fw = full.shape[:2]
        k = (W * 1.4) / fw
        big = cv2.resize(full, (int(fw * k), int(fh * k)), interpolation=cv2.INTER_AREA)
        box = CROPS.get(s["img"], {}).get(s["crop"])
        cy = int(((box[1] + box[3]) / 2 if box else fh / 2) * k)
        y0 = int(np.clip(cy - H * 1.4 / 2, 0, big.shape[0] - H * 1.4)); big = big[y0:y0 + int(H * 1.4)]
        big = cv2.resize(cv2.GaussianBlur(big, (0, 0), 28), (int(W * 1.4), int(H * 1.4)))
        big = (big.astype(np.float32) * 0.62 * np.array(s["tint"], np.float32)).clip(0, 255).astype(np.uint8)
        _cache[key] = big
    return _cache[key]

_dust = np.random.default_rng(7).random((90, 4))   # x, y, depth, size

def draw_panel(out, p, cx, cy, z, th, opacity):
    ph, pw = p.shape[:2]; f = 1100.0
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = sx * pw * z / 2, sy * ph * z / 2
        d = f / (f + x * math.sin(th))
        pts.append((cx + x * math.cos(th) * d, cy + y * d))
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), np.float32(pts))
    warped = cv2.warpPerspective(p, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    al = warped[:, :, 3:4].astype(np.float32) / 255.0 * opacity
    glow = cv2.GaussianBlur((al * np.array([160, 90, 255], np.float32)), (0, 0), 26) * 0.9
    return (out + glow) * (1 - al) + warped[:, :, :3].astype(np.float32) * al

def scene(s, t):
    """The picture of one shot, as it looks at the time t: far blurred background, the screen turning in space, near dust and streaks."""
    u = float(np.clip((t - s["t0"]) / max(0.2, (s.get("dur") or next_t0(s) - s["t0"])), 0, 1))
    # far layer
    bg = bg_of(s); k = 1.0 + 0.10 * u
    M = np.float32([[k, 0, -(bg.shape[1] * (k - 1) / 2) - 18 * (u - 0.5) * 2], [0, k, -(bg.shape[0] * (k - 1) / 2)]])
    frame = cv2.warpAffine(bg, M, (bg.shape[1], bg.shape[0]))
    ox, oy = (bg.shape[1] - W) // 2, (bg.shape[0] - H) // 2
    frame = frame[oy:oy + H, ox:ox + W].copy()
    # a faint perspective floor of lines, moving toward us
    for i in range(9):
        y = int(H * (0.55 + 0.45 * ((i + u * 1.0) % 9) / 9) ** 1.0)
        cv2.line(frame, (0, y), (W, y), (90, 40, 140), 1)
    # the screen, turning, and a second one farther away on the other side (another screen of the application), so that the space has depth
    out = frame.astype(np.float32)
    if s["side"] != "c" and s.get("ghost"):
        ghost = dict(s, crop="full", img=s["ghost"], side="c")
        gx = W * (0.78 if s["side"] == "l" else 0.22)
        out = draw_panel(out, panel_of(ghost, 0.62), gx, H * 0.5 - 20 * math.sin(u * 3), 1.0 + 0.05 * u, -math.radians(s["yaw"][0] * 1.6 + 8 + 10 * u), 0.55)
    z = s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * u
    th = math.radians(s["yaw"][0] + (s["yaw"][1] - s["yaw"][0]) * u)
    cx = {"l": W * 0.34, "c": W * 0.5, "r": W * 0.66}[s["side"]] + 16 * math.sin(u * 3)
    cy = H * 0.5 + 8 * math.cos(u * 3)
    out = draw_panel(out, panel_of(s), cx, cy, z, th, 1.0)
    # near layer: dust at several depths, drifting with their own speed, and two light streaks
    fg = np.zeros((H, W, 3), np.float32)
    for x0, y0, d, sz in _dust:
        px = (x0 * W * 1.2 - 60 + (t * 22 * d) + (u - 0.5) * 140 * d) % (W + 60) - 30
        py = (y0 * H + (t * 9 * d)) % H
        cv2.circle(fg, (int(px), int(py)), max(1, int(1 + sz * 3 * d)), (170 * d, 120 * d, 255 * d), -1, cv2.LINE_AA)
    fg = cv2.GaussianBlur(fg, (0, 0), 1.2)
    for j in range(2):
        x = int((((t * 0.18 + j * 0.5) % 1.0) * (W + 600)) - 300)
        cv2.line(fg, (x, 0), (x - 320, H), (60, 110, 190) if j else (150, 60, 170), 2, cv2.LINE_AA)
    out += cv2.GaussianBlur(fg, (0, 0), 6) * 0.9 + fg * 0.45
    return out.clip(0, 255).astype(np.uint8)

def next_t0(s):
    i = SHOTS.index(s)
    return SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else s["t0"] + 6.0

def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if s["t0"] <= t: cur = s
    return cur


# ------------------------------------------------------------------ the set
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_nx, _ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
_r2 = _nx ** 2 + _ny ** 2
_BARREL = (_r2 * 0.075)
MAPX = ((_nx * (1 + _BARREL)) * (W / 2) + W / 2).astype(np.float32)
MAPY = ((_ny * (1 + _BARREL)) * (H / 2) + H / 2).astype(np.float32)
VIGN = np.clip(1.0 - 0.55 * _r2 ** 1.1, 0.12, 1)[:, :, None].astype(np.float32)
SCAN = (0.80 + 0.20 * (np.arange(H) % 2 == 0).astype(np.float32))[:, None, None]
_font = {}
def font(n):
    if n not in _font: _font[n] = ImageFont.truetype(MONO, n)
    return _font[n]

def text(img, s, xy, size, color, glow=True):
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    if glow:
        layer = Image.new("RGB", pil.size, (0, 0, 0)); ImageDraw.Draw(layer).text(xy, s, font=font(size), fill=color)
        g = cv2.GaussianBlur(np.array(layer), (0, 0), 3)
        img = np.clip(np.array(pil).astype(np.int32) + g, 0, 255).astype(np.uint8); pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    d.text(xy, s, font=font(size), fill=color)
    return np.array(pil)

def bars():
    b = np.zeros((H, W, 3), np.uint8)
    cols = [(235, 235, 235), (235, 235, 20), (20, 235, 235), (20, 235, 20), (235, 20, 235), (235, 20, 20), (20, 20, 235)]
    w = W // 7
    for i, c in enumerate(cols): b[:, i * w:(i + 1) * w if i < 6 else W] = c
    b[int(H * 0.72):, :] = (16, 16, 16); b[int(H * 0.72):, W // 8:W // 4] = (235, 235, 235)
    return b

def snow(rng, amount=1.0):
    n = rng.normal(128, 70 * amount, (H, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    n += rng.normal(0, 30, (H, W))
    # a bright rolling band
    y = rng.integers(0, H); n[y:y + 40] += 60
    return np.dstack([n, n, n * 1.04]).clip(0, 255).astype(np.uint8)

def tv(frame, t, I, rng, zap=None, clean=False):
    """The picture, as the set shows it."""
    f = frame
    if zap:
        z, u = zap
        # the three moments of a change of channel
        if u < 0.38:                       # the picture tears and rolls, more and more
            I = max(I, 0.35 + 1.4 * u)
            roll = int((u / 0.38) ** 2 * H * 0.5); f = np.roll(f, roll, axis=0)
        elif u < 0.74:                     # snow, bars, the number of the channel
            v = (u - 0.38) / 0.36
            f = snow(rng, 1.0)
            if 0.35 < v < 0.65: f = (bars().astype(np.float32) * 0.8 + f * 0.2).astype(np.uint8)
            f = np.roll(f, int(rng.integers(0, H)), axis=0) if v > 0.8 else f
            I = 1.0
        else:                              # the new picture, the hold coming back
            v = (u - 0.74) / 0.26
            I = max(I, 1.0 - 0.7 * v); f = np.roll(f, int((1 - v) ** 3 * H * 0.12), axis=0)
    if clean and not zap:
        return f
    I = float(np.clip(I, 0, 1))
    # the bands that slide (a bad tracking)
    f = f.copy()
    nb = int(rng.integers(0, 2 + int(7 * I)))
    for _ in range(nb if I > 0.12 else 0):
        y = int(rng.integers(0, H - 20)); h = int(rng.integers(4, 26)); dx = int(rng.normal(0, 8 + 60 * I))
        f[y:y + h] = np.roll(f[y:y + h], dx, axis=1)
    # the colours come apart
    d = int(1 + 5 * I)
    f[:, :, 0] = np.roll(f[:, :, 0], d, axis=1); f[:, :, 2] = np.roll(f[:, :, 2], -d, axis=1)
    f = cv2.remap(f, MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    g = f.astype(np.float32)
    # bloom
    small = cv2.GaussianBlur(cv2.resize(g, (W // 4, H // 4)), (0, 0), 3)
    g += cv2.resize(np.maximum(small - 110, 0), (W, H)) * 0.55
    # grain, scan lines, the hum bar that rolls, the flicker, the dark corners
    g += rng.normal(0, 6 + 34 * I, (H, W, 1)).astype(np.float32)
    g *= SCAN
    bar = 1.0 + 0.10 * np.sin((np.arange(H) / H * 2 * math.pi * 1.5) - t * 3.1)[:, None, None]
    g *= bar * (1 + 0.05 * I * float(rng.normal()))
    g *= VIGN * 1.14
    return g.clip(0, 255).astype(np.uint8)

def osd(f, t, zap):
    """The only writing of the set: the number of the channel, while it changes."""
    if zap and 0.30 < zap[1] < 0.9:
        f = text(f, "CH %02d" % (3 + int(abs(zap[0] * 7.3)) % 9), (W - 190, 38), 40, (90, 255, 110))
    return f

_real = {}
def insert_frame(t, at, frm, dur):
    key = (round(at, 3),)
    if key not in _real:
        cap = cv2.VideoCapture(REAL); _real[key] = cap
    cap = _real[key]; cap.set(cv2.CAP_PROP_POS_MSEC, (frm + (t - at)) * 1000.0)
    ok, im = cap.read()
    if not ok: return np.zeros((H, W, 3), np.uint8)
    return cv2.cvtColor(cv2.resize(im, (W, H)), cv2.COLOR_BGR2RGB)


def apply_fx(f, ev, t, rng):
    """One of the ways the set breaks, chosen with the sound that goes with it."""
    k = ev["kind"]; f = f.copy()
    if k == "mosaic":
        b = int(rng.choice([16, 24, 40])); f = cv2.resize(cv2.resize(f, (W // b, H // b), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
    elif k == "blockshift":
        for _ in range(int(rng.integers(8, 20))):
            x = int(rng.integers(0, W - 120)); y = int(rng.integers(0, H - 60)); w = int(rng.integers(60, 360)); h = int(rng.integers(16, 90)); dx = int(rng.integers(-90, 90))
            w = min(w, W - x); h = min(h, H - y); blk = f[y:y + h, x:x + w].copy(); xs = int(np.clip(x + dx, 0, W - w)); f[y:y + h, xs:xs + w] = blk[:, :, ::-1] if rng.random() < 0.4 else blk
    elif k == "wave":
        amp = 18 + 40 * float(rng.random()); mx = (xx + amp * np.sin(yy / 22.0 + t * 25.0)).astype(np.float32); f = cv2.remap(f, mx, yy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    elif k == "rgbsplit":
        d = int(rng.integers(18, 48)); f[:, :, 0] = np.roll(f[:, :, 0], d, axis=1); f[:, :, 2] = np.roll(f[:, :, 2], -d, axis=1); f[:, :, 1] = np.roll(f[:, :, 1], d // 3, axis=0)
    elif k == "negative":
        f = 255 - f
    elif k == "posterize":
        f = ((f >> 6) << 6).astype(np.uint8); f = np.clip(f.astype(np.float32) * np.array([1.3, 0.8, 1.3], np.float32), 0, 255).astype(np.uint8)
    return f

def clip_frame(src_t):
    return insert_frame(src_t, 0.0, 0.0, 0.0)

# ------------------------------------------------------------------ the transitions: a cut most of the time, else one of many (slides to the left or the right, whips, zooms, an iris, a flash, wipes, a turn)
def unit_at(t):
    """What the picture is at the time t: a piece of the presentation film, an animation, or a photograph."""
    seg = next((x for x in SEGL if x[0] <= t < x[1]), SEGL[-1])
    if seg[2] == "C": return ("C", seg[0], seg[1], seg)
    aw = next((x for x in ANIM if x["t0"] <= t < x["t1"]), None)
    if aw: return ("A", max(aw["t0"], seg[0]), min(aw["t1"], seg[1]), aw)
    sh = shot_at(t); i = SHOTS.index(sh); u1 = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else seg[1]
    return ("V", max(sh["t0"], seg[0]), min(u1, seg[1]), sh)

def crescendo(t):
    """How much the set is breaking at the time t of the opening: 0.07 at the start, 0.95 at the end."""
    r = min(1.0, max(0.0, (t - 1.0) / max(1.0, OPEN_END - 1.0)))
    return 0.07 + 0.88 * r ** 1.6

def crescendo2(t):
    """The passage that comes back at the end: the set is already breaking, and it ends in disorder."""
    r = min(1.0, max(0.0, (t - CLOSE_START) / max(1.0, END_AT - CLOSE_START)))
    return 0.35 + 0.6 * r ** 1.2

def restart(t, b, rng):
    """The television restarts: the picture shrinks to a line and goes out, a flash of snow, then it comes on again."""
    u = t - b
    if u < -0.14:
        w = (u + 0.40) / 0.26; last = draw_unit(unit_at(b - 0.05), b - 0.05, rng); hh = max(2, int(H * (1 - w) ** 3))
        f = np.zeros((H, W, 3), np.uint8); y = (H - hh) // 2; f[y:y + hh] = cv2.resize(last, (W, hh)); return tv(f, t, 0.3 + 0.5 * w, rng)
    if u < 0.0:
        return tv(snow(rng, 0.9 if u > -0.07 else 0.45), t, 1.0, rng)
    v = u / 0.5; f = draw_unit(unit_at(b + 0.001), max(t, b + 0.001), rng)
    f = (f.astype(np.float32) * min(1.0, 0.25 + v * 1.2)).astype(np.uint8)
    return tv(f, t, 1.0 - 0.9 * v, rng)

def draw_unit(u, t, rng):
    k, a, b, d = u; tc = min(max(t, a), max(a, b - 1.0 / FPS))
    if k == "C": return clip_frame(d[3] + (tc - d[0]))
    if k == "A":
        im = cv2.imread(os.path.join(ANIM_DIR, "%05d.jpg" % (int(round(tc * FPS)) + 1)))
        base = cv2.cvtColor(cv2.resize(im, (W, H)), cv2.COLOR_BGR2RGB) if im is not None else scene(d if "img" in d else shot_at(tc), tc)
    else: base = scene(d, tc)
    if UNI:
        # the dystopia rises: from a faint tracking trouble to a set that tears itself, until the presentation film begins (clean)
        if tc < OPEN_END: return tv(base, tc, crescendo(tc), rng)
        if CLOSE_START and tc >= CLOSE_START: return tv(base, tc, crescendo2(tc), rng)
        return base
    return tv(base, tc, level(tc), rng)

def _scale_about(f, s, cx=0.5, cy=0.5):
    M = np.float32([[s, 0, W * cx * (1 - s)], [0, s, H * cy * (1 - s)]]); return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def trans(A, B, kind, p):
    q = p * p * (3 - 2 * p)
    if kind in ("slideL", "slideR"):
        x = int(q * W); out = np.empty_like(A)
        if kind == "slideL": out[:, :W - x] = A[:, x:]; out[:, W - x:] = B[:, :x]
        else: out[:, x:] = A[:, :W - x]; out[:, :x] = B[:, W - x:]
        return out
    if kind in ("slideU", "slideD"):
        y = int(q * H); out = np.empty_like(A)
        if kind == "slideU": out[:H - y] = A[y:]; out[H - y:] = B[:y]
        else: out[y:] = A[:H - y]; out[:y] = B[H - y:]
        return out
    if kind in ("whipL", "whipR"):
        sgn = -1 if kind == "whipL" else 1; src = A if p < 0.5 else B; off = int(sgn * (q - 0.5) * W * 0.9)
        out = np.roll(src, off, axis=1); k = int(8 + 120 * math.sin(math.pi * p)) | 1
        return cv2.blur(out, (k, 1))
    if kind == "zoomin":
        a = _scale_about(A, 1 + q * 0.9); b = _scale_about(B, 1.3 - 0.3 * q); return (a.astype(np.float32) * (1 - q) + b.astype(np.float32) * q).astype(np.uint8)
    if kind == "zoomout":
        b = _scale_about(B, 0.55 + 0.45 * q); a = _scale_about(A, 1 - 0.2 * q); out = a.copy(); w = max(1, int(q * 255)); out = (a.astype(np.float32) * (1 - q) + b.astype(np.float32) * q).astype(np.uint8); return out
    if kind == "iris":
        yy2, xx2 = np.mgrid[0:H, 0:W]; r = q * math.hypot(W, H) / 2 * 1.05; m = ((xx2 - W / 2) ** 2 + (yy2 - H / 2) ** 2 < r * r)[:, :, None]; return np.where(m, B, A)
    if kind == "flash":
        w = 1 - abs(2 * p - 1); base = A if p < 0.5 else B; return np.clip(base.astype(np.float32) * (1 - w) + 255 * w, 0, 255).astype(np.uint8)
    if kind in ("wipeH", "wipeD"):
        yy2, xx2 = np.mgrid[0:H, 0:W]; u = (xx2 / W) if kind == "wipeH" else ((xx2 / W + yy2 / H) / 2); e = q * 1.2 - 0.1; m = np.clip((e - u) / 0.1, 0, 1)[:, :, None]; return (A * (1 - m) + B * m).astype(np.uint8)
    if kind == "spin":
        ang = 25 * (q if p < 0.5 else q - 1); src = A if p < 0.5 else B; M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1 + 0.5 * abs(math.sin(math.pi * p))); out = cv2.warpAffine(src, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        return np.clip(out.astype(np.float32) * (1 - 0.5 * math.sin(math.pi * p)), 0, 255).astype(np.uint8)
    return B if p >= 0.5 else A

_TYPES = ["cut"] * 14 + ["slideL", "slideR", "whipL", "whipR", "zoomin", "zoomout", "iris", "flash", "wipeH", "wipeD", "spin", "slideU", "slideD"]
if UNI: _TYPES = ["cut"] * 26 + ["slideL", "slideR", "whipL", "whipR", "zoomin", "iris", "wipeH"]
HALF = 0.14
TRANS = []
if V3:
    _prev = unit_at(0.5); _ri = random.Random(5); _last = None
    for _i in range(int(0.5 * FPS) + 1, int(TOTAL * FPS)):
        _t = _i / FPS
        if _t >= END_AT: break
        _u = unit_at(_t)
        if (_u[0], _u[1]) != (_prev[0], _prev[1]):
            # not twice the same, a cut between two photographs, a slide rather than a cut where a piece of the film begins or ends
            _k = _ri.choice(_TYPES)
            while _k == _last and _k != "cut": _k = _ri.choice(_TYPES)
            if _k == "cut" and not UNI and "C" in (_u[0], _prev[0]) and _ri.random() < 0.2: _k = _ri.choice(["slideL", "slideR", "whipL", "whipR", "zoomin", "iris", "wipeH"])
            if _k != "cut": TRANS.append((_t, _k, _prev, _u))
            _last = _k; _prev = _u

def render3(i):
    t = i / FPS
    rng = np.random.default_rng(i * 7919 + 13)
    if t < 0.5: return tv(snow(rng, 1.0 - t), t, 1.0, rng)
    cs = [x for x in SEGL if x[2] == "C"]
    if t >= END_AT:
        v = (t - END_AT) / (TOTAL - END_AT); last = draw_unit(unit_at(END_AT - 0.05), END_AT - 0.05, rng)
        if v < 0.12: f = tv(snow(rng, 0.8) if v < 0.04 else last, t, 0.9 - v * 5, rng)
        elif v < 0.30:
            w = (v - 0.12) / 0.18; hh = max(2, int(H * (1 - w) ** 3)); f = np.zeros((H, W, 3), np.uint8); y = (H - hh) // 2; f[y:y + hh] = cv2.resize(last, (W, hh)); f = tv(f, t, 0.3, rng)
        else:
            w = (v - 0.30) / 0.70; f = np.zeros((H, W, 3), np.uint8); cv2.circle(f, (W // 2, H // 2), int(max(0, 24 * (1 - w) ** 2)), (255, 255, 255), -1, cv2.LINE_AA)
            f = cv2.GaussianBlur(f, (0, 0), 4 + 2 * (1 - w)); f = (f.astype(np.float32) * (1 - w) ** 1.2).astype(np.uint8)
        return f
    if UNI and t < 1.0: return tv(draw_unit(unit_at(t), t, rng), t, 1.0 - (t - 0.5) * 2, rng)      # the television comes on
    for b_ in RESTARTS:
        if b_ - 0.40 <= t < b_ + 0.50: return restart(t, b_, rng)
    tr = next((x for x in TRANS if x[0] - HALF <= t < x[0] + HALF), None)
    if tr:
        A = draw_unit(tr[2], t, rng); B = draw_unit(tr[3], t, rng)
        return trans(A, B, tr[1], (t - (tr[0] - HALF)) / (2 * HALF))
    if any(a_ <= t < b_ for a_, b_ in CLEAN): return draw_unit(unit_at(t), t, rng)      # the rest of the presentation film: whole, nothing on it
    ev = next((e for e in FXE if e["t"] <= t < e["t"] + max(0.14, e["dur"])), None)
    te = t
    if ev and ev["kind"] == "mosaic": te = math.floor(t * 9) / 9          # the picture steps, stuck
    u = unit_at(te); onclip = u[0] == "C"; base = draw_unit(u, te, rng)
    fl = next((x for x in FLASHES if x["t0"] <= t < x["t1"]), None)
    if fl and fl.get("img"):
        s2 = dict(t0=fl["t0"], img=fl["img"], crop="full", side=["c", "l", "r"][fl["k"] % 3], yaw=(8 - 16 * (fl["k"] % 2), 0), zoom=(1.0, 1.15), tint=(1.0, 0.85, 1.0), ghost=None, dur=max(0.3, fl["t1"] - fl["t0"]))
        ph = scene(s2, t); a = 0.88 if onclip else 1.0
        base = (base.astype(np.float32) * (1 - a) + ph.astype(np.float32) * a).astype(np.uint8)
    if onclip and not DYN: return base      # (the montage that never covers the film)
    if onclip and not ev and not fl: return base
    f = tv(base, t, 0.5, rng) if onclip else base
    if ev: f = apply_fx(f, ev, t, rng)
    return f


def render(i):
    if V3: return render3(i)
    t = i / FPS
    rng = np.random.default_rng(i * 7919 + 13)
    if t < 0.5:
        return tv(snow(rng, 1.0 - t), t, 1.0, rng)
    zap = zap_phase(t)
    ins = next(((a, f, d) for a, f, d in INSERTS if a <= t < a + d), None)
    if t >= END_AT:
        # the set goes off: the picture squeezes to a line, then to a dot, and the light stays a moment
        v = (t - END_AT) / (TOTAL - END_AT)
        last = insert_frame(INSERTS[2][0] + INSERTS[2][2] - 0.05, *INSERTS[2][:1], INSERTS[2][1], INSERTS[2][2])
        if v < 0.12:
            f = snow(rng, 0.8) if v < 0.04 else last
            f = tv(f, t, 0.9 - v * 5, rng)
        elif v < 0.30:
            w = (v - 0.12) / 0.18; hh = max(2, int(H * (1 - w) ** 3)); sq = cv2.resize(last, (W, hh))
            f = np.zeros((H, W, 3), np.uint8); y = (H - hh) // 2; f[y:y + hh] = sq
            f = tv(f, t, 0.3, rng)
        else:
            w = (v - 0.30) / 0.70; f = np.zeros((H, W, 3), np.uint8)
            r = int(max(0, 4 * (1 - w) ** 2 * 6)); cv2.circle(f, (W // 2, H // 2), r, (255, 255, 255), -1, cv2.LINE_AA)
            f = cv2.GaussianBlur(f, (0, 0), 4 + 2 * (1 - w)); f = (f.astype(np.float32) * (1 - w) ** 1.2).astype(np.uint8)
        return f
    if ins:
        a, frm, dur = ins
        f = insert_frame(t, a, frm, dur)
        if zap: f = tv(f, t, 0.5, rng, zap)       # only the change of channel, in and out
        return f
    s = shot_at(t)
    f = scene(s, t)
    f = tv(f, t, level(t), rng, zap)
    f = osd(f, t, zap)
    return f


# ------------------------------------------------------------------ the sound of the set: the tape, and the snow of each change of channel
def noise_track(path, sr=48000):
    rng = np.random.default_rng(3); n = int(TOTAL * sr); y = np.zeros(n, np.float32)
    t = np.arange(n) / sr
    lvl = np.array([level(x) for x in np.arange(0, TOTAL, 0.1)], np.float32)
    env = np.interp(t, np.arange(0, TOTAL, 0.1), lvl)
    y += (rng.normal(0, 1, n) * (0.0015 + 0.006 * env)).astype(np.float32)        # the hiss of the tape
    y += (np.sin(2 * np.pi * 50 * t) * (0.001 + 0.004 * env)).astype(np.float32)  # the hum
    import soundfile as sf
    sf.write(path, y.clip(-0.6, 0.6), sr)


def work(rng_):
    a, b, part = rng_
    fn = os.path.join(OUT, "part%02d.mp4" % part)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(render(i).tobytes())
    p.stdin.close(); p.wait()
    return fn


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 5:                      # a few stills to look at: archive.py SRC FILM OUT still t1,t2,...
        for tt in sys.argv[5].split(","):
            cv2.imwrite(os.path.join(OUT, "still-%s.png" % tt), cv2.cvtColor(render(int(float(tt) * FPS)), cv2.COLOR_RGB2BGR))
        sys.exit(0)
    n = int(TOTAL * FPS); k = 8; edges = [round(n * j / k) for j in range(k + 1)]
    with Pool(4) as pool: parts = pool.map(work, [(edges[j], edges[j + 1], j) for j in range(k)])
    open(os.path.join(OUT, "list.txt"), "w").write("".join("file '%s'\n" % p for p in parts))
    noise_track(os.path.join(OUT, "tv-noise.wav"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"), "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video.mp4"), "-i", FILM, "-i", os.path.join(OUT, "tv-noise.wav"),
                    "-filter_complex", "[1:a]aresample=48000[a];[2:a]aresample=48000[n];[a][n]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[m]",
                    "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(OUT, "le-recommencement-archive.mp4")], check=True)
    print("ok", os.path.join(OUT, "le-recommencement-archive.mp4"))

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
import os, sys, subprocess, math, json
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, FILM, OUT = [os.path.abspath(a) for a in sys.argv[1:4]] if len(sys.argv) >= 4 else (None, None, None)
REAL = os.path.join(HERE, "..", "aiwa-real", "aiwa-real-720p.mp4")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# the sequences of the film (seconds), the three inserts of the last film (at, from, duration) and the end
SEQ = {"S1": (0.0, 21.95), "S2": (21.95, 38.86), "S3": (38.86, 54.49), "S4": (54.49, 73.5), "S5": (73.5, 106.72), "S6": (106.72, 155.01), "S7": (155.01, 185.96)}
INSERTS = [(93.5, 20.0, 13.0), (140.2, 3.0, 15.0), (167.1, 33.0, 19.0)]
TOTAL = 190.12
END_AT = 186.1   # the last insert ends here; the set goes off

# what each screen gives: boxes (x0, y0, x1, y1) in the 720 x 1600 screenshots
CROPS = {
    "home": {"full": None, "girl": (190, 640, 700, 1400), "chat": (20, 665, 335, 1210)},
    "projets": {"full": None, "ship": (180, 420, 700, 650), "card": (180, 660, 710, 1080)},
    "fichiers": {"full": None, "list": (250, 60, 665, 1120)},
    "wallet": {"full": None, "neuron": (190, 120, 700, 400), "card": (180, 415, 710, 1260)},
    "relation": {"full": None, "side": (550, 70, 705, 1390), "spheres": (140, 1230, 380, 1350), "text": (60, 830, 480, 1030)},
    "monde": {"full": None, "sphere": (30, 330, 700, 850), "bar": (20, 70, 700, 190)},
}

def shot(t0, img, crop, side="c", yaw=(-10, 10), zoom=(1.0, 1.1), tint=(1.0, 0.8, 1.0)):
    return dict(t0=t0, img=img, crop=crop, side=side, yaw=yaw, zoom=zoom, tint=tint)

# the cuts of each sequence: each one is a change of channel
SHOTS = [
    # S1 · the observation: calm, cold, the interference is light and comes back
    shot(0.0, "home", "girl", "r", (12, -4), (1.0, 1.12), (0.8, 0.9, 1.1)),
    shot(5.4, "home", "chat", "l", (-12, 6), (1.0, 1.10), (0.8, 0.9, 1.1)),
    shot(10.2, "fichiers", "list", "c", (8, -8), (1.0, 1.08), (0.8, 0.9, 1.1)),
    shot(15.0, "wallet", "neuron", "c", (-6, 6), (1.0, 1.15), (0.9, 0.9, 1.1)),
    shot(18.4, "projets", "ship", "c", (6, -6), (1.0, 1.12), (0.9, 0.9, 1.1)),
]
# S2 · the acceleration: cuts from 2.4 s to 0.3 s, then it stops dead
_t = 21.95; _d = 2.6; _k = 0
_seq2 = [("home", "full"), ("projets", "card"), ("fichiers", "list"), ("wallet", "card"), ("relation", "side"), ("monde", "sphere"), ("home", "girl"), ("projets", "full"), ("wallet", "neuron")]
while _t < 37.2:
    im, cr = _seq2[_k % len(_seq2)]
    SHOTS.append(shot(round(_t, 2), im, cr, ["l", "c", "r"][_k % 3], (-14 + 28 * (_k % 2), 14 - 28 * (_k % 2)), (1.0, 1.12), (1.0, 0.85, 1.0)))
    _t += _d; _d = max(0.28, _d * 0.78); _k += 1
SHOTS += [
    shot(37.2, "monde", "sphere", "c", (0, 0), (1.0, 1.0), (1.0, 0.7, 1.0)),      # it stops dead
    # S3 · she was there: almost still
    shot(38.86, "home", "girl", "c", (-4, 4), (1.0, 1.18), (0.9, 0.8, 1.1)),
    shot(46.6, "monde", "sphere", "c", (3, -3), (1.0, 1.2), (1.0, 0.7, 1.0)),
    # S4 · the new beginning: each time faster, pink
    shot(54.49, "wallet", "neuron", "c", (-8, 8), (1.0, 1.2), (1.1, 0.7, 1.0)),
    shot(61.0, "home", "girl", "l", (10, -10), (1.0, 1.15), (1.1, 0.7, 1.0)),
    shot(65.6, "monde", "sphere", "c", (-12, 12), (1.0, 1.2), (1.1, 0.7, 1.0)),
    shot(69.0, "relation", "spheres", "c", (8, -8), (1.0, 1.3), (1.1, 0.7, 1.0)),
    shot(71.4, "monde", "sphere", "c", (0, 0), (1.0, 1.25), (1.1, 0.7, 1.0)),
    # S5 · the revelation (then the insert at 93.5)
    shot(73.5, "monde", "full", "c", (-6, 6), (1.0, 1.1), (1.0, 0.8, 1.1)),
    shot(80.2, "relation", "full", "r", (10, -3), (1.0, 1.1), (1.0, 0.8, 1.1)),
    shot(86.8, "home", "full", "l", (-10, 4), (1.0, 1.1), (1.0, 0.8, 1.1)),
    # S6 · the prophecies: a recruitment, a sale, the economy (then the insert at 140.2)
    shot(106.72, "projets", "full", "c", (-8, 8), (1.0, 1.1), (1.0, 0.85, 0.9)),
    shot(112.5, "relation", "side", "l", (10, -10), (1.0, 1.12), (1.0, 0.85, 0.9)),
    shot(118.6, "fichiers", "full", "r", (-6, 6), (1.0, 1.08), (1.0, 0.85, 0.9)),
    shot(124.4, "wallet", "card", "c", (6, -6), (1.0, 1.1), (1.0, 0.85, 0.9)),
    shot(130.2, "home", "chat", "r", (-10, 10), (1.0, 1.12), (1.0, 0.85, 0.9)),
    shot(135.4, "monde", "sphere", "c", (0, 0), (1.0, 1.2), (1.0, 0.85, 0.9)),
    # S7 · the new universe (then the insert at 167.1)
    shot(155.4, "monde", "sphere", "c", (-6, 6), (1.0, 1.2), (0.9, 0.9, 1.1)),
    shot(160.6, "home", "girl", "c", (5, -5), (1.0, 1.18), (0.9, 0.9, 1.1)),
]
SHOTS.sort(key=lambda s: s["t0"])
# the changes of channel: at every cut, and around the inserts (in, out); the middle of each
ZAPS = [s["t0"] for s in SHOTS[1:]] + [INSERTS[0][0], INSERTS[0][0] + INSERTS[0][2], INSERTS[1][0], INSERTS[1][0] + INSERTS[1][2], INSERTS[2][0]]
ZAPS += [63.1, 66.8, 70.2]   # extra, in the fourth sequence (the new beginning breaks and forms again)
ZAPS = sorted(set(round(z, 2) for z in ZAPS))
ZAP_BEFORE, ZAP_AFTER = 0.22, 0.34


def level(t):
    """How much the set is disturbed, 0..1, at the time t: it follows the sequences, comes and goes slowly, and has short bursts."""
    base = 0.28
    for name, (a, b) in SEQ.items():
        if a <= t < b:
            u = (t - a) / (b - a)
            base = {"S1": 0.22 + 0.1 * u, "S2": 0.4 + 0.55 * u, "S3": 0.1 + 0.05 * math.sin(u * 6), "S4": 0.3 + 0.5 * u, "S5": 0.18, "S6": 0.4, "S7": 0.28 - 0.15 * u}[name]
    slow = 0.12 * math.sin(t * 0.9) + 0.08 * math.sin(t * 2.3 + 1.0)
    burst = max(0.0, math.sin(t * 7.1)) ** 24 * 0.5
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
        im = cv2.imread(os.path.join(SRC, name + ".jpg"))
        _cache[name] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _cache[name]

def panel_of(s, scale=1.0):
    key = ("panel", s["img"], s["crop"], scale)
    if key not in _cache:
        full = load(s["img"]); box = CROPS[s["img"]][s["crop"]]
        p = full if box is None else full[box[1]:box[3], box[0]:box[2]]
        ph, pw = p.shape[:2]
        k = scale * (min(W * 0.66 / pw, H * 0.88 / ph) if pw > ph else min(W * 0.55 / pw, H * 0.94 / ph))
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
        box = CROPS[s["img"]][s["crop"]]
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
    u = float(np.clip((t - s["t0"]) / max(0.2, next_t0(s) - s["t0"]), 0, 1))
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
    if s["side"] != "c":
        ghost = dict(s, crop="full", img={"home": "relation", "projets": "monde", "fichiers": "wallet", "wallet": "projets", "relation": "home", "monde": "fichiers"}[s["img"]])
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
    """The writing of the set: the channel, the counter of the tape."""
    ch = "03"
    if zap:
        z = zap[0]; ch = "%02d" % (3 + int(abs(z * 7.3)) % 9)
    if zap and 0.30 < zap[1] < 0.9 or (int(t * 2) % 7 == 0 and False):
        f = text(f, "CH " + ch, (W - 190, 38), 40, (90, 255, 110))
    else:
        f = text(f, "AV 1", (W - 150, 38), 30, (90, 255, 110), glow=False) if (int(t) % 9) < 2 else f
    sec = t % 86400; hh, mm, ss, ff = int(sec // 3600), int(sec // 60 % 60), int(sec % 60), int((sec % 1) * 24)
    f = text(f, "\u25b6 PLAY", (60, H - 96), 30, (225, 235, 255), glow=False)
    f = text(f, "%02d:%02d:%02d:%02d" % (hh, mm, ss, ff), (60, H - 58), 24, (225, 235, 255), glow=False)
    return f

_real = {}
def insert_frame(t, at, frm, dur):
    key = (at,)
    if key not in _real:
        cap = cv2.VideoCapture(REAL); _real[key] = cap
    cap = _real[key]; cap.set(cv2.CAP_PROP_POS_MSEC, (frm + (t - at)) * 1000.0)
    ok, im = cap.read()
    if not ok: return np.zeros((H, W, 3), np.uint8)
    return cv2.cvtColor(cv2.resize(im, (W, H)), cv2.COLOR_BGR2RGB)


def render(i):
    t = i / FPS
    rng = np.random.default_rng(i * 7919 + 13)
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
    y += (rng.normal(0, 1, n) * (0.004 + 0.018 * env)).astype(np.float32)        # the hiss of the tape
    y += (np.sin(2 * np.pi * 50 * t) * (0.002 + 0.010 * env)).astype(np.float32)  # the hum
    for z in ZAPS:
        i0 = int((z - ZAP_BEFORE + 0.06) * sr); L = int(0.26 * sr)
        if i0 + L > n: continue
        e = np.hanning(L).astype(np.float32) ** 0.6
        y[i0:i0 + L] += (rng.normal(0, 1, L) * 0.11 * e).astype(np.float32)
        y[i0:i0 + L] += (np.sin(2 * np.pi * (900 + 400 * np.sin(np.linspace(0, 6, L))) * np.arange(L) / sr) * 0.03 * e).astype(np.float32)
    import soundfile as sf
    sf.write(path, y.clip(-0.6, 0.6), sr)


def work(rng_):
    a, b, part = rng_
    fn = os.path.join(OUT, "part%02d.mp4" % part)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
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
                    "-filter_complex", "[1:a]aresample=48000[a];[2:a]aresample=48000[n];[a][n]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=0[m]",
                    "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(OUT, "le-recommencement-archive.mp4")], check=True)
    print("ok", os.path.join(OUT, "le-recommencement-archive.mp4"))

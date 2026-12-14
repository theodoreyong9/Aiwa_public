"""Cuts the picture into the layers that the animation moves: the character, the tentacles of light, the background without them, and the lights (the red of the visor, the cyan triangle).
python3.13 prep.py   (needs numpy, opencv, pillow, rembg; the model is downloaded once by rembg)"""
import numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
W, H = 1080, 1620
src = Image.open('src/hero.jpg').convert('RGB')
# a clean enlargement: the picture is small (493 x 740), so it is enlarged once, sharpened a little, and every layer comes from this one
big = cv2.resize(np.asarray(src), (W, H), interpolation=cv2.INTER_LANCZOS4)
blur = cv2.GaussianBlur(big, (0, 0), 1.6); big = np.clip(big.astype(np.float32) * 1.5 - blur.astype(np.float32) * 0.5, 0, 255).astype(np.uint8)
m = np.asarray(remove(src, session=new_session('isnet-general-use'), only_mask=True))
m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
m = np.clip((m - 0.18) / 0.62, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.2)             # the edge of the character
hsv = cv2.cvtColor(big, cv2.COLOR_RGB2HSV).astype(np.float32); h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
blue = ((h > 180) & (h < 230) & (s > 0.35) & (v > 0.35)).astype(np.float32)
core = cv2.erode((m > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)       # inside the body: the blue panels stay on the suit
tent = np.clip(blue * (1 - core), 0, 1)
# only the long thin shapes are tentacles: small specks of the wall are dropped
n, lab, stats, _ = cv2.connectedComponentsWithStats((tent > 0.5).astype(np.uint8), connectivity=8)
keep = np.zeros_like(tent)
for i in range(1, n):
    x, y, w_, h_, area = stats[i]
    if area >= 260 and max(w_, h_) >= 40 and float(s[lab == i].mean()) > 0.52: keep[lab == i] = 1
keep = keep * (s > 0.46)                                                       # inside the shape, only the saturated part: the grey of the wall stays out
tent = cv2.dilate(keep, np.ones((5, 5), np.uint8)); tent = cv2.GaussianBlur(tent, (0, 0), 1.6)
tent = np.clip(tent * 1.15, 0, 1) * (1 - 0.0 * m)
# the background: the character and the tentacles are taken out and the place is filled in from around, then softened (depth of field)
hole = np.clip(np.maximum(m, tent), 0, 1); hole = cv2.dilate((hole > 0.05).astype(np.uint8), np.ones((15, 15), np.uint8))
small = cv2.resize(big, (W // 3, H // 3)); hs = cv2.resize(hole, (W // 3, H // 3), interpolation=cv2.INTER_NEAREST)
fill = cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA); fill = cv2.resize(fill, (W, H), interpolation=cv2.INTER_CUBIC)
for _ in range(3): fill = cv2.GaussianBlur(fill, (0, 0), 14)
bg = big.copy().astype(np.float32); hole_soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 6)[..., None]
bg = bg * (1 - hole_soft) + fill.astype(np.float32) * hole_soft
bg = cv2.GaussianBlur(bg, (0, 0), 3.0)                                                       # the place behind is out of focus
# the lights of the character
red = (((h < 14) | (h > 340)) & (s > 0.55) & (v > 0.55)).astype(np.float32) * m
cyan = ((h > 165) & (h < 200) & (s > 0.35) & (v > 0.75)).astype(np.float32) * (m > 0.5)
red = cv2.GaussianBlur(red, (0, 0), 1.2); cyan = cv2.GaussianBlur(cyan, (0, 0), 1.2)
def rgba(rgb, a): return Image.fromarray(np.dstack([rgb, np.clip(a * 255, 0, 255).astype(np.uint8)]), 'RGBA')
rgba(big, m).save('src/char.png'); rgba(big, tent).save('src/tent.png'); Image.fromarray(bg.astype(np.uint8)).save('src/bg.jpg', quality=92)
rgba(np.dstack([np.full((H, W), 255, np.uint8), (big[..., 1] * 0.45).astype(np.uint8), (big[..., 2] * 0.4).astype(np.uint8)]), red).save('src/red.png')
rgba(np.dstack([(big[..., 0] * 0.4).astype(np.uint8), np.full((H, W), 235, np.uint8), np.full((H, W), 255, np.uint8)]), cyan).save('src/cyan.png')
Image.fromarray((m * 255).astype(np.uint8)).save('src/matte.png')
print('layers ok', float(m.mean()), float(tent.mean()), float(red.mean()), float(cyan.mean()))

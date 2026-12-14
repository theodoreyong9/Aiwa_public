"""The three characters of the Manga face (Aiwa, Soldier, Angel), each cut in three layers for the application:
bg.webp (the place, without the character, softened), char.webp (the character, with an alpha edge), glow.webp (the lights of the suit: the saturated bright parts, drawn added and pulsed).
python3.13 prep_manga.py <aiwa.png> <soldier.jpg> <angel.jpg> <out-dir>   (needs numpy, opencv, pillow, rembg)"""
import sys, os, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
W, H = 720, 1080
ses = new_session('isnet-general-use')
for name, path in zip(['aiwa', 'soldier', 'angel'], sys.argv[1:4]):
    src = Image.open(path).convert('RGB')
    big = np.asarray(src.resize((W, H), Image.LANCZOS))
    m = np.asarray(remove(src, session=ses, only_mask=True)); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    m = np.clip((m - 0.15) / 0.65, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.0)
    hole = cv2.dilate((m > 0.05).astype(np.uint8), np.ones((13, 13), np.uint8))
    sm = cv2.resize(big, (W // 3, H // 3)); hs = cv2.resize(hole, (W // 3, H // 3), interpolation=cv2.INTER_NEAREST)
    fill = cv2.resize(cv2.inpaint(sm, hs, 9, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
    fill = cv2.GaussianBlur(fill, (0, 0), 7)
    bg = np.where(hole[..., None] > 0, fill, cv2.GaussianBlur(big, (0, 0), 4)).astype(np.uint8)
    hsv = cv2.cvtColor(big, cv2.COLOR_RGB2HSV).astype(np.float32); s, v = hsv[..., 1] / 255, hsv[..., 2] / 255
    g = np.clip((s - 0.45) / 0.25, 0, 1) * np.clip((v - 0.62) / 0.25, 0, 1) * (m > 0.5)
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.2)
    glow = np.dstack([big, (g * 255).astype(np.uint8)])
    char = np.dstack([big, (m * 255).astype(np.uint8)])
    d = os.path.join(sys.argv[4], name); os.makedirs(d, exist_ok=True)
    Image.fromarray(bg).save(d + '/bg.webp', quality=82); Image.fromarray(char, 'RGBA').save(d + '/char.webp', quality=88, method=6); Image.fromarray(glow, 'RGBA').save(d + '/glow.webp', quality=80)
    print(name, [os.path.getsize(f'{d}/{x}.webp') // 1024 for x in ('bg', 'char', 'glow')], 'KB', 'glow px', int((g > .3).sum()))

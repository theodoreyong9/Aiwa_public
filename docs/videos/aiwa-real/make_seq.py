"""Turns the rendered frames of a 3D shot into the image sequence that the application and the site play: RGBA webp, 640x360, the black ground made transparent (the orbs only, their light and their sealed contexts).
python3 make_seq.py shots3d/campaign out-dir [count]     (default 30 images, taken evenly from the frames)"""
import sys, os, glob, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
count = int(sys.argv[3]) if len(sys.argv) > 3 else 30
frames = sorted(glob.glob(os.path.join(src, '*.png')))
os.makedirs(out, exist_ok=True)
pick = [frames[round(i * (len(frames) - 1) / (count - 1))] for i in range(count)]
for i, path in enumerate(pick):
    rgb = np.asarray(Image.open(path).convert('RGB').resize((640, 360), Image.LANCZOS)).astype(np.float32) / 255
    peak = rgb.max(axis=2)
    # the ground is a dark grey in the render: what is not clearly lighter than it is taken away; the light of the orbs stays, with its soft edge
    alpha = np.clip((peak - 0.36) / 0.34, 0, 1)
    colour = np.where(alpha[..., None] > 0.02, np.clip(rgb / np.maximum(alpha[..., None], 0.2), 0, 1), 0)
    Image.fromarray(np.dstack([(colour * 255).astype(np.uint8), (alpha * 255).astype(np.uint8)]), 'RGBA').save(os.path.join(out, '%02d.webp' % i), quality=80, method=6)
print(len(pick), 'images in', out)

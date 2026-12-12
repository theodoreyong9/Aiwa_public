"""Tracks the bright points (the lights of the cities) of a real footage, many at once, with pyramidal Lucas-Kanade optical flow and a forward-backward check:
a point is followed as long as it can be, new ones are seeded where the lights are every half second, and the result is a list of tracks (first frame + one position per frame).
  python3.13 track_points.py footage.webm start seconds out.json [--max 60] [--spacing 70] [--thr 190]
Honest limit: it follows light, not meaning; nothing is recognised, a track can slide on a moving cloud and is dropped when the check fails."""
import sys, json, cv2, numpy as np
src, start, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
opt = dict(zip(sys.argv[5::2], sys.argv[6::2]))
MAXP, SP, THR = int(opt.get('--max', 60)), int(opt.get('--spacing', 70)), int(opt.get('--thr', 190))
cap = cv2.VideoCapture(src); fps = 30.0
cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
frames = []
src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
n = int(round(dur * fps)); t = 0.0; last = None
# resample to 30 images a second by taking the nearest decoded image
decoded = []
while True:
    ok, im = cap.read()
    if not ok or len(decoded) > dur * src_fps + 3: break
    decoded.append(im)
for i in range(n):
    frames.append(decoded[min(len(decoded) - 1, int(round(i * src_fps / fps)))])
H, W = frames[0].shape[:2]; sx, sy = 1920.0 / W, 1080.0 / H
gray = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.2) for f in frames]
lk = dict(winSize=(31, 31), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
tracks = []; live = []
def seed(i):
    g = gray[i]; mask = np.full(g.shape, 255, np.uint8)
    for k in live: cv2.circle(mask, tuple(int(v) for v in tracks[k]['xy'][-1]), SP, 0, -1)
    mask[g < THR] = 0
    pts = cv2.goodFeaturesToTrack(g, maxCorners=MAXP, qualityLevel=0.05, minDistance=SP, mask=mask)
    if pts is None: return
    for p in pts.reshape(-1, 2):
        if len(live) >= MAXP: break
        tracks.append({'f0': i, 'xy': [[float(p[0]), float(p[1])]], 'b': float(g[int(p[1]), int(p[0])])}); live.append(len(tracks) - 1)
for i in range(n - 1):
    if i % 15 == 0: seed(i)
    if not live: continue
    p0 = np.array([tracks[k]['xy'][-1] for k in live], np.float32).reshape(-1, 1, 2)
    p1, st, er = cv2.calcOpticalFlowPyrLK(gray[i], gray[i + 1], p0, None, **lk)
    p0r, st2, _ = cv2.calcOpticalFlowPyrLK(gray[i + 1], gray[i], p1, None, **lk)
    keep = []
    for j, k in enumerate(live):
        ok = st[j][0] == 1 and st2[j][0] == 1 and np.linalg.norm(p0[j] - p0r[j]) < 1.5 and 0 <= p1[j][0][0] < W and 0 <= p1[j][0][1] < H and gray[i + 1][int(p1[j][0][1]), int(p1[j][0][0])] > THR * 0.45
        if ok: tracks[k]['xy'].append([float(p1[j][0][0]), float(p1[j][0][1])]); keep.append(k)
    live = keep
res = [{'f0': t_['f0'], 'b': t_['b'], 'xy': [[round(x * sx, 1), round(y * sy, 1)] for x, y in t_['xy']]} for t_ in tracks if len(t_['xy']) >= 20]
json.dump({'fps': fps, 'frames': n, 'tracks': res}, open(out, 'w'))
print(len(tracks), 'seeded,', len(res), 'kept (20 images or more); longest', max(len(t_['xy']) for t_ in res) if res else 0)

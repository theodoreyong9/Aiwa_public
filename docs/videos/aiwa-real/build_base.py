"""The base pictures of the scenes that are not drawn by the page, as numbered JPEGs at 1920x1080 and 30 images a second: base/<scene>/00000.jpg …
 - the 3D shots (shots3d/<shot>/, rendered at 12 a second by shots.py) are brought to 30 with motion-compensated interpolation;
 - the two real footages (footage/, NASA public domain and a CC BY night view of Chicago) are cut, graded to the palette of the film, and the tracks of their lights (track_points.py) are drawn by the page over them.
  python3 build_base.py hook give aiwa want each os"""
import subprocess, sys, os, shutil
SC = {'hook': 0, 'recruit': 5.0847, 'sell': 12.2034, 'notbot': 19.322, 'each': 23.3898, 'want': 30.5085, 'give': 34.5763, 'ctx': 38.6441, 'os': 41.6949, 'aiwa': 47.7966, 'free': 51.8644}
order = list(SC)
def nframes(name):
    i = order.index(name); nxt = SC[order[i + 1]] if i + 1 < len(order) else 58.983
    return round(nxt * 30) - round(SC[name] * 30) + 3
GRADE_EARTH = 'eq=contrast=1.1:saturation=1.08:gamma=0.92,colorbalance=rm=.02:bm=.07:bs=.05:rs=.02'
GRADE_NIGHT = 'eq=contrast=1.25:brightness=0.03:gamma=0.9,colorbalance=bs=.07:bm=.04:rs=.02'
for name in sys.argv[1:]:
    out = f'base/{name}'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    n = nframes(name)
    if name in ('hook', 'give', 'aiwa', 'want'):
        mi = "mi_mode=mci:mc_mode=aobmc:vsbmc=1:me_mode=bidir" if name in ("hook", "aiwa") else "mi_mode=blend"
        vf = f"minterpolate=fps=30:{mi},scale=1920:1080:flags=lanczos,curves=all='0/0 0.36/0 0.64/0.56 1/1',eq=saturation=1.25"
        cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '12', '-i', f'shots3d/{name}/%05d.png', '-vf', vf, '-frames:v', str(n), '-q:v', '2', f'{out}/%05d.jpg']
    else:
        src, ss, g = ('footage/iss-city-night.webm', 4.0, GRADE_EARTH) if name == 'each' else ('footage/chicago-night.webm', 3.0, GRADE_NIGHT)
        cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', f'fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{g}', '-frames:v', str(n), '-q:v', '2', f'{out}/%05d.jpg']
    r = subprocess.run(cmd, capture_output=True, text=True); print(name, n, 'frames', r.returncode, r.stderr[-200:])

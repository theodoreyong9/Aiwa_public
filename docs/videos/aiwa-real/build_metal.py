"""The base pictures of the scenes made by metal.py: numbered JPEGs at 1920x1080 and 30 images a second (the shots are rendered at 12 and brought to 30 with motion-compensated interpolation), graded
like the rest of the film. The last picture is held when the scene lasts longer than the shot.
  python3 build_metal.py [shots3d-dir]      -> aiwa-real/base-metal/<scene>/ and ../aiwa-dystopie/base-dys/<shot>/"""
import subprocess, sys, os, shutil
SRC = sys.argv[1] if len(sys.argv) > 1 else 'metal3d'
HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = {'logo': ('meet', 84), 'hook': ('hook', 155), 'sell': ('sell', 217), 'each': ('each', 217), 'want': ('want', 125), 'give': ('give', 125), 'aiwa': ('aiwa', 125)}
OPENING = {'interface': 30, 'direct': 34, 'vanish': 28, 'itself': 32, 'server': 60, 'inference': 24, 'unpredictable': 20}
for shot, (scene, n) in SCENES.items():
    out = os.path.join(HERE, 'base-metal', scene)
    todo = [(shot, scene, n, out)]
    for shot, scene, n, out in todo:
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        vf = f"minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1:me_mode=bidir,scale=1920:1080:flags=lanczos,curves=all='0/0 0.34/0 0.64/0.56 1/1',eq=saturation=1.15,tpad=stop=60:stop_mode=clone"
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '12', '-i', f'{SRC}/{shot}/%05d.png', '-vf', vf, '-frames:v', str(n), '-q:v', '2', f'{out}/%05d.jpg'], capture_output=True, text=True)
        print(shot, '->', scene, n, r.returncode, r.stderr[-100:])
for shot, fr in OPENING.items():
    out = os.path.join(HERE, '..', 'aiwa-dystopie', 'base-dys', shot); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); n = round(fr / 12 * 30) + 3
    vf = f"minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1:me_mode=bidir,scale=1920:1080:flags=lanczos,curves=all='0/0 0.34/0 0.64/0.56 1/1',eq=saturation=1.15,tpad=stop=60:stop_mode=clone"
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '12', '-i', f'{SRC}/{shot}/%05d.png', '-vf', vf, '-frames:v', str(n + 30), '-q:v', '2', f'{out}/%05d.jpg'], capture_output=True, text=True)
    print(shot, n + 30, r.returncode, r.stderr[-100:])

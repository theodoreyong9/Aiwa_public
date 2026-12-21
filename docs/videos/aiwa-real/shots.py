"""The real 3D shots of the film (Blender, headless, CPU), written for this film with the functions of video-kit/shots/blender/kit.py.
  python3.13 shots.py -- --shot hook|give|aiwa|want --out shots3d/hook --width 1280 --height 720 --samples 24 [--still 40]
Every shot is rendered at 12 images a second (`--frames` is that count) and brought to 30 afterwards. The orbs are the AIs (one colour per person), the cube with a keyhole is a sealed context,
the ring is the rights, the card is the result: drawings of the mechanism in real light, not captures of anything."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit

PINK, VIOLET, CYAN, GOLD = '#f47bcb', '#8b50d8', '#55d9ed', '#ffc46e'
HERE = os.path.dirname(os.path.abspath(__file__))
HDR = os.path.join(HERE, 'assets/hdri/monochrome_studio_03_1k.hdr')
shot = kit.args('shot', 'hook')
FRAMES = {'hook': 61, 'give': 49, 'aiwa': 49, 'aiwaloop': 150, 'want': 49, 'recruit': 86, 'sell': 86, 'notbot': 49, 'each': 86, 'campaign': 86, 'recruitc': 86, 'interface': 30, 'direct': 34, 'vanish': 28, 'itself': 32, 'server': 60, 'inference': 24, 'unpredictable': 20, 'science': 30, 'economy': 26, 'amplify': 26}[shot]


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def span(f, a, b): return ease((f - a) / max(1e-6, b - a))


def orb(name, loc, radius, color, ign=1.0, phase=0.0):
    """An AI: a glossy sphere with a coat, thin glowing waves that run on it, and a value `ign` that lights it (animated by the caller)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=96, ring_count=48, location=loc); o = bpy.context.active_object; o.name = name
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes['Principled BSDF']; col = kit.rgba(color)
    p.inputs['Base Color'].default_value = tuple(c * 0.55 for c in col[:3]) + (1.0,); p.inputs['Roughness'].default_value = 0.22; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.03
    p.inputs['Emission Color'].default_value = col
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = 2.6 / radius; wv.inputs['Distortion'].default_value = 3.2; wv.inputs['Detail'].default_value = 1.0; wv.inputs['Detail Scale'].default_value = 0.8
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.46; ramp.color_ramp.elements[1].position = 0.52
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    base = nt.nodes.new('ShaderNodeValue'); base.outputs[0].default_value = 0.35; iv = nt.nodes.new('ShaderNodeValue'); iv.name = 'ign'; iv.outputs[0].default_value = ign
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(ramp.outputs['Color'], mul.inputs[0]); nt.links.new(iv.outputs[0], mul.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; nt.links.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.7
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(mul2.outputs[0], add.inputs[0]); add.inputs[1].default_value = 0.0; sc = nt.nodes.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; nt.links.new(iv.outputs[0], sc.inputs[0]); sc.inputs[1].default_value = 0.1; nt.links.new(sc.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], p.inputs['Emission Strength'])
    o.data.materials.append(m); o['wave'] = wv.name; o['mat'] = m.name
    wv.inputs['Phase Offset'].default_value = phase
    return o


def set_ign(o, f, v):
    m = bpy.data.materials[o['mat']]; n = m.node_tree.nodes['ign'].outputs[0]; n.default_value = v; n.keyframe_insert('default_value', frame=f)


def spin_waves(o, frames, turns=1.0):
    wv = bpy.data.materials[o['mat']].node_tree.nodes[o['wave']].inputs['Phase Offset']
    for f in range(0, frames, max(1, frames // 6)):
        wv.default_value = turns * 6.283 * f / frames; wv.keyframe_insert('default_value', frame=f)
    wv.default_value = turns * 6.283; wv.keyframe_insert('default_value', frame=frames - 1)


def key(o, f, loc=None, scale=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)


def packet(name, loc, size, color):
    """A sealed context: a bevelled cube of the colour of its owner, with a keyhole on the face that looks at the camera."""
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc); o = bpy.context.active_object; o.name = name
    b = o.modifiers.new('b', 'BEVEL'); b.width = size * 0.16; b.segments = 6; bpy.ops.object.shade_smooth()
    o.data.materials.append(kit.material(name, color, metallic=0.0, rough=0.22, emit=color, emit_strength=0.9))
    dark = kit.material(name + 'k', '#07050d', rough=0.4)
    bpy.ops.mesh.primitive_cylinder_add(radius=size * 0.1, depth=size * 0.06, location=(0, -size * 0.5, size * 0.06), rotation=(math.pi / 2, 0, 0)); k1 = bpy.context.active_object
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -size * 0.5, -size * 0.1)); k2 = bpy.context.active_object; k2.scale = (size * 0.07, size * 0.06, size * 0.22)
    for k in (k1, k2): k.data.materials.append(dark); k.parent = o
    return o


def ring(name, loc, radius, thick, color, strength=3.0, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thick, major_segments=96, minor_segments=16, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(kit.material(name, color, emit=color, emit_strength=strength)); bpy.ops.object.shade_smooth(); return o


def stage(floor_z=-1.0, strength=0.16):
    kit.reset(samples=kit.args('samples', 24, int), fps=12)
    kit.hdri(HDR, strength=strength, rotation=0.6, visible=False, backdrop='#06040c')
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, floor_z)); fl = bpy.context.active_object; fm = kit.material('floor', '#020106', metallic=0.0, rough=0.1); fm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.28; fl.data.materials.append(fm)
    bpy.context.scene.cycles.use_adaptive_sampling = True


def accent(loc, color, energy=900, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def cam_at(target_loc, loc_a, loc_b, frames, lens=50, fstop=2.2, look=None):
    bpy.ops.object.empty_add(location=target_loc); t = bpy.context.active_object; t.name = 'target'
    cam = kit.camera(lens=lens, target=t, fstop=fstop)
    for f in range(frames):
        e = ease(f / max(1, frames - 1)); cam.location = tuple(lerp(a, b, e) for a, b in zip(loc_a, loc_b)); cam.keyframe_insert('location', frame=f)
    return cam, t


if shot == 'hook':
    stage(floor_z=-1.25)
    o = orb('ai', (0, 0, 0), 1.0, PINK, ign=0.0)
    for f, v in [(0, 0.0), (29, 0.0), (33, 3.0), (41, 1.0), (60, 1.15)]: set_ign(o, f, v)
    for f, s in [(0, 0.55), (29, 0.55), (36, 1.12), (44, 1.0), (60, 1.04)]: key(o, f, scale=s)
    spin_waves(o, FRAMES, 1.0)
    accent((-3, -3, 2.5), PINK, 500); accent((3.5, -2, 1.5), CYAN, 380)
    cam_at((0, 0, 0), (0, -9.0, 0.7), (0, -7.0, 0.3), FRAMES, lens=48, fstop=1.8)
elif shot == 'give':
    stage(floor_z=-1.1)
    a = orb('a', (-3.6, 0, 0.2), 0.8, PINK, ign=1.0); b = orb('b', (3.6, 0, 0.2), 0.8, CYAN, ign=1.0, phase=2.0)
    spin_waves(a, FRAMES, 1.0); spin_waves(b, FRAMES, -1.0)
    pk = packet('pk', (-2.6, 0, 0.2), 0.62, PINK)
    # the context leaves A, the rights close on it, the result comes back from B
    for f, x, z, s in [(0, -2.6, 0.2, 0.01), (5, -2.6, 0.2, 1.0), (13, 0.0, 0.95, 1.0), (20, 0.0, 0.2, 1.0), (28, 0.0, 0.2, 1.0), (33, 3.1, 0.2, 0.01)]:
        key(pk, f, loc=(x, 0, z), scale=s)
    for f in range(0, 34): pk.rotation_euler = (0, 0, math.radians(18 * math.sin(f / 5.0))); pk.keyframe_insert('rotation_euler', frame=f)
    rg = ring('rg', (0, 0, 0.2), 0.62, 0.028, GOLD, 4.0); rg2 = ring('rg2', (0, 0, 0.2), 0.78, 0.014, GOLD, 2.5)
    for r in (rg, rg2):
        for f, s in [(0, 0.01), (19, 0.01), (25, 1.0), (33, 1.0), (36, 0.01)]: key(r, f, scale=s)
        for f in range(0, FRAMES, 4): r.rotation_euler = (math.pi / 2 + 0.2 * math.sin(f / 5.0), 0, f * 0.05); r.keyframe_insert('rotation_euler', frame=f)
    # the result: a white card with lines and a cyan seal
    bpy.ops.mesh.primitive_cube_add(size=1, location=(3.1, 0, 0.2)); cd = bpy.context.active_object; cd.scale = (0.5, 0.05, 0.66); cd.name = 'card'
    bv = cd.modifiers.new('b', 'BEVEL'); bv.width = 0.03; bv.segments = 4
    cd.data.materials.append(kit.material('card', '#f4efe6', rough=0.5, emit='#f4efe6', emit_strength=0.35))
    for i, w in enumerate([0.8, 0.8, 0.8, 0.55]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.1 * (1 - w) * 0.5, -0.03, 0.2 - 0.02 + (0.18 - 0.11 * i) * 1.0)); l = bpy.context.active_object
        l.scale = (0.34 * w, 0.01, 0.028); l.data.materials.append(kit.material('ln', '#1a1426', rough=0.6)); l.parent = cd; l.location = (-0.0, -0.55, 0.25 - 0.14 * i); l.scale = (0.7 * w, 0.02, 0.05)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0, -0.6, -0.27)); sd = bpy.context.active_object; sd.data.materials.append(kit.material('seal', CYAN, emit=CYAN, emit_strength=6)); sd.parent = cd; sd.location = (0.28, -0.6, -0.3)
    for f, x, s in [(0, 3.1, 0.01), (35, 3.1, 0.01), (37, 3.0, 1.0), (47, -2.5, 1.0), (48, -2.5, 0.01)]:
        key(cd, f, loc=(x, 0, 0.2), scale=s if False else (s * 1.0, s * 1.0, s * 1.0))
    kit.signal((-2.9, 0, 0.1), (2.9, 0, 0.1), color=PINK, count=18, size=0.035, cycles=1.0, frames=34, strength=8)
    accent((-2, -3.5, 2.5), GOLD, 420); accent((3.5, -3, 1.5), CYAN, 300)
    cam_at((0, 0, 0.2), (-1.3, -8.6, 1.0), (1.0, -8.0, 0.55), FRAMES, lens=40, fstop=3.2)
elif shot in ('aiwa', 'aiwaloop'):
    # `aiwaloop`: the same sphere and its three satellites in a loop that only goes forward (each satellite makes one turn in the 150 images, the waves of the sphere one turn too), with a still camera: the sequence of the page of the agent, much slower at the same number of images a second
    slow = shot == 'aiwaloop'
    stage(floor_z=-1.35)
    big = orb('big', (0, 0, 0), 1.25, VIOLET, ign=1.2)
    if slow:
        wv = bpy.data.materials[big['mat']].node_tree.nodes[big['wave']].inputs['Phase Offset']
        for f in range(FRAMES):
            wv.default_value = 6.2832 * f / FRAMES; wv.keyframe_insert('default_value', frame=f)
    else:
        spin_waves(big, FRAMES, 1.0)
    sats = []
    for i, (c, r_, ph, al) in enumerate([(PINK, 2.1, 0.0, 22), (CYAN, 2.75, 2.1, 14), (GOLD, 3.4, 4.2, 30)]):
        sm = orb('s%d' % i, (r_, 0, 0), 0.24, c, ign=1.0, phase=i); sats.append((sm, r_, ph, math.radians(al)))
        ring('orb%d' % i, (0, 0, 0), r_, 0.009, c, 1.6, rot=(math.radians(al), 0, 0))
    for f in range(FRAMES):
        for sm, r_, ph, al in sats:
            a = ph + (6.2832 * f / FRAMES if slow else f * 0.11 / (r_ / 2.1))
            sm.location = (math.cos(a) * r_, math.sin(a) * r_ * math.cos(al), math.sin(a) * r_ * math.sin(al)); sm.keyframe_insert('location', frame=f)
    accent((-3, -3, 3), PINK, 650); accent((3.5, -2.5, 1.0), CYAN, 420)
    cam_at((0, 0, 0), (0, -9.4, 1.1), (0, -9.4, 1.1), FRAMES, lens=42, fstop=2.0) if slow else cam_at((0, 0, 0), (0, -10.5, 1.6), (0, -8.4, 0.6), FRAMES, lens=42, fstop=2.0)
elif shot == 'want':
    stage(floor_z=-0.95)
    # four short shots in one scene, cut by the film: meet (0-11), build (12-21), negotiate (22-31), collaborate (32-48). Each part has its own props, hidden in the others.
    parts = {}
    def hide(objs, f0, f1):
        for o in [x for y in objs for x in (y, *y.children_recursive)]:
            for f, hv in [(max(0, f0 - 1), True), (f0, False), (f1, False), (min(FRAMES - 1, f1 + 1), True)]:
                o.hide_render = hv; o.keyframe_insert('hide_render', frame=f)
    # meet
    m1 = orb('m1', (-3, 0, 0), 0.85, PINK); m2 = orb('m2', (3, 0, 0), 0.85, CYAN, phase=2)
    for f, x in [(0, 3.0), (10, 0.95)]:
        key(m1, f, loc=(-x, 0, 0)); key(m2, f, loc=(x, 0, 0))
    hide([m1, m2], 0, 11)
    # build
    cubes = []
    pos = [(-1.0, 0, -0.55), (0.0, 0, -0.55), (1.0, 0, -0.55), (-0.5, 0, 0.45), (0.5, 0, 0.45), (0.0, 0, 1.45)]
    for i, (x, y, z) in enumerate(pos):
        c = packet('c%d' % i, (x, y, z), 0.9, [GOLD, PINK, CYAN, VIOLET, GOLD, PINK][i]); cubes.append(c)
        f0 = 12 + i
        key(c, f0 - 1, loc=(x, y, z + 3.2), scale=0.01); key(c, f0, loc=(x, y, z + 3.2), scale=1.0); key(c, f0 + 4, loc=(x, y, z), scale=1.0)
    hide(cubes, 12, 21)
    # negotiate
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); bm = bpy.context.active_object; bm.scale = (4.4, 0.12, 0.1); bm.data.materials.append(kit.material('beam', '#f4efe6', metallic=0.7, rough=0.25))
    bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.04, depth=1.4, location=(0, 0, -0.75)); fu = bpy.context.active_object; fu.data.materials.append(kit.material('fulcrum', '#f4efe6', metallic=0.7, rough=0.25))
    n1 = orb('n1', (-2.0, 0, 0.6), 0.52, PINK); n2 = orb('n2', (2.0, 0, 0.6), 0.52, CYAN, phase=2)
    for f in range(22, 32):
        t = (f - 22) / 9.0; th = math.radians(13 * math.cos(t * 5.0) * math.exp(-t * 2.4))
        bm.location = (0, 0, 0); bm.rotation_euler = (0, th, 0); bm.keyframe_insert('rotation_euler', frame=f); bm.keyframe_insert('location', frame=f)
        for o, x in ((n1, -2.0), (n2, 2.0)):
            h = 0.62; o.location = (x * math.cos(th) + h * math.sin(th), 0, -x * math.sin(th) + h * math.cos(th)); o.keyframe_insert('location', frame=f)
    hide([bm, fu, n1, n2], 22, 31)
    # collaborate
    c1 = orb('c1', (-2.4, 0, 0), 1.0, PINK); c2 = orb('c2', (2.4, 0, 0), 1.0, CYAN, phase=2)
    for f, x in [(32, 2.6), (40, 0.55), (48, 0.2)]:
        key(c1, f, loc=(-x, 0, 0)); key(c2, f, loc=(x, 0, 0))
    ps = packet('ps', (0, 0, 0), 0.8, VIOLET)
    for f, s in [(32, 0.01), (41, 0.01), (45, 1.0), (48, 1.15)]: key(ps, f, scale=s)
    hide([c1, c2, ps], 32, 48)
    accent((-3, -3, 3), PINK, 600); accent((3.5, -3, 2), CYAN, 420)
    cam, tgt = cam_at((0, 0, 0.2), (0, -8.0, 0.8), (0, -6.4, 0.5), FRAMES, lens=44, fstop=2.4)
elif shot in ('recruit', 'sell', 'recruitc'):
    stage(floor_z=-1.1)
    ac, ax_, bx_ = (PINK, 1.45, 3.25) if shot in ('recruit', 'recruitc') else (VIOLET, -1.3, -3.2)
    side = 1 if shot in ('recruit', 'recruitc') else -1
    a = orb('a', (ax_, 0, 0.2), 0.8, ac, ign=1.0); spin_waves(a, FRAMES, 1.0)
    for f, sc in [(0, 0.01), (14, 1.0)]: key(a, f, scale=sc)
    b = orb('b', (bx_, 0, 0.2), 0.56, CYAN, ign=1.0, phase=2.0); spin_waves(b, FRAMES, -1.0)
    arrive = 44 if shot in ('recruit', 'recruitc') else 50
    for f, x, sc in [(0, bx_ + 6 * side, 1.0), (arrive, bx_ + 6 * side, 1.0), (arrive + 12, bx_, 1.0)]: key(b, f, loc=(x, 0, 0.2), scale=sc)
    # their own AI is there: a context crosses between the two, again and again
    t0 = arrive + 14
    pk = packet('pk', (ax_, 0, 0.2), 0.34, ac)
    for k in range(3):
        f0 = t0 + k * 9
        if f0 + 8 >= FRAMES: break
        for f, x, sc in [(f0 - 1, ax_, 0.01), (f0, ax_ + 0.6 * side, 1.0), (f0 + 7, bx_ - 0.6 * side, 1.0), (f0 + 8, bx_ - 0.6 * side, 0.01)]: key(pk, f, loc=(x, 0, 0.25), scale=sc)
    accent((-2 * side, -3.5, 2.5), ac, 520); accent((3.5 * side, -3, 1.5), CYAN, 330)
    # « recruitc »: the same, the camera centred on the two orbs (for the head of the page Relations)
    cx = 2.35 if shot == 'recruitc' else 0.0
    cam_at((cx, 0, 0.2), (cx, -9.6, 0.9), (cx, -8.6, 0.6), FRAMES, lens=40, fstop=2.6)
elif shot == 'notbot':
    stage(floor_z=-1.0)
    o = orb('lone', (1.7, 0, 0.0), 0.95, VIOLET, ign=1.0); spin_waves(o, FRAMES, 0.6)
    for f, v in [(0, 1.0), (34, 1.0), (47, 0.08)]: set_ign(o, f, v)
    cube = packet('you', (-1.9, 0, -0.15), 0.42, PINK)
    # the leash: a thin rod between the cube and the orb, cut and gone
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=2.2, location=(-0.1, 0, -0.1), rotation=(0, math.pi / 2, 0)); rope = bpy.context.active_object
    rope.data.materials.append(kit.material('rope', PINK, emit=PINK, emit_strength=3.0))
    for f, hv in [(0, False), (34, False), (35, True)]: rope.hide_render = hv; rope.keyframe_insert('hide_render', frame=f)
    for f, x in [(0, -1.9), (34, -1.9), (47, -2.6)]: key(cube, f, loc=(x, 0, -0.15))
    for f, x in [(0, 1.7), (34, 1.7), (47, 2.2)]: key(o, f, loc=(x, 0, 0.0))
    accent((-2.5, -3.5, 2.5), PINK, 420); accent((3.5, -3, 1.5), VIOLET, 360)
    cam_at((0, 0, 0.0), (0, -9.2, 0.7), (0, -8.4, 0.5), FRAMES, lens=40, fstop=2.6)
elif shot == 'each':
    stage(floor_z=-1.0)
    xs = [-3.0, 0.0, 3.0]; cols = [PINK, CYAN, VIOLET]; orbs = []
    for i in range(3):
        o = orb('e%d' % i, (xs[i], 0, 0.45), 0.85, cols[i], ign=0.12, phase=i * 2.0); spin_waves(o, FRAMES, 0.6 + 0.2 * i); orbs.append(o)
        for f, sc in [(0, 0.01), (6 + 3 * i, 1.0)]: key(o, f, scale=sc)
    at = [18, 53, 70]
    for i, o in enumerate(orbs):
        for f, v in [(0, 0.12), (at[i] - 1, 0.12), (at[i] + 4, 3.0), (at[i] + 12, 1.1), (FRAMES - 1, 1.2)]: set_ign(o, f, v)
        for f, sc in [(at[i] - 1, 1.0), (at[i] + 4, 1.14), (at[i] + 12, 1.0)]: key(o, f, scale=sc)
    # intelligence: two thin rings of light around the first; context: a ring of small sealed cubes around the second; control: the rights close around the third
    for j, (rr, th) in enumerate([(1.25, 0.012), (1.5, 0.008)]):
        rg = ring('i%d' % j, (xs[0], 0, 0.45), rr, th, PINK, 2.5)
        for f, sc in [(0, 0.01), (at[0] - 1, 0.01), (at[0] + 6 + 2 * j, 1.0)]: key(rg, f, scale=sc)
        for f in range(0, FRAMES, 4): rg.rotation_euler = (math.pi / 2 + 0.35 * math.sin(f / 7.0 + j), 0.2 * j, f * 0.04); rg.keyframe_insert('rotation_euler', frame=f)
    bpy.ops.object.empty_add(location=(xs[1], 0, 0.45)); hub = bpy.context.active_object
    for k in range(10):
        a_ = k / 10 * 6.2832; c = packet('cs%d' % k, (math.cos(a_) * 1.45, 0, math.sin(a_) * 1.45 * 0.35), 0.2, CYAN); c.parent = hub
        for f, sc in [(0, 0.01), (at[1], 0.01), (at[1] + 4 + k // 2, 1.0)]: key(c, f, scale=sc)
    for f in range(0, FRAMES, 3): hub.rotation_euler = (0.25, 0, f * 0.07); hub.keyframe_insert('rotation_euler', frame=f)
    cr = ring('ctl', (xs[2], 0, 0.45), 1.3, 0.03, GOLD, 4.0)
    for f, sc in [(0, 0.01), (at[2], 0.01), (at[2] + 8, 1.0)]: key(cr, f, scale=sc)
    for f in range(0, FRAMES, 4): cr.rotation_euler = (math.pi / 2 + 0.25 * math.sin(f / 6.0), 0, f * 0.05); cr.keyframe_insert('rotation_euler', frame=f)
    ck = packet('ctlk', (xs[2], 0, 2.0), 0.34, GOLD)
    for f, sc in [(0, 0.01), (at[2] + 6, 0.01), (at[2] + 12, 1.0)]: key(ck, f, loc=(xs[2], 0, 1.9), scale=sc)
    accent((-3, -3.5, 3), PINK, 420); accent((3.5, -3, 2.5), VIOLET, 420); accent((0, -4, 3), CYAN, 380)
    cam_at((0, 0, 0.4), (0, -11.0, 1.0), (0, -9.8, 0.7), FRAMES, lens=36, fstop=3.0)
elif shot == 'campaign':
    # a campaign: one request (the large pink light) sends a sealed context to several others, one after the other; each one that receives it ignites
    stage(floor_z=-1.5)
    src = orb('src', (-3.4, 0, 0.2), 0.95, PINK, ign=1.0); spin_waves(src, FRAMES, 0.8)
    for f, sc in [(0, 0.01), (8, 1.0)]: key(src, f, scale=sc)
    tx = [2.5, 3.5, 3.5, 2.5]; tz = [1.7, 0.75, -0.2, -1.15]; tcols = [CYAN, GOLD, VIOLET, CYAN]
    targets = []
    for i in range(4):
        o = orb('t%d' % i, (tx[i], 0, tz[i]), 0.4, tcols[i], ign=0.12, phase=i * 1.7); spin_waves(o, FRAMES, 0.5 + 0.15 * i); targets.append(o)
        for f, sc in [(0, 0.01), (10 + 3 * i, 1.0)]: key(o, f, scale=sc)
    for i in range(4):
        f0 = 16 + i * 16
        pk = packet('pk%d' % i, (-2.4, 0, 0.2), 0.3, PINK)
        for f, loc, sc in [(f0 - 1, (-2.4, 0, 0.2), 0.01), (f0, (-2.3, 0, 0.2), 1.0), (f0 + 10, (tx[i] - 0.55, 0, tz[i]), 1.0), (f0 + 11, (tx[i] - 0.55, 0, tz[i]), 0.01)]: key(pk, f, loc=loc, scale=sc)
        # the one that sends breathes, the one that receives ignites and keeps a glow
        for f, sc in [(f0 - 1, 1.0), (f0 + 2, 1.1), (f0 + 8, 1.0)]: key(src, f, scale=sc)
        for f, v in [(max(0, f0 + 8), 0.12 if i == 0 else 1.2), (f0 + 11, 3.2), (f0 + 20, 1.3)]: set_ign(targets[i], f, v)
        for f, sc in [(f0 + 10, 1.0), (f0 + 13, 1.16), (f0 + 22, 1.0)]: key(targets[i], f, scale=sc)
    accent((-3.2, -3.5, 2.5), PINK, 520); accent((3.5, -3, 1.5), CYAN, 380)
    cam_at((0.0, 0, 0.0), (0, -12.4, 0.8), (0, -11.4, 0.6), FRAMES, lens=36, fstop=3.0)

# ---------------------------------------------------------------- the shots of the dystopian film (« Le recommencement »): the same kit, the same orbs, sealed contexts, rings and light, in the same world
def slab(name, loc, w, h, color, lines=3):
    """An interface: a thin bevelled plate of light with a few dark lines on the face that looks at the camera."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = (w, 0.06, h)
    b = o.modifiers.new('b', 'BEVEL'); b.width = 0.03; b.segments = 4; bpy.ops.object.shade_smooth()
    o.data.materials.append(kit.material(name, color, rough=0.3, emit=color, emit_strength=0.55))
    dark = kit.material(name + 'l', '#0a0714', rough=0.5)
    for i in range(lines):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.6, 0)); l = bpy.context.active_object; l.data.materials.append(dark); l.parent = o
        l.location = (-0.08 * (i % 2), -0.55, 0.28 - 0.26 * i); l.scale = (0.62 - 0.14 * (i % 2), 0.5, 0.07)
    return o


def cam_orbit(target, r, z0, z1, a0, a1, frames, lens=40, fstop=2.6):
    bpy.ops.object.empty_add(location=target); t = bpy.context.active_object; t.name = 'target'
    cam = kit.camera(lens=lens, target=t, fstop=fstop)
    for f in range(frames):
        e = ease(f / max(1, frames - 1)); a = lerp(a0, a1, e); cam.location = (target[0] + math.sin(a) * r, target[1] - math.cos(a) * r, lerp(z0, z1, e)); cam.keyframe_insert('location', frame=f)
    return cam, t


def server_layout(frames, calm=1.0):
    """The server on the left (sealed contexts under their rights), the user on the right (three AIs with their own), and a pane of light between."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.2)); pn = bpy.context.active_object; pn.scale = (0.05, 1.2, 4.2); pn.name = 'pane'
    pn.data.materials.append(kit.material('pane', '#150f2a', rough=0.15, emit=VIOLET, emit_strength=0.5 * calm))
    stack = []
    for i in range(5):
        c = packet('sv%d' % i, (-3.0, 0, -0.95 + i * 0.95), 0.8, VIOLET); stack.append(c)
        for f, sc in [(0, 0.01), (2 + i * 2, 1.0)]: key(c, f, scale=sc)
        r1 = ring('sr%d' % i, (-3.0, 0, -0.95 + i * 0.95), 0.74, 0.02, GOLD, 3.0)
        for f, sc in [(0, 0.01), (6 + i * 2, 1.0)]: key(r1, f, scale=sc)
        for f in range(0, frames, 4): r1.rotation_euler = (math.pi / 2 + 0.2 * math.sin(f / 5.0 + i), 0, f * 0.06); r1.keyframe_insert('rotation_euler', frame=f)
    users = []
    for i, (c, z) in enumerate([(PINK, 1.4), (CYAN, -0.1), (VIOLET, -1.5)]):
        o = orb('us%d' % i, (3.2, 0, z), 0.62, c, ign=1.0, phase=i * 2.0); spin_waves(o, frames, 0.7); users.append(o)
        for f, sc in [(0, 0.01), (8 + 3 * i, 1.0)]: key(o, f, scale=sc)
        k = packet('uk%d' % i, (2.1, 0, z), 0.36, c)
        for f, sc in [(0, 0.01), (10 + 3 * i, 1.0)]: key(k, f, scale=sc)
    return pn, stack, users


if shot == 'interface':
    stage(floor_z=-1.3)
    a = orb('a', (-4.2, 5.0, 0.4), 1.0, PINK, ign=1.0); b = orb('b', (4.2, 5.0, 0.4), 1.0, CYAN, ign=1.0, phase=2.0); spin_waves(a, FRAMES, 0.8); spin_waves(b, FRAMES, -0.8)
    cols = [PINK, CYAN, VIOLET, GOLD, PINK, CYAN]
    for i in range(6):
        x = (i % 3 - 1) * 2.7; z = 1.0 - (i // 3) * 1.9; sl = slab('s%d' % i, (x, 0.0 + 0.4 * (i % 2), z), 2.2, 1.45, cols[i], lines=3)
        for f, sc in [(0, 0.01), (2 + i * 3, 1.0)]: key(sl, f, scale=(sc, sc, sc))
        for f in range(0, FRAMES, 3): sl.location = (x, 0.4 * (i % 2), z + 0.09 * math.sin(f / 4.0 + i)); sl.keyframe_insert('location', frame=f)
    accent((-3, -4, 3), PINK, 520); accent((3.5, -3, 2), CYAN, 420)
    cam_at((0, 0, 0.2), (0.8, -11.5, 1.2), (-0.4, -8.6, 0.7), FRAMES, lens=40, fstop=2.8)
elif shot == 'direct':
    stage(floor_z=-1.1)
    a = orb('a', (-3.8, 0, 0.2), 0.95, PINK, ign=1.0); b = orb('b', (3.8, 0, 0.2), 0.95, CYAN, ign=1.0, phase=2.0); spin_waves(a, FRAMES, 1.0); spin_waves(b, FRAMES, -1.0)
    for i in range(6):
        x = (i % 3 - 1) * 2.4; z = 1.0 - (i // 3) * 1.8; sl = slab('s%d' % i, (x, 0, z), 2.0, 1.3, [PINK, CYAN, VIOLET][i % 3], lines=2)
        for f, loc, sc in [(0, (x, 0, z), 1.0), (6 + i, (x, 0, z), 1.0), (16 + i, (x + (i % 3 - 1) * 3.0, 0, z + 5.0), 0.01)]: key(sl, f, loc=loc, scale=(sc, sc, sc))
    for k in range(7):
        f0 = 8 + k * 3
        if f0 + 9 >= FRAMES: break
        pk = packet('pk%d' % k, (-3.0, 0, 0.2), 0.42, [PINK, CYAN, GOLD][k % 3])
        up = 1.8 + 0.5 * (k % 3)
        for f, loc, sc in [(f0 - 1, (-3.0, 0, 0.2), 0.01), (f0, (-2.8, 0, 0.3), 1.0), (f0 + 4, (0.0, 0, 0.2 + up), 1.0), (f0 + 8, (2.8, 0, 0.3), 1.0), (f0 + 9, (2.9, 0, 0.3), 0.01)]: key(pk, f, loc=loc, scale=sc)
    kit.signal((-2.9, 0, 0.1), (2.9, 0, 0.1), color=PINK, count=16, size=0.035, cycles=1.5, frames=FRAMES, strength=8)
    accent((-2, -3.5, 2.5), PINK, 480); accent((3.5, -3, 1.5), CYAN, 380)
    cam_orbit((0, 0, 0.3), 9.0, 0.9, 0.6, 0.35, -0.3, FRAMES, lens=40, fstop=2.8)
elif shot == 'vanish':
    stage(floor_z=-1.1)
    a = orb('a', (-3.6, 0, 0.2), 0.9, PINK, ign=1.0); b = orb('b', (3.6, 0, 0.2), 0.9, CYAN, ign=1.0, phase=2.0); spin_waves(a, FRAMES, 1.0); spin_waves(b, FRAMES, -1.0)
    kit.signal((-2.7, 0, 0.1), (2.7, 0, 0.1), color=PINK, count=18, size=0.03, cycles=1.0, frames=FRAMES, strength=7)
    for i in range(6):
        x = (i % 3 - 1) * 2.4; z = 1.0 - (i // 3) * 1.8; sl = slab('s%d' % i, (x, -0.3, z), 2.0, 1.3, [PINK, CYAN, VIOLET][i % 3], lines=2)
        for f, loc, sc, rot in [(0, (x, -0.3, z), 1.0, (0, 0, 0)), (4 + i, (x, -0.3, z), 1.0, (0, 0, 0)), (20 + i, (x + 0.6 * (i % 3 - 1), -0.3, z - 3.4), 0.01, (0.9, 0.5, 0.3 * (i % 3 - 1)))]: key(sl, f, loc=loc, scale=(sc, sc, sc), rot=rot)
    accent((-2, -3.5, 2.5), PINK, 480); accent((3.5, -3, 1.5), CYAN, 380)
    cam_orbit((0, 0, 0.3), 9.5, 0.7, 0.5, -0.3, 0.25, FRAMES, lens=40, fstop=2.8)
elif shot == 'itself':
    stage(floor_z=-1.1)
    a = orb('a', (-3.6, 0, 0.2), 0.9, PINK, ign=1.0); b = orb('b', (3.6, 0, 0.2), 0.9, CYAN, ign=1.0, phase=2.0); spin_waves(a, FRAMES, 1.0); spin_waves(b, FRAMES, -1.0)
    for o in (a, b):
        for f, v in [(0, 1.0), (6, 1.0), (24, 0.04)]: set_ign(o, f, v)
        for f, sc in [(0, 1.0), (8, 1.0), (26, 0.01)]: key(o, f, scale=sc)
    sg = kit.signal((-2.7, 0, 0.1), (2.7, 0, 0.1), color=PINK, count=18, size=0.03, cycles=1.0, frames=14, strength=6)
    for k in range(3):
        r = ring('w%d' % k, (0, 0, 0.2), 0.4, 0.02, PINK, 3.0, rot=(math.pi / 2, 0, 0))
        for f, sc in [(0, 0.01), (6 + 4 * k, 0.5), (FRAMES - 1, 9.0)]: key(r, f, scale=sc)
    accent((-2, -3.5, 2.5), PINK, 420); accent((3.5, -3, 1.5), CYAN, 320)
    cam_at((0, 0, 0.2), (0, -9.0, 0.7), (0, -7.4, 0.6), FRAMES, lens=40, fstop=2.8)
elif shot == 'server':
    stage(floor_z=-1.3)
    pn, stack, users = server_layout(FRAMES)
    accent((-4, -4, 3), VIOLET, 600); accent((4, -3.5, 2.5), CYAN, 460); accent((0, -5, 1.0), GOLD, 260)
    cam_orbit((0, 0, 0.2), 11.0, 1.4, 0.4, -0.55, 0.45, FRAMES, lens=38, fstop=3.0)
elif shot == 'inference':
    stage(floor_z=-1.3)
    pn, stack, users = server_layout(FRAMES, 0.6)
    sg = orb('sg', (-3.0, 0, 0.2), 0.2, PINK, ign=3.0)
    for f, x, sc in [(0, -3.0, 0.01), (3, -3.0, 1.0), (12, 0.0, 1.0), (20, 3.0, 1.0), (22, 3.0, 0.01)]: key(sg, f, loc=(x, 0, 0.2), scale=sc)
    kit.signal((-2.9, 0, 0.2), (2.9, 0, 0.2), color=PINK, count=14, size=0.04, cycles=1.0, frames=FRAMES, strength=10)
    rg = ring('gate', (0, 0, 0.2), 0.7, 0.04, PINK, 5.0, rot=(0, math.pi / 2, 0))
    for f, sc in [(0, 0.01), (8, 0.01), (11, 1.0), (14, 1.3), (17, 0.01)]: key(rg, f, scale=sc)
    accent((-4, -4, 3), VIOLET, 500); accent((4, -3.5, 2.5), CYAN, 400)
    cam_orbit((0, 0, 0.2), 10.0, 1.0, 0.5, -0.25, 0.25, FRAMES, lens=40, fstop=3.0)
elif shot == 'unpredictable':
    stage(floor_z=-1.2)
    o = orb('lone', (0, 0, 0.3), 0.8, PINK, ign=1.5); spin_waves(o, FRAMES, 2.0)
    rnd = random.Random(7)
    for f in range(0, FRAMES, 2):
        key(o, f, loc=(rnd.uniform(-4.2, 4.2), rnd.uniform(-1.5, 1.5), rnd.uniform(-0.4, 1.6)), scale=rnd.uniform(0.55, 1.35)); set_ign(o, f, rnd.choice([0.4, 1.4, 3.0]))
    for i in range(8):
        f0 = 2 + i * 2; pk = packet('u%d' % i, (rnd.uniform(-4, 4), rnd.uniform(-1, 3), rnd.uniform(-0.5, 2.2)), 0.4, [CYAN, VIOLET, GOLD, PINK][i % 4])
        for f, sc in [(f0 - 1, 0.01), (f0, 1.0), (f0 + 4, 0.01)]: key(pk, f, scale=sc)
    accent((-3, -3, 3), PINK, 520); accent((3.5, -3, 1.5), CYAN, 420); accent((0, -4, 3), GOLD, 360)
    cam, tg = cam_at((0, 0, 0.3), (0, -9.5, 0.8), (0, -8.0, 0.6), FRAMES, lens=36, fstop=2.6)
    for f in range(FRAMES): cam.location = (rnd.uniform(-0.25, 0.25), -9.5 + 0.08 * f + rnd.uniform(-0.2, 0.2), 0.7 + rnd.uniform(-0.18, 0.18)); cam.keyframe_insert('location', frame=f)
elif shot == 'science':
    stage(floor_z=-1.6)
    pts = []
    for i in range(4):
        for j in range(4):
            for k in range(3):
                x, y, z = (i - 1.5) * 1.6, (k - 1) * 1.5, (j - 1.5) * 1.2 + 0.4
                o = orb('l%d%d%d' % (i, j, k), (x, y, z), 0.16, [CYAN, VIOLET][(i + j + k) % 2], ign=1.0, phase=i + j); pts.append((o, x, y, z))
    rnd = random.Random(3)
    for o, x, y, z in pts:
        d = (rnd.uniform(-5, 5), rnd.uniform(-3, 5), rnd.uniform(-1, 4))
        for f, loc, sc in [(0, (x, y, z), 1.0), (9, (x, y, z), 1.0), (FRAMES - 1, (x + d[0], y + d[1], z + d[2]), 0.01)]: key(o, f, loc=loc, scale=sc)
    nu = orb('nu', (0, 0, 0.4), 0.28, GOLD, ign=2.0)
    for f, sc in [(0, 1.0), (10, 1.0), (FRAMES - 1, 0.01)]: key(nu, f, scale=sc)
    for i, (c, al) in enumerate([(PINK, 20), (CYAN, 70), (VIOLET, 120)]):
        r = ring('at%d' % i, (0, 0, 0.4), 1.5, 0.012, c, 2.4, rot=(math.radians(al), 0, 0))
        for f, sc in [(0, 1.0), (10, 1.0), (FRAMES - 1, 0.01)]: key(r, f, scale=sc)
        for f in range(0, FRAMES, 3): r.rotation_euler = (math.radians(al), 0.15 * i, f * (0.08 + 0.03 * i)); r.keyframe_insert('rotation_euler', frame=f)
    accent((-3, -3.5, 3), CYAN, 480); accent((3.5, -3, 2.5), VIOLET, 420)
    cam_orbit((0, 0, 0.3), 10.5, 2.4, 1.0, -0.7, 0.7, FRAMES, lens=38, fstop=3.2)
elif shot == 'economy':
    stage(floor_z=-1.4)
    hts = [2, 4, 3, 6, 4, 5, 3]
    for c in range(7):
        x = (c - 3) * 1.15
        for k in range(hts[c]):
            pk = packet('g%d_%d' % (c, k), (x, 0, -0.95 + k * 0.62), 0.55, GOLD); f0 = 1 + c * 2 + k * 2
            for f, loc, sc in [(f0 - 1, (x, 0, 4.2), 0.01), (f0, (x, 0, 4.2), 1.0), (f0 + 4, (x, 0, -0.95 + k * 0.62), 1.0)]: key(pk, f, loc=loc, scale=sc)
    for i, (c, z) in enumerate([(PINK, 2.0), (CYAN, 2.6), (VIOLET, 3.2)]):
        o = orb('m%d' % i, (-5.0, 3.0, z), 0.4, c, ign=1.2, phase=i); spin_waves(o, FRAMES, 1.0)
        for f, x in [(0, -5.2 + i), (FRAMES - 1, 5.2 + i)]: key(o, f, loc=(x, 3.0, z))
    accent((-3, -4, 3), GOLD, 640); accent((3.5, -3, 2), PINK, 380)
    cam_orbit((0, 0, 0.9), 10.0, 0.4, 3.2, -0.55, 0.5, FRAMES, lens=36, fstop=3.0)
elif shot == 'amplify':
    stage(floor_z=-1.4)
    first = orb('o0', (0, 0, 0.3), 1.0, PINK, ign=1.3); spin_waves(first, FRAMES, 1.0)
    cols = [CYAN, VIOLET, GOLD, PINK]
    for gen, (n, rr, f0) in enumerate([(2, 1.9, 4), (4, 3.4, 10), (8, 5.0, 16)]):
        for i in range(n):
            a = i / n * 6.2832 + gen * 0.5; o = orb('g%d_%d' % (gen, i), (math.cos(a) * rr, math.sin(a) * rr * 0.55, 0.3 + math.sin(a * 2) * 0.5), 0.8 - gen * 0.17, cols[(i + gen) % 4], ign=1.2, phase=i); spin_waves(o, FRAMES, 0.8)
            for f, loc, sc in [(f0 - 1, (0, 0, 0.3), 0.01), (f0 + 5, (math.cos(a) * rr, math.sin(a) * rr * 0.55, 0.3 + math.sin(a * 2) * 0.5), 1.0)]: key(o, f, loc=loc, scale=sc)
    accent((-3, -3.5, 3), PINK, 520); accent((3.5, -3, 2.5), CYAN, 460)
    cam_at((0, 0.5, 0.3), (0, -9.0, 1.6), (0, -15.5, 3.0), FRAMES, lens=36, fstop=3.0)
# « --portrait 1 »: the same scenes for a tall picture. The camera is turned a quarter turn about its axis, so that what lay from left to right lies from the top to the bottom (the pair of AIs, the line of signals, the row of cubes),
# and the picture is as tall as the screen of a phone.
if kit.args('portrait', '0') == '1':
    for o in bpy.data.objects:
        if o.type == 'CAMERA':
            for c in o.constraints:
                if c.type == 'TRACK_TO': c.up_axis = 'UP_X'
            o.data.lens = o.data.lens * kit.args('wide', 0.72, float)      # the long side of the picture now holds the width of the scene
        # the floor, turned onto its side, would be a grey wall: the AIs float in the dark, lit
        if o.type == 'MESH' and o.name.startswith('Plane') and o.dimensions.x > 40: o.hide_render = True
kit.render(kit.args('out', 'shots3d/' + shot), frames=FRAMES)

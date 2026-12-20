"""The shots of « Aiwa » and of « Le recommencement » in the new look: graphite felted metal, turquoise, and a fluid that moves (liquid turquoise that flows, then sets). Everything starts from the logo:
the AI is the disc of graphite crossed by its turquoise wave. Blender, headless, CPU, with the kit of the film.
  python3 metal.py -- --shot logo|hook|sell|each|want|give|aiwa|interface|direct|vanish|itself|server|inference|unpredictable --out metal3d/hook --width 1280 --height 720 --samples 20 [--still 20]
Every shot is rendered at 12 images a second and brought to 30 afterwards (build_metal.py)."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit

TURQ, STEEL, GRAPH, BONE = '#00ffd5', '#8c9199', '#34353a', '#c9ccd1'
HERE = os.path.dirname(os.path.abspath(__file__))
HDR = os.path.join(HERE, 'assets/hdri/monochrome_studio_03_1k.hdr')
shot = kit.args('shot', 'hook')
FRAMES = {'logo': 32, 'hook': 61, 'sell': 86, 'each': 86, 'want': 49, 'give': 49, 'aiwa': 49, 'interface': 30, 'direct': 34, 'vanish': 28, 'itself': 32, 'server': 60, 'inference': 24, 'unpredictable': 20}[shot]


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t


def key(o, f, loc=None, scale=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)


# ------------------------------------------------------------------ the materials: a metal that is not shiny, and a liquid that is
def felted(name, tone, rough=0.5, grain=700.0, bump=0.45, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name); nt = m.node_tree if m.use_nodes else None
    m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = kit.rgba(tone); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough; p.inputs['Anisotropic'].default_value = 0.55
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = grain; n.inputs['Detail'].default_value = 10.0; n.inputs['Roughness'].default_value = 0.75
    nt.links.new(tc.outputs['Object'], n.inputs['Vector']); b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.02
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    if emit: p.inputs['Emission Color'].default_value = kit.rgba(emit); p.inputs['Emission Strength'].default_value = emit_strength
    return m


def liquid(name, tone=TURQ, rough=0.12, glow=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = kit.rgba(tone); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    p.inputs['Emission Color'].default_value = kit.rgba(tone); p.inputs['Emission Strength'].default_value = glow
    return m


LIQ = None
def liq():
    global LIQ
    if LIQ is None: LIQ = liquid('liquid')
    return LIQ


def set_glow(mat, f, v):
    inp = mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; inp.default_value = v; inp.keyframe_insert('default_value', frame=f)


# ------------------------------------------------------------------ the objects of the world
WAVE = [(170, 498), (230, 516), (290, 497), (335, 432), (378, 404), (432, 416), (482, 410), (524, 374), (558, 322)]
def ai(name, loc, r, tone=GRAPH, turn=0.0, draw=1.0):
    """An AI: the logo, a sphere of felted graphite metal crossed by one wave of liquid turquoise. Returns the root (an empty): move, scale and turn it; `.wave` is the ribbon, `.mat` its material."""
    bpy.ops.object.empty_add(location=loc); root = bpy.context.active_object; root.name = name; root.rotation_euler = (0, 0, turn)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=96, ring_count=48, location=(0, 0, 0)); sp = bpy.context.active_object; sp.name = name + '_s'; bpy.ops.object.shade_smooth()
    sp.data.materials.append(felted(name + '_m', tone, 0.5)); sp.parent = root
    pts = []
    for px, py in WAVE:
        x, y = (px - 310) / 245.0, -(py - 305) / 245.0; z = math.sqrt(max(0.0, 1 - x * x - y * y)); pts.append((x * r * 1.012, -z * r * 1.012, y * r * 1.012))
    cu = bpy.data.curves.new(name + '_c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.19 * r; cu.bevel_resolution = 6; cu.resolution_u = 20; cu.use_fill_caps = True
    spl = cu.splines.new('NURBS'); spl.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts): spl.points[i].co = (x, y, z, 1.0)
    spl.order_u = 4; spl.use_endpoint_u = True; cu.bevel_factor_end = max(0.0001, draw)
    rb = bpy.data.objects.new(name + '_w', cu); bpy.context.collection.objects.link(rb); rb.parent = root
    mt = liquid(name + '_l', TURQ, 0.1, 0.5); rb.data.materials.append(mt)
    root['mat'] = mt.name; root['wave'] = rb.name
    return root


def wave_draw(root, f, v):
    cu = bpy.data.objects[root['wave']].data; cu.bevel_factor_end = max(0.0001, v); cu.keyframe_insert('bevel_factor_end', frame=f)


def glow(root, f, v): set_glow(bpy.data.materials[root['mat']], f, v)


def spin(root, frames, turns=0.5, z0=0.0):
    for f in range(0, frames, max(1, frames // 8)): root.rotation_euler = (0, 0, z0 + turns * 6.2832 * f / frames); root.keyframe_insert('rotation_euler', frame=f)
    root.rotation_euler = (0, 0, z0 + turns * 6.2832); root.keyframe_insert('rotation_euler', frame=frames - 1)


def ctx(name, loc, size, tone=GRAPH):
    """A sealed context: a cube of felted metal with a keyhole that glows turquoise."""
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc); o = bpy.context.active_object; o.name = name
    b = o.modifiers.new('b', 'BEVEL'); b.width = size * 0.14; b.segments = 6; bpy.ops.object.shade_smooth()
    o.data.materials.append(felted(name, tone, 0.45, grain=500.0))
    lm = liquid(name + 'k', TURQ, 0.2, 5.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=size * 0.1, depth=size * 0.05, location=(0, -size * 0.5, size * 0.06), rotation=(math.pi / 2, 0, 0)); k1 = bpy.context.active_object
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -size * 0.5, -size * 0.1)); k2 = bpy.context.active_object; k2.scale = (size * 0.07, size * 0.05, size * 0.22)
    for k in (k1, k2): k.data.materials.append(lm); k.parent = o
    return o


def rights(name, loc, radius, thick=0.025, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thick, major_segments=96, minor_segments=16, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(felted(name, BONE, 0.3, grain=300.0, bump=0.2, emit=TURQ, emit_strength=2.5)); bpy.ops.object.shade_smooth(); return o


def plate(name, loc, w, h, tone=STEEL, lines=3):
    """An interface or a result: a plate of brushed metal, thin, with a few engraved lines and a turquoise seal."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = (w, 0.06, h)
    b = o.modifiers.new('b', 'BEVEL'); b.width = 0.03; b.segments = 4; bpy.ops.object.shade_smooth(); o.data.materials.append(felted(name, tone, 0.38, grain=400.0, bump=0.3))
    dark = felted(name + 'l', '#1b1c20', 0.6)
    for i in range(lines):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.6, 0)); l = bpy.context.active_object; l.data.materials.append(dark); l.parent = o
        l.location = (-0.08 * (i % 2), -0.55, 0.28 - 0.26 * i); l.scale = (0.62 - 0.14 * (i % 2), 0.5, 0.07)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, -0.6, 0)); sd = bpy.context.active_object; sd.data.materials.append(liquid(name + 's', TURQ, 0.2, 6.0)); sd.parent = o; sd.location = (0.36, -0.6, -0.34)
    return o


def flow(name, pts, depth=0.06, start=0.0, end=1.0):
    """A ribbon of liquid turquoise between points: it grows, and its end can leave (bevel factors animated by the caller)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = depth; cu.bevel_resolution = 6; cu.resolution_u = 24; cu.use_fill_caps = True
    spl = cu.splines.new('NURBS'); spl.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts): spl.points[i].co = (x, y, z, 1.0)
    spl.order_u = 4; spl.use_endpoint_u = True; cu.bevel_factor_start = start; cu.bevel_factor_end = max(0.0001, end)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(liq()); return o


def fkey(o, f, a=None, b=None):
    if a is not None: o.data.bevel_factor_start = a; o.data.keyframe_insert('bevel_factor_start', frame=f)
    if b is not None: o.data.bevel_factor_end = max(0.0001, b); o.data.keyframe_insert('bevel_factor_end', frame=f)


def drop(name, loc, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=loc); o = bpy.context.active_object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(liq()); return o


def stage(floor_z=-1.0, strength=0.5):
    kit.reset(samples=kit.args('samples', 20, int), fps=12)
    kit.hdri(HDR, strength=strength, rotation=0.9, visible=False, backdrop='#06070a')
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, floor_z)); fl = bpy.context.active_object; fl.data.materials.append(kit.material('floor', '#0c0d10', metallic=0.5, rough=0.42))
    bpy.context.scene.cycles.use_adaptive_sampling = True


def accent(loc, color, energy=700, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def lights(k=1.0): accent((-4, -5, 3.5), '#fff2e6', 700 * k, 3.0); accent((5, -4, 1.5), TURQ, 520 * k); accent((0, -6, -0.5), '#9fb8ff', 200 * k)


def cam_at(target, a, b, frames, lens=42, fstop=2.8):
    bpy.ops.object.empty_add(location=target); t = bpy.context.active_object; t.name = 'target'; cam = kit.camera(lens=lens, target=t, fstop=fstop)
    for f in range(frames):
        e = ease(f / max(1, frames - 1)); cam.location = tuple(lerp(x, y, e) for x, y in zip(a, b)); cam.keyframe_insert('location', frame=f)
    return cam


def cam_orbit(target, r, z0, z1, a0, a1, frames, lens=40, fstop=2.8):
    bpy.ops.object.empty_add(location=target); t = bpy.context.active_object; t.name = 'target'; cam = kit.camera(lens=lens, target=t, fstop=fstop)
    for f in range(frames):
        e = ease(f / max(1, frames - 1)); a = lerp(a0, a1, e); cam.location = (target[0] + math.sin(a) * r, target[1] - math.cos(a) * r, lerp(z0, z1, e)); cam.keyframe_insert('location', frame=f)
    return cam


def hide(objs, f0, f1, frames):
    for o in [x for y in objs for x in (y, *y.children_recursive)]:
        for f, hv in [(max(0, f0 - 1), True), (f0, False), (f1, False), (min(frames - 1, f1 + 1), True)]:
            o.hide_render = hv; o.keyframe_insert('hide_render', frame=f)


# ------------------------------------------------------------------ the shots
if shot == 'logo':
    # the logo drawn in space: the disc settles, the wave runs over it as a liquid and stays
    stage(floor_z=-1.45)
    o = ai('logo', (0, 0, 0), 1.45, GRAPH, draw=0.0)
    for f, s in [(0, 0.01), (8, 1.0)]: key(o, f, scale=s)
    for f, v in [(0, 0.0), (7, 0.0), (22, 1.0)]: wave_draw(o, f, v)
    for f, v in [(0, 0.0), (7, 2.5), (14, 0.6), (31, 0.45)]: glow(o, f, v)
    spin(o, FRAMES, 0.12, -0.25)
    lights(); cam_at((0, 0, -0.1), (0.4, -11.5, 0.7), (-0.2, -8.8, 0.45), FRAMES, lens=44, fstop=3.0)
elif shot == 'hook':
    # an AI that wakes: the wave ignites and the liquid runs once around it
    stage(floor_z=-1.25)
    o = ai('ai', (0, 0, 0), 1.0, GRAPH, draw=1.0); spin(o, FRAMES, 0.3, -0.5)
    for f, v in [(0, 0.0), (29, 0.0), (33, 5.0), (41, 1.6), (60, 0.9)]: glow(o, f, v)
    for f, s in [(0, 0.55), (29, 0.55), (36, 1.12), (44, 1.0), (60, 1.04)]: key(o, f, scale=s)
    ring = rights('halo', (0, 0, 0), 1.35, 0.012);
    for f, s in [(0, 0.01), (31, 0.01), (36, 1.0), (50, 1.5), (60, 0.01)]: key(ring, f, scale=s)
    lights(); cam_at((0, 0, 0), (0, -9.0, 0.7), (0, -7.0, 0.3), FRAMES, lens=48, fstop=1.8)
elif shot in ('sell', 'recruit'):
    stage(floor_z=-1.1)
    a = ai('a', (-1.4, 0, 0.2), 0.8, GRAPH, turn=-0.3); spin(a, FRAMES, 0.4, -0.3)
    for f, sc in [(0, 0.01), (14, 1.0)]: key(a, f, scale=sc)
    b = ai('b', (-3.3, 0, 0.2), 0.56, STEEL, turn=0.4); spin(b, FRAMES, -0.4, 0.4)
    for f, x in [(0, -9.5), (50, -9.5), (62, -3.3)]: key(b, f, loc=(x, 0, 0.2), scale=1.0)
    t0 = 64
    for k in range(3):
        f0 = t0 + k * 7
        if f0 + 7 >= FRAMES: break
        c = ctx('c%d' % k, (-1.4, 0, 0.25), 0.34)
        for f, x, sc in [(f0 - 1, -1.8, 0.01), (f0, -2.0, 1.0), (f0 + 6, -2.8, 1.0), (f0 + 7, -2.8, 0.01)]: key(c, f, loc=(x, 0, 0.3), scale=sc)
    fl = flow('fl', [(-1.9, 0, 0.1), (-2.3, 0, 0.35), (-2.7, 0, 0.1), (-3.0, 0, 0.2)], 0.025)
    for f, a_, b_ in [(0, 0, 0.0001), (60, 0, 0.0001), (72, 0, 1.0), (FRAMES - 1, 0.2, 1.0)]: fkey(fl, f, a_, b_)
    lights(); cam_at((-2.3, 0, 0.2), (-2.3, -9.6, 0.9), (-2.3, -8.4, 0.6), FRAMES, lens=40, fstop=2.6)
elif shot == 'each':
    stage(floor_z=-1.0)
    xs = [-3.0, 0.0, 3.0]; tones = [GRAPH, STEEL, BONE]; orbs = []
    for i in range(3):
        o = ai('e%d' % i, (xs[i], 0, 0.45), 0.85, tones[i], turn=0.3 * i); spin(o, FRAMES, 0.3 + 0.1 * i, 0.3 * i); orbs.append(o)
        for f, sc in [(0, 0.01), (6 + 3 * i, 1.0)]: key(o, f, scale=sc)
    at = [18, 53, 70]
    for i, o in enumerate(orbs):
        for f, v in [(0, 0.0), (at[i] - 1, 0.0), (at[i] + 4, 5.0), (at[i] + 12, 1.2), (FRAMES - 1, 1.0)]: glow(o, f, v)
        for f, sc in [(at[i] - 1, 1.0), (at[i] + 4, 1.14), (at[i] + 12, 1.0)]: key(o, f, scale=sc)
    for j, rr in enumerate([1.25, 1.5]):
        rg = rights('i%d' % j, (xs[0], 0, 0.45), rr, 0.012)
        for f, sc in [(0, 0.01), (at[0] - 1, 0.01), (at[0] + 6 + 2 * j, 1.0)]: key(rg, f, scale=sc)
        for f in range(0, FRAMES, 4): rg.rotation_euler = (math.pi / 2 + 0.35 * math.sin(f / 7.0 + j), 0.2 * j, f * 0.04); rg.keyframe_insert('rotation_euler', frame=f)
    bpy.ops.object.empty_add(location=(xs[1], 0, 0.45)); hub = bpy.context.active_object
    for k in range(10):
        a_ = k / 10 * 6.2832; c = ctx('cs%d' % k, (math.cos(a_) * 1.45, 0, math.sin(a_) * 1.45 * 0.35), 0.2); c.parent = hub
        for f, sc in [(0, 0.01), (at[1], 0.01), (at[1] + 4 + k // 2, 1.0)]: key(c, f, scale=sc)
    for f in range(0, FRAMES, 3): hub.rotation_euler = (0.25, 0, f * 0.07); hub.keyframe_insert('rotation_euler', frame=f)
    cr = rights('ctl', (xs[2], 0, 0.45), 1.3, 0.03)
    for f, sc in [(0, 0.01), (at[2], 0.01), (at[2] + 8, 1.0)]: key(cr, f, scale=sc)
    for f in range(0, FRAMES, 4): cr.rotation_euler = (math.pi / 2 + 0.25 * math.sin(f / 6.0), 0, f * 0.05); cr.keyframe_insert('rotation_euler', frame=f)
    lights(); cam_at((0, 0, 0.4), (0, -11.0, 1.0), (0, -9.8, 0.7), FRAMES, lens=36, fstop=3.0)
elif shot == 'want':
    stage(floor_z=-0.95)
    m1 = ai('m1', (-3, 0, 0), 0.85, GRAPH); m2 = ai('m2', (3, 0, 0), 0.85, STEEL, turn=0.5)
    for f, x in [(0, 3.0), (10, 0.95)]: key(m1, f, loc=(-x, 0, 0)); key(m2, f, loc=(x, 0, 0))
    hide([m1, m2], 0, 11, FRAMES)
    cubes = []
    for i, (x, y, z) in enumerate([(-1.0, 0, -0.55), (0.0, 0, -0.55), (1.0, 0, -0.55), (-0.5, 0, 0.45), (0.5, 0, 0.45), (0.0, 0, 1.45)]):
        c = ctx('b%d' % i, (x, y, z), 0.9, [GRAPH, STEEL, BONE][i % 3]); cubes.append(c); f0 = 12 + i
        key(c, f0 - 1, loc=(x, y, z + 3.2), scale=0.01); key(c, f0, loc=(x, y, z + 3.2), scale=1.0); key(c, f0 + 4, loc=(x, y, z), scale=1.0)
    hide(cubes, 12, 21, FRAMES)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); bm = bpy.context.active_object; bm.scale = (4.4, 0.12, 0.1); bm.data.materials.append(felted('beam', BONE, 0.3))
    bpy.ops.mesh.primitive_cone_add(radius1=0.5, radius2=0.04, depth=1.4, location=(0, 0, -0.75)); fu = bpy.context.active_object; fu.data.materials.append(felted('fulcrum', STEEL, 0.3))
    n1 = ai('n1', (-2.0, 0, 0.6), 0.52, GRAPH); n2 = ai('n2', (2.0, 0, 0.6), 0.52, STEEL, turn=0.5)
    for f in range(22, 32):
        t = (f - 22) / 9.0; th = math.radians(13 * math.cos(t * 5.0) * math.exp(-t * 2.4)); bm.rotation_euler = (0, th, 0); bm.keyframe_insert('rotation_euler', frame=f); bm.location = (0, 0, 0); bm.keyframe_insert('location', frame=f)
        for o, x in ((n1, -2.0), (n2, 2.0)): h = 0.62; o.location = (x * math.cos(th) + h * math.sin(th), 0, -x * math.sin(th) + h * math.cos(th)); o.keyframe_insert('location', frame=f)
    hide([bm, fu, n1, n2], 22, 31, FRAMES)
    c1 = ai('c1', (-2.4, 0, 0), 1.0, GRAPH); c2 = ai('c2', (2.4, 0, 0), 1.0, STEEL, turn=0.5)
    for f, x in [(32, 2.6), (40, 0.55), (48, 0.2)]: key(c1, f, loc=(-x, 0, 0)); key(c2, f, loc=(x, 0, 0))
    ps = ctx('ps', (0, 0, 0), 0.8, BONE)
    for f, s in [(32, 0.01), (41, 0.01), (45, 1.0), (48, 1.15)]: key(ps, f, scale=s)
    hide([c1, c2, ps], 32, 48, FRAMES)
    lights(); cam_at((0, 0, 0.2), (0, -8.0, 0.8), (0, -6.4, 0.5), FRAMES, lens=44, fstop=2.4)
elif shot == 'give':
    stage(floor_z=-1.1)
    a = ai('a', (-3.6, 0, 0.2), 0.8, GRAPH, turn=-0.3); b = ai('b', (3.6, 0, 0.2), 0.8, STEEL, turn=0.5); spin(a, FRAMES, 0.3, -0.3); spin(b, FRAMES, -0.3, 0.5)
    pk = ctx('pk', (-2.6, 0, 0.2), 0.62)
    for f, x, z, s in [(0, -2.6, 0.2, 0.01), (5, -2.6, 0.2, 1.0), (13, 0.0, 0.95, 1.0), (20, 0.0, 0.2, 1.0), (28, 0.0, 0.2, 1.0), (33, 3.1, 0.2, 0.01)]: key(pk, f, loc=(x, 0, z), scale=s)
    for r_ in (0.62, 0.78):
        rg = rights('rg%d' % int(r_ * 100), (0, 0, 0.2), r_, 0.02)
        for f, s in [(0, 0.01), (19, 0.01), (25, 1.0), (33, 1.0), (36, 0.01)]: key(rg, f, scale=s)
        for f in range(0, FRAMES, 4): rg.rotation_euler = (math.pi / 2 + 0.2 * math.sin(f / 5.0), 0, f * 0.05); rg.keyframe_insert('rotation_euler', frame=f)
    cd = plate('card', (3.1, 0, 0.2), 0.9, 1.2, BONE, 3)
    for f, x, s in [(0, 3.1, 0.01), (35, 3.1, 0.01), (37, 3.0, 1.0), (47, -2.5, 1.0), (48, -2.5, 0.01)]: key(cd, f, loc=(x, 0, 0.2), scale=(s, s, s))
    fl = flow('fl', [(-2.9, 0, 0.1), (-1.4, 0, 0.3), (0.0, 0, 0.1), (1.4, 0, 0.3), (2.9, 0, 0.1)], 0.03)
    for f, a_, b_ in [(0, 0, 0.0001), (4, 0, 0.0001), (30, 0, 1.0), (34, 0.9, 1.0)]: fkey(fl, f, a_, b_)
    lights(); cam_at((0, 0, 0.2), (-1.3, -8.6, 1.0), (1.0, -8.0, 0.55), FRAMES, lens=40, fstop=3.2)
elif shot == 'aiwa':
    # the logo, large, and what orbits it: the one AI and the others
    stage(floor_z=-1.35)
    big = ai('big', (0, 0, 0), 1.25, GRAPH); spin(big, FRAMES, 0.25, -0.4); glow(big, 0, 1.2)
    sats = []
    for i, (tone, r_, ph, al) in enumerate([(STEEL, 2.1, 0.0, 22), (BONE, 2.75, 2.1, 14), (GRAPH, 3.4, 4.2, 30)]):
        sm = ai('s%d' % i, (r_, 0, 0), 0.26, tone, turn=i); sats.append((sm, r_, ph, math.radians(al))); rights('orb%d' % i, (0, 0, 0), r_, 0.009, rot=(math.radians(al), 0, 0))
    for f in range(FRAMES):
        for sm, r_, ph, al in sats:
            a = ph + f * 0.11 / (r_ / 2.1); sm.location = (math.cos(a) * r_, math.sin(a) * r_ * math.cos(al), math.sin(a) * r_ * math.sin(al)); sm.keyframe_insert('location', frame=f)
    lights(); cam_at((0, 0, 0), (0, -10.5, 1.6), (0, -8.4, 0.6), FRAMES, lens=42, fstop=2.0)
elif shot == 'interface':
    stage(floor_z=-1.3)
    a = ai('a', (-4.2, 5.0, 0.4), 1.0, GRAPH); b = ai('b', (4.2, 5.0, 0.4), 1.0, STEEL, turn=0.5); spin(a, FRAMES, 0.3); spin(b, FRAMES, -0.3, 0.5)
    for i in range(6):
        x = (i % 3 - 1) * 2.7; z = 1.0 - (i // 3) * 1.9; sl = plate('s%d' % i, (x, 0.4 * (i % 2), z), 2.2, 1.45, [STEEL, BONE, GRAPH][i % 3], 3)
        for f, sc in [(0, 0.01), (2 + i * 3, 1.0)]: key(sl, f, scale=(sc, sc, sc))
        for f in range(0, FRAMES, 3): sl.location = (x, 0.4 * (i % 2), z + 0.09 * math.sin(f / 4.0 + i)); sl.keyframe_insert('location', frame=f)
    lights(); cam_at((0, 0, 0.2), (0.8, -11.5, 1.2), (-0.4, -8.6, 0.7), FRAMES, lens=40, fstop=2.8)
elif shot == 'direct':
    stage(floor_z=-1.1)
    a = ai('a', (-3.8, 0, 0.2), 0.95, GRAPH); b = ai('b', (3.8, 0, 0.2), 0.95, STEEL, turn=0.5); spin(a, FRAMES, 0.3); spin(b, FRAMES, -0.3, 0.5)
    for i in range(6):
        x = (i % 3 - 1) * 2.4; z = 1.0 - (i // 3) * 1.8; sl = plate('s%d' % i, (x, 0, z), 2.0, 1.3, STEEL, 2)
        for f, loc, sc in [(0, (x, 0, z), 1.0), (6 + i, (x, 0, z), 1.0), (16 + i, (x + (i % 3 - 1) * 3.0, 0, z + 5.0), 0.01)]: key(sl, f, loc=loc, scale=(sc, sc, sc))
    fl = flow('fl', [(-3.0, 0, 0.2), (-1.5, 0, 1.4), (0.0, 0, 1.9), (1.5, 0, 1.4), (3.0, 0, 0.2)], 0.05)
    for f, a_, b_ in [(0, 0, 0.0001), (8, 0, 0.0001), (22, 0, 1.0), (FRAMES - 1, 0.35, 1.0)]: fkey(fl, f, a_, b_)
    for k in range(5):
        f0 = 10 + k * 4
        if f0 + 8 >= FRAMES: break
        c = ctx('pk%d' % k, (-3.0, 0, 0.2), 0.42)
        for f, loc, sc in [(f0 - 1, (-3.0, 0, 0.2), 0.01), (f0, (-2.8, 0, 0.3), 1.0), (f0 + 4, (0.0, 0, 1.9), 1.0), (f0 + 8, (2.8, 0, 0.3), 1.0), (f0 + 9, (2.9, 0, 0.3), 0.01)]: key(c, f, loc=loc, scale=sc)
    lights(); cam_orbit((0, 0, 0.3), 9.0, 0.9, 0.6, 0.35, -0.3, FRAMES)
elif shot == 'vanish':
    stage(floor_z=-1.1)
    a = ai('a', (-3.6, 0, 0.2), 0.9, GRAPH); b = ai('b', (3.6, 0, 0.2), 0.9, STEEL, turn=0.5); spin(a, FRAMES, 0.3); spin(b, FRAMES, -0.3, 0.5)
    fl = flow('fl', [(-2.7, 0, 0.1), (-0.9, 0, 0.3), (0.9, 0, 0.1), (2.7, 0, 0.2)], 0.035)
    for f, a_, b_ in [(0, 0, 1.0), (FRAMES - 1, 0, 1.0)]: fkey(fl, f, a_, b_)
    for i in range(6):
        x = (i % 3 - 1) * 2.4; z = 1.0 - (i // 3) * 1.8; sl = plate('s%d' % i, (x, -0.3, z), 2.0, 1.3, STEEL, 2)
        for f, loc, sc, rot in [(0, (x, -0.3, z), 1.0, (0, 0, 0)), (4 + i, (x, -0.3, z), 1.0, (0, 0, 0)), (20 + i, (x + 0.6 * (i % 3 - 1), -0.3, z - 3.4), 0.01, (0.9, 0.5, 0.3 * (i % 3 - 1)))]: key(sl, f, loc=loc, scale=(sc, sc, sc), rot=rot)
    lights(); cam_orbit((0, 0, 0.3), 9.5, 0.7, 0.5, -0.3, 0.25, FRAMES)
elif shot == 'itself':
    stage(floor_z=-1.1)
    a = ai('a', (-3.6, 0, 0.2), 0.9, GRAPH); b = ai('b', (3.6, 0, 0.2), 0.9, STEEL, turn=0.5)
    for o in (a, b):
        for f, v in [(0, 1.0), (6, 1.0), (24, 0.0)]: glow(o, f, v)
        for f, sc in [(0, 1.0), (8, 1.0), (26, 0.01)]: key(o, f, scale=sc)
    fl = flow('fl', [(-2.7, 0, 0.2), (-0.9, 0, 0.3), (0.9, 0, 0.1), (2.7, 0, 0.2)], 0.035)
    for f, a_, b_ in [(0, 0, 1.0), (10, 0, 1.0), (22, 0.99, 1.0)]: fkey(fl, f, a_, b_)
    for k in range(3):
        r = rights('w%d' % k, (0, 0, 0.2), 0.4)
        for f, sc in [(0, 0.01), (6 + 4 * k, 0.5), (FRAMES - 1, 9.0)]: key(r, f, scale=sc)
    lights(); cam_at((0, 0, 0.2), (0, -9.0, 0.7), (0, -7.4, 0.6), FRAMES, lens=40, fstop=2.8)
elif shot in ('server', 'inference'):
    stage(floor_z=-1.3); calm = 1.0 if shot == 'server' else 0.6
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.2)); pn = bpy.context.active_object; pn.scale = (0.05, 1.2, 4.2); pn.name = 'pane'; pn.data.materials.append(liquid('pane', '#27e0c0', 0.15, 0.5 * calm))
    for i in range(5):
        c = ctx('sv%d' % i, (-3.0, 0, -0.95 + i * 0.95), 0.8, GRAPH)
        for f, sc in [(0, 0.01), (2 + i * 2, 1.0)]: key(c, f, scale=sc)
        r1 = rights('sr%d' % i, (-3.0, 0, -0.95 + i * 0.95), 0.74, 0.02)
        for f, sc in [(0, 0.01), (6 + i * 2, 1.0)]: key(r1, f, scale=sc)
        for f in range(0, FRAMES, 4): r1.rotation_euler = (math.pi / 2 + 0.2 * math.sin(f / 5.0 + i), 0, f * 0.06); r1.keyframe_insert('rotation_euler', frame=f)
    for i, (tone, z) in enumerate([(STEEL, 1.4), (BONE, -0.1), (GRAPH, -1.5)]):
        o = ai('us%d' % i, (3.2, 0, z), 0.62, tone, turn=0.4 * i); spin(o, FRAMES, 0.3)
        for f, sc in [(0, 0.01), (8 + 3 * i, 1.0)]: key(o, f, scale=sc)
        k = ctx('uk%d' % i, (2.1, 0, z), 0.36)
        for f, sc in [(0, 0.01), (10 + 3 * i, 1.0)]: key(k, f, scale=sc)
    if shot == 'inference':
        sg = drop('sg', (-3.0, 0, 0.2), 0.2)
        for f, x, sc in [(0, -3.0, 0.01), (3, -3.0, 1.0), (12, 0.0, 1.0), (20, 3.0, 1.0), (22, 3.0, 0.01)]: key(sg, f, loc=(x, 0, 0.2), scale=sc)
        fl = flow('fl', [(-2.9, 0, 0.2), (-1.0, 0, 0.35), (1.0, 0, 0.1), (2.9, 0, 0.2)], 0.03)
        for f, a_, b_ in [(0, 0, 0.0001), (3, 0, 0.0001), (20, 0, 1.0), (23, 0.8, 1.0)]: fkey(fl, f, a_, b_)
        rg = rights('gate', (0, 0, 0.2), 0.7, 0.04, rot=(0, math.pi / 2, 0))
        for f, sc in [(0, 0.01), (8, 0.01), (11, 1.0), (14, 1.3), (17, 0.01)]: key(rg, f, scale=sc)
        lights(); cam_orbit((0, 0, 0.2), 10.0, 1.0, 0.5, -0.25, 0.25, FRAMES, lens=40, fstop=3.0)
    else:
        lights(); cam_orbit((0, 0, 0.2), 11.0, 1.4, 0.4, -0.55, 0.45, FRAMES, lens=38, fstop=3.0)
elif shot == 'unpredictable':
    stage(floor_z=-1.2)
    o = ai('lone', (0, 0, 0.3), 0.8, GRAPH); spin(o, FRAMES, 1.5)
    rnd = random.Random(7)
    for f in range(0, FRAMES, 2):
        key(o, f, loc=(rnd.uniform(-4.2, 4.2), rnd.uniform(-1.5, 1.5), rnd.uniform(-0.4, 1.6)), scale=rnd.uniform(0.55, 1.35)); glow(o, f, rnd.choice([0.2, 1.2, 4.0]))
    for i in range(8):
        f0 = 2 + i * 2; pk = ctx('u%d' % i, (rnd.uniform(-4, 4), rnd.uniform(-1, 3), rnd.uniform(-0.5, 2.2)), 0.4, [GRAPH, STEEL, BONE][i % 3])
        for f, sc in [(f0 - 1, 0.01), (f0, 1.0), (f0 + 4, 0.01)]: key(pk, f, scale=sc)
    lights(); cam = cam_at((0, 0, 0.3), (0, -9.5, 0.8), (0, -8.0, 0.6), FRAMES, lens=36, fstop=2.6)
    for f in range(FRAMES): cam.location = (rnd.uniform(-0.25, 0.25), -9.5 + 0.08 * f + rnd.uniform(-0.2, 0.2), 0.7 + rnd.uniform(-0.18, 0.18)); cam.keyframe_insert('location', frame=f)
kit.render(kit.args('out', 'metal3d/' + shot), frames=FRAMES)

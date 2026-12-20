"""A transition test: the real logo of Aiwa — a disc of dark graphite crossed by one turquoise wave, its edge eroded — in metal. The disc is a sphere of felted graphite metal (matte, a fine grain); the wave is liquid
turquoise metal laid on it. The logo stays whole; the fluidity is in the movement: the wave leaves the disc as a liquid ribbon, loops once around it, and settles into a solid satin ring.
  python3 metal_transition.py -- --out /tmp/metal --width 1280 --height 720 --samples 24 --frames 36"""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit

TURQ = '#00ffd5'
HDR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../aiwa-real/assets/hdri/monochrome_studio_03_1k.hdr')
kit.reset(samples=kit.args('samples', 48, int), fps=12)
kit.hdri(HDR, strength=0.5, rotation=0.9, visible=False, backdrop='#06070a')
bpy.context.scene.cycles.use_adaptive_sampling = True
R = 1.5


def felted(name, tone, rough):
    """Metal that is not shiny: graphite with a felt of fine bumps and a brushed grain."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = kit.rgba(tone); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough; p.inputs['Anisotropic'].default_value = 0.6
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 700.0; n.inputs['Detail'].default_value = 10.0; n.inputs['Roughness'].default_value = 0.75
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.45; b.inputs['Distance'].default_value = 0.02
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def liquid(name, tone, rough=0.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = kit.rgba(tone); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    p.inputs['Emission Color'].default_value = kit.rgba(tone); p.inputs['Emission Strength'].default_value = 0.35
    return m



FR = kit.args('frames', 36, int)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -R)); fl = bpy.context.active_object; fl.data.materials.append(kit.material('floor', '#0c0d10', metallic=0.5, rough=0.42))
bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=160, ring_count=80, location=(0, 0, 0)); sp = bpy.context.active_object; sp.name = 'graphite'; bpy.ops.object.shade_smooth()
sp.data.materials.append(felted('graphite', '#34353a', 0.5))
PTS = [(170, 498), (230, 516), (290, 497), (335, 432), (378, 404), (432, 416), (482, 410), (524, 374), (558, 322)]
cx, cy, rd = 310.0, 305.0, 245.0
LIFT = 0.012
pts = []
for px, py in PTS:
    x, y = (px - cx) / rd, -(py - cy) / rd; z = math.sqrt(max(0.0, 1 - x * x - y * y)); pts.append((x * R * (1 + LIFT), -z * R * (1 + LIFT), y * R * (1 + LIFT)))
# the ribbon leaves the edge of the disc, turns once around it and closes in a ring (the orbit of the old logo)
RING, TILT = 2.35, 1.2
ex = pts[-1]
for k in range(1, 26):
    phi = k / 25 * 6.2832 + 0.15; e = min(1.0, phi / 1.6); e = e * e * (3 - 2 * e); r = R * 1.02 + (RING - R * 1.02) * e
    pts.append((r * math.cos(phi), r * math.sin(phi) * math.cos(TILT), r * math.sin(phi) * math.sin(TILT)))
cu = bpy.data.curves.new('wave', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.17; cu.bevel_resolution = 8; cu.resolution_u = 32; cu.use_fill_caps = True
spl = cu.splines.new('NURBS'); spl.points.add(len(pts) - 1)
for i, (x, y, z) in enumerate(pts): spl.points[i].co = (x, y, z, 1.0)
spl.order_u = 4; spl.use_endpoint_u = True
ribbon = bpy.data.objects.new('wave', cu); bpy.context.collection.objects.link(ribbon)
rm = liquid('turq', TURQ, 0.1); ribbon.data.materials.append(rm); pb = rm.node_tree.nodes['Principled BSDF']
for f, v in [(0, 0.0), (FR * 0.08, 0.0), (FR * 0.55, 1.0)]:
    cu.bevel_factor_end = max(0.0001, v); cu.keyframe_insert('bevel_factor_end', frame=int(f))
# liquid, then solid: the roughness rises and the glow goes out, the thickness settles
for f, rough, em, bd in [(0, 0.08, 0.5, 0.17), (int(FR * 0.5), 0.08, 0.5, 0.15), (int(FR * 0.85), 0.42, 0.0, 0.06), (FR - 1, 0.42, 0.0, 0.06)]:
    pb.inputs['Roughness'].default_value = rough; pb.inputs['Roughness'].keyframe_insert('default_value', frame=f)
    pb.inputs['Emission Strength'].default_value = em; pb.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    cu.bevel_depth = bd; cu.keyframe_insert('bevel_depth', frame=f)
# the grit of the eroded edge, along the wave on the disc
rnd = random.Random(5)
for i in range(220):
    u = rnd.random() * 0.999; n_ = 9; k = u * (n_ - 1); a = int(min(n_ - 2, k)); f = k - a
    v = mathutils.Vector(tuple(pts[a][j] * (1 - f) + pts[a + 1][j] * f for j in range(3))); nn = v.normalized(); up = mathutils.Vector((0, 0, 1)) - nn * nn.z; up.normalize()
    v = (v + up * (0.16 + rnd.random() * 0.2) + nn * 0.004).normalized() * R * 1.006
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.008, 0.022), segments=8, ring_count=6, location=v); g = bpy.context.active_object; bpy.ops.object.shade_smooth()
    g.data.materials.append(liquid('g%d' % (i % 3), TURQ if rnd.random() < 0.35 else '#1b1c20', 0.2))


def accent(loc, color, energy, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
accent((-4, -5, 3.5), '#fff2e6', 700, 3.0); accent((5, -4, 1.5), TURQ, 520); accent((0, -6, -0.5), '#9fb8ff', 220)
bpy.ops.object.empty_add(location=(0.0, 0, -0.1)); t = bpy.context.active_object
cam = kit.camera(lens=40, target=t, fstop=3.2)
for f in range(FR):
    a = -0.25 + 0.5 * f / (FR - 1); cam.location = (math.sin(a) * 12.5, -math.cos(a) * 12.5, 1.0 + 0.4 * f / FR); cam.keyframe_insert('location', frame=f)
kit.render(kit.args('out', '/tmp/metal'), frames=FR)

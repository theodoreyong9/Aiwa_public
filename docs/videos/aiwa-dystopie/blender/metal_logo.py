"""A look test: the real logo of Aiwa — a disc of dark graphite crossed by one turquoise wave, its edge eroded — in metal. The disc is a sphere of felted graphite metal (matte, a fine grain); the wave is liquid
turquoise metal laid on it, that runs over the edge and drips onto the floor. Blender, headless, CPU, with the kit of the presentation film.
  python3 metal_logo.py -- --out /tmp/metal --width 1280 --height 720 --samples 48 --still 0"""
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


# the floor: a dark matte slab
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -R)); fl = bpy.context.active_object; fl.data.materials.append(kit.material('floor', '#0c0d10', metallic=0.5, rough=0.42))
# the disc of the logo, as a sphere of graphite
bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=160, ring_count=80, location=(0, 0, 0)); sp = bpy.context.active_object; sp.name = 'graphite'; bpy.ops.object.shade_smooth()
sp.data.materials.append(felted('graphite', '#34353a', 0.5))
# the wave of the logo: the centre line of the ribbon, in the unit disc of the drawing (x to the right, y up), laid on the front of the sphere
PTS = [(170, 498), (230, 516), (290, 497), (335, 432), (378, 404), (432, 416), (482, 410), (524, 374), (558, 322)]
cx, cy, rd = 310.0, 305.0, 245.0
LIFT = 0.012
pts = []
for px, py in PTS:
    x, y = (px - cx) / rd, -(py - cy) / rd; z = math.sqrt(max(0.0, 1 - x * x - y * y)); pts.append((x * R * (1 + LIFT), -z * R * (1 + LIFT) * -1.0 if False else -z * R * (1 + LIFT), y * R * (1 + LIFT)))
cu = bpy.data.curves.new('wave', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.19 * R / 1.5; cu.bevel_resolution = 8; cu.resolution_u = 24
spl = cu.splines.new('NURBS'); spl.points.add(len(pts) - 1)
for i, (x, y, z) in enumerate(pts): spl.points[i].co = (x, y, z, 1.0)
spl.order_u = 4; spl.use_endpoint_u = True
ribbon = bpy.data.objects.new('wave', cu); bpy.context.collection.objects.link(ribbon); ribbon.data.materials.append(liquid('turq', TURQ, 0.1))
# the edge eroded, as in the drawing: a grit of tiny graphite and turquoise grains along the upper edge of the ribbon
rnd = random.Random(5)
for i in range(260):
    u = rnd.random(); k = u * (len(pts) - 1); a = int(min(len(pts) - 2, k)); f = k - a
    x = pts[a][0] * (1 - f) + pts[a + 1][0] * f; y = pts[a][1] * (1 - f) + pts[a + 1][1] * f; z = pts[a][2] * (1 - f) + pts[a + 1][2] * f
    v = mathutils.Vector((x, y, z)); n = v.normalized(); up = mathutils.Vector((0, 0, 1)) - n * n.z; up.normalize()
    off = 0.16 + rnd.random() * 0.20; v = v + up * off + n * 0.004; v = v.normalized() * R * 1.006
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.008, 0.022), segments=8, ring_count=6, location=v); g = bpy.context.active_object; bpy.ops.object.shade_smooth()
    g.data.materials.append(liquid('g%d' % (i % 3), TURQ if rnd.random() < 0.35 else '#1b1c20', 0.2))
# the liquid that leaves the disc: the ribbon runs over the edge and drips onto the floor (metaballs)
bpy.ops.object.metaball_add(type='BALL', radius=0.5, location=(pts[-1][0] * 0.98, pts[-1][1] * 0.6, pts[-1][2] * 0.98)); mb = bpy.context.active_object; mb.name = 'drip'
mb.data.resolution = 0.02; mb.data.render_resolution = 0.02; mb.data.threshold = 0.5; mb.data.materials.append(liquid('drip', TURQ, 0.08))
for (dx, dy, dz, rr) in [(0.05, 0.0, -0.45, 0.30), (0.08, 0.05, -0.95, 0.24), (0.10, 0.1, -1.55, 0.20), (0.12, 0.12, -2.05, 0.30)]:
    e = mb.data.elements.new(type='BALL'); e.co = (dx, dy, dz); e.radius = rr * 1.2
bpy.ops.mesh.primitive_cylinder_add(radius=0.9, depth=0.03, location=(pts[-1][0] * 0.98 + 0.45, pts[-1][1] * 0.6 + 0.15, -R + 0.015)); pool = bpy.context.active_object; pool.data.materials.append(liquid('pool', TURQ, 0.1)); bpy.ops.object.shade_smooth()


def accent(loc, color, energy, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
accent((-4, -5, 3.5), '#fff2e6', 700, 3.0); accent((5, -4, 1.5), TURQ, 520); accent((0, -6, -0.5), '#9fb8ff', 220)
bpy.ops.object.empty_add(location=(0.2, 0, -0.2)); t = bpy.context.active_object
cam = kit.camera(lens=46, target=t, fstop=3.2); cam.location = (0.6, -12.5, 0.9)
kit.render(kit.args('out', '/tmp/metal'), frames=1)

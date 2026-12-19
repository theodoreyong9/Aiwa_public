"""The 3D plans of the dystopian world of « Le recommencement » (Blender, headless, CPU, Cycles): a city at night, made of nothing but boxes and light — cold windows, a wet street that reflects them.
Written with video-kit/shots/blender/kit.py.   python3.13 city.py -- --shot city|tower --out shots3d/city --width 1280 --height 720 --samples 20 [--still 40]
  city : a low flight along a street between towers (8 s, 12 images a second; brought to 24 afterwards)      tower: a rise along the face of one tower, from the foot to the top (6 s)"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit

shot = kit.args('shot', 'city')
FRAMES = {'city': 96, 'tower': 72}[shot]
s = kit.reset(samples=kit.args('samples', 20, int))
s.cycles.max_bounces = 4; s.cycles.use_adaptive_sampling = True
bg = s.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.012, 0.02, 0.04, 1); bg.inputs['Strength'].default_value = 0.7
moon = bpy.data.lights.new('moon', 'SUN'); moon.energy = 0.4; moon.color = (0.55, 0.72, 1.0)
mo = bpy.data.objects.new('moon', moon); s.collection.objects.link(mo); mo.rotation_euler = (math.radians(55), 0, math.radians(35))


def facade():
    """One material for every tower: a dark, slightly metallic wall; windows that are a grid of squares, lit in patches (a noise decides which floors), each tower different."""
    m = bpy.data.materials.new('facade'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (0.02, 0.026, 0.036, 1); p.inputs['Roughness'].default_value = 0.4; p.inputs['Metallic'].default_value = 0.25
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    hor = nt.nodes.new('ShaderNodeMath'); hor.operation = 'ADD'; nt.links.new(sep.outputs['X'], hor.inputs[0]); nt.links.new(sep.outputs['Y'], hor.inputs[1])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(hor.outputs[0], cmb.inputs['X']); nt.links.new(sep.outputs['Z'], cmb.inputs['Y'])
    chk = nt.nodes.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 0.55; chk.inputs['Color1'].default_value = (1, 1, 1, 1); chk.inputs['Color2'].default_value = (0, 0, 0, 1)
    nt.links.new(cmb.outputs[0], chk.inputs['Vector'])
    seed = nt.nodes.new('ShaderNodeMath'); seed.operation = 'MULTIPLY'; seed.inputs[1].default_value = 180.0; nt.links.new(oi.outputs['Random'], seed.inputs[0])
    shift = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(seed.outputs[0], shift.inputs['X']); nt.links.new(sep.outputs['Z'], shift.inputs['Y'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.09; nz.inputs['Detail'].default_value = 1.0; nt.links.new(shift.outputs[0], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.52; ramp.color_ramp.elements[1].position = 0.60; nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; nt.links.new(chk.outputs['Fac'], both.inputs[0]); nt.links.new(ramp.outputs['Color'], both.inputs[1])
    glow = nt.nodes.new('ShaderNodeEmission'); glow.inputs['Color'].default_value = (0.72, 0.86, 1.0, 1); glow.inputs['Strength'].default_value = 7.0
    mixr = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(both.outputs[0], mixr.inputs['Fac']); nt.links.new(p.outputs['BSDF'], mixr.inputs[1]); nt.links.new(glow.outputs['Emission'], mixr.inputs[2])
    nt.links.new(mixr.outputs['Shader'], out.inputs['Surface'])
    return m


def ground():
    m = bpy.data.materials.new('wet'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.01, 0.012, 0.018, 1); p.inputs['Roughness'].default_value = 0.1; p.inputs['Metallic'].default_value = 0.4
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, 0)); g = bpy.context.active_object; g.data.materials.append(m)


def tower(x, y, w, d, h, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2)); o = bpy.context.active_object; o.scale = (w, d, h); o.data.materials.append(mat)


mat = facade(); ground()
rnd = random.Random(7 if shot == 'city' else 11)
street = 6.5
for gx in range(-8, 9):
    for gy in range(-14, 15):
        x, y = gx * 14.0, gy * 14.0
        if abs(x) < street + 4:
            continue
        w, d = rnd.uniform(7, 11), rnd.uniform(7, 11)
        h = rnd.choice([30, 40, 55, 70, 95, 130, 160]) * rnd.uniform(0.8, 1.25)
        tower(x + rnd.uniform(-1.5, 1.5), y + rnd.uniform(-1.5, 1.5), w, d, h, mat)
# the lamps of the street: small points of cold light (emission only: no real lamp to keep the render cheap)
lamp = bpy.data.materials.new('lamp'); lamp.use_nodes = True; nt = lamp.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
e.inputs['Color'].default_value = (0.7, 0.85, 1.0, 1); e.inputs['Strength'].default_value = 90.0; nt.links.new(e.outputs[0], o.inputs[0])
for i in range(-22, 23):
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(side * street, i * 14.0, 7.5)); bpy.context.active_object.data.materials.append(lamp)
# the camera: a low flight along the street (city), or a rise along one tower (tower)
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); s.collection.objects.link(cam); s.camera = cam
if shot == 'city':
    cam_data.lens = 24
    for f in range(FRAMES):
        t = f / (FRAMES - 1); e_ = t * t * (3 - 2 * t) * 0.35 + t * 0.65
        cam.location = (math.sin(t * 3.0) * 1.2, -150 + 300 * e_, 5.5 + 4.0 * t); cam.rotation_euler = (math.radians(86 - 4 * t), math.radians(math.sin(t * 2.0) * 1.5), 0)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
else:
    cam_data.lens = 20
    bpy.ops.mesh.primitive_cube_add(size=1, location=(22, 0, 90)); big = bpy.context.active_object; big.scale = (16, 16, 180); big.data.materials.append(mat)
    for f in range(FRAMES):
        t = f / (FRAMES - 1); e_ = t * t * (3 - 2 * t)
        cam.location = (0.0, -30.0, 2.0 + 140 * e_); cam.rotation_euler = (math.radians(104 - 16 * e_), 0, math.radians(-6 + 8 * e_))
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
kit.render(kit.args('out', 'shots3d/' + shot), frames=FRAMES)

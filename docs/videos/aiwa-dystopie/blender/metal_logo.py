"""A look test: the logo of Aiwa (the orb with its stripes, one orbit and a satellite) in two states of the same metal, brushed and felted on one side (solid), liquid on the other, a bridge of drops between them.
Blender, headless, CPU, with the kit of the presentation film.
  python3 metal_logo.py -- --out /tmp/metal --width 1280 --height 720 --samples 48 --still 0"""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit

PINK, VIOLET, CYAN, GOLD = '#f47bcb', '#8b50d8', '#55d9ed', '#ffc46e'
HDR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../aiwa-real/assets/hdri/monochrome_studio_03_1k.hdr')
kit.reset(samples=kit.args('samples', 48, int), fps=12)
kit.hdri(HDR, strength=0.55, rotation=0.9, visible=False, backdrop='#06040c')
bpy.context.scene.cycles.use_adaptive_sampling = True


def metal(name, color, rough, aniso=0.0, felt=0.0, bands=0.0, tone='#8d8ba0'):
    """A metal that is not shiny: pewter with a brushed grain (anisotropy), a felt of fine bumps, stripes engraved in it like those of the logo."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = kit.rgba(tone); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = rough
    if aniso: p.inputs['Anisotropic'].default_value = aniso
    height = None
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if felt:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900.0; n.inputs['Detail'].default_value = 8.0; n.inputs['Roughness'].default_value = 0.7
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); height = n.outputs['Fac']
    if bands:
        w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 2.9; w.inputs['Distortion'].default_value = 3.0; w.inputs['Detail'].default_value = 1.0
        nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.55; nt.links.new(w.outputs['Fac'], ramp.inputs['Fac'])
        height = ramp.outputs['Color'] if height is None else height
        if felt:
            add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(ramp.outputs['Color'], add.inputs[0]); nt.links.new(height, add.inputs[1]); height = add.outputs[0]
        # the stripes are a little darker, as if oxidised in the grooves
        mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; mixc.inputs['B'].default_value = kit.rgba('#2a2733'); nt.links.new(ramp.outputs['Color'], mixc.inputs['Factor']); mixc.inputs['A'].default_value = kit.rgba(tone)
        nt.links.new(mixc.outputs['Result'], p.inputs['Base Color'])
    if height is not None:
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35 if not bands else 0.6; b.inputs['Distance'].default_value = 0.02
        nt.links.new(height, b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def sphere(name, loc, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=128, ring_count=64, location=loc); o = bpy.context.active_object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o


# ground: a dark matte slab, a little reflective
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -1.3)); fl = bpy.context.active_object
fm = kit.material('floor', '#0b0912', metallic=0.4, rough=0.38); fl.data.materials.append(fm)

# the solid orb: brushed, felted pewter, the stripes engraved; one orbit and a satellite
solid = sphere('solid', (-2.2, 0, 0), 1.25, metal('brushed', '#9a97ab', 0.42, aniso=0.85, felt=1.0, bands=1.0))
bpy.ops.mesh.primitive_torus_add(major_radius=2.1, minor_radius=0.022, location=(-2.2, 0, 0), rotation=(math.radians(72), 0, math.radians(8))); orbit = bpy.context.active_object
orbit.data.materials.append(metal('ring', '#b9b6c9', 0.35, aniso=0.7)); bpy.ops.object.shade_smooth()
sat = sphere('sat', (-2.2 + 2.1 * math.cos(0.8), 0.35 * math.sin(0.8) * 2.1, 2.1 * math.sin(0.8) * 0.9), 0.24, metal('sat', '#c9a0b8', 0.3, aniso=0.5))

# the liquid orb: the same orb, its lower half given way: mercury that has not yet fallen
liq_mat = bpy.data.materials.new('liquid'); liq_mat.use_nodes = True; lp = liq_mat.node_tree.nodes['Principled BSDF']
lp.inputs['Base Color'].default_value = kit.rgba('#b8b6c8'); lp.inputs['Metallic'].default_value = 1.0; lp.inputs['Roughness'].default_value = 0.06
bpy.ops.object.metaball_add(type='BALL', radius=1.25, location=(2.2, 0, 0.1)); mb = bpy.context.active_object; mb.name = 'liquid'
mb.data.resolution = 0.025; mb.data.render_resolution = 0.025; mb.data.threshold = 0.45; mb.data.materials.append(liq_mat)
rnd = random.Random(4)
for i, (dx, dz, rr) in enumerate([(0.0, -1.5, 0.78), (0.55, -2.15, 0.5), (-0.5, -2.45, 0.34), (0.15, -3.0, 0.22), (-1.1, -1.35, 0.46), (1.0, -1.6, 0.4)]):
    e = mb.data.elements.new(type='BALL'); e.co = (dx, 0, dz + 0.1); e.radius = rr * 1.35
# a pool of the same metal under it, matte on its edges
bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=0.04, location=(2.2, 0, -1.28)); pool = bpy.context.active_object; pool.data.materials.append(liq_mat); bpy.ops.object.shade_smooth()
# drops that cross from one to the other
for i, (x, z, r) in enumerate([(-0.4, 0.9, 0.12), (0.2, 0.55, 0.09), (0.7, 0.9, 0.07)]):
    sphere('d%d' % i, (x, 0, z), r, liq_mat)


def accent(loc, color, energy, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
accent((-4, -4, 3.5), PINK, 700); accent((4.5, -3.5, 2.5), CYAN, 600); accent((0, -5, 4.5), '#fff2e6', 500, 3.0)
bpy.ops.object.empty_add(location=(0, 0, -0.3)); t = bpy.context.active_object
cam = kit.camera(lens=42, target=t, fstop=2.6); cam.location = (0.4, -11.5, 1.2)
kit.render(kit.args('out', '/tmp/metal'), frames=1)

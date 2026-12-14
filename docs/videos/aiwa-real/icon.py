"""The icon of the application: the orb of the film (the AI), glossy, with its stripes of light and one orbit with a satellite, on black. Blender, CPU.
  python3.13 icon.py -- --out icon3d --width 1024 --height 1024 --samples 128 [--transparent 1]"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../skills/kit/video-kit/shots/blender'))
import bpy, mathutils
import kit
PINK, VIOLET, CYAN, GOLD = '#f47bcb', '#8b50d8', '#55d9ed', '#ffc46e'
kit.reset(samples=kit.args('samples', 128, int), fps=12, transparent=True)
kit.hdri(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/hdri/monochrome_studio_03_1k.hdr'), strength=0.35, rotation=0.6, visible=False)
bpy.context.scene.view_settings.view_transform = 'Standard'
def orb(loc, radius, color_a, color_b, stripes=True, emit=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=128, ring_count=64, location=loc); o = bpy.context.active_object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('orb'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.2; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.03
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = kit.rgba(color_b); ramp.color_ramp.elements[1].color = kit.rgba(color_a)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -radius; mp.inputs['From Max'].default_value = radius
    nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], ramp.inputs['Fac'])
    dark = nt.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.inputs['Factor'].default_value = 0.5
    nt.links.new(ramp.outputs['Color'], dark.inputs['A']); dark.inputs['B'].default_value = (0.01, 0.0, 0.03, 1)
    nt.links.new(dark.outputs['Result'], p.inputs['Base Color'])
    if stripes:
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SIN'
        wv.inputs['Scale'].default_value = 2.1 / radius; wv.inputs['Distortion'].default_value = 2.6; wv.inputs['Detail'].default_value = 1.0; wv.inputs['Detail Scale'].default_value = 0.8; wv.inputs['Phase Offset'].default_value = 1.3
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        rr = nt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = 0.46; rr.color_ramp.elements[1].position = 0.53; nt.links.new(wv.outputs['Fac'], rr.inputs['Fac'])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(rr.outputs['Color'], mul.inputs[0]); mul.inputs[1].default_value = 1.5 * emit
        nt.links.new(mul.outputs[0], p.inputs['Emission Strength']); nt.links.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    o.data.materials.append(m); return o
def ring(loc, radius, thick, color, rot):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thick, major_segments=192, minor_segments=24, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(kit.material('ring', color, emit=color, emit_strength=2.0)); bpy.ops.object.shade_smooth(); return o
def accent(loc, color, energy, size=2.0):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.data.energy = energy; L.data.size = size; L.data.color = kit.rgba(color)[:3]
    L.rotation_euler = (mathutils.Vector((0, 0, 0)) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
orb((0, 0, 0), 1.0, PINK, VIOLET)
tilt = math.radians(24)
ring((0, 0, 0), 1.42, 0.03, GOLD, (tilt + math.radians(90) - math.radians(90), 0, math.radians(-12)))
a = math.radians(32); r = 1.42
sat = orb((math.cos(a) * r, math.sin(a) * r * math.cos(tilt), math.sin(a) * r * math.sin(tilt)), 0.2, CYAN, '#2a8fa0', stripes=False)
accent((-3.2, -3.4, 3.0), PINK, 520); accent((3.6, -2.6, 1.2), CYAN, 380); accent((0, -4, -2), VIOLET, 260)
bpy.ops.object.empty_add(location=(0, 0, 0)); t = bpy.context.active_object
cam = kit.camera(lens=62, target=t, fstop=0)
cam.location = (0, -8.0, 1.5)
kit.render(kit.args('out', 'icon3d'), frames=1)

"""vista_kit.py - what a picture made in Blender is built and lit with (tools/pictures: robotorium_vista.py): materials,
the plain shapes, a sunset sky drawn from nodes, a light-shaft's material, and the render. Run from a script that
imports bpy (Blender 5 as a Python module)."""
import math

import bpy
import bmesh
from mathutils import Vector


def mat(name, color, metal=0.0, rough=0.6, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def box(name, size, at, material, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = obj(name, bm, material)
    o.location = at
    o.rotation_euler = [math.radians(r) for r in rot]
    return o


def cone(name, r, h, at, material, r2=0.0, seg=16):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2, depth=h)
    o = obj(name, bm, material)
    o.location = (at[0], at[1], at[2] + h / 2)
    return o


def quad(name, pts, material):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    return obj(name, bm, material)


def sunset_sky(nt, sun):
    """Indigo overhead, red and gold at the horizon, the sun just above it with its glow, and a band of streaked
    cloud lit from underneath: Blender's physical sky is too pale for this."""
    N, L = nt.nodes.new, nt.links.new
    coord = N('ShaderNodeTexCoord')
    norm = N('ShaderNodeVectorMath'); norm.operation = 'NORMALIZE'
    L(coord.outputs['Generated'], norm.inputs[0])
    xyz = N('ShaderNodeSeparateXYZ'); L(norm.outputs['Vector'], xyz.inputs[0])
    up = N('ShaderNodeMapRange'); up.inputs['From Min'].default_value = -0.02; up.inputs['From Max'].default_value = 0.7
    L(xyz.outputs['Z'], up.inputs['Value'])
    ramp = N('ShaderNodeValToRGB'); L(up.outputs['Result'], ramp.inputs['Fac'])
    els = ramp.color_ramp.elements
    els[0].color = (1.0, 0.36, 0.08, 1); els[1].position = 1.0; els[1].color = (0.015, 0.012, 0.05, 1)
    for at, c in ((0.05, (0.95, 0.18, 0.1)), (0.16, (0.5, 0.08, 0.22)), (0.4, (0.1, 0.05, 0.2))):
        e = els.new(at); e.color = (*c, 1)
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(norm.outputs['Vector'], dot.inputs[0]); dot.inputs[1].default_value = sun
    clamp = N('ShaderNodeMath'); clamp.operation = 'MAXIMUM'; clamp.inputs[1].default_value = 0.0
    L(dot.outputs['Value'], clamp.inputs[0])
    def glow(power, colour, strength):
        pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power
        L(clamp.outputs[0], pw.inputs[0])
        e = N('ShaderNodeEmission'); e.inputs['Color'].default_value = (*colour, 1)
        sc = N('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = strength
        L(pw.outputs[0], sc.inputs[0]); L(sc.outputs[0], e.inputs['Strength'])
        return e, pw
    disc, _ = glow(3000.0, (1.0, 0.8, 0.55), 16.0)
    halo, near = glow(12.0, (1.0, 0.45, 0.12), 1.6)
    # the cloud band: noise on a flat ceiling seen in perspective, streaked across the view
    lift = N('ShaderNodeMath'); lift.operation = 'ADD'; lift.inputs[1].default_value = 0.04
    L(xyz.outputs['Z'], lift.inputs[0])
    flat = N('ShaderNodeVectorMath'); flat.operation = 'DIVIDE'; L(norm.outputs['Vector'], flat.inputs[0])
    comb = N('ShaderNodeCombineXYZ'); [L(lift.outputs[0], comb.inputs[i]) for i in range(3)]
    L(comb.outputs[0], flat.inputs[1])
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 2.2, 1.0)
    L(flat.outputs['Vector'], mp.inputs['Vector'])
    noise = N('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1.4; noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.62
    L(mp.outputs['Vector'], noise.inputs['Vector'])
    cut = N('ShaderNodeMapRange'); cut.inputs['From Min'].default_value = 0.5; cut.inputs['From Max'].default_value = 0.68
    L(noise.outputs['Fac'], cut.inputs['Value'])
    band = N('ShaderNodeMapRange'); band.interpolation_type = 'SMOOTHSTEP'
    band.inputs['From Min'].default_value = 0.42; band.inputs['From Max'].default_value = 0.06
    L(xyz.outputs['Z'], band.inputs['Value'])
    low = N('ShaderNodeMapRange'); low.inputs['From Min'].default_value = 0.0; low.inputs['From Max'].default_value = 0.035
    L(xyz.outputs['Z'], low.inputs['Value'])
    m1 = N('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(cut.outputs['Result'], m1.inputs[0]); L(band.outputs['Result'], m1.inputs[1])
    m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(low.outputs['Result'], m2.inputs[1])
    tint = N('ShaderNodeMix'); tint.data_type = 'RGBA'
    tint.inputs['A'].default_value = (0.32, 0.1, 0.22, 1); tint.inputs['B'].default_value = (1.0, 0.55, 0.22, 1)
    nearc = N('ShaderNodeMath'); nearc.operation = 'POWER'; nearc.inputs[1].default_value = 3.0
    L(clamp.outputs[0], nearc.inputs[0]); L(nearc.outputs[0], tint.inputs['Factor'])
    cloud = N('ShaderNodeMix'); cloud.data_type = 'RGBA'
    L(m2.outputs[0], cloud.inputs['Factor']); L(ramp.outputs['Color'], cloud.inputs['A']); L(tint.outputs['Result'], cloud.inputs['B'])
    bg = nt.nodes['Background']; L(cloud.outputs['Result'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    add1 = N('ShaderNodeAddShader'); L(bg.outputs[0], add1.inputs[0]); L(halo.outputs[0], add1.inputs[1])
    add2 = N('ShaderNodeAddShader'); L(add1.outputs[0], add2.inputs[0]); L(disc.outputs[0], add2.inputs[1])
    L(add2.outputs[0], nt.nodes['World Output'].inputs['Surface'])


def beam_material(name, colour):
    """A light-shaft: adds light and hides nothing (emission over transparent), fading along the length of its object
    (Generated z) and soft at its sides (bright where it is seen through most)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*colour, 1)
    gen = nt.nodes.new('ShaderNodeTexCoord')                           # fading along its length, soft at its sides
    z = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(gen.outputs['Generated'], z.inputs[0])
    fade = nt.nodes.new('ShaderNodeMapRange')
    fade.inputs['To Min'].default_value, fade.inputs['To Max'].default_value = 0.22, 0.0
    nt.links.new(z.outputs['Z'], fade.inputs['Value'])
    face = nt.nodes.new('ShaderNodeLayerWeight')
    face.inputs['Blend'].default_value = 0.5
    soft = nt.nodes.new('ShaderNodeMath'); soft.operation = 'POWER'; soft.inputs[1].default_value = 3.0
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(face.outputs['Facing'], inv.inputs[1])
    nt.links.new(inv.outputs[0], soft.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(fade.outputs['Result'], mul.inputs[0])
    nt.links.new(soft.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


def render(sc, w, h, samples, path):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 0.0
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

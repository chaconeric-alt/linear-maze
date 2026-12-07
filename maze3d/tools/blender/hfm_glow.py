"""hfm_glow.py - the High Fashion Monoids' lamps lit (Eric, 7 Dec: "The red lit areas should glow"). Tripo painted the
lamps into the colour map (the eye in the crown of the disc, the one under its front rim) as soft red spots with a
halo; nothing in the model made them give light. glow() makes an emission map from the colour map: each texel as red
as a lamp, by how much its red stands above its green and blue, keeps its own colour, faded in over its halo, and the
rest is black; it goes to the material's emission at STRENGTH, so Godot draws the lamps lit (and bright enough to
bloom). The map is made 1K: a lamp is a small soft thing."""
import bpy
import numpy as np

STRENGTH = 4.0
SIZE = 1024
LO, HI = 0.22, 0.5                 # how far red stands above green and blue: none at LO, all of it at HI


def lamp_map(px):
    """px: (h, w, 4) floats, the colour map. The emission map, the same shape."""
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    red = r - np.maximum(g, b)
    k = np.clip((red - LO) / (HI - LO), 0.0, 1.0)
    k = k * k * (3 - 2 * k)
    k *= np.clip((r - 0.3) / 0.2, 0.0, 1.0)           # a dark red (a stain, a shadow) is not a lamp
    out = px.copy()
    out[..., :3] *= k[..., None]
    out[..., 3] = 1.0
    return out


def glow(a, look):
    """Light every red lamp of the adopted model's colour map."""
    for m in a.meshes:
        for mat in m.data.materials:
            nt = mat.node_tree
            tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image is not None), None)
            bsdf = nt.nodes.get('Principled BSDF')
            if tex is None or bsdf is None:
                continue
            src = tex.image
            w, h = src.size
            px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)
            em = bpy.data.images.new('HFM_%s_glow' % look, w, h, alpha=False)
            em.pixels.foreach_set(lamp_map(px).ravel())
            em.scale(SIZE, SIZE)
            em.file_format = 'JPEG'
            em.pack()
            node = nt.nodes.new('ShaderNodeTexImage')
            node.image = em
            nt.links.new(tex.inputs['Vector'].links[0].from_socket if tex.inputs['Vector'].links else
                         nt.nodes.new('ShaderNodeTexCoord').outputs['UV'], node.inputs['Vector'])
            nt.links.new(node.outputs['Color'], bsdf.inputs['Emission Color'])
            bsdf.inputs['Emission Strength'].default_value = STRENGTH

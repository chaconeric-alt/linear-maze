"""adopt.py - take a rigged .glb made somewhere else (Tripo, Meshy, by hand) and give it clips.

    import adopt
    a = adopt.Adopted('actors/source/thing.glb', rename={'tripo::Root': 'root', ...})
    a.clip('walk-loop', 0.3, {'leg_l1_a': [(0, (0, 0, 20)), (0.15, (0, 0, -20)), (0.3, (0, 0, 20))]})
    a.export('actors/thing.glb')

Keys are the same as mz.Rig.clip: {bone: [(seconds, (rx, ry, rz) degrees about the MODEL's axes, optional (dx, dy, dz))]}.
The model's axes are whatever the file has: look at it first (tools/inspect_model.py, a.preview()).
Nothing here changes the mesh, the weights or the textures."""
import bpy, math
from mathutils import Vector, Quaternion, Euler, Matrix
import mz


class Adopted:
    def __init__(self, path, rename=None, world_axes=False):
        self.world_axes = world_axes
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
        for o in list(bpy.data.objects):                 # importers leave a bone-shape sphere behind
            if o.type == 'MESH' and not o.vertex_groups and o.name.lower().startswith('icosphere'):
                bpy.data.objects.remove(o)
        arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
        self.ob = arms[0] if arms else None              # None: it came with no skeleton at all; call rerig
        self.meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        if self.ob is None:
            self.names = []
            return
        if self.ob.animation_data:                       # whatever came with it is replaced
            self.ob.animation_data_clear()
        for old, new in (rename or {}).items():
            b = self.ob.data.bones.get(old)
            if b is None:
                raise KeyError('no bone called %r' % old)
            b.name = new                                  # vertex groups follow the bone's new name
        for pb in self.ob.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        bpy.context.view_layer.objects.active = self.ob
        self.names = []

    def decimate(self, ratio):
        """Thin the mesh to ratio of its triangles. Weights and UVs survive; do it before writing clips."""
        for m in self.meshes:
            bpy.context.view_layer.objects.active = m
            mod = m.modifiers.new('thin', 'DECIMATE')
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            # the armature modifier must stay last
            while m.modifiers[0].name != 'thin':
                bpy.ops.object.modifier_move_up(modifier='thin')
            bpy.ops.object.modifier_apply(modifier='thin')
        bpy.context.view_layer.objects.active = self.ob

    def bones(self):
        return [b.name for b in self.ob.data.bones]

    def rerig(self, bones, assign, normals=False):
        """Throw the skeleton away and build a new one. For machines, where every part is rigid.
        bones: [(name, parent or None, head, tail)] in world space. assign(world position, set of old bone names the
        vertex followed) -> the new bone it follows wholly, or {bone: weight} to share it between bones (for soft things);
        with normals, assign(position, followed, the vertex's normal in world space): which way a surface faces tells
        a sleeve from the coat beside it. The mesh is baked to world space, so afterwards the
        model's axes are the world's and clips need no world_axes."""
        import bmesh
        old = self.ob
        for m in self.meshes:
            names = [g.name for g in m.vertex_groups]
            wm = m.matrix_world.copy()
            pick = []
            nm = wm.to_3x3().inverted().transposed()
            for v in m.data.vertices:
                followed = {names[g.group] for g in v.groups if g.weight > 0.25}
                if normals:
                    pick.append(assign(wm @ v.co, followed, (nm @ v.normal).normalized()))
                else:
                    pick.append(assign(wm @ v.co, followed))
            for mod in list(m.modifiers):
                if mod.type == 'ARMATURE':
                    m.modifiers.remove(mod)
            m.parent = None
            m.data.transform(wm)
            m.matrix_world = Matrix.Identity(4)
            m.vertex_groups.clear()
            groups = {}                                  # bone -> ([vertex], [weight])
            for i, b in enumerate(pick):
                for bn, wt in (b.items() if isinstance(b, dict) else ((b, 1.0),)):   # one bone, or a blend {bone: weight}
                    if wt > 0.004:
                        groups.setdefault(bn, []).append((i, wt))
            for b, lst in groups.items():
                vg = m.vertex_groups.new(name=b)
                for i, wt in lst:
                    vg.add([i], wt, 'REPLACE')
            self.counts = {b: len(lst) for b, lst in groups.items()}
        for o in list(bpy.data.objects):
            if o.type in ('ARMATURE', 'EMPTY'):
                bpy.data.objects.remove(o)
        arm = bpy.data.armatures.new('rig')
        ob = bpy.data.objects.new('rig', arm)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT')
        for (name, parent, head, tail) in bones:
            eb = arm.edit_bones.new(name)
            eb.head, eb.tail = Vector(head), Vector(tail)
            if parent:
                eb.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        for m in self.meshes:
            m.parent = ob
            m.modifiers.new('Armature', 'ARMATURE').object = ob
        for pb in ob.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        self.ob = ob
        self.world_axes = False

    def split_off(self, name, parent, pick, head, tail):
        """Give some of the mesh a bone of its own (a saw blade, a wheel): every vertex for which pick(world position)
        is true follows the new bone and nothing else. head and tail are in world space; the bone spins about that line."""
        inv = self.ob.matrix_world.inverted()
        bpy.context.view_layer.objects.active = self.ob
        bpy.ops.object.mode_set(mode='EDIT')
        eb = self.ob.data.edit_bones.new(name)
        eb.head = inv @ Vector(head)
        eb.tail = inv @ Vector(tail)
        eb.parent = self.ob.data.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        n = 0
        for m in self.meshes:
            ids = [v.index for v in m.data.vertices if pick(m.matrix_world @ v.co)]
            if not ids:
                continue
            for g in m.vertex_groups:
                g.remove(ids)
            m.vertex_groups.new(name=name).add(ids, 1.0, 'REPLACE')
            n += len(ids)
        self.ob.pose.bones[name].rotation_mode = 'QUATERNION'
        return n

    def clip(self, name, length, keys, fps=30):
        if self.world_axes:                          # the armature sits crooked in the file: keys are in world axes
            M = self.ob.matrix_world.to_3x3().normalized()
            Mi = M.inverted()
            conv = {}
            for b, ks in keys.items():
                out = []
                for k in ks:
                    R = Euler([math.radians(x) for x in k[1]], 'XYZ').to_matrix()
                    e = (Mi @ R @ M).to_euler('XYZ')
                    kk = (k[0], tuple(math.degrees(x) for x in e))
                    if len(k) > 2:
                        kk += (tuple(Mi @ Vector(k[2])),)
                    out.append(kk)
                conv[b] = out
            keys = conv
        mz.Rig.clip(self, name, length, keys, fps)
        self.names.append(name)

    def export(self, path):
        mz.export(path)

    def preview(self, path, clip, t, look_from=(1.6, -1.6, 1.0), look_at=(0, 0, 0.3), res=(560, 420)):
        """A picture of one moment of one clip."""
        ad = self.ob.animation_data
        for tr in ad.nla_tracks:                     # only this clip: the others must not leak into the picture
            tr.mute = True
        for pb in self.ob.pose.bones:
            pb.rotation_quaternion = Quaternion()
            pb.location = (0, 0, 0)
            pb.scale = (1, 1, 1)
        ad.action = bpy.data.actions[clip]
        try:
            ad.action_slot = ad.action.slots[0]
        except Exception:
            pass
        bpy.context.scene.frame_set(int(round(t * bpy.context.scene.render.fps)))
        bpy.context.view_layer.update()
        sc = bpy.context.scene
        sc.view_settings.view_transform = 'Standard'
        mz.preview(path, look_from, look_at, res, 16)
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.82, 0.86, 1)
        ad.action = None
        for pb in self.ob.pose.bones:
            pb.rotation_quaternion = Quaternion()
            pb.location = (0, 0, 0)
            pb.scale = (1, 1, 1)
        for tr in ad.nla_tracks:
            tr.mute = False
        bpy.context.scene.frame_set(0)


def plain_jpegs(path, quality=90, change=None):
    """Write a .glb's JPEG maps again as plain baseline JPEGs. A map Blender has changed (made smaller) and written
    carries an ICC profile that Godot 4.7's JPEG reader refuses ("Couldn't load image"), and the model then imports
    with no colour (the Turbo Cricket, 4 Dec). The buffer is laid out again with the new sizes; nothing else changes.
    change(PIL image) -> PIL image, if given, alters each map on the way (another colour for a second kind)."""
    import json, struct, io
    from PIL import Image
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    doc = json.loads(b[20:20 + n])
    at = 20 + n + 8
    views = doc['bufferViews']
    blobs = [b[at + v.get('byteOffset', 0):at + v.get('byteOffset', 0) + v['byteLength']] for v in views]
    for im in doc.get('images', []):
        if im.get('mimeType') == 'image/jpeg' and 'bufferView' in im:
            out = io.BytesIO()
            pic = Image.open(io.BytesIO(blobs[im['bufferView']])).convert('RGB')
            (change(pic) if change else pic).save(out, 'JPEG', quality=quality)
            blobs[im['bufferView']] = out.getvalue()
    data = b''
    for v, blob in zip(views, blobs):
        data += b'\0' * (-len(data) % 4)
        v['byteOffset'] = len(data)
        v['byteLength'] = len(blob)
        data += blob
    data += b'\0' * (-len(data) % 4)
    doc['buffers'][0]['byteLength'] = len(data)
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(data)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
        f.write(struct.pack('<II', len(data), 0x004E4942) + data)


def paint(a, path, views=((0, -3.0, 0.6), (3.0, 0, 0.6), (-2.2, -2.2, 1.4), (0, 3.0, 0.6)), look_at=(0, 0, 0.5), res=(420, 480)):
    """Pictures of the model from each of views, side by side in one file, each bone's vertices in a colour of their
    own (the colour of the bone it follows most), to see what a new skeleton holds."""
    import colorsys, os
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = a.meshes[0]
    names = [g.name for g in m.vertex_groups]
    col = {n: colorsys.hsv_to_rgb((i * 0.618) % 1, 0.55 + 0.45 * (i % 2), 1.0 - 0.35 * (i % 3 == 2)) for i, n in enumerate(sorted(names))}
    ca = m.data.color_attributes.new('bone', 'FLOAT_COLOR', 'POINT')
    for v in m.data.vertices:
        g = max(v.groups, key=lambda g: g.weight) if v.groups else None
        c = col[names[g.group]] if g else (0, 0, 0)
        ca.data[v.index].color = (c[0], c[1], c[2], 1)
    keep = list(m.data.materials)
    mat = bpy.data.materials.new('bones')
    mat.use_nodes = True
    attr = mat.node_tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = 'bone'
    mat.node_tree.links.new(attr.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    m.data.materials.clear()
    m.data.materials.append(mat)
    shots = []
    for i, frm in enumerate(views):
        shots.append(path.replace('.png', '_%d.png' % i))
        mz.preview(shots[-1], frm, look_at, res, 16)
    sheet = Image.new('RGB', (res[0] * len(shots), res[1]))
    for i, s in enumerate(shots):
        sheet.paste(Image.open(s).convert('RGB'), (i * res[0], 0))
        os.remove(s)
    sheet.save(path)
    m.data.materials.clear()
    for k in keep:
        m.data.materials.append(k)
    m.data.color_attributes.remove(ca)

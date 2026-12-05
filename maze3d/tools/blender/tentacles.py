"""tentacles.py - a skeleton found in the surface of something soft with many arms (the Slorn, from Tripo), not laid
by hand: too many arms, fused where they leave the body, curling every way.

How: a core is chosen (the body: every vertex inside an ellipsoid). Each vertex outside it is given its distance from
the core, walking over the surface. The surface is cut in bands of that distance, every `step`; in each band, each
separate patch (a ring round one arm) is a node, joined to the node in the band below that it grew from. That makes a
tree, rooted on the core: an arm is a chain of nodes, and two arms fused near the body are one chain that forks. Each
node's middle is a joint; each bone runs from its parent's joint to its own. Little patches at the ends (fewer than
`least` vertices) fold back into the node before them. Each vertex follows the bone of the stretch it lies on, then
the weights are smoothed over the surface, so arms bend softly and forks and the body's edge do not tear.

Pieces that do not touch the main surface (eyes, teeth) follow whatever the nearest vertex of it follows.

Each chain of bones from the core out, taking the larger branch at a fork, is a strand: Strand.bones in order,
Strand.root (where it leaves the body) and Strand.tip; a smaller branch at a fork starts a strand of its own, its
first bone the child of the fork. Bone names: 's<strand>_<n>', n from 0 at the root.
All positions are world space, as Adopted.rerig takes them (the mesh is baked to world space there)."""
import heapq
import bmesh
from mathutils import Vector


def pieces(adj, ids):
    """The separate pieces among the vertices ids, joined by the edges in adj (each vertex's neighbours)."""
    out, left = [], set(ids)
    while left:
        s = left.pop()
        seen, todo = {s}, [s]
        while todo:
            x = todo.pop()
            for o in adj[x]:
                if o in left:
                    left.discard(o)
                    seen.add(o)
                    todo.append(o)
        out.append(seen)
    return out


class Strand:
    def __init__(self, label, parent_bone):
        self.label = label
        self.parent_bone = parent_bone        # 'body', or the bone it forks from
        self.bones = []                       # names, root first
        self.joints = []                      # each bone's tail, root first
        self.root = None                      # the first bone's head
        self.kind = 'arm'                     # adopt_ scripts may sort them ('snout', 'crown', ...)

    @property
    def tip(self):
        return self.joints[-1]


class Tentacles:
    def __init__(self, mesh, inside, step=0.1, least=8, body=('body', None, None), extra=(), attach=None, core_weights=None):
        """mesh: the joined mesh object; inside(p) -> True for the body's vertices; body: (name, head, tail).
        For a body that is more than one bone (a head on it, a jaw): extra, more bones [(name, parent, head, tail)];
        attach(p) -> the bone a chain starting at p grows from (the body if not given); core_weights(p) -> {bone:
        weight} for a vertex of the body (all the body's if not given)."""
        self.step, self.least = step, least
        self.body, self.body_head, self.body_tail = body
        self.extra = list(extra)
        self.attach = attach or (lambda p: self.body)
        self.core_weights = core_weights or (lambda p: {self.body: 1.0})
        wm = mesh.matrix_world
        bm = bmesh.new()
        bm.from_mesh(mesh.data)
        bm.verts.ensure_lookup_table()
        self.P = [wm @ v.co for v in bm.verts]
        self.adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
        bm.free()
        everything = self._pieces(set(range(len(self.P))))
        self.main = max(everything, key=len)
        self.loose = [p for p in everything if p is not self.main]
        self.core = {i for i in self.main if inside(self.P[i])}
        self._distances()
        self._nodes()
        self._prune()
        self._strands()

    # ------------------------------------------------------------------ the surface
    def _pieces(self, ids):
        return pieces(self.adj, ids)

    def _distances(self):
        """How far each vertex is from the core over the surface, and the vertex it was reached from."""
        self.d, self.came = {}, {}
        hq = []
        for i in self.main - self.core:
            if any(o in self.core for o in self.adj[i]):
                self.d[i] = 0.0
                self.came[i] = None
                hq.append((0.0, i))
        heapq.heapify(hq)
        while hq:
            dd, x = heapq.heappop(hq)
            if dd > self.d[x]:
                continue
            for o in self.adj[x]:
                if o in self.core or o not in self.main:
                    continue
                nd = dd + (self.P[x] - self.P[o]).length
                if nd < self.d.get(o, 1e9):
                    self.d[o] = nd
                    self.came[o] = x
                    heapq.heappush(hq, (nd, o))

    def _nodes(self):
        """The patches of each band, each joined to the node it grew from."""
        band = {i: int(d / self.step) for i, d in self.d.items()}
        self.node_of, self.nodes = {}, []
        for k in sorted(set(band.values())):
            ids = {i for i, b in band.items() if b == k}
            for patch in self._pieces(ids):
                n = len(self.nodes)
                self.nodes.append({'verts': set(patch), 'band': k, 'parent': None, 'kids': []})
                for i in patch:
                    self.node_of[i] = n
        for n, nd in enumerate(self.nodes):
            low = min(nd['verts'], key=lambda i: self.d[i])
            came = self.came[low]
            nd['parent'] = self.node_of[came] if came is not None else None
            if nd['parent'] is not None:
                self.nodes[nd['parent']]['kids'].append(n)

    def _prune(self):
        """Little end patches fold into the node before them (or, at the root, into the body)."""
        changed = True
        while changed:
            changed = False
            for n, nd in enumerate(self.nodes):
                if nd is None or nd['kids'] or len(nd['verts']) >= self.least:
                    continue
                p = nd['parent']
                if p is None:
                    self.core |= nd['verts']
                    for i in nd['verts']:
                        del self.node_of[i]
                else:
                    self.nodes[p]['verts'] |= nd['verts']
                    self.nodes[p]['kids'].remove(n)
                    for i in nd['verts']:
                        self.node_of[i] = p
                self.nodes[n] = None
                changed = True
        for nd in self.nodes:
            if nd is not None:
                nd['joint'] = sum((self.P[i] for i in nd['verts']), Vector()) / len(nd['verts'])
                nd['dmid'] = sum(self.d[i] for i in nd['verts']) / len(nd['verts'])

    # ------------------------------------------------------------------ bones
    def _size(self, n):
        nd = self.nodes[n]
        return 1 + sum(self._size(k) for k in nd['kids'])

    def _strands(self):
        """Chains from the core out, the larger branch first; their bones, named and placed."""
        self.strands, self.bone_of_node, self.bones = [], {}, []
        roots = [n for n, nd in enumerate(self.nodes) if nd is not None and nd['parent'] is None]
        todo = [(n, None) for n in roots]
        while todo:
            n, parent_bone = todo.pop(0)
            st = Strand(len(self.strands), parent_bone or self.attach(self._attach(n)))
            self.strands.append(st)
            while n is not None:
                nd = self.nodes[n]
                if nd['parent'] is None:
                    head = self._attach(n)
                    st.root = head
                else:
                    head = self.nodes[nd['parent']]['joint']
                    if st.root is None:
                        st.root = head
                tail = nd['joint']
                if (tail - head).length < 0.01:
                    tail = head + (tail - head + Vector((0, 0, -1e-3))).normalized() * 0.01
                name = 's%d_%d' % (st.label, len(st.bones))
                self.bones.append((name, st.parent_bone if not st.bones else st.bones[-1], tuple(head), tuple(tail)))
                st.bones.append(name)
                st.joints.append(tail)
                self.bone_of_node[n] = name
                kids = sorted(nd['kids'], key=self._size, reverse=True)
                for k in kids[1:]:
                    todo.append((k, name))
                n = kids[0] if kids else None

    def _attach(self, n):
        """Where a root node leaves the body: the middle of its vertices nearest the core."""
        nd = self.nodes[n]
        near = [i for i in nd['verts'] if self.d[i] < self.step * 0.3] or list(nd['verts'])
        return sum((self.P[i] for i in near), Vector()) / len(near)

    def all_bones(self):
        h, t = self.body_head, self.body_tail
        return [(self.body, None, tuple(h), tuple(t))] + [(n, p, tuple(a), tuple(b)) for n, p, a, b in self.extra] + self.bones

    # ------------------------------------------------------------------ weights
    def weights(self, rounds=6, loose=None):
        """{vertex index: {bone: weight}}: each vertex follows the bone of its stretch, then smoothed over the surface.
        loose(middle) -> {bone: weight} or None, for a loose piece (by where its middle is); None, or no loose given:
        each of its vertices as the nearest vertex of the main surface."""
        w = {}
        for i in self.core:
            w[i] = dict(self.core_weights(self.P[i]))
        for i, n in self.node_of.items():
            nd = self.nodes[n]
            near = [n] + nd['kids']
            best = min(near, key=lambda m: self._seg(i, m))
            w[i] = {self.bone_of_node[best]: 1.0}
        for _ in range(rounds):
            nw = {}
            for i, wi in w.items():
                acc = dict(wi)
                k = 1
                for o in self.adj[i]:
                    if o in w:
                        k += 1
                        for b, x in w[o].items():
                            acc[b] = acc.get(b, 0.0) + x
                nw[i] = {b: x / k for b, x in acc.items() if x / k > 0.02}
            w = nw
        for i, wi in w.items():
            s = sum(wi.values())
            w[i] = {b: x / s for b, x in wi.items()}
        for piece in self.loose:                       # eyes, teeth: as the nearest vertex of the body does
            mid = sum((self.P[i] for i in piece), Vector()) / len(piece)
            own = loose(mid) if loose else None
            for i in piece:
                if own:
                    w[i] = own
                    continue
                j = min(w, key=lambda m: (self.P[m] - self.P[i]).length_squared)
                w[i] = w[j]
        return w

    def _seg(self, i, n):
        nd = self.nodes[n]
        a = self.nodes[nd['parent']]['joint'] if nd['parent'] is not None else self._attach(n)
        b = nd['joint']
        p, ab = self.P[i], b - a
        t = 0.0 if ab.length_squared < 1e-9 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return (p - (a + ab * t)).length

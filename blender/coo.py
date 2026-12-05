"""The wee coo: a chunky toy Highland cow every costume is built on.

Authored in Unity space (x right, y up, z forward = the way the coo faces), metres.
A coo stands about 0.30 m tall. Anchor points for costumes are in ANCHOR.

The fur is modelled as real hanging locks (tiers round the body, a parting down the spine, a layered fringe
falling over the brow, cheek tufts, a tail tuft) melted into one soft skin. Every vertex then remembers which
lock it belongs to and how far down that lock it sits, so the colour can run dark at the root and sun-bleached
at the tip, with a little hue jitter per lock. That depth survives plain lighting and the Unity triplanar fur.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bpy, bmesh
from mathutils import Vector, noise
from mathutils.kdtree import KDTree

FUR = {
    'ginger': ('c8682a', 'eca561', '7e3714'),
    'red': ('a8402a', 'd5714a', '611e13'),
    'dun': ('d9b064', 'f4dba0', '94692e'),
    'black': ('3a3330', '6e625a', '1a1614'),
    'white': ('e9e1d2', 'fffbf2', 'b2a590'),
    'silver': ('a9a6a3', 'dcdad6', '68645f'),
    'brindle': ('7a4a2a', 'ad774c', '3f2317'),
    'heather': ('8e5a9e', 'bd90ca', '553060'),
    'loch': ('2f5e86', '5f90ba', '1a3753'),
    'sky': ('7cc0e6', 'b8e3f7', '4888b0'),
    'moss': ('4f8a3a', '8cc062', '2c5620'),
    'pink': ('e58aa8', 'f9c4d4', 'ad5272'),
}
HORN, HORNTIP = hexc('f3e7cf'), hexc('8a7058')
NOSE, NOSED = hexc('eeb3a3'), hexc('6a3236')
EYE = hexc('1a1210')
HOOF = hexc('3b2a22')
BLUSH = hexc('f08c98')

# Where costumes attach. Head top is just above the fringe; brow is under the horns.
ANCHOR = {
    'top': (0, .300, .075),      # crown of the head, for hats
    'brow': (0, .262, .150),     # forehead, for visors/headbands
    'eyes': (0, .222, .178),     # eye line, for glasses
    'nose': (0, .172, .208),     # tip of the muzzle
    'chin': (0, .128, .170),     # under the muzzle, for beards/bow ties
    'neck': (0, .140, .110),     # where a scarf or collar goes
    'chest': (0, .115, .160),    # front of the body
    'back': (0, .170, -.110),    # back, for capes, backpacks, wings
    'belly': (0, .070, .120),
    'side': (.150, .120, .040),  # right side (+x), for held props; mirror for left
    'base': (0, 0, 0),
}
HEAD = Vector((0, .212, .100))
BODY = Vector((0, .125, -.015))

# Unity only knows the materials Build.cs makes; the face parts map onto those (glossy eyes, waxy horns).
REMAP = {'Skin': 'Paint', 'Eye': 'Glass', 'Horn': 'Plastic'}


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- coo-sized primitives: round where it shows, cheap where it doesn't -------------------------------------
class CooPart(Part):
    def ball(self, r, color, mat='Paint', pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), sub=2, **kw):
        """Icosphere sized to how big it is on a 30 cm coo (kit's ball is sized for furniture)."""
        re = r * max(scale)
        sub = 1 if re < .0042 else 2 if re < .042 else 3
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
        return self.add(b, color, mat, rot, pos, scale, **kw)

    def torus(self, R, r, color, mat='Metal', pos=(0, 0, 0), rot=(0, 0, 0), seg=20, rs=8, arc=1.0, scale=(1, 1, 1), **kw):
        seg = max(12, min(seg, int(10 + R * 120)))
        rs = min(rs, 6 if r < .006 else 8)
        kw.setdefault('exact', True)
        return Part.torus(self, R, r, color, mat, pos=pos, rot=rot, seg=seg, rs=rs, arc=arc, scale=scale, **kw)


class CooModel(Model):
    def __init__(self, name, folder='Coos', **kw):
        Model.__init__(self, name, folder, **kw)
        self.parts = [CooPart(name)]

    def finish(self, export=True):
        for p in self.parts:
            p.mats = [REMAP.get(x, x) for x in p.mats]
            if p.normals is None: p.normals = _normals(p, self.angle)
        # two slots can now share a name (Skin and Paint): merge them so the FBX has one slot each
        for p in self.parts:
            uniq = list(dict.fromkeys(p.mats))
            if len(uniq) != len(p.mats):
                idx = [uniq.index(x) for x in p.mats]
                for f in p.bm.faces: f.material_index = idx[f.material_index]
                p.mats = uniq
        return Model.finish(self, export)


SOFT = {'Fur', 'Gold', 'Crystal', 'Bronze', 'Moon', 'Knit'}


def _normals(p, angle):
    """Fur (and what replaces it on the legends) is shaded fully smooth; hard pieces keep a crisp edge past `angle`."""
    def fn(me):
        soft = {i for i, m_ in enumerate(p.mats) if m_ in SOFT}
        lim = math.cos(math.radians(angle))
        vf = [[] for _ in me.vertices]
        for f in me.polygons:
            for v in f.vertices: vf[v].append(f)
        out = []
        for f in me.polygons:
            n0, fs = f.normal, f.material_index in soft
            for li in f.loop_indices:
                acc = Vector()
                for g in vf[me.loops[li].vertex_index]:
                    if fs:
                        if g.material_index == f.material_index: acc += g.normal * g.area
                    elif g.normal.dot(n0) > lim:
                        acc += g.normal * g.area
                out.append(acc.normalized() if acc.length > 1e-12 else n0.copy())
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.normals_split_custom_set(out)
    return fn


# ---- fur ---------------------------------------------------------------------------------------------------
def _melt(shapes, voxel, smooth):
    t = Part('t')
    for sh in shapes:
        if sh[0] == 'ball':
            t.ball(sh[2], (1, 1, 1), pos=sh[1], scale=sh[3] if len(sh) > 3 else (1, 1, 1), sub=3)
        else:
            pts, rs = spline(sh[1], sh[2], 5)
            t.tube(pts, rs, (1, 1, 1), seg=12, exact=True)
            for q, r in ((pts[0], rs[0]), (pts[-1], rs[-1])): t.ball(r, (1, 1, 1), pos=q, sub=2)
    me = bpy.data.meshes.new('b')
    t.bm.to_mesh(me)
    t.bm.free()
    ob = bpy.data.objects.new('b', me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode, m.voxel_size = 'VOXEL', voxel
    m = ob.modifiers.new('s', 'SMOOTH'); m.factor, m.iterations = .5, smooth
    bpy.context.view_layer.update()
    ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return ev


def _decimate(b, tris):
    me = bpy.data.meshes.new('c')
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new('c', me)
    bpy.context.scene.collection.objects.link(ob)
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / max(1, n)); m.use_symmetry, m.symmetry_axis = True, 'X'
    bpy.context.view_layer.update()
    ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    out = bmesh.new()
    out.from_mesh(ev)
    bmesh.ops.triangulate(out, faces=out.faces[:])
    return out


def shaggy(part, shapes, color, colorfn=None, voxel=.0042, locks=.0011, mat='Fur', tris=1900, seed=0, droop=1.0, L=None, groove=.0045):
    """Melt blobs and locks into one soft skin, carve a groove where two locks meet, add a strand-wise wobble,
    then thin it to `tris` and relax it so nothing ends in a shard."""
    ev = _melt(shapes, voxel, 3)
    b = bmesh.new()
    b.from_mesh(ev)
    b.normal_update()
    off = Vector((seed * 1.7, seed * .3, 0))
    kd = L.tree() if L else None
    for v in b.verts:
        n, p = v.normal, v.co.copy()
        s = noise.noise(Vector((p.x * 70, p.y * 14, p.z * 70)) + off)
        c = noise.noise(Vector((p.x * 22, p.y * 16, p.z * 22)) + off * 2)
        d = locks * (.8 * s + .5 * c)
        if kd: d -= groove * L.crease(kd, p) ** 1.5
        v.co = p + n * d
        if n.y < -.35: v.co.y -= locks * droop * (-n.y - .35) * 1.2
    b = _decimate(b, tris)
    bmesh.ops.smooth_vert(b, verts=b.verts[:], factor=.3, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    return part.add(b, color, mat, colorfn=colorfn, vary=0)


class Locks:
    """The hanging locks of hair: shapes to melt, plus a lookup of (lock, how far down it) for colouring."""

    def __init__(self, seed):
        self.shapes, self.samples, self.r = [], [], random.Random(seed)
        self.jit = []

    def lock(self, pts, rs, k=1.0):
        i = len(self.jit)
        self.jit.append((self.r.uniform(-1, 1), self.r.uniform(-1, 1)))
        self.shapes.append(('limb', pts, rs))
        q, rr = spline(pts, rs, 5)
        n = len(q) - 1
        for j, (p, r) in enumerate(zip(q, rr)):
            self.samples.append((p, i, j / n * k, r))

    def crease(self, kd, p):
        """1 in the valley between two locks, 0 on top of one (or on bare body)."""
        hits = kd.find_n(p, 24)
        if not hits: return 0.0
        _, j1, d1 = hits[0]
        a, r1 = self.samples[j1][1], self.samples[j1][3]
        if d1 > r1 * 1.9: return 0.0
        for _, j, d in hits[1:]:
            if self.samples[j][1] != a:
                return (1 - smoothstep(0, r1 * .55, d - d1)) * smoothstep(r1 * 1.9, r1 * 1.2, d1)
        return 0.0

    def tree(self):
        kd = KDTree(len(self.samples))
        for j, (p, *_x) in enumerate(self.samples): kd.insert(p, j)
        kd.balance()
        return kd


def _hang(L, root, out, L_, r0, down=1.0, spread=1.0, tip=.50, k=1.0):
    """A lock that leaves the skin at root, bellies outwards, then hangs down to a soft rounded point."""
    root, out = Vector(root), Vector(out).normalized()
    p1 = root + out * .018 * spread - Vector((0, .010 + L_ * .16, 0)) * down
    p2 = p1 + out * .008 * spread - Vector((0, L_ * .46, 0)) * down
    p3 = p2 + out * .001 * spread - Vector((0, L_ * .38, 0)) * down
    L.lock([root, p1, p2, p3], [r0, r0 * 1.04, r0 * .86, r0 * tip], k)


def _coat(seed, bx, by, bz, hs, fringe):
    """All the fur shapes for one coo."""
    H = HEAD
    L = Locks(seed)
    r = L.r
    B = Vector((0, .118 * by, -.018))
    rx, ry, rz = .125 * bx, .100 * by, .123 * bz
    core = [
        ('ball', tuple(B), .112, (1.08 * bx, .92 * by, 1.06 * bz)),                   # body
        ('ball', (0, .140 * by, .040), .092, (1.04 * bx, .95 * by, 1.0)),           # chest
        ('ball', (H.x, H.y, H.z), .094 * hs, (1.12, 1.0, 1.0)),                      # head
        ('ball', (0, H.y + .050 * hs, H.z - .004 * hs), .058 * hs, (1.22, .85, 1.08)),  # poll: the mop between the horns
    ]
    # body: three tiers of fat locks all the way round, each hanging over the one below, flaring to an A-line hem
    for tier, (yf, n, Ln, rr, fl) in enumerate(((.78, 8, .066, .029, .9), (.30, 11, .066, .030, .75), (-.18, 13, .056, .029, .8))):
        yr = B.y + yf * ry
        kk = math.sqrt(max(.05, 1 - yf * yf))
        for i in range(n):
            a = (i + (tier % 2) * .5) / n * math.tau + r.uniform(-.07, .07)
            sx, cz = math.sin(a), math.cos(a)
            if tier == 0 and cz > .5: continue          # the head covers the top of the chest
            root = Vector((B.x + sx * rx * kk * (.86 - tier * .03), yr, B.z + cz * rz * kk * (.86 - tier * .03)))
            _hang(L, root, (sx, 0, cz), Ln * r.uniform(.85, 1.15) * by, rr * r.uniform(.92, 1.08), spread=fl)
    # the parting down the spine: locks fall away to each side
    for i in range(4):
        z = B.z + .075 * bz - i * .052 * bz
        for s in (-1, 1):
            root = Vector((s * .010, B.y + ry * .98 - abs(i - 1.5) * .005, z))
            L.lock([root, root + Vector((s * .032, -.002, 0)), root + Vector((s * .064 * bx, -.028, 0)), root + Vector((s * .076 * bx, -.060, -.002))],
                   [.024, .026, .022, .015])
    # head: cheek tufts that frame the face, and hair behind the ears
    for s in (-1, 1):
        for j, (dx, dy, dz, Ln) in enumerate(((.078, .026, .036, .058), (.088, .040, -.006, .066), (.068, .052, -.048, .062))):
            root = Vector((s * dx * hs, H.y + dy * hs, H.z + dz * hs))
            _hang(L, root, (s, 0, .4 - j * .45), Ln * hs, .025 * hs, spread=.8)
        root = Vector((s * .052 * hs, H.y - .008 * hs, H.z + .070 * hs))      # beside the muzzle
        _hang(L, root, (s, -.2, .7), .030 * hs, .018 * hs, spread=.5)
    # the fringe: a domed mop from the poll, falling forward over the brow in fat scalloped locks; eyes peek out below
    f = fringe
    for i in range(5):                     # back layer: the dome, highest in the middle
        a = (i - 2) / 2
        x = a * .060 * hs
        top = (.085 - a * a * .014) * hs
        root = Vector((x * .5, H.y + .064 * hs, H.z - .026 * hs))
        L.lock([root, Vector((x * .85, H.y + top, H.z + .020 * hs)), Vector((x * 1.02, H.y + top - .020 * hs, H.z + .060 * hs)),
                Vector((x * 1.08, H.y + top - .040 * hs, H.z + .080 * hs))],
               [.026 * hs * f, .028 * hs * f, .025 * hs * f, .020 * hs * f], .7)
    # front layer: a long lock down the middle, shorter ones just over each eye, long ones framing the cheeks
    for a, tipy, rr in ((0, .024, .019), (-.42, .038, .020), (.42, .037, .020), (-.80, .030, .020), (.80, .031, .020), (-1.08, .006, .018), (1.08, .007, .018)):
        x = a * .074 * hs
        lift = a * a * .020
        root = Vector((x * .55, H.y + (.076 - lift) * hs, H.z + .028 * hs))
        mid = Vector((x * .95, H.y + (.072 - lift * 1.1) * hs, H.z + (.084 - abs(a) * .014) * hs))
        tip = Vector((x * 1.05 + r.uniform(-.002, .002), H.y + (tipy - .006 * (f - 1)) * hs, H.z + (.100 - abs(a) ** 2 * .022) * hs))
        bend = mid.lerp(tip, .5) + Vector((0, .002, .008)) * hs
        L.lock([root, mid, bend, tip], [rr * hs * f, rr * 1.1 * hs * f, rr * .95 * hs * f, rr * .55 * hs * f], k=1.15)
    # tail tuft
    L.lock([(0, .110, -.150 * bz), (0, .084, -.158 * bz), (0, .060, -.156 * bz), (0, .042, -.148 * bz)], [.014, .020, .018, .010])
    return core, L


def _furshade(top, bot, base, L, seed, blush=.3, hs=1.0):
    lo, hi, mid = hexc(bot), hexc(top), hexc(base)
    kd = L.tree()
    cheeks = [Vector((s * .066 * hs, HEAD.y - .014 * hs, HEAD.z + .072 * hs)) for s in (-1, 1)]

    def fn(c, _b):
        p, j, _d = kd.find(c)
        _, li, t, rr = L.samples[j]
        near = smoothstep(rr * 2.4, rr * 1.05, _d)          # 1 on the lock, 0 on bare body
        cr = L.crease(kd, c)                                  # valleys between locks
        tip = min(1.0, t) * near * (1 - cr * .7)
        h = max(0, min(1, (c.y - .02) / .30))
        k = mixc(lo, mid, smoothstep(0, .55, h) * .75 + .25)              # lower coat a touch darker
        k = mixc(k, lo, (1 - tip) * .30 * (1 - near * .4) + cr * .42)     # roots and creases deepen
        k = mixc(k, hi, smoothstep(.45, 1.0, tip) * .62)                  # sun-bleached tips
        k = mixc(k, hi, smoothstep(.72, 1.0, h) * .22)                    # crown catches the light
        jv, jh = L.jit[li]
        k = tuple(max(0, min(1, ch * (1 + .06 * jv))) for ch in k)
        k = mixc(k, hi if jh > 0 else lo, abs(jh) * .10)
        s = noise.noise(Vector((c.x * 90 + seed, c.y * 20, c.z * 90)))
        k = mixc(k, hi if s > 0 else lo, min(.18, abs(s) * .3))
        if blush:
            w = max(smoothstep(.030 * hs, .008 * hs, (c - q).length) for q in cheeks)
            k = mixc(k, mixc(k, BLUSH, .75), w * blush)
        return k
    return fn


# ---- face and the hard bits ------------------------------------------------------------------------------
def horn(m, side, col=HORN, tip=HORNTIP, scale=1.0, style='classic'):
    """Out sideways, then up and a little forward to a fine point; cream at the root, smoky at the tip."""
    s, k = side, scale
    if style == 'classic':
        pts = [(.064 * s, .262, .092), (.112 * s, .266, .096), (.156 * s, .278, .095), (.186 * s, .302, .090), (.196 * s, .330, .084), (.196 * s, .346, .081)]
        rs = [.021, .0195, .016, .0115, .0065, .0022]
    else:  # stubby calf horns
        pts = [(.064 * s, .266, .092), (.094 * s, .282, .094), (.108 * s, .302, .091), (.110 * s, .312, .090)]
        rs = [.018, .015, .009, .003]
    pts = [Vector((HEAD.x + (p[0] - HEAD.x) * k, HEAD.y + (p[1] - HEAD.y) * k, HEAD.z + (p[2] - HEAD.z) * k)) for p in pts]
    rs = [x * k for x in rs]
    end = abs(pts[-1].x)
    base = abs(pts[0].x)

    def fn(c, b):
        t = max(0.0, (abs(c.x) - base) / max(end - base, 1e-4) + max(0, c.y - pts[-2].y) * 6)
        q = mixc(mixc(col, (.86, .80, .70), smoothstep(.0, .12, -t + .12) * .5), tip, smoothstep(.42, 1.0, t) ** 1.1)
        return q
    m.tube(pts, rs, col, 'Horn', seg=8, curve=2, colorfn=fn, vary=0, exact=True)


def eye(m, s, hs):
    """A big glossy eye: a 16-sided dome so it stays round, deep brown-black, warmer at the bottom, two catchlights."""
    e = Vector((s * .036 * hs, HEAD.y + .003 * hs, HEAD.z + .089 * hs))
    r, d = .0175 * hs, .0175 * hs
    prof = [(r * math.cos(math.radians(t)), d * math.sin(math.radians(t))) for t in (-40, 0, 30, 55, 75)] + [(0, d)]

    def iris(c, b):   # lathe local: y looks out of the eye, -z is up
        return mixc(EYE, hexc('4e2c20'), smoothstep(-.2, .9, c.z / r) * .9)
    m.lathe(prof, EYE, 'Eye', pos=e, rot=(90 - 6, 0, s * -10), scale=(1, .72, 1.18), seg=16, exact=True, vary=0, colorfn=iris)
    m.ball(.0050 * hs, (1, 1, 1), 'Emit', pos=e + Vector((s * .004 * hs + .003 * hs, .008 * hs, .0118 * hs)), scale=(1, 1, .5), vary=0)
    m.ball(.0024 * hs, (.92, .92, .95), 'Emit', pos=e + Vector((-s * .005 * hs, -.007 * hs, .0122 * hs)), scale=(1, 1, .5), vary=0)


def muzzle(m, hs, blush=.3):
    """Soft pink nose pad: lighter on top, rosy at the sides, two tear-drop nostrils and a wee smile."""
    mz = Vector((0, HEAD.y - .044 * hs, HEAD.z + .088 * hs))
    rx, ry, rz = .050 * 1.30 * hs, .050 * .86 * hs, .050 * .84 * hs

    def pad(c, b):
        u = c / .050
        k = mixc(NOSE, hexc('f8d2c6'), smoothstep(.1, .9, u.y) * .55)
        k = mixc(k, mixc(NOSE, BLUSH, .6), smoothstep(.55, .95, abs(u.x)) * blush * 1.6)
        return mixc(k, hexc('d99484'), smoothstep(-.3, -.95, u.y) * .45)
    m.ball(.050 * hs, NOSE, 'Skin', pos=mz, scale=(1.30, .86, .84), vary=0, colorfn=pad)
    for s in (-1, 1):
        q = mz + Vector((s * .023 * hs, .006 * hs, rz * .92))
        m.ball(.0095 * hs, NOSED, 'Skin', pos=q, scale=(.95, .62, .42), rot=(-24, 0, s * 28), vary=0)
    m.tube([(-.017 * hs, mz.y - .020 * hs, mz.z + .0345 * hs), (-.006 * hs, mz.y - .025 * hs, mz.z + .0375 * hs), (0, mz.y - .022 * hs, mz.z + .038 * hs),
            (.006 * hs, mz.y - .025 * hs, mz.z + .0375 * hs), (.017 * hs, mz.y - .020 * hs, mz.z + .0345 * hs)],
           .0022 * hs, NOSED, 'Skin', seg=5, curve=2, vary=0, exact=True)


def hoof(m, p):
    m.lathe([(0, 0), (.029, 0), (.032, .003), (.031, .011), (.027, .017), (0, .017)], HOOF, 'Horn', pos=p, seg=9, exact=True, vary=0,
            colorfn=lambda c, b: mixc(HOOF, hexc('6a5040'), smoothstep(.010, .017, c.y) * .5))


def coo(name, fur='ginger', folder='Coos', horns='classic', fringe=1.0, eyes=True, legs=True, tail=True, nose=True,
        body_scale=(1, 1, 1), head_scale=1.0, seed=None, ao=.7, blush=.3, fur_tris=1900):
    """One wee coo. Returns the Model so a costume can be added before finish()."""
    seed = sum(map(ord, name)) % 97 if seed is None else seed
    base, top, bot = FUR[fur] if isinstance(fur, str) else fur
    m = CooModel(name, folder, ao=ao, aodist=.12, angle=85)
    bx, by, bz = body_scale
    hs = head_scale
    H = HEAD
    core, L = _coat(seed, bx, by, bz, hs, fringe)
    if not tail: L.shapes.pop(); L.samples = [x for x in L.samples if x[1] != len(L.jit) - 1]
    shaggy(m, core + L.shapes, base, colorfn=_furshade(top, bot, base, L, seed, blush if nose else 0, hs), seed=seed, tris=fur_tris, L=L)
    if nose: muzzle(m, hs, blush)
    if eyes:
        for s in (-1, 1): eye(m, s, hs)
    # ears stick out sideways under the horns, pink inside
    for s in (-1, 1):
        ep = Vector((s * .102 * hs, H.y + .014 * hs, H.z - .008 * hs))
        inner = mixc(hexc('e9a69a'), BLUSH, .3)
        m.ball(.027 * hs, hexc(base), 'Fur', pos=ep, scale=(1.35, .55, .85), rot=(0, s * -12, s * -22), vary=0,
               colorfn=lambda c, b, ii=inner, bb=hexc(base): mixc(bb, ii, smoothstep(.2, .7, c.z / .027) * smoothstep(.95, .55, abs(c.x) / .027)))
    if horns:
        for s in (-1, 1): horn(m, s, style=horns, scale=hs)
    if legs:
        lc = mixc(hexc(bot), hexc(base), .35)
        for x in (-1, 1):
            for z in (-1, 1):
                p = (x * .066 * bx, 0, z * .068 * bz - .012)
                m.cyl(.026, .036, lc, 'Fur', pos=(p[0], .032, p[2]), r2=.030, seg=8, caps=False, vary=0)
                hoof(m, p)
    if tail:
        m.tube([(0, .150, -.128 * bz), (0, .134, -.146 * bz), (0, .110, -.152 * bz)], [.008, .007, .006], hexc(base), 'Fur', seg=6, curve=2, vary=0, exact=True)
    m.seed = seed
    return m


def preview_materials():
    """Blender-side stand-ins for the Unity looks, so previews and icons read right (glossy eyes and horns)."""
    for name, rough, spec in (('Glass', .18, .7), ('Plastic', .45, .4), ('Metal', .3, .5), ('Fur', .75, .3), ('Paint', .6, .4), ('Horn', .45, .4),
                              ('Eye', .18, .7), ('Skin', .55, .4), ('Gold', .32, .6), ('Bronze', .32, .6), ('Crystal', .08, .8), ('Moon', .5, .4)):
        mt = bpy.data.materials.get(name)
        if not mt or not mt.node_tree: continue
        bs = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs: continue
        bs.inputs['Roughness'].default_value = rough
        if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value = spec
        if name in ('Gold', 'Bronze'):
            bs.inputs['Metallic'].default_value, bs.inputs['Roughness'].default_value = .9, .32
        if name == 'Crystal':
            bs.inputs['Roughness'].default_value = .08
            if 'Coat Weight' in bs.inputs: bs.inputs['Coat Weight'].default_value = .6
        if name == 'Moon' and 'Emission Strength' in bs.inputs:
            mt.node_tree.links.new(next(n for n in mt.node_tree.nodes if n.type == 'VERTEX_COLOR').outputs['Color'], bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value = .35
        if name == 'Fur' and 'Sheen Weight' in bs.inputs:
            bs.inputs['Sheen Weight'].default_value = .5
            bs.inputs['Sheen Roughness'].default_value = .4


if __name__ == '__main__':
    reset()
    for i, f in enumerate(['ginger', 'black', 'dun', 'white', 'heather', 'loch']):
        coo('Test_' + f, f)
    for m in Model.all: m.finish(export=False)   # a preview only: nothing goes into game/
    preview_materials()
    portraits(os.path.join(ROOT, 'build', 'previews', 'coo_base.png'), cols=3)
